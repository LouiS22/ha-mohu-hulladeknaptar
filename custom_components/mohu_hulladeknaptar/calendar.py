"""Naptár a szállítási napokkal."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .const import text
from .coordinator import MohuConfigEntry, MohuCoordinator
from .entity import MohuEntity


async def async_setup_entry(
    hass: HomeAssistant,
    entry: MohuConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Létrehozás."""
    async_add_entities([WasteCalendar(entry.runtime_data)])


class WasteCalendar(MohuEntity, CalendarEntity):
    """Fajtánként egy egész napos esemény minden szállítási napon."""

    _attr_icon = "mdi:calendar-month"

    def __init__(self, coordinator: MohuCoordinator) -> None:
        """Azonosító beállítása."""
        super().__init__(coordinator, "calendar")

    def _events(self) -> list[CalendarEvent]:
        coordinator = self.coordinator
        return [
            CalendarEvent(
                start=day,
                end=day + timedelta(days=1),
                summary=text(coordinator.language, kind),
                location=coordinator.config_entry.title,
                uid=f"{day.isoformat()}_{kind}_{coordinator.config_entry.entry_id}",
            )
            for day, kinds in coordinator.pickups()
            for kind in kinds
        ]

    @property
    def event(self) -> CalendarEvent | None:
        """A mostani vagy a következő esemény."""
        today = dt_util.now().date()
        return next((event for event in self._events() if event.start >= today), None)

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        """Az időszak eseményei."""
        return [
            event
            for event in self._events()
            if event.start_datetime_local < end_date and event.end_datetime_local > start_date
        ]
