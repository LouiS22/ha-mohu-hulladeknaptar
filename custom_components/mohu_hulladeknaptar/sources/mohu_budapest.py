"""A MOHU Budapest címkeresője (mohubudapest.hu/hulladeknaptar).

Az oldal három lépésben kéri a címet, és a korábbi lépéseket a munkamenetben jegyzi meg.
Minden lekérdezés ezért végigmegy a kerület, közterület, házszám sorrenden. A válasz
az aktuális hetet és az azt követő négy hetet tartalmazza.
"""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from html.parser import HTMLParser
import json
import logging
import re
from typing import Any

import aiohttp

from ..const import (
    BIO,
    COMMUNAL,
    CONF_DISTRICT,
    CONF_HOUSE,
    CONF_STREET,
    GREEN,
    OTHER,
    SELECTIVE,
)
from .base import (
    AddressNotFound,
    Choice,
    Schedule,
    Source,
    SourceConnectionError,
    SourceFormatError,
    SourceSslError,
)

_LOGGER = logging.getLogger(__name__)

URL = "https://mohubudapest.hu/hulladeknaptar"
TIMEOUT = aiohttp.ClientTimeout(total=45)
USER_AGENT = "HomeAssistant ha-mohu-hulladeknaptar"

_DATE = re.compile(r"(20\d\d)\.\s*(\d{1,2})\.\s*(\d{1,2})")
_SPACES = re.compile(r"\s+")
# A konyhai hulladék nevében is benne van a „zöld” szó, ezért azt vesszük ki elsőként.
_BIO = re.compile(r"konyhai(?:\s+zöld\S*(?:\s+és)?)?(?:\s+élelmiszer\w*)?|élelmiszer\w*")
_TYPES = (
    (GREEN, re.compile(r"(?:kerti\s+)?zöld\w*")),
    (SELECTIVE, re.compile(r"szelektív")),
    (COMMUNAL, re.compile(r"kommunális|vegyes")),
)


def _clean(value: str) -> str:
    return _SPACES.sub(" ", value).strip()


class _Page(HTMLParser):
    """Kigyűjti a legördülők elemeit, a táblázat sorait és a hibaüzeneteket."""

    def __init__(self, markup: str) -> None:
        super().__init__()
        self.options: list[tuple[str, str, str]] = []  # legördülő neve, érték, felirat
        self.rows: list[list[str]] = []
        self.alert = False
        self._select = ""
        self._option: list[str] | None = None
        self._value = ""
        self._cell: list[str] | None = None
        self.feed(markup)
        self.close()
        self._end_option()
        self._end_cell()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        if "alert" in (attributes.get("class") or "").split():
            self.alert = True
        if tag == "select":
            self._select = attributes.get("name") or ""
        elif tag == "option":
            self._end_option()
            self._option, self._value = [], attributes.get("value") or ""
        elif tag == "tr":
            self._end_cell()
            self.rows.append([])
        elif tag == "td":
            self._end_cell()
            self._cell = []
        elif self._cell is not None:
            self._cell.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag == "option":
            self._end_option()
        elif tag == "select":
            self._end_option()
            self._select = ""
        elif tag in ("td", "tr", "table"):
            self._end_cell()

    def handle_data(self, data: str) -> None:
        if self._option is not None:
            self._option.append(data)
        elif self._cell is not None:
            self._cell.append(data)

    def _end_option(self) -> None:
        if self._option is not None:
            self.options.append((self._select, self._value, _clean("".join(self._option))))
            self._option = None

    def _end_cell(self) -> None:
        if self._cell is not None:
            if not self.rows:
                self.rows.append([])
            self.rows[-1].append(_clean("".join(self._cell)))
            self._cell = None

    def choices(self, select: str | None = None) -> list[Choice]:
        """A valódi választási lehetőségek, ismétlődés és kitöltő sor nélkül."""
        found: dict[str, Choice] = {}
        for name, value, label in self.options:
            if select is not None and name != select:
                continue
            if value in ("", "0", "false") or label.lower().startswith("kérem"):
                continue
            found.setdefault(value, Choice(value, label or value))
        return list(found.values())


