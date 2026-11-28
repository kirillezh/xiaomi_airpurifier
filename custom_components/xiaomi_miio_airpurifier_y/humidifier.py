"""Support for Xiaomi Mi Air Humidifier and Air Dehumidifier."""

from enum import Enum
from functools import partial
import logging
from typing import Any

from homeassistant.components.humidifier import (
    PLATFORM_SCHEMA,
    HumidifierAction,
    HumidifierDeviceClass,
    HumidifierEntity,
    HumidifierEntityFeature,
)
from homeassistant.const import ATTR_MODE, CONF_HOST, CONF_NAME, CONF_TOKEN
from homeassistant.exceptions import PlatformNotReady
import homeassistant.helpers.config_validation as cv
from homeassistant.helpers.device_registry import DeviceInfo
from miio import (  # pylint: disable=import-error
    AirDehumidifier,
    AirHumidifier,
    AirHumidifierJsq,
    AirHumidifierJsqs,
    AirHumidifierMiot,
    AirHumidifierMjjsq,
    Device,
    DeviceException,
)
from miio.airdehumidifier import (  # pylint: disable=import-error
    OperationMode as AirdehumidifierOperationMode,
)
from miio.integrations.humidifier.deerma.airhumidifier_jsqs import (  # pylint: disable=import-error
    OperationMode as AirhumidifierJsqsOperationMode,
)
from miio.integrations.humidifier.deerma.airhumidifier_mjjsq import (  # pylint: disable=import-error
    OperationMode as AirhumidifierMjjsqOperationMode,
)
from miio.integrations.humidifier.shuii.airhumidifier_jsq import (  # pylint: disable=import-error
    OperationMode as AirhumidifierJsqOperationMode,
)
from miio.integrations.humidifier.zhimi.airhumidifier import (  # pylint: disable=import-error
    OperationMode as AirhumidifierOperationMode,
)
from miio.integrations.humidifier.zhimi.airhumidifier_miot import (  # pylint: disable=import-error
    OperationMode as AirhumidifierMiotOperationMode,
)
import voluptuous as vol

_LOGGER = logging.getLogger(__name__)

DEFAULT_NAME = "Xiaomi Miio Humidifier"
DATA_KEY = "humidifier.xiaomi_miio_airpurifier_y"
DOMAIN = "xiaomi_miio_airpurifier_y"

CONF_MODEL = "model"

MODEL_AIRHUMIDIFIER_V1 = "zhimi.humidifier.v1"
MODEL_AIRHUMIDIFIER_CA1 = "zhimi.humidifier.ca1"
MODEL_AIRHUMIDIFIER_CA4 = "zhimi.humidifier.ca4"
MODEL_AIRHUMIDIFIER_CB1 = "zhimi.humidifier.cb1"
MODEL_AIRHUMIDIFIER_CB2 = "zhimi.humidifier.cb2"
MODEL_AIRHUMIDIFIER_MJJSQ = "deerma.humidifier.mjjsq"
MODEL_AIRHUMIDIFIER_JSQ = "deerma.humidifier.jsq"
MODEL_AIRHUMIDIFIER_JSQ1 = "deerma.humidifier.jsq1"
MODEL_AIRHUMIDIFIER_JSQ2W = "deerma.humidifier.jsq2w"
MODEL_AIRHUMIDIFIER_JSQ3 = "deerma.humidifier.jsq3"
MODEL_AIRHUMIDIFIER_JSQ5 = "deerma.humidifier.jsq5"
MODEL_AIRHUMIDIFIER_JSQS = "deerma.humidifier.jsqs"
MODEL_AIRHUMIDIFIER_JSQ001 = "shuii.humidifier.jsq001"
MODEL_AIRDEHUMIDIFIER_V1 = "nwt.derh.wdh318efw1"

HUMIDIFIER_MIOT = [MODEL_AIRHUMIDIFIER_CA4]

