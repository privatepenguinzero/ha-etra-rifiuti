"""Today / tomorrow / next collection sensors."""

from __future__ import annotations

from datetime import date, timedelta

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.event import async_track_time_change
from homeassistant.util import dt as dt_util

from . import EtraConfigEntry
from .const import NONE_ICON, icon_for
from .entity import EtraEntity

NOTHING = "Niente"
NOT_PUBLISHED = "Non ancora pubblicato"


def join(wastes: list[str]) -> str:
    """'Umido', 'Umido e Secco', 'Umido, Secco e Vetro'."""
    if len(wastes) < 2:
        return wastes[0] if wastes else NOTHING
    return ", ".join(wastes[:-1]) + " e " + wastes[-1]


async def async_setup_entry(
    hass: HomeAssistant, entry: EtraConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(
        [
            DaySensor(coordinator, "oggi", 0),
            DaySensor(coordinator, "domani", 1),
            NextSensor(coordinator, "prossima"),
            ZoneSensor(coordinator, "zona"),
        ]
    )


class _MidnightMixin(EtraEntity):
    """Recompute right after midnight, not only when data is fetched."""

    async def async_added_to_hass(self) -> None:
        await super().async_added_to_hass()
        self.async_on_remove(
            async_track_time_change(self.hass, self._midnight, hour=0, minute=0, second=5)
        )

    @callback
    def _midnight(self, _now) -> None:
        self.async_write_ha_state()


class DaySensor(_MidnightMixin, SensorEntity):
    """What is collected today (offset 0) or tomorrow (offset 1)."""

    def __init__(self, coordinator, key: str, offset: int) -> None:
        super().__init__(coordinator, key)
        self._offset = offset

    @property
    def _day(self) -> date:
        return dt_util.now().date() + timedelta(days=self._offset)

    @property
    def _wastes(self) -> list[str] | None:
        sched = self.coordinator.data
        if not sched.covers(self._day):
            return None
        return sched.on(self._day)

    @property
    def native_value(self) -> str:
        wastes = self._wastes
        return NOT_PUBLISHED if wastes is None else join(wastes)

    @property
    def icon(self) -> str:
        wastes = self._wastes
        return icon_for(wastes[0]) if wastes else NONE_ICON

    @property
    def extra_state_attributes(self) -> dict:
        wastes = self._wastes or []
        return {
            "data": self._day.isoformat(),
            "rifiuti": wastes,
            "icone": [icon_for(w) for w in wastes],
            "pubblicato": self._wastes is not None,
            "zona": self.coordinator.data.zone,
        }


class NextSensor(_MidnightMixin, SensorEntity):
    """Date of the next collection from today on, with what is collected."""

    _attr_device_class = SensorDeviceClass.DATE

    def _next(self) -> tuple[date, list[str]] | None:
        today = dt_util.now().date()
        sched = self.coordinator.data
        for c in sched.collections:
            if c.day >= today:
                return c.day, sched.on(c.day)
        return None

    @property
    def native_value(self) -> date | None:
        nxt = self._next()
        return nxt[0] if nxt else None

    @property
    def icon(self) -> str:
        nxt = self._next()
        return icon_for(nxt[1][0]) if nxt else NONE_ICON

    def _week(self) -> list[dict]:
        """The next 7 days, used by the dashboard card."""
        today = dt_util.now().date()
        sched = self.coordinator.data
        out = []
        for i in range(7):
            day = today + timedelta(days=i)
            out.append(
                {
                    "data": day.isoformat(),
                    "rifiuti": sched.on(day),
                    "pubblicato": sched.covers(day),
                }
            )
        return out

    @property
    def extra_state_attributes(self) -> dict:
        nxt = self._next()
        base = {"zona": self.coordinator.data.zone, "giorni": self._week()}
        if not nxt:
            return {"rifiuti": [], "descrizione": None, "tra_giorni": None, **base}
        day, wastes = nxt
        return {
            "rifiuti": wastes,
            "descrizione": join(wastes),
            "tra_giorni": (day - dt_util.now().date()).days,
            **base,
        }


class ZoneSensor(EtraEntity, SensorEntity):
    """Collection zone ETRA assigns to this address (e.g. A or B)."""

    _attr_icon = "mdi:map-marker-radius-outline"

    @property
    def native_value(self) -> str | None:
        return self.coordinator.data.zone
