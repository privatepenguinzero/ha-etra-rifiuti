"""Calendar entity with every published collection."""

from __future__ import annotations

from datetime import datetime, timedelta

from homeassistant.components.calendar import CalendarEntity, CalendarEvent
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.util import dt as dt_util

from . import EtraConfigEntry
from .entity import EtraEntity
from .sensor import join

NOTE = "Esporre il rifiuto la sera prima."


async def async_setup_entry(
    hass: HomeAssistant, entry: EtraConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities([EtraCalendar(entry.runtime_data, "calendario")])


class EtraCalendar(EtraEntity, CalendarEntity):
    """One all-day event per collection day."""

    def _events(self) -> list[CalendarEvent]:
        sched = self.coordinator.data
        days = sorted({c.day for c in sched.collections})
        return [
            CalendarEvent(
                start=d,
                end=d + timedelta(days=1),
                summary=join(sched.on(d)),
                description=NOTE,
            )
            for d in days
        ]

    @property
    def event(self) -> CalendarEvent | None:
        today = dt_util.now().date()
        for ev in self._events():
            if ev.start >= today:
                return ev
        return None

    async def async_get_events(
        self, hass: HomeAssistant, start_date: datetime, end_date: datetime
    ) -> list[CalendarEvent]:
        start = dt_util.as_local(start_date).date()
        end = dt_util.as_local(end_date).date()
        return [ev for ev in self._events() if ev.end > start and ev.start < end]