PLATFORM_SCHEMA = PLATFORM_SCHEMA.extend(
    {
        vol.Required(CONF_HOST): cv.string,
        vol.Required(CONF_TOKEN): vol.All(cv.string, vol.Length(min=32, max=32)),
        vol.Optional(CONF_NAME, default=DEFAULT_NAME): cv.string,
        vol.Optional(CONF_MODEL): vol.In(
            [
                MODEL_AIRHUMIDIFIER_V1,
                MODEL_AIRHUMIDIFIER_CA1,
                MODEL_AIRHUMIDIFIER_CA4,
                MODEL_AIRHUMIDIFIER_CB1,
                MODEL_AIRHUMIDIFIER_CB2,
                MODEL_AIRHUMIDIFIER_MJJSQ,
                MODEL_AIRHUMIDIFIER_JSQ,
                MODEL_AIRHUMIDIFIER_JSQ1,
                MODEL_AIRHUMIDIFIER_JSQ2W,
                MODEL_AIRHUMIDIFIER_JSQ3,
                MODEL_AIRHUMIDIFIER_JSQ5,
                MODEL_AIRHUMIDIFIER_JSQS,
                MODEL_AIRHUMIDIFIER_JSQ001,
                MODEL_AIRDEHUMIDIFIER_V1,
            ]
        ),
    }
)

ATTR_MODEL = "model"
ATTR_TEMPERATURE = "temperature"
ATTR_HUMIDITY = "humidity"
ATTR_TARGET_HUMIDITY = "target_humidity"
ATTR_BUZZER = "buzzer"
ATTR_CHILD_LOCK = "child_lock"
ATTR_LED = "led"
ATTR_LED_BRIGHTNESS = "led_brightness"
ATTR_MOTOR_SPEED = "motor_speed"
ATTR_ACTUAL_MOTOR_SPEED = "actual_speed"
ATTR_USE_TIME = "use_time"
ATTR_BUTTON_PRESSED = "button_pressed"
ATTR_TRANS_LEVEL = "trans_level"
ATTR_HARDWARE_VERSION = "hardware_version"
ATTR_DRY = "dry"
ATTR_WATER_LEVEL = "water_level"
ATTR_FAHRENHEIT = "fahrenheit"
ATTR_POWER_TIME = "power_time"
ATTR_CLEAN_MODE = "clean_mode"
ATTR_NO_WATER = "no_water"
ATTR_WATER_TANK_DETACHED = "water_tank_detached"
ATTR_WET_PROTECTION = "wet_protection"
ATTR_LID_OPENED = "lid_opened"
ATTR_FAN_SPEED = "fan_speed"
ATTR_TANK_FULL = "tank_full"
ATTR_COMPRESSOR_STATUS = "compressor_status"
ATTR_DEFROST_STATUS = "defrost_status"
ATTR_FAN_ST = "fan_st"
ATTR_ALARM = "alarm"

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON = {
    ATTR_TEMPERATURE: "temperature",
    ATTR_HUMIDITY: "humidity",
    ATTR_MODE: "mode",
    ATTR_BUZZER: "buzzer",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON,
    ATTR_TARGET_HUMIDITY: "target_humidity",
    ATTR_TRANS_LEVEL: "trans_level",
    ATTR_BUTTON_PRESSED: "button_pressed",
    ATTR_CHILD_LOCK: "child_lock",
    ATTR_LED_BRIGHTNESS: "led_brightness",
    ATTR_USE_TIME: "use_time",
    ATTR_HARDWARE_VERSION: "hardware_version",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_CA_AND_CB = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON,
    ATTR_TARGET_HUMIDITY: "target_humidity",
    ATTR_MOTOR_SPEED: "motor_speed",
    ATTR_DRY: "dry",
    ATTR_CHILD_LOCK: "child_lock",
    ATTR_LED_BRIGHTNESS: "led_brightness",
    ATTR_USE_TIME: "use_time",
    ATTR_HARDWARE_VERSION: "hardware_version",
    ATTR_WATER_LEVEL: "water_level",
    ATTR_WATER_TANK_DETACHED: "water_tank_detached",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_CA4 = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON,
    ATTR_CHILD_LOCK: "child_lock",
    ATTR_LED_BRIGHTNESS: "led_brightness",
    ATTR_TARGET_HUMIDITY: "target_humidity",
    ATTR_ACTUAL_MOTOR_SPEED: "actual_speed",
    ATTR_BUTTON_PRESSED: "button_pressed",
    ATTR_DRY: "dry",
    ATTR_FAHRENHEIT: "fahrenheit",
    ATTR_MOTOR_SPEED: "motor_speed",
    ATTR_POWER_TIME: "power_time",
    ATTR_WATER_LEVEL: "water_level",
    ATTR_USE_TIME: "use_time",
    ATTR_CLEAN_MODE: "clean_mode",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_MJJSQ = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON,
    ATTR_TARGET_HUMIDITY: "target_humidity",
    ATTR_LED: "led",
    ATTR_NO_WATER: "no_water",
    ATTR_WATER_TANK_DETACHED: "water_tank_detached",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ1 = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_MJJSQ,
    ATTR_WET_PROTECTION: "wet_protection",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ5 = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON,
    ATTR_HUMIDITY: "relative_humidity",
    ATTR_TARGET_HUMIDITY: "target_humidity",
    ATTR_LED: "led_light",
    ATTR_NO_WATER: "water_shortage_fault",
    ATTR_WATER_TANK_DETACHED: "tank_filed",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQS = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ5,
    ATTR_WET_PROTECTION: "overwet_protect",
}

AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ = {
    **AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_COMMON,
    ATTR_CHILD_LOCK: "child_lock",
    ATTR_LED: "led",
    ATTR_LED_BRIGHTNESS: "led_brightness",
    ATTR_NO_WATER: "no_water",
    ATTR_LID_OPENED: "lid_opened",
}

AVAILABLE_ATTRIBUTES_AIRDEHUMIDIFIER = {
    ATTR_TEMPERATURE: "temperature",
    ATTR_HUMIDITY: "humidity",
    ATTR_MODE: "mode",
    ATTR_BUZZER: "buzzer",
    ATTR_CHILD_LOCK: "child_lock",
    ATTR_TARGET_HUMIDITY: "target_humidity",
    ATTR_LED: "led",
    ATTR_FAN_SPEED: "fan_speed",
    ATTR_TANK_FULL: "tank_full",
    ATTR_COMPRESSOR_STATUS: "compressor_status",
    ATTR_DEFROST_STATUS: "defrost_status",
    ATTR_FAN_ST: "fan_st",
    ATTR_ALARM: "alarm",
}

SUCCESS = ["ok"]
RESERVED_HUMIDIFIER_ATTRS = {ATTR_HUMIDITY, ATTR_MODE, ATTR_TARGET_HUMIDITY}


def _create_humidifier_entity(
    name: str,
    device: Any,
    model: str,
    unique_id: str | None,
    coordinator: Any = None,
) -> XiaomiHumidifierEntity | None:
    """Create the appropriate XiaomiHumidifierEntity subclass for the model."""
    if model in HUMIDIFIER_MIOT:
        return XiaomiAirHumidifierMiotEntity(
            name, device, model, unique_id, coordinator
        )
    if model.startswith("zhimi.humidifier."):
        return XiaomiAirHumidifierEntity(name, device, model, unique_id, coordinator)
    if model in [
        MODEL_AIRHUMIDIFIER_MJJSQ,
        MODEL_AIRHUMIDIFIER_JSQ,
        MODEL_AIRHUMIDIFIER_JSQ1,
    ]:
        return XiaomiAirHumidifierMjjsqEntity(
            name, device, model, unique_id, coordinator
        )
    if model in [
        MODEL_AIRHUMIDIFIER_JSQ2W,
        MODEL_AIRHUMIDIFIER_JSQ3,
        MODEL_AIRHUMIDIFIER_JSQ5,
        MODEL_AIRHUMIDIFIER_JSQS,
    ]:
        return XiaomiAirHumidifierJsqsEntity(
            name, device, model, unique_id, coordinator
        )
    if model == MODEL_AIRHUMIDIFIER_JSQ001:
        return XiaomiAirHumidifierJsqEntity(name, device, model, unique_id, coordinator)
    if model.startswith("nwt.derh."):
        return XiaomiAirDehumidifierEntity(name, device, model, unique_id, coordinator)
    return None