def waste_types(label: str) -> set[str]:
    """A táblázat feliratából a hulladékfajták."""
    rest = label.lower()
    found: set[str] = set()
    if _BIO.search(rest):
        found.add(BIO)
        rest = _BIO.sub(" ", rest)
    for kind, pattern in _TYPES:
        if pattern.search(rest):
            found.add(kind)
    if not found and label:
        _LOGGER.debug("Ismeretlen hulladékfajta: %s", label)
        found.add(OTHER)
    return found


def parse_schedule(markup: str) -> Schedule:
    """A találati táblázat feldolgozása."""
    days: Schedule = {}
    for row in _Page(markup).rows:
        for index, cell in enumerate(row):
            if match := _DATE.search(cell):
                try:
                    day = date(*(int(part) for part in match.groups()))
                except ValueError:
                    break
                if kinds := waste_types(_clean(" ".join(row[index + 1 :]))):
                    days.setdefault(day, set()).update(kinds)
                break
    return days


class MohuBudapest(Source):
    """Budapesti címek szállítási napjai."""

    key = "mohu_budapest"

    async def districts(self) -> list[Choice]:
        """Az irányítószámok."""
        found = [
            choice
            for choice in _Page(await self._request("GET")).choices("district")
            if choice.value.isdigit()
        ]
        if not found:
            raise SourceFormatError("Nincs kerületlista az oldalon")
        return found

    async def streets(self, district: str) -> list[Choice]:
        """A kerület közterületei."""
        markup = await self._ajax(
            "onSelectDistricts", "publicPlaces", {"district": district}
        )
        return self._choices(markup, district)

    async def houses(self, district: str, street: str) -> list[Choice]:
        """A közterület házszámai."""
        await self.streets(district)
        markup = await self._ajax(
            "onSavePublicPlace", "houseNumbers", {"publicPlace": street}
        )
        return self._choices(markup, street)

    async def schedule(self, address: Mapping[str, Any]) -> Schedule:
        """A cím szállítási napjai."""
        house = address[CONF_HOUSE]
        houses = await self.houses(address[CONF_DISTRICT], address[CONF_STREET])
        if house not in {choice.value for choice in houses}:
            raise AddressNotFound(house)
        markup = await self._ajax("onSearch", "calSearchResults", {"houseNumber": house})
        if not (days := parse_schedule(markup)):
            if _Page(markup).alert:
                raise AddressNotFound(house)
            raise SourceFormatError("A válaszban nincs szállítási nap")
        return days

    @staticmethod
    def _choices(markup: str, value: str) -> list[Choice]:
        page = _Page(markup)
        if choices := page.choices():
            return choices
        # Az oldal hibaüzenettel vagy csak kitöltő sort tartalmazó listával jelzi, ha nincs találat.
        if page.alert or page.options:
            raise AddressNotFound(value)
        raise SourceFormatError("Üres lista érkezett")

    async def _ajax(self, handler: str, partial: str, data: dict[str, str]) -> str:
        body = await self._request(
            "POST",
            data=data,
            headers={
                "X-October-Request-Handler": handler,
                "X-October-Request-Partials": f"ajax/{partial}",
                "X-Requested-With": "XMLHttpRequest",
            },
        )
        try:
            answer = json.loads(body)
        except ValueError as err:
            raise SourceFormatError("A válasz nem JSON") from err
        if not isinstance(answer, dict):
            raise SourceFormatError("Váratlan válasz")
        return " ".join(value for value in answer.values() if isinstance(value, str))

    async def _request(
        self,
        method: str,
        *,
        data: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> str:
        try:
            async with self._session.request(
                method,
                URL,
                data=data,
                headers={"User-Agent": USER_AGENT, **(headers or {})},
                timeout=TIMEOUT,
            ) as response:
                response.raise_for_status()
                return await response.text(encoding="utf-8", errors="replace")
        except aiohttp.ClientConnectorCertificateError as err:
            raise SourceSslError(str(err)) from err
        except (aiohttp.ClientError, TimeoutError) as err:
            raise SourceConnectionError(f"{type(err).__name__}: {err}") from err
