"""A cím szállítási napjainak lekérdezése és megőrzése."""

from __future__ import annotations

from collections.abc import AsyncIterator, Mapping
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
import logging
from typing import Any

import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import issue_registry as ir
from homeassistant.helpers.aiohttp_client import async_create_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from homeassistant.util import dt as dt_util

from .const import (
    CONF_DISTRICT,
    CONF_EXCLUDED,
    CONF_HOUSE,
    CONF_LANGUAGE,
    CONF_REMINDER_END,
    CONF_REMINDER_START,
    CONF_SOURCE,
    CONF_STREET,
    CONF_VERIFY_SSL,
    DEFAULT_LANGUAGE,
    DEFAULT_REMINDER_END,
    DEFAULT_REMINDER_START,
    DOMAIN,
    KEEP_PAST,
    RETRY_INTERVAL,
    STALE_AFTER,
    UPDATE_INTERVAL,
    WASTE_TYPES,
    translation_key,
)
from .sources import SOURCES, AddressNotFound, Schedule, Source, SourceError

_LOGGER = logging.getLogger(__name__)

type MohuConfigEntry = ConfigEntry[MohuCoordinator]


@asynccontextmanager
async def open_source(
    hass: HomeAssistant, key: str, verify_ssl: bool
) -> AsyncIterator[Source]:
    """Adatforrás saját sütikkel, hogy a címek lekérdezései ne keveredjenek."""
    session = async_create_clientsession(
        hass,
        verify_ssl=verify_ssl,
        auto_cleanup=False,
        cookie_jar=aiohttp.CookieJar(),
    )
    try:
        yield SOURCES[key](session)
    finally:
        session.detach()


def address_key(data: Mapping[str, Any]) -> str:
    """A címet egyértelműen azonosító szöveg."""
    return "|".join(data[key] for key in (CONF_SOURCE, CONF_DISTRICT, CONF_STREET, CONF_HOUSE))


def sort_types(types: set[str] | list[str]) -> list[str]:
    """A hulladékfajták a megjelenítés sorrendjében."""
    return [kind for kind in WASTE_TYPES if kind in types]


@dataclass
class MohuData:
    """Egy cím adatai."""

    pickups: Schedule = field(default_factory=dict)
    types: list[str] = field(default_factory=list)
    last_success: datetime | None = None