async def async_setup_entry(
    hass: Any,
    entry: Any,
    async_add_entities: Any,
) -> None:
    """Set up the miio humidifier device from a config entry."""
    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    entry_data = hass.data[DOMAIN][entry.entry_id]
    coordinator = entry_data["coordinator"]
    host = entry_data["host"]

    entity = _create_humidifier_entity(
        coordinator.device_name,
        coordinator.device,
        coordinator.model,
        coordinator.unique_id,
        coordinator=coordinator,
    )
    if entity is None:
        return

    hass.data[DATA_KEY][host] = entity
    async_add_entities([entity])


async def async_setup_platform(
    hass: Any,
    config: dict[str, Any],
    async_add_entities: Any,
    discovery_info: Any = None,
) -> bool | None:
    """Set up the miio humidifier device from config."""
    if DATA_KEY not in hass.data:
        hass.data[DATA_KEY] = {}

    host = config[CONF_HOST]
    token = config[CONF_TOKEN]
    name = config[CONF_NAME]
    model = config.get(CONF_MODEL)

    _LOGGER.info("Initializing humidifier with host %s (token %s...)", host, token[:5])
    unique_id = (
        discovery_info.get("unique_id") if isinstance(discovery_info, dict) else None
    )

    if model is None:
        try:
            miio_device = Device(host, token)
            device_info = await hass.async_add_executor_job(miio_device.info)
            model = device_info.model
            unique_id = f"{model}-{device_info.mac_address}"
            _LOGGER.info(
                "%s %s %s detected",
                model,
                device_info.firmware_version,
                device_info.hardware_version,
            )
        except DeviceException as ex:
            raise PlatformNotReady from ex

    device: Any
    if model in HUMIDIFIER_MIOT:
        device = AirHumidifierMiot(host, token)
    elif model.startswith("zhimi.humidifier."):
        device = AirHumidifier(host, token, model=model)
    elif model in [
        MODEL_AIRHUMIDIFIER_MJJSQ,
        MODEL_AIRHUMIDIFIER_JSQ,
        MODEL_AIRHUMIDIFIER_JSQ1,
    ]:
        device = AirHumidifierMjjsq(host, token, model=model)
    elif model in [
        MODEL_AIRHUMIDIFIER_JSQ2W,
        MODEL_AIRHUMIDIFIER_JSQ3,
        MODEL_AIRHUMIDIFIER_JSQ5,
        MODEL_AIRHUMIDIFIER_JSQS,
    ]:
        device = AirHumidifierJsqs(host, token, model=model)
    elif model == MODEL_AIRHUMIDIFIER_JSQ001:
        device = AirHumidifierJsq(host, token, model=model)
    elif model.startswith("nwt.derh."):
        device = AirDehumidifier(host, token, model=model)
    else:
        _LOGGER.error(
            "Unsupported humidifier device found! Please create an issue at "
            "https://github.com/kirillezh/xiaomi_airpurifier/issues "
            "and provide the following data: %s",
            model,
        )
        return False

    entity = _create_humidifier_entity(name, device, model, unique_id)
    if entity is None:
        return False

    hass.data[DATA_KEY][host] = entity
    async_add_entities([entity], update_before_add=True)
    return True


