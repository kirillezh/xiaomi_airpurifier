"""Sensor platform for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
    CONCENTRATION_PARTS_PER_MILLION,
    LIGHT_LUX,
    PERCENTAGE,
    REVOLUTIONS_PER_MINUTE,
    EntityCategory,
    UnitOfTemperature,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import XiaomiMiioCoordinator


@dataclass(frozen=True, kw_only=True)
class XiaomiMiioSensorDescription(SensorEntityDescription):
    """Describes a Xiaomi Miio sensor entity."""

    attrs: tuple[str, ...]


SENSOR_DESCRIPTIONS: tuple[XiaomiMiioSensorDescription, ...] = (
    XiaomiMiioSensorDescription(
        key="humidity",
        translation_key="humidity",
        attrs=("relative_humidity", "humidity"),
        device_class=SensorDeviceClass.HUMIDITY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    XiaomiMiioSensorDescription(
        key="temperature",
        translation_key="temperature",
        attrs=("temperature",),
        device_class=SensorDeviceClass.TEMPERATURE,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    XiaomiMiioSensorDescription(
        key="water_level",
        translation_key="water_level",
        attrs=("water_level",),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:water-percent",
    ),
    XiaomiMiioSensorDescription(
        key="motor_speed",
        translation_key="motor_speed",
        attrs=("actual_speed", "motor_speed"),
        native_unit_of_measurement=REVOLUTIONS_PER_MINUTE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:fan",
    ),
    XiaomiMiioSensorDescription(
        key="aqi",
        translation_key="aqi",
        attrs=("aqi", "pm25"),
        device_class=SensorDeviceClass.PM25,
        native_unit_of_measurement=CONCENTRATION_MICROGRAMS_PER_CUBIC_METER,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    XiaomiMiioSensorDescription(
        key="co2",
        translation_key="co2",
        attrs=("co2",),
        device_class=SensorDeviceClass.CO2,
        native_unit_of_measurement=CONCENTRATION_PARTS_PER_MILLION,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    XiaomiMiioSensorDescription(
        key="filter_life_remaining",
        translation_key="filter_life_remaining",
        attrs=("filter_life_remaining",),
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:air-filter",
    ),
    XiaomiMiioSensorDescription(
        key="filter_hours_used",
        translation_key="filter_hours_used",
        attrs=("filter_hours_used",),
        native_unit_of_measurement=UnitOfTime.HOURS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:clock-outline",
    ),
    XiaomiMiioSensorDescription(
        key="illuminance",
        translation_key="illuminance",
        attrs=("illuminance",),
        device_class=SensorDeviceClass.ILLUMINANCE,
        native_unit_of_measurement=LIGHT_LUX,
        state_class=SensorStateClass.MEASUREMENT,
    ),
    XiaomiMiioSensorDescription(
        key="use_time",
        translation_key="use_time",
        attrs=("use_time",),
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
)


def _find_attr(state: Any, attrs: tuple[str, ...]) -> str | None:
    """Return the first attribute name present with a non-None value on state."""
    for attr in attrs:
        if hasattr(state, attr) and getattr(state, attr) is not None:
            return attr
    return None


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Xiaomi Miio sensor entities from a config entry."""
    coordinator: XiaomiMiioCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    state = coordinator.data
    if state is None:
        return

    entities: list[XiaomiMiioSensor] = []
    for description in SENSOR_DESCRIPTIONS:
        attr = _find_attr(state, description.attrs)
        if attr is not None:
            entities.append(XiaomiMiioSensor(coordinator, description, attr))

    if entities:
        async_add_entities(entities)


class XiaomiMiioSensor(CoordinatorEntity[XiaomiMiioCoordinator], SensorEntity):
    """Representation of a Xiaomi Miio sensor."""

    _attr_has_entity_name = True
    entity_description: XiaomiMiioSensorDescription

    def __init__(
        self,
        coordinator: XiaomiMiioCoordinator,
        description: XiaomiMiioSensorDescription,
        attr: str,
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr = attr
        self._attr_unique_id = f"{coordinator.unique_id}_{description.key}"
        self._attr_device_info = coordinator.device_info

    @property
    def native_value(self) -> Any:
        """Return the current sensor value."""
        if self.coordinator.data is None:
            return None
        return getattr(self.coordinator.data, self._attr, None)
