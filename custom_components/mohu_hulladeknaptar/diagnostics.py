"""Letölthető diagnosztika, a cím nélkül."""

from __future__ import annotations

from typing import Any

from homeassistant.components.diagnostics import async_redact_data
from homeassistant.core import HomeAssistant

from .const import CONF_DISTRICT, CONF_HOUSE, CONF_STREET
from .coordinator import MohuConfigEntry


async def async_get_config_entry_diagnostics(
    hass: HomeAssistant, entry: MohuConfigEntry
) -> dict[str, Any]:
    """A hibakereséshez szükséges adatok."""
    coordinator = entry.runtime_data
    data = coordinator.data
    return {
        "data": async_redact_data(dict(entry.data), {CONF_DISTRICT, CONF_STREET, CONF_HOUSE}),
        "options": dict(entry.options),
        "last_success": data.last_success.isoformat() if data.last_success else None,
        "types": data.types,
        "pickups": {day.isoformat(): sorted(kinds) for day, kinds in data.pickups.items()},
    }
