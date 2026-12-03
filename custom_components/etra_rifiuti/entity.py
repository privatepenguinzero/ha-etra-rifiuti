"""Common entity base."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import EtraCoordinator


class EtraEntity(CoordinatorEntity[EtraCoordinator]):
    """Base entity, one device per address."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: EtraCoordinator, key: str) -> None:
        super().__init__(coordinator)
        entry = coordinator.config_entry
        self._attr_unique_id = f"{entry.unique_id}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.unique_id)},
            name=f"ETRA {entry.title}",
            manufacturer="ETRA S.p.A.",
            entry_type=DeviceEntryType.SERVICE,
            configuration_url="https://www.etraspa.it",
        )
