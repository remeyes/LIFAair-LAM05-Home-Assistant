"""Czujniki powietrza i stan filtrów."""

from __future__ import annotations

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import Lam05Coordinator
from .entity import Lam05Entity

UG_M3 = "µg/m³"
# pole stanu: (klasa urządzenia, jednostka)
SENSORS = {
    "co2": (SensorDeviceClass.CO2, "ppm"),
    "formaldehyde": (None, "mg/m³"),
    "tvoc": (None, UG_M3),
    "pm1": (SensorDeviceClass.PM1, UG_M3),
    "pm2_5": (SensorDeviceClass.PM25, UG_M3),
    "pm10": (SensorDeviceClass.PM10, UG_M3),
    "temperature": (SensorDeviceClass.TEMPERATURE, "°C"),
    "humidity": (SensorDeviceClass.HUMIDITY, "%"),
    "filter_pre": (None, "%"),
    "filter_hepa": (None, "%"),
    "filter_carbon": (None, "%"),
}


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities(Lam05Sensor(entry.runtime_data, key) for key in SENSORS)


class Lam05Sensor(Lam05Entity, SensorEntity):
    _attr_state_class = SensorStateClass.MEASUREMENT

    def __init__(self, coordinator: Lam05Coordinator, key: str) -> None:
        super().__init__(coordinator, key)
        self._key = key
        self._attr_device_class, self._attr_native_unit_of_measurement = SENSORS[key]

    @property
    def native_value(self) -> float | int | None:
        return getattr(self.coordinator.data, self._key)