class MohuCoordinator(DataUpdateCoordinator[MohuData]):
    """Lekérdezi egy cím szállítási napjait, és hiba esetén a mentettet használja."""

    config_entry: MohuConfigEntry

    def __init__(self, hass: HomeAssistant, entry: MohuConfigEntry) -> None:
        """Beállítások átvétele."""
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=UPDATE_INTERVAL,
        )
        self._store: Store[dict[str, Any]] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self._address = address_key(entry.data)
        self._cache = MohuData()
        self._failing = False
        self.marked: set[date] = set()
        options = entry.options
        self.language: str = options.get(CONF_LANGUAGE, DEFAULT_LANGUAGE)
        self.excluded: set[str] = set(options.get(CONF_EXCLUDED, []))
        self.reminder_start = time.fromisoformat(
            options.get(CONF_REMINDER_START, DEFAULT_REMINDER_START)
        )
        self.reminder_end = time.fromisoformat(
            options.get(CONF_REMINDER_END, DEFAULT_REMINDER_END)
        )

    async def async_load(self) -> None:
        """A mentett naptár betöltése."""
        if not (saved := await self._store.async_load()):
            return
        # Címváltás után a régi cím napjai nem jelenhetnek meg.
        if saved.get("address", self._address) != self._address:
            return
        self._cache = MohuData(
            pickups={
                date.fromisoformat(day): set(kinds)
                for day, kinds in saved["pickups"].items()
            },
            types=sort_types(saved["types"]),
            last_success=dt_util.parse_datetime(saved["last_success"] or ""),
        )
        self.marked = {date.fromisoformat(day) for day in saved["marked"]}
        if "address" not in saved:  # 0.2.0 előtti mentés
            await self._async_save()

    async def async_remove_saved(self) -> None:
        """A mentett naptár törlése a cím eltávolításakor."""
        await self._store.async_remove()

    async def _async_update_data(self) -> MohuData:
        data = self.config_entry.data
        try:
            async with open_source(
                self.hass, data[CONF_SOURCE], data[CONF_VERIFY_SSL]
            ) as source:
                fetched = await source.schedule(data)
        except SourceError as err:
            return self._use_cache(err)

        today = dt_util.now().date()
        past = {
            day: kinds
            for day, kinds in self._cache.pickups.items()
            if today - KEEP_PAST <= day < today
        }
        self._cache = MohuData(
            pickups=dict(sorted({**past, **fetched}.items())),
            types=sort_types({*self._cache.types, *(k for v in fetched.values() for k in v)}),
            last_success=dt_util.utcnow(),
        )
        self.marked = {day for day in self.marked if day >= today}
        if self._failing:
            _LOGGER.info("A MOHU hulladéknaptár újra elérhető")
        self._failing = False
        self.update_interval = UPDATE_INTERVAL
        self._clear_issues()
        await self._async_save()
        return self._cache

    def _use_cache(self, err: SourceError) -> MohuData:
        self.update_interval = RETRY_INTERVAL
        success = self._cache.last_success
        if isinstance(err, AddressNotFound):
            self._raise_issue("address_not_found")
        elif success and dt_util.utcnow() - success > STALE_AFTER:
            self._raise_issue("source_unavailable")
        if not any(day >= dt_util.now().date() for day in self._cache.pickups):
            raise UpdateFailed(
                translation_domain=DOMAIN,
                translation_key=translation_key(self.language, "update_failed"),
                translation_placeholders={"error": str(err) or type(err).__name__},
            ) from err
        if not self._failing:
            _LOGGER.warning(
                "Nem sikerült lekérdezni a naptárt, a legutóbb mentett marad érvényben: %r",
                err,
            )
        self._failing = True
        return self._cache

    def _issue_id(self, key: str) -> str:
        return f"{key}_{self.config_entry.entry_id}"

    def _raise_issue(self, key: str) -> None:
        ir.async_create_issue(
            self.hass,
            DOMAIN,
            self._issue_id(key),
            is_fixable=False,
            severity=ir.IssueSeverity.WARNING,
            translation_key=translation_key(self.language, key),
            translation_placeholders={"address": self.config_entry.title},
        )

    def _clear_issues(self) -> None:
        for key in ("address_not_found", "source_unavailable"):
            ir.async_delete_issue(self.hass, DOMAIN, self._issue_id(key))

    async def _async_save(self) -> None:
        success = self._cache.last_success
        await self._store.async_save(
            {
                "address": self._address,
                "pickups": {
                    day.isoformat(): sort_types(kinds)
                    for day, kinds in self._cache.pickups.items()
                },
                "types": self._cache.types,
                "last_success": success.isoformat() if success else None,
                "marked": sorted(day.isoformat() for day in self.marked),
            }
        )

    # --- A kiválasztott fajtákra szűrt adatok ---

    @property
    def types(self) -> list[str]:
        """A címen elérhető és a felhasználó által kért fajták."""
        return [kind for kind in self.data.types if kind not in self.excluded]

    def pickups(self, kind: str | None = None) -> list[tuple[date, list[str]]]:
        """Szállítási napok időrendben, a múltbeliekkel együtt."""
        wanted = {kind} if kind else set(self.types)
        return [
            (day, sort_types(kinds & wanted))
            for day, kinds in sorted(self.data.pickups.items())
            if kinds & wanted
        ]

    def upcoming(self, kind: str | None = None) -> list[tuple[date, list[str]]]:
        """A mai és a későbbi szállítási napok."""
        today = dt_util.now().date()
        return [pickup for pickup in self.pickups(kind) if pickup[0] >= today]

    def target(self) -> date | None:
        """Az a szállítás, amelyre most készülni kell."""
        now = dt_util.now()
        for day, _ in self.upcoming():
            if day > now.date() or now.time() < self.reminder_end:
                return day
        return None

    @property
    def due(self) -> bool:
        """Ki kell-e most tenni a kukát."""
        if (target := self.target()) is None or target in self.marked:
            return False
        now = dt_util.now()
        if target == now.date():
            return True
        return (
            target - now.date() == timedelta(days=1) and now.time() >= self.reminder_start
        )

    async def async_mark(self, done: bool) -> None:
        """Az esedékes szállítás megjelölése kitettként."""
        if (target := self.target()) is None:
            return
        if done:
            self.marked.add(target)
        else:
            self.marked.discard(target)
        await self._async_save()
        self.async_update_listeners()

    @callback
    def async_clock_tick(self, _now: datetime) -> None:
        """A dátumtól függő állapotok frissítése lekérdezés nélkül."""
        self.async_update_listeners()
