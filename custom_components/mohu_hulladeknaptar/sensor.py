"""Szenzorok: a következő szállítás összesen és hulladékfajtánként."""

from __future__ import annotations

from datetime import date, datetime
from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.const import EntityCategory, Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import DOMAIN, TYPE_ICONS, text
from .coordinator import MohuConfigEntry, MohuCoordinator
from .entity import MohuEntity, type_unique_id


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MohuConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Szenzorok létrehozása, az idény közben megjelenő fajtáké is."""
    coordinator = entry.runtime_data
    async_add_entities([NextPickupSensor(coordinator), LastSuccessSensor(coordinator)])
    known: set[str] = set()

    @callback
    def add_types() -> None:
        new = [kind for kind in coordinator.types if kind not in known]
        if new:
            known.update(new)
            async_add_entities(TypeSensor(coordinator, kind) for kind in new)

    add_types()
    entry.async_on_unload(coordinator.async_add_listener(add_types))


class NextPickupSensor(MohuEntity, SensorEntity):
    """A legközelebbi szállítás napja. A kártyák ebből az entitásból dolgoznak."""

    _attr_device_class = SensorDeviceClass.DATE
    _attr_icon = "mdi:calendar-clock"
    _unrecorded_attributes = frozenset(
        {
            "integration",
            "language",
            "address",
            "pickups",
            "available_types",
            "target_date",
            "marked_dates",
            "switch_entity",
        }
    )

    def __init__(self, coordinator: MohuCoordinator) -> None:
        """Azonosító beállítása."""
        super().__init__(coordinator, "next")

    @property
    def native_value(self) -> date | None:
        """A legközelebbi szállítási nap."""
        upcoming = self.coordinator.upcoming()
        return upcoming[0][0] if upcoming else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """A következő szállítás részletei és a kártyák adatai."""
        coordinator = self.coordinator
        upcoming = coordinator.upcoming()
        day, kinds = upcoming[0] if upcoming else (None, [])
        target = coordinator.target()
        switch = er.async_get(self.hass).async_get_entity_id(
            Platform.SWITCH, DOMAIN, f"{coordinator.config_entry.entry_id}_out"
        )
        return {
            "days": (day - dt_util.now().date()).days if day else None,
            "types": [text(coordinator.language, kind) for kind in kinds],
            "integration": DOMAIN,
            "language": coordinator.language,
            "address": coordinator.config_entry.title,
            "available_types": coordinator.types,
            "pickups": [
                {"date": when.isoformat(), "types": what}
                for when, what in coordinator.pickups()
            ],
            "target_date": target.isoformat() if target else None,
            "marked_dates": sorted(when.isoformat() for when in coordinator.marked),
            "switch_entity": switch,
        }


class TypeSensor(MohuEntity, SensorEntity):
    """Egy hulladékfajta következő szállítási napja."""

    _attr_device_class = SensorDeviceClass.DATE
    _unrecorded_attributes = frozenset({"dates"})

    def __init__(self, coordinator: MohuCoordinator, kind: str) -> None:
        """Fajta beállítása."""
        super().__init__(coordinator, kind)
        self._kind = kind
        self._attr_unique_id = type_unique_id(coordinator.config_entry, kind)
        self._attr_icon = TYPE_ICONS[kind]

    @property
    def native_value(self) -> date | None:
        """A fajta legközelebbi szállítási napja."""
        upcoming = self.coordinator.upcoming(self._kind)
        return upcoming[0][0] if upcoming else None

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Hátralévő napok és a további időpontok."""
        dates = [day for day, _ in self.coordinator.upcoming(self._kind)]
        return {
            "days": (dates[0] - dt_util.now().date()).days if dates else None,
            "dates": [day.isoformat() for day in dates],
            "waste_type": self._kind,
        }


class LastSuccessSensor(MohuEntity, SensorEntity):
    """Mikor sikerült legutóbb lekérdezni a naptárt."""

    _attr_device_class = SensorDeviceClass.TIMESTAMP
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: MohuCoordinator) -> None:
        """Azonosító beállítása."""
        super().__init__(coordinator, "last_success")

    @property
    def native_value(self) -> datetime | None:
        """Az utolsó sikeres lekérdezés ideje."""
        return self.coordinator.data.last_success
