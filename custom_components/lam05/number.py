"""Moc ręczna 0-121 w skali sterownika."""

from __future__ import annotations

from homeassistant.components.number import NumberEntity, NumberMode
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .client import MAX_SPEED
from .entity import Lam05Entity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([Lam05Power(entry.runtime_data, "power")])


class Lam05Power(Lam05Entity, NumberEntity):
    """Ustawienie wartości przełącza w tryb ręczny (121 sterownik zgłasza jako Turbo)."""

    _attr_native_min_value = 0
    _attr_native_max_value = MAX_SPEED
    _attr_native_step = 1
    _attr_mode = NumberMode.SLIDER

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data.purifier_online

    @property
    def native_value(self) -> int | None:
        return self.coordinator.data.speed

    async def async_set_native_value(self, value: float) -> None:
        await self.coordinator.async_command(self.coordinator.client.set_speed(int(value)))
