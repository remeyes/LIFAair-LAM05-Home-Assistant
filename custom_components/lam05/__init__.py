"""Integracja LIFAair LAM05: lokalne odczyty i sterowanie."""

from __future__ import annotations

from broadlink_async.exceptions import BroadlinkException

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady

from .client import Lam05, NotLam05
from .coordinator import Lam05Coordinator

PLATFORMS = [
    Platform.BINARY_SENSOR,
    Platform.FAN,
    Platform.NUMBER,
    Platform.SELECT,
    Platform.SENSOR,
]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    try:
        client = await Lam05.connect(entry.data[CONF_HOST])
    except (BroadlinkException, OSError, NotLam05) as err:
        raise ConfigEntryNotReady(f"Brak połączenia z LAM05: {err}") from err
    coordinator = Lam05Coordinator(hass, entry, client)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    if unloaded := await hass.config_entries.async_unload_platforms(entry, PLATFORMS):
        await entry.runtime_data.client.close()
    return unloaded
