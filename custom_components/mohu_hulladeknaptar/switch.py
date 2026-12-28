"""Kapcsoló, amellyel jelezhető, hogy a kuka már kint van."""

from __future__ import annotations

from typing import Any

from homeassistant.components.switch import SwitchEntity
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import MohuConfigEntry, MohuCoordinator
from .entity import MohuEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MohuConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Létrehozás."""
    async_add_entities([OutSwitch(entry.runtime_data)])


class OutSwitch(MohuEntity, SwitchEntity):
    """A soron következő szállításra vonatkozik, utána magától kikapcsol."""

    _attr_icon = "mdi:check-circle"

    def __init__(self, coordinator: MohuCoordinator) -> None:
        """Azonosító beállítása."""
        super().__init__(coordinator, "out")

    @property
    def is_on(self) -> bool:
        """Kitették-e már."""
        return self.coordinator.target() in self.coordinator.marked

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Megjelölés kitettként."""
        await self.coordinator.async_mark(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        """A jelölés visszavonása."""
        await self.coordinator.async_mark(False)
