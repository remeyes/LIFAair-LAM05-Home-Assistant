"""Cykliczny odczyt i wysyłanie komend."""

from __future__ import annotations

import asyncio
from collections.abc import Awaitable
from datetime import timedelta
import logging

from broadlink_async.exceptions import BroadlinkException

from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .client import Lam05, State

_LOGGER = logging.getLogger(__name__)


class Lam05Coordinator(DataUpdateCoordinator[State]):
    def __init__(self, hass: HomeAssistant, entry: ConfigEntry, client: Lam05) -> None:
        super().__init__(
            hass, _LOGGER, config_entry=entry, name="LAM05", update_interval=timedelta(seconds=10)
        )
        self.client = client

    async def _async_update_data(self) -> State:
        try:
            return await self.client.read()
        except (BroadlinkException, OSError, ValueError) as err:
            raise UpdateFailed(f"Błąd odczytu: {err}") from err

    async def async_command(self, command: Awaitable[None]) -> None:
        """Wysyła komendę i po chwili odświeża stan."""
        try:
            await command
        except (BroadlinkException, OSError) as err:
            raise HomeAssistantError(
                f"LAM05 odrzucił komendę ({err}). Sprawdź, czy oczyszczacz jest połączony "
                "i czy App Control jest włączone."
            ) from err
        await asyncio.sleep(2)
        await self.async_request_refresh()