class XiaomiHumidifierEntity(HumidifierEntity):
    """Base representation of a Xiaomi Miio humidifier or dehumidifier."""

    _attr_device_class = HumidifierDeviceClass.HUMIDIFIER
    _attr_supported_features = HumidifierEntityFeature.MODES
    _attr_min_humidity = 30
    _attr_max_humidity = 80

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi humidifier entity."""
        self._name = name
        self._device = device
        self._model = model
        self._unique_id = unique_id
        self._coordinator = coordinator

        if coordinator is not None:
            self._attr_has_entity_name = True
            self._attr_device_info: DeviceInfo | None = coordinator.device_info

        self._available = False
        self._state: bool | None = None
        self._state_attrs: dict[str, Any] = {ATTR_MODEL: self._model}
        self._available_attributes: dict[str, str] = {}
        self._available_modes: list[str] = []
        self._skip_update = False

    def _apply_state(self, state: Any) -> None:
        """Update internal state from a python-miio status object."""
        if state is None:
            self._available = False
            return
        self._available = True
        self._state = state.is_on
        self._state_attrs.update(
            {
                key: self._extract_value_from_attribute(state, value)
                for key, value in self._available_attributes.items()
            }
        )

    async def async_added_to_hass(self) -> None:
        """Subscribe to coordinator updates when added to Home Assistant."""
        await super().async_added_to_hass()
        if self._coordinator is not None:
            self._apply_state(self._coordinator.data)
            self.async_on_remove(
                self._coordinator.async_add_listener(self._handle_coordinator_update)
            )

    def _handle_coordinator_update(self) -> None:
        """Handle updated data from the coordinator."""
        if self._coordinator is not None:
            self._apply_state(self._coordinator.data)
        self.async_write_ha_state()

    @property
    def should_poll(self) -> bool:
        """Poll the device only when not managed by a coordinator."""
        return self._coordinator is None

    @property
    def unique_id(self) -> str | None:
        """Return a unique ID."""
        return self._unique_id

    @property
    def name(self) -> str | None:
        """Return the name of the device."""
        if self._coordinator is not None:
            return None
        return self._name

    @property
    def available(self) -> bool:
        """Return true when state is known."""
        if self._coordinator is not None:
            return bool(self._coordinator.last_update_success and self._available)
        return self._available

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        """Return the extra state attributes without colliding with HA humidifier keys."""
        return {
            key: value
            for key, value in self._state_attrs.items()
            if key not in RESERVED_HUMIDIFIER_ATTRS
        }

    @property
    def is_on(self) -> bool | None:
        """Return true if device is on."""
        return self._state

    @property
    def action(self) -> HumidifierAction | None:
        """Return the current action."""
        if self._state is None:
            return None
        if not self._state:
            return HumidifierAction.OFF
        if self.device_class == HumidifierDeviceClass.DEHUMIDIFIER:
            return HumidifierAction.DRYING
        return HumidifierAction.HUMIDIFYING

    @property
    def current_humidity(self) -> int | None:
        """Return the current humidity."""
        return self._state_attrs.get(ATTR_HUMIDITY)

    @property
    def target_humidity(self) -> int | None:
        """Return the humidity we try to reach."""
        return self._state_attrs.get(ATTR_TARGET_HUMIDITY)

    @property
    def available_modes(self) -> list[str] | None:
        """Return a list of available modes."""
        return self._available_modes

    @staticmethod
    def _extract_value_from_attribute(state: Any, attribute: str) -> Any:
        value = getattr(state, attribute)
        if isinstance(value, Enum):
            return value.value

        return value

    async def _try_command(
        self, mask_error: str, func: Any, *args: Any, **kwargs: Any
    ) -> bool:
        """Call a miio device command handling error messages."""
        if self._coordinator is not None:
            return bool(
                await self._coordinator.async_send_command(
                    mask_error, func, *args, **kwargs
                )
            )

        try:
            result = await self.hass.async_add_executor_job(
                partial(func, *args, **kwargs)
            )
        except DeviceException as exc:
            _LOGGER.error(mask_error, exc)
            self._available = False
            return False

        _LOGGER.debug("Response received from miio device: %s", result)

        return bool(result == SUCCESS)

    @staticmethod
    def _resolve_mode_enum(enum_cls: type[Enum], mode: str) -> Enum:
        """Resolve a mode string to an Enum member case-insensitively."""
        if mode in enum_cls.__members__:
            return enum_cls[mode]
        mode_lower = mode.lower()
        for member in enum_cls:
            if member.name.lower() == mode_lower:
                return member
        raise ValueError(f"Unsupported mode '{mode}' for {enum_cls.__name__}")

    async def _async_set_mode_enum(self, mode_enum: Enum) -> None:
        """Optimistically update mode and send it to the device."""
        prev_mode = self._state_attrs.get(ATTR_MODE)
        self._state_attrs[ATTR_MODE] = mode_enum.value
        self.async_write_ha_state()

        result = await self._try_command(
            "Setting mode of the miio device failed.",
            self._device.set_mode,
            mode_enum,
        )
        if not result:
            self._state_attrs[ATTR_MODE] = prev_mode
            self.async_write_ha_state()

    async def async_update(self) -> None:
        """Fetch state from the device."""
        if self._skip_update:
            self._skip_update = False
            return

        try:
            state = await self.hass.async_add_executor_job(self._device.status)
        except DeviceException as ex:
            self._available = False
            _LOGGER.error("Got exception while fetching the state: %s", ex)
            return

        _LOGGER.debug("Got new state: %s", state)

        self._available = True
        self._state = state.is_on
        self._state_attrs.update(
            {
                key: self._extract_value_from_attribute(state, value)
                for key, value in self._available_attributes.items()
            }
        )

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the humidifier on."""
        prev_state = self._state
        self._state = True
        self.async_write_ha_state()

        result = await self._try_command(
            "Turning the miio device on failed.", self._device.on
        )
        if result:
            self._skip_update = True
        else:
            self._state = prev_state
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the humidifier off."""
        prev_state = self._state
        self._state = False
        self.async_write_ha_state()

        result = await self._try_command(
            "Turning the miio device off failed.", self._device.off
        )
        if result:
            self._skip_update = True
        else:
            self._state = prev_state
            self.async_write_ha_state()

    async def async_set_humidity(self, humidity: int) -> None:
        """Set new target humidity with immediate optimistic UI update."""
        target = max(self.min_humidity, min(self.max_humidity, int(humidity)))
        prev_target = self._state_attrs.get(ATTR_TARGET_HUMIDITY)
        self._state_attrs[ATTR_TARGET_HUMIDITY] = target
        self.async_write_ha_state()

        result = await self._try_command(
            "Setting the target humidity of the miio device failed.",
            self._device.set_target_humidity,
            target,
        )
        if not result:
            self._state_attrs[ATTR_TARGET_HUMIDITY] = prev_target
            self.async_write_ha_state()


class XiaomiAirHumidifierEntity(XiaomiHumidifierEntity):
    """Representation of a Xiaomi Air Humidifier (v1, CA1, CB1, CB2)."""

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi Air Humidifier."""
        super().__init__(name, device, model, unique_id, coordinator)

        if self._model in [
            MODEL_AIRHUMIDIFIER_CA1,
            MODEL_AIRHUMIDIFIER_CB1,
            MODEL_AIRHUMIDIFIER_CB2,
        ]:
            self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_CA_AND_CB
            self._available_modes = [
                mode.name
                for mode in AirhumidifierOperationMode
                if mode is not AirhumidifierOperationMode.Strong
            ]
        else:
            self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER
            self._available_modes = [
                mode.name
                for mode in AirhumidifierOperationMode
                if mode is not AirhumidifierOperationMode.Auto
            ]

        self._state_attrs.update(
            {attribute: None for attribute in self._available_attributes}
        )

    @property
    def mode(self) -> str | None:
        """Return the current mode."""
        mode_value = self._state_attrs.get(ATTR_MODE)
        if self._state and mode_value is not None:
            return str(AirhumidifierOperationMode(mode_value).name)
        return None

    async def async_set_mode(self, mode: str) -> None:
        """Set new mode."""
        _LOGGER.debug("Setting the mode to: %s", mode)
        await self._async_set_mode_enum(
            self._resolve_mode_enum(AirhumidifierOperationMode, mode)
        )

    async def async_set_humidity(self, humidity: int) -> None:
        """Set new target humidity rounded to steps of 10."""
        rounded = round(humidity / 10) * 10
        await super().async_set_humidity(rounded)


