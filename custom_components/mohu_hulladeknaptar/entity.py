"""Közös entitásalap."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, text
from .coordinator import MohuConfigEntry, MohuCoordinator


def type_unique_id(entry: MohuConfigEntry, kind: str) -> str:
    """Egy hulladékfajta szenzorának azonosítója."""
    return f"{entry.entry_id}_type_{kind}"


class MohuEntity(CoordinatorEntity[MohuCoordinator]):
    """Egy cím entitása. A nevet a beállított nyelv adja, nem a rendszer nyelve."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: MohuCoordinator, key: str) -> None:
        """Név és eszköz beállítása."""
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_name = text(coordinator.language, key)
        self._attr_translation_key = key  # az ikonhoz, lásd icons.json
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            manufacturer="MOHU Budapest",
            model="Hulladéknaptár" if coordinator.language == "hu" else "Waste calendar",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://mohubudapest.hu/hulladeknaptar",
        )
