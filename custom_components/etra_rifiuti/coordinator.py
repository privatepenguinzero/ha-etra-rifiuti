"""Fetch the calendar a few times a day and keep the last good copy."""

from __future__ import annotations

from datetime import date, timedelta
import logging

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.storage import Store
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import Collection, EtraClient, EtraError, Schedule
from .const import CONF_BARRATO, CONF_CIVICO, CONF_UTENZA, CONF_VIA, DOMAIN

_LOGGER = logging.getLogger(__name__)
UPDATE_INTERVAL = timedelta(hours=6)

class EtraCoordinator(DataUpdateCoordinator[Schedule]):
    """Holds the published schedule for one address."""

    def __init__(self, hass: HomeAssistant, entry: ConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN} {entry.title}",
            update_interval=UPDATE_INTERVAL,
            config_entry=entry,
        )
        self._client = EtraClient(async_get_clientsession(hass))
        self._store: Store[dict] = Store(hass, 1, f"{DOMAIN}.{entry.entry_id}")
        self._merged: Schedule | None = None

    async def _async_update_data(self) -> Schedule:
        cfg = self.config_entry.data
        if self._merged is None:
            self._merged = await self._load()
        try:
            fresh = await self._client.calendar(
                cfg[CONF_VIA], cfg[CONF_CIVICO], cfg.get(CONF_BARRATO, ""), cfg[CONF_UTENZA]
            )
        except EtraError as err:
            if self._merged and self._merged.collections:
                _LOGGER.warning("ETRA non raggiungibile, uso i dati salvati: %s", err)
                return self._merged
            raise UpdateFailed(str(err)) from err
        # The site only shows three months: keep older months we saw before,
        # replace the ones it publishes now.
        old = self._merged or Schedule([], set())
        keep = [c for c in old.collections if (c.day.year, c.day.month) not in fresh.months]
        self._merged = Schedule(
            sorted(keep + fresh.collections, key=lambda c: (c.day, c.waste)),
            old.months | fresh.months,
        )
        await self._save()
        return self._merged

    async def _load(self) -> Schedule | None:
        raw = await self._store.async_load()
        if not raw:
            return None

        return Schedule(
            [Collection(date.fromisoformat(d), w, z) for d, w, z in raw["collections"]],
            {tuple(m) for m in raw["months"]},
        )

    async def _save(self) -> None:
        s = self._merged
        cutoff = max(s.months) if s.months else None
        # Keep about a year of history at most.
        if cutoff:
            y, m = cutoff
            first = (y - 1, m)
            s.months = {mm for mm in s.months if mm >= first}
            s.collections = [c for c in s.collections if (c.day.year, c.day.month) >= first]
        await self._store.async_save(
            {
                "collections": [(c.day.isoformat(), c.waste, c.zone) for c in s.collections],
                "months": sorted(s.months),
            }
        )
