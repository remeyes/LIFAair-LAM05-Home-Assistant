"""Połączenie z oczyszczaczem i ustawienie App Control."""

from __future__ import annotations

from homeassistant.components.binary_sensor import BinarySensorDeviceClass, BinarySensorEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import Lam05Coordinator
from .entity import Lam05Entity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities(
        Lam05Binary(entry.runtime_data, key) for key in ("purifier_online", "app_control")
    )


class Lam05Binary(Lam05Entity, BinarySensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: Lam05Coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._key = key
        if key == "purifier_online":
            self._attr_device_class = BinarySensorDeviceClass.CONNECTIVITY

    @property
    def is_on(self) -> bool:
        return getattr(self.coordinator.data, self._key)
