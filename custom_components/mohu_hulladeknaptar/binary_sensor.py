"""Jelzés, ha ki kell tenni a kukát."""

from __future__ import annotations

from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .const import text
from .coordinator import MohuConfigEntry, MohuCoordinator
from .entity import MohuEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MohuConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Létrehozás."""
    async_add_entities([DueSensor(entry.runtime_data)])


class DueSensor(MohuEntity, BinarySensorEntity):
    """Bekapcsolt a szállítás előtti estétől, amíg ki nem tették a kukát."""

    _attr_icon = "mdi:trash-can-clock"

    def __init__(self, coordinator: MohuCoordinator) -> None:
        """Azonosító beállítása."""
        super().__init__(coordinator, "due")

    @property
    def is_on(self) -> bool:
        """Ki kell-e most tenni."""
        return self.coordinator.due

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Melyik szállításról és mely fajtákról van szó."""
        coordinator = self.coordinator
        target = coordinator.target()
        kinds = dict(coordinator.upcoming()).get(target, []) if target else []
        return {
            "date": target.isoformat() if target else None,
            "types": [text(coordinator.language, kind) for kind in kinds],
        }
