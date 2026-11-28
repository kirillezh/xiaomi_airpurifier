"""Config flow for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import (
    ConfigEntry,
    ConfigFlow,
    ConfigFlowResult,
    OptionsFlow,
)
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_TOKEN
from homeassistant.core import callback
from miio import Device, DeviceException  # pylint: disable=import-error
import voluptuous as vol

from .const import (
    CONF_FIRMWARE_VERSION,
    CONF_HARDWARE_VERSION,
    CONF_MODEL,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    get_model_name,
    is_supported_model,
)

_LOGGER = logging.getLogger(__name__)

STEP_USER_DATA_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_HOST): str,
        vol.Required(CONF_TOKEN): str,
    }
)


class XiaomiAirPurifierConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Xiaomi Mi Air Purifier (by Y')."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Handle the initial step with minimal fields (host and token)."""
        errors: dict[str, str] = {}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            token = user_input[CONF_TOKEN].strip()

            if len(token) != 32:
                errors[CONF_TOKEN] = "invalid_token"
            else:
                try:
                    miio_device = Device(host, token)
                    device_info = await self.hass.async_add_executor_job(
                        miio_device.info
                    )
                except DeviceException as ex:
                    _LOGGER.debug("Failed to connect to %s: %s", host, ex)
                    errors["base"] = "cannot_connect"
                else:
                    model = device_info.model
                    if not is_supported_model(model):
                        errors["base"] = "unsupported_model"
                    else:
                        unique_id = f"{model}-{device_info.mac_address}"
                        await self.async_set_unique_id(unique_id)
                        self._abort_if_unique_id_configured()

                        friendly_name = get_model_name(model)
                        return self.async_create_entry(
                            title=friendly_name,
                            data={
                                CONF_HOST: host,
                                CONF_TOKEN: token,
                                CONF_MODEL: model,
                                CONF_NAME: friendly_name,
                                CONF_FIRMWARE_VERSION: device_info.firmware_version,
                                CONF_HARDWARE_VERSION: device_info.hardware_version,
                            },
                        )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_DATA_SCHEMA,
            errors=errors,
        )

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        """Get the options flow for this handler."""
        return XiaomiAirPurifierOptionsFlow()


class XiaomiAirPurifierOptionsFlow(OptionsFlow):
    """Handle options flow for Xiaomi Mi Air Purifier (by Y')."""

    async def async_step_init(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manage the options without requiring a restart."""
        errors: dict[str, str] = {}
        current = {**self.config_entry.data, **self.config_entry.options}

        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            token = user_input[CONF_TOKEN].strip()
            name = user_input[CONF_NAME].strip() or current.get(CONF_MODEL, host)
            scan_interval = int(user_input[CONF_SCAN_INTERVAL])

            if len(token) != 32:
                errors[CONF_TOKEN] = "invalid_token"
            else:
                if host != current.get(CONF_HOST) or token != current.get(CONF_TOKEN):
                    try:
                        miio_device = Device(host, token)
                        await self.hass.async_add_executor_job(miio_device.info)
                    except DeviceException as ex:
                        _LOGGER.debug("Failed to connect to %s: %s", host, ex)
                        errors["base"] = "cannot_connect"

                if not errors:
                    if name != self.config_entry.title:
                        self.hass.config_entries.async_update_entry(
                            self.config_entry, title=name
                        )
                    return self.async_create_entry(
                        title="",
                        data={
                            CONF_HOST: host,
                            CONF_TOKEN: token,
                            CONF_NAME: name,
                            CONF_SCAN_INTERVAL: scan_interval,
                        },
                    )

        options_schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default=current.get(CONF_HOST, "")): str,
                vol.Required(CONF_TOKEN, default=current.get(CONF_TOKEN, "")): str,
                vol.Optional(
                    CONF_NAME,
                    default=current.get(CONF_NAME, current.get(CONF_MODEL, "")),
                ): str,
                vol.Required(
                    CONF_SCAN_INTERVAL,
                    default=current.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL),
                ): vol.All(vol.Coerce(int), vol.Range(min=5, max=300)),
            }
        )

        return self.async_show_form(
            step_id="init",
            data_schema=options_schema,
            errors=errors,
        )
