"""Oczyszczacz jako wentylator: włącz/wyłącz, tryby i prędkość."""

from __future__ import annotations

from typing import Any

from homeassistant.components.fan import FanEntity, FanEntityFeature
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .client import AUTO, MANUAL, MAX_SPEED, NIGHT, OFF, TURBO
from .entity import Lam05Entity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([Lam05Fan(entry.runtime_data, "purifier")])


class Lam05Fan(Lam05Entity, FanEntity):
    _attr_preset_modes = [AUTO, NIGHT, TURBO]
    _attr_speed_count = 100
    _attr_supported_features = (
        FanEntityFeature.SET_SPEED
        | FanEntityFeature.PRESET_MODE
        | FanEntityFeature.TURN_ON
        | FanEntityFeature.TURN_OFF
    )

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data.purifier_online

    @property
    def is_on(self) -> bool:
        data = self.coordinator.data
        # W trybie ręcznym z prędkością 0 wentylator stoi.
        return data.mode not in (None, OFF) and not (data.mode == MANUAL and data.speed == 0)

    @property
    def percentage(self) -> int:
        if not self.is_on or not self.coordinator.data.speed:
            return 0
        return max(1, round(self.coordinator.data.speed * 100 / MAX_SPEED))

    @property
    def preset_mode(self) -> str | None:
        mode = self.coordinator.data.mode
        return mode if mode in self._attr_preset_modes else None

    async def async_turn_on(
        self, percentage: int | None = None, preset_mode: str | None = None, **kwargs: Any
    ) -> None:
        if percentage is not None:
            await self.async_set_percentage(percentage)
        else:
            await self.async_set_preset_mode(preset_mode or AUTO)

    async def async_turn_off(self, **kwargs: Any) -> None:
        await self.coordinator.async_command(self.coordinator.client.set_mode(OFF))

    async def async_set_percentage(self, percentage: int) -> None:
        if percentage == 0:
            await self.async_turn_off()
            return
        speed = max(1, round(percentage * MAX_SPEED / 100))
        await self.coordinator.async_command(self.coordinator.client.set_speed(speed))

    async def async_set_preset_mode(self, preset_mode: str) -> None:
        await self.coordinator.async_command(self.coordinator.client.set_mode(preset_mode))
