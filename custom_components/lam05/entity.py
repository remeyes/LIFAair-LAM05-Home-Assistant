"""Wspólna baza encji."""

from __future__ import annotations

from homeassistant.helpers.device_registry import CONNECTION_NETWORK_MAC, DeviceInfo, format_mac
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .coordinator import Lam05Coordinator


class Lam05Entity(CoordinatorEntity[Lam05Coordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: Lam05Coordinator, key: str) -> None:
        super().__init__(coordinator)
        mac = coordinator.client.mac
        self._attr_unique_id = f"{mac}_{key}"
        self._attr_translation_key = key
        self._attr_device_info = DeviceInfo(
            identifiers={("lam05", mac)},
            connections={(CONNECTION_NETWORK_MAC, format_mac(mac))},
            manufacturer="LIFAair",
            model="LAM05",
            name="LAM05",
        )
