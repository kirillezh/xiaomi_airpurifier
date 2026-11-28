"""DataUpdateCoordinator and device factory for Xiaomi Miio Air Purifier (by Y')."""

from __future__ import annotations

import asyncio
from datetime import timedelta
from functools import partial
import logging
import time
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
from miio import (  # pylint: disable=import-error
    AirDehumidifier,
    AirDogX3,
    AirFresh,
    AirFreshA1,
    AirFreshT2017,
    AirHumidifier,
    AirHumidifierJsq,
    AirHumidifierJsqs,
    AirHumidifierMiot,
    AirHumidifierMjjsq,
    AirPurifier,
    AirPurifierMiot,
    DeviceException,
    Fan,
    Fan1C,
    FanLeshow,
    FanMiot,
    FanP5,
)

from .const import DEFAULT_SCAN_INTERVAL, DOMAIN, get_manufacturer

_LOGGER = logging.getLogger(__name__)

SCAN_INTERVAL = timedelta(seconds=DEFAULT_SCAN_INTERVAL)
COMMAND_REFRESH_DELAY = 1.5
MAX_CONSECUTIVE_FAILURES = 3

PURIFIER_MIOT_MODELS = {
    "zhimi.airpurifier.ma4",
    "zhimi.airpurifier.mb3",
    "zhimi.airpurifier.za1",
    "zhimi.airp.vb4",
    "zhimi.airp.rmb1",
}
HUMIDIFIER_MIOT_MODELS = {"zhimi.humidifier.ca4"}
HUMIDIFIER_MJJSQ_MODELS = {
    "deerma.humidifier.mjjsq",
    "deerma.humidifier.jsq",
    "deerma.humidifier.jsq1",
}
HUMIDIFIER_JSQS_MODELS = {
    "deerma.humidifier.jsq2w",
    "deerma.humidifier.jsq3",
    "deerma.humidifier.jsq5",
    "deerma.humidifier.jsqs",
}
FAN_LEGACY_MODELS = {
    "zhimi.fan.v2",
    "zhimi.fan.v3",
    "zhimi.fan.sa1",
    "zhimi.fan.za1",
    "zhimi.fan.za3",
    "zhimi.fan.za4",
}
FAN_MIOT_P10_MODELS = {"dmaker.fan.p10", "dmaker.fan.p18"}
FAN_MIOT_MODELS = {"dmaker.fan.p9", "dmaker.fan.p11"}
FAN_1C_MODELS = {"dmaker.fan.1c", "dmaker.fan.p8"}
AIRDOG_MODELS = {
    "airdog.airpurifier.x3",
    "airdog.airpurifier.x5",
    "airdog.airpurifier.x7sm",
}


def create_miio_device(host: str, token: str, model: str) -> Any:
    """Create the appropriate python-miio device instance for the given model."""
    if model in PURIFIER_MIOT_MODELS:
        return AirPurifierMiot(host, token)
    if model.startswith("zhimi.airpurifier."):
        return AirPurifier(host, token)
    if model in HUMIDIFIER_MIOT_MODELS:
        return AirHumidifierMiot(host, token)
    if model.startswith("zhimi.humidifier."):
        return AirHumidifier(host, token, model=model)
    if model in HUMIDIFIER_MJJSQ_MODELS:
        return AirHumidifierMjjsq(host, token, model=model)
    if model in HUMIDIFIER_JSQS_MODELS:
        return AirHumidifierJsqs(host, token, model=model)
    if model == "shuii.humidifier.jsq001":
        return AirHumidifierJsq(host, token, model=model)
    if model.startswith("nwt.derh."):
        return AirDehumidifier(host, token, model=model)
    if model.startswith("zhimi.airfresh."):
        return AirFresh(host, token, model=model)
    if model == "dmaker.airfresh.a1":
        return AirFreshA1(host, token, model=model)
    if model == "dmaker.airfresh.t2017":
        return AirFreshT2017(host, token, model=model)
    if model in FAN_LEGACY_MODELS:
        return Fan(host, token, model=model)
    if model == "dmaker.fan.p5":
        return FanP5(host, token, model=model)
    if model in FAN_MIOT_P10_MODELS:
        return FanMiot(host, token, model="dmaker.fan.p10")
    if model in FAN_MIOT_MODELS:
        return FanMiot(host, token, model=model)
    if model == "leshow.fan.ss4":
        return FanLeshow(host, token, model=model)
    if model in AIRDOG_MODELS:
        return AirDogX3(host, token, model=model)
    if model in FAN_1C_MODELS:
        return Fan1C(host, token, model=model)

    raise ValueError(f"Unsupported Xiaomi Miio model: {model}")