class XiaomiAirHumidifierMiotEntity(XiaomiHumidifierEntity):
    """Representation of a Xiaomi Air Humidifier (MiOT protocol, CA4)."""

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi Air Humidifier MiOT."""
        super().__init__(name, device, model, unique_id, coordinator)

        self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_CA4
        self._available_modes = [mode.name for mode in AirhumidifierMiotOperationMode]
        self._state_attrs.update(
            {attribute: None for attribute in self._available_attributes}
        )

    @property
    def mode(self) -> str | None:
        """Return the current mode."""
        mode_value = self._state_attrs.get(ATTR_MODE)
        if self._state and mode_value is not None:
            return str(AirhumidifierMiotOperationMode(mode_value).name)
        return None

    async def async_set_mode(self, mode: str) -> None:
        """Set new mode."""
        _LOGGER.debug("Setting the mode to: %s", mode)
        await self._async_set_mode_enum(
            self._resolve_mode_enum(AirhumidifierMiotOperationMode, mode)
        )


class XiaomiAirHumidifierMjjsqEntity(XiaomiHumidifierEntity):
    """Representation of a Xiaomi Air Humidifier Mjjsq (mjjsq, jsq, jsq1)."""

    _attr_min_humidity = 40
    _attr_max_humidity = 80

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi Air Humidifier Mjjsq."""
        super().__init__(name, device, model, unique_id, coordinator)

        if self._model == MODEL_AIRHUMIDIFIER_JSQ1:
            self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ1
            self._available_modes = [
                mode.name for mode in AirhumidifierMjjsqOperationMode
            ]
        else:
            self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_MJJSQ
            self._available_modes = [
                mode.name
                for mode in AirhumidifierMjjsqOperationMode
                if mode != AirhumidifierMjjsqOperationMode.WetAndProtect
            ]

        self._state_attrs.update(
            {attribute: None for attribute in self._available_attributes}
        )

    @property
    def mode(self) -> str | None:
        """Return the current mode."""
        mode_value = self._state_attrs.get(ATTR_MODE)
        if self._state and mode_value is not None:
            return str(AirhumidifierMjjsqOperationMode(mode_value).name)
        return None

    async def async_set_mode(self, mode: str) -> None:
        """Set new mode."""
        _LOGGER.debug("Setting the mode to: %s", mode)
        await self._async_set_mode_enum(
            self._resolve_mode_enum(AirhumidifierMjjsqOperationMode, mode)
        )


