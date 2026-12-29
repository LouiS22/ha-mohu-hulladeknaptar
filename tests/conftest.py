"""Közös tesztelemek. A válaszok a mohubudapest.hu szerkezetét követik, kitalált napokkal."""

from datetime import date, timedelta
import json
import re

import pytest

from custom_components.mohu_hulladeknaptar.const import DOMAIN
from custom_components.mohu_hulladeknaptar.sources.mohu_budapest import URL

ADDRESS = {
    "source": "mohu_budapest",
    "district": "1011",
    "street": "Minta---utca",
    "house_number": "10",
    "verify_ssl": True,
}
OPTIONS = {
    "language": "hu",
    "excluded_types": [],
    "reminder_start": "18:00:00",
    "reminder_end": "08:00:00",
}
PAGE = """<form><select name="district"><option value="">Kérem, válasszon</option>
<option value="1011">Budapest I. (1011)</option><option value="1152">Budapest XV. (1152)</option>
<option value="1152">Budapest XV. (1152)</option></select></form>"""
STREETS = """<select name="publicPlace"><option value="">Kérem, válasszon</option>
<option value="Minta---utca">Minta utca</option><option value="Pr&oacute;ba---t&eacute;r">Próba tér</option></select>"""
HOUSES = """<select name="houseNumber"><option value="">Kérem, válasszon</option>
<option value="10">10</option><option value="12/A">12/A</option></select>"""


def row(day: date, *kinds: str) -> str:
    cells = "".join(
        f'<div class="communal d-inline-block"><i class="fas fa-trash fa-lg mr-2"></i>{kind}</div>'
        for kind in kinds
    )
    return f"<tr><td>Nap</td><td>{day:%Y.%m.%d}</td><td>{cells}</td></tr>"


def results(rows: list[str]) -> str:
    return f'<div class="col-12 mt-4"><table>{"".join(rows)}</table></div>'


class Server:
    """A MOHU oldal utánzata."""

    def __init__(self, mock) -> None:
        self.mock = mock
        self.rows: list[str] = []
        self.houses = HOUSES
        self.calls: list[tuple[str, dict]] = []
        self.error: Exception | None = None
        self.garbage: str | None = None
        mock.get(re.compile(re.escape(URL)), side_effect=self.answer)
        mock.post(re.compile(re.escape(URL)), side_effect=self.answer)

    async def answer(self, method, url, data):
        from pytest_homeassistant_custom_component.test_util.aiohttp import (
            AiohttpClientMockResponse,
        )

        if self.error:
            raise self.error
        self.calls.append((method, data))
        if self.garbage is not None:
            body = self.garbage
        elif method.lower() == "get":
            body = PAGE
        elif "district" in data:
            body = json.dumps({".publicPlaces": STREETS})
        elif "publicPlace" in data:
            body = json.dumps({"ajax/houseNumbers": self.houses})
        else:
            body = json.dumps({".results": results(self.rows)})
        return AiohttpClientMockResponse(method, url, text=body)


@pytest.fixture(autouse=True)
def _custom(enable_custom_integrations):
    return


@pytest.fixture
def server(aioclient_mock):
    return Server(aioclient_mock)


@pytest.fixture
async def budapest_time(hass):
    await hass.config.async_set_time_zone("Europe/Budapest")


@pytest.fixture
def entry(hass):
    from pytest_homeassistant_custom_component.common import MockConfigEntry

    item = MockConfigEntry(
        domain=DOMAIN,
        title="1011 Budapest, Minta utca 10",
        data=ADDRESS,
        options=OPTIONS,
        unique_id="mohu_budapest|1011|Minta---utca|10",
    )
    item.add_to_hass(hass)
    return item


def days(start: date, *offsets: int) -> list[date]:
    return [start + timedelta(days=offset) for offset in offsets]
