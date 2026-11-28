"""Support for Xiaomi Miio Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_TOKEN, Platform
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import ConfigEntryNotReady
from miio import Device, DeviceException  # pylint: disable=import-error

from .const import (
    CONF_FIRMWARE_VERSION,
    CONF_HARDWARE_VERSION,
    CONF_MODEL,
    CONF_SCAN_INTERVAL,
    DEFAULT_SCAN_INTERVAL,
    DOMAIN,
    get_model_name,
    get_platforms_for_model,
)
from .coordinator import XiaomiMiioCoordinator, create_miio_device

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up Xiaomi Miio Air Purifier (by Y') from a config entry."""
    config: dict[str, Any] = {**entry.data, **entry.options}
    host: str = config[CONF_HOST]
    token: str = config[CONF_TOKEN]
    model: str | None = config.get(CONF_MODEL)
    fw_version: str | None = config.get(CONF_FIRMWARE_VERSION)
    hw_version: str | None = config.get(CONF_HARDWARE_VERSION)

    if not model:
        try:
            miio_device = Device(host, token)
            device_info = await hass.async_add_executor_job(miio_device.info)
            model = device_info.model
            fw_version = fw_version or device_info.firmware_version
            hw_version = hw_version or device_info.hardware_version
        except DeviceException as ex:
            raise ConfigEntryNotReady(
                f"Unable to connect to Xiaomi Miio device at {host}"
            ) from ex

    name: str = config.get(CONF_NAME) or get_model_name(model)
    unique_id: str = entry.unique_id or f"{model}-{host}"

    try:
        device = create_miio_device(host, token, model)
    except ValueError as ex:
        _LOGGER.error("Unsupported device model: %s", ex)
        return False

    scan_interval: int = int(config.get(CONF_SCAN_INTERVAL, DEFAULT_SCAN_INTERVAL))

    coordinator = XiaomiMiioCoordinator(
        hass=hass,
        device=device,
        model=model,
        name=name,
        unique_id=unique_id,
        firmware_version=fw_version,
        hardware_version=hw_version,
        scan_interval=scan_interval,
    )
    await coordinator.async_config_entry_first_refresh()

    platforms = get_platforms_for_model(model)
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {
        "coordinator": coordinator,
        "host": host,
        "model": model,
        "platforms": platforms,
    }

    entry.async_on_unload(entry.add_update_listener(async_reload_entry))
    await hass.config_entries.async_forward_entry_setups(entry, platforms)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry without requiring a Home Assistant restart."""
    entry_data = hass.data.get(DOMAIN, {}).get(entry.entry_id)
    platforms: list[Platform] = (
        entry_data["platforms"] if entry_data else [Platform.FAN, Platform.HUMIDIFIER]
    )

    unload_ok = await hass.config_entries.async_unload_platforms(entry, platforms)
    if unload_ok and entry_data:
        coordinator = entry_data.get("coordinator")
        if coordinator is not None:
            coordinator.async_cancel_delayed_refresh()
        host = entry_data.get("host")
        for data_key in (
            f"fan.{DOMAIN}",
            f"humidifier.{DOMAIN}",
            f"climate.{DOMAIN}",
        ):
            if data_key in hass.data and host in hass.data[data_key]:
                hass.data[data_key].pop(host, None)
        hass.data[DOMAIN].pop(entry.entry_id, None)

    return unload_ok


async def async_reload_entry(hass: HomeAssistant, entry: ConfigEntry) -> None:
    """Reload config entry when options are updated."""
    await hass.config_entries.async_reload(entry.entry_id)