class XiaomiAirHumidifierJsqsEntity(XiaomiHumidifierEntity):
    """Representation of a Xiaomi Air Humidifier Jsqs (jsq2w, jsq3, jsq5, jsqs)."""

    _attr_min_humidity = 40
    _attr_max_humidity = 80

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi Air Humidifier Jsqs."""
        super().__init__(name, device, model, unique_id, coordinator)

        if self._model in [MODEL_AIRHUMIDIFIER_JSQ3, MODEL_AIRHUMIDIFIER_JSQ5]:
            self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ5
        else:
            self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQS

        self._available_modes = [mode.name for mode in AirhumidifierJsqsOperationMode]
        self._state_attrs.update(
            {attribute: None for attribute in self._available_attributes}
        )

    @property
    def mode(self) -> str | None:
        """Return the current mode."""
        mode_value = self._state_attrs.get(ATTR_MODE)
        if self._state and mode_value is not None:
            return str(AirhumidifierJsqsOperationMode(mode_value).name)
        return None

    async def async_set_mode(self, mode: str) -> None:
        """Set new mode."""
        _LOGGER.debug("Setting the mode to: %s", mode)
        await self._async_set_mode_enum(
            self._resolve_mode_enum(AirhumidifierJsqsOperationMode, mode)
        )


class XiaomiAirHumidifierJsqEntity(XiaomiHumidifierEntity):
    """Representation of a Xiaomi Zero Fog Humidifier (shuii.humidifier.jsq001)."""

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi Air Humidifier Jsq001."""
        super().__init__(name, device, model, unique_id, coordinator)

        self._available_attributes = AVAILABLE_ATTRIBUTES_AIRHUMIDIFIER_JSQ
        self._available_modes = [mode.name for mode in AirhumidifierJsqOperationMode]
        self._state_attrs.update(
            {attribute: None for attribute in self._available_attributes}
        )

    @property
    def mode(self) -> str | None:
        """Return the current mode."""
        mode_value = self._state_attrs.get(ATTR_MODE)
        if self._state and mode_value is not None:
            return str(AirhumidifierJsqOperationMode(mode_value).name)
        return None

    async def async_set_mode(self, mode: str) -> None:
        """Set new mode."""
        _LOGGER.debug("Setting the mode to: %s", mode)
        await self._async_set_mode_enum(
            self._resolve_mode_enum(AirhumidifierJsqOperationMode, mode)
        )

    async def async_set_humidity(self, humidity: int) -> None:
        """Target humidity is not supported by this model."""
        _LOGGER.warning("Setting target humidity is not supported for %s", self._model)


