"""Dodawanie LAM05 w interfejsie: podaje się tylko adres IP."""

from __future__ import annotations

from typing import Any

from broadlink_async.exceptions import BroadlinkException
import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST

from .client import Lam05, NotLam05


class Lam05ConfigFlow(ConfigFlow, domain="lam05"):
    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            try:
                client = await Lam05.connect(host)
            except NotLam05:
                errors["base"] = "not_lam05"
            except (BroadlinkException, OSError):
                errors["base"] = "cannot_connect"
            else:
                mac = client.mac
                await client.close()
                await self.async_set_unique_id(mac)
                self._abort_if_unique_id_configured(updates={CONF_HOST: host})
                return self.async_create_entry(title="LAM05", data={CONF_HOST: host})
        return self.async_show_form(
            step_id="user", data_schema=vol.Schema({vol.Required(CONF_HOST): str}), errors=errors
        )
