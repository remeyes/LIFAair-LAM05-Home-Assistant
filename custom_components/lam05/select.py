"""Norma jakości powietrza (US/CN)."""

from __future__ import annotations

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .entity import Lam05Entity


async def async_setup_entry(
    hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddConfigEntryEntitiesCallback
) -> None:
    async_add_entities([Lam05Standard(entry.runtime_data, "standard")])


class Lam05Standard(Lam05Entity, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _attr_options = ["us", "cn"]

    @property
    def current_option(self) -> str:
        return self.coordinator.data.standard

    async def async_select_option(self, option: str) -> None:
        await self.coordinator.async_command(self.coordinator.client.set_standard(option))
