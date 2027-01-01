"""MOHU Hulladéknaptár integráció."""

from __future__ import annotations

from datetime import time
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url, remove_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv, entity_registry as er
from homeassistant.helpers.event import async_track_time_change
from homeassistant.helpers.typing import ConfigType
from homeassistant.loader import async_get_integration

from .const import DOMAIN, WASTE_TYPES
from .coordinator import MohuConfigEntry, MohuCoordinator
from .entity import type_unique_id

PLATFORMS = [Platform.BINARY_SENSOR, Platform.CALENDAR, Platform.SENSOR, Platform.SWITCH]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
FRONTEND_URL = f"/{DOMAIN}"
FRONTEND_DIR = Path(__file__).parent / "frontend"
CARDS_URL = f"{FRONTEND_URL}/mohu-hulladeknaptar-cards.js"


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """A kártyák mappája; újraindításig megmarad, ezért csak egyszer kell felvenni."""
    await hass.http.async_register_static_paths(
        [StaticPathConfig(FRONTEND_URL, str(FRONTEND_DIR), False)]
    )
    return True


async def _async_cards_url(hass: HomeAssistant) -> str:
    """A verzió a címben: frissítés után a böngésző az új fájlt tölti be."""
    integration = await async_get_integration(hass, DOMAIN)
    return f"{CARDS_URL}?v={integration.version}"


async def _async_remove_cards(hass: HomeAssistant, entry: MohuConfigEntry) -> None:
    """A kártyák szkriptjének levétele, ha más cím már nem használja."""
    url = await _async_cards_url(hass)
    if not any(
        other.state in (ConfigEntryState.LOADED, ConfigEntryState.SETUP_RETRY)
        for other in hass.config_entries.async_entries(DOMAIN)
        if other.entry_id != entry.entry_id
    ):
        remove_extra_js_url(hass, url)
        remove_extra_js_url(hass, url, es5=True)


async def async_setup_entry(hass: HomeAssistant, entry: MohuConfigEntry) -> bool:
    """Egy cím beállítása."""
    # Az első lekérdezés előtt: a kártyák akkor is betöltődnek, ha a forrás nem érhető el.
    url = await _async_cards_url(hass)
    add_extra_js_url(hass, url)
    # Régebbi böngészőknek a felület másik változata töltődik be, oda külön kell felvenni.
    add_extra_js_url(hass, url, es5=True)

    coordinator = MohuCoordinator(hass, entry)
    await coordinator.async_load()
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator

    registry = er.async_get(hass)
    # A kikapcsolt, illetve címváltás után a már nem elérhető fajták szenzorai nem maradnak meg.
    for kind in set(WASTE_TYPES) - set(coordinator.types):
        if entity_id := registry.async_get_entity_id(
            Platform.SENSOR, DOMAIN, type_unique_id(entry, kind)
        ):
            registry.async_remove(entity_id)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    # A fő szenzor hivatkozik a kapcsolóra, ami csak most került a nyilvántartásba.
    coordinator.async_update_listeners()

    for moment in {time(0, 0, 1), coordinator.reminder_start, coordinator.reminder_end}:
        entry.async_on_unload(
            async_track_time_change(
                hass,
                coordinator.async_clock_tick,
                hour=moment.hour,
                minute=moment.minute,
                second=moment.second,
            )
        )
    return True


async def async_unload_entry(hass: HomeAssistant, entry: MohuConfigEntry) -> bool:
    """Egy cím leállítása."""
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await _async_remove_cards(hass, entry)
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: MohuConfigEntry) -> None:
    """A mentett adatok törlése."""
    # Sikertelen indulás után nincs leállítás, ezért itt is el kell távolítani.
    await _async_remove_cards(hass, entry)
    coordinator = MohuCoordinator(hass, entry)
    coordinator._clear_issues()  # noqa: SLF001
    await coordinator.async_remove_saved()