class XiaomiAirDehumidifierEntity(XiaomiHumidifierEntity):
    """Representation of a Xiaomi Air Dehumidifier (nwt.derh.wdh318efw1)."""

    _attr_device_class = HumidifierDeviceClass.DEHUMIDIFIER
    _attr_min_humidity = 40
    _attr_max_humidity = 60

    def __init__(
        self,
        name: str,
        device: Any,
        model: str,
        unique_id: str | None,
        coordinator: Any = None,
    ) -> None:
        """Initialize the Xiaomi Air Dehumidifier."""
        super().__init__(name, device, model, unique_id, coordinator)

        self._available_attributes = AVAILABLE_ATTRIBUTES_AIRDEHUMIDIFIER
        self._available_modes = [mode.name for mode in AirdehumidifierOperationMode]
        self._state_attrs.update(
            {attribute: None for attribute in self._available_attributes}
        )

    @property
    def mode(self) -> str | None:
        """Return the current mode."""
        mode_value = self._state_attrs.get(ATTR_MODE)
        if self._state and mode_value is not None:
            return str(AirdehumidifierOperationMode(mode_value).name)
        return None

    async def async_set_mode(self, mode: str) -> None:
        """Set new mode."""
        _LOGGER.debug("Setting the mode to: %s", mode)
        await self._async_set_mode_enum(
            self._resolve_mode_enum(AirdehumidifierOperationMode, mode)
        )

    async def async_set_humidity(self, humidity: int) -> None:
        """Set new target humidity rounded to steps of 10."""
        if self.mode != AirdehumidifierOperationMode.Auto.name:
            await self.async_set_mode(AirdehumidifierOperationMode.Auto.name)

        rounded = round(humidity / 10) * 10
        await super().async_set_humidity(rounded)
