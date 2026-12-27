"""Tryb pracy i norma jakości powietrza (US/CN)."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .client import AUTO, MANUAL, NIGHT, OFF, TURBO
from .entity import Lam05Entity

# Prędkość przy wyborze trybu ręcznego, gdy oczyszczacz stoi.
_DEFAULT_SPEED = 10


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities(
        [
            Lam05Mode(entry.runtime_data, "mode"),
            Lam05Standard(entry.runtime_data, "standard"),
        ]
    )


class Lam05Mode(Lam05Entity, SelectEntity):
    _attr_options = [OFF, AUTO, NIGHT, TURBO, MANUAL]

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.data.purifier_online

    @property
    def current_option(self) -> str | None:
        return self.coordinator.data.mode

    async def async_select_option(self, option: str) -> None:
        client = self.coordinator.client
        if option == MANUAL:
            command = client.set_speed(self.coordinator.data.speed or _DEFAULT_SPEED)
        else:
            command = client.set_mode(option)
        await self.coordinator.async_command(command)


class Lam05Standard(Lam05Entity, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["us", "cn"]

    @property
    def current_option(self) -> str:
        return self.coordinator.data.standard

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_command(self.coordinator.client.set_standard(option))