class XiaomiMiioCoordinator(DataUpdateCoordinator[Any]):
    """Coordinator that polls a Xiaomi Miio device once for all its entities."""

    def __init__(
        self,
        hass: HomeAssistant,
        device: Any,
        model: str,
        name: str,
        unique_id: str,
        firmware_version: str | None = None,
        hardware_version: str | None = None,
        scan_interval: int = DEFAULT_SCAN_INTERVAL,
    ) -> None:
        """Initialize the coordinator."""
        super().__init__(
            hass,
            _LOGGER,
            name=f"{DOMAIN}_{name}",
            update_interval=timedelta(seconds=scan_interval),
        )
        self.device = device
        self.model = model
        self.device_name = name
        self.unique_id = unique_id
        self._lock = asyncio.Lock()
        self._delayed_refresh_task: asyncio.Task[None] | None = None
        self._consecutive_failures = 0
        self._suppress_poll_until = 0.0
        self.device_info = DeviceInfo(
            identifiers={(DOMAIN, unique_id)},
            manufacturer=get_manufacturer(model),
            model=model,
            name=name,
            sw_version=firmware_version,
            hw_version=hardware_version,
        )

    async def _async_update_data(self) -> Any:
        """Fetch latest status from the Miio device with lock and UDP glitch tolerance."""
        if self.data is not None and time.monotonic() < self._suppress_poll_until:
            return self.data

        async with self._lock:
            try:
                state = await self.hass.async_add_executor_job(self.device.status)
            except DeviceException as ex:
                self._consecutive_failures += 1
                if (
                    self.data is not None
                    and self._consecutive_failures < MAX_CONSECUTIVE_FAILURES
                ):
                    _LOGGER.debug(
                        "Transient error polling %s (%s/%s): %s",
                        self.model,
                        self._consecutive_failures,
                        MAX_CONSECUTIVE_FAILURES,
                        ex,
                    )
                    return self.data
                raise UpdateFailed(
                    f"Error communicating with {self.model}: {ex}"
                ) from ex

        self._consecutive_failures = 0
        _LOGGER.debug("Coordinator fetched new state for %s: %s", self.model, state)
        return state

    def async_schedule_refresh(self, delay: float = COMMAND_REFRESH_DELAY) -> None:
        """Schedule a debounced coordinator refresh after the device commits a change."""
        self._suppress_poll_until = time.monotonic() + delay
        if (
            self._delayed_refresh_task is not None
            and not self._delayed_refresh_task.done()
        ):
            self._delayed_refresh_task.cancel()

        async def _delayed() -> None:
            await asyncio.sleep(delay)
            self._suppress_poll_until = 0.0
            await self.async_request_refresh()

        self._delayed_refresh_task = self.hass.async_create_task(_delayed())

    def async_cancel_delayed_refresh(self) -> None:
        """Cancel any pending delayed refresh."""
        if (
            self._delayed_refresh_task is not None
            and not self._delayed_refresh_task.done()
        ):
            self._delayed_refresh_task.cancel()
            self._delayed_refresh_task = None

    async def async_send_command(
        self,
        mask_error: str,
        func: Any,
        *args: Any,
        delay_refresh: float = COMMAND_REFRESH_DELAY,
        **kwargs: Any,
    ) -> bool:
        """Send a serialized command to the device and schedule a debounced refresh."""
        self._suppress_poll_until = time.monotonic() + delay_refresh
        async with self._lock:
            try:
                result = await self.hass.async_add_executor_job(
                    partial(func, *args, **kwargs)
                )
            except DeviceException as exc:
                _LOGGER.error(mask_error, exc)
                self._suppress_poll_until = 0.0
                return False

        _LOGGER.debug("Response received from miio device: %s", result)
        self.async_schedule_refresh(delay=delay_refresh)
        return True
