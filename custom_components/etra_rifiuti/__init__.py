"""ETRA waste collection calendar for Home Assistant."""

from __future__ import annotations

import json
from pathlib import Path

from homeassistant.components.frontend import add_extra_js_url
from homeassistant.components.http import StaticPathConfig
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import DOMAIN
from .coordinator import EtraCoordinator

CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)
CARD_URL = f"/{DOMAIN}/etra-rifiuti-card.js"

PLATFORMS = [Platform.SENSOR, Platform.CALENDAR]

type EtraConfigEntry = ConfigEntry[EtraCoordinator]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    """Serve the dashboard card and load it in every browser."""
    here = Path(__file__).parent
    version = await hass.async_add_executor_job(
        lambda: json.loads((here / "manifest.json").read_text())["version"]
    )
    await hass.http.async_register_static_paths(
        [StaticPathConfig(CARD_URL, str(here / "frontend" / "etra-rifiuti-card.js"), False)]
    )
    # The version in the URL makes browsers fetch the new card after an update.
    add_extra_js_url(hass, f"{CARD_URL}?v={version}")
    return True


async def async_setup_entry(hass: HomeAssistant, entry: EtraConfigEntry) -> bool:
    """Set up from a config entry."""
    coordinator = EtraCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: EtraConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
