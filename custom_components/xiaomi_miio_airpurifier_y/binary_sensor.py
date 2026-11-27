"""Binary sensor platform for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import XiaomiMiioCoordinator


@dataclass(frozen=True, kw_only=True)
class XiaomiMiioBinarySensorDescription(BinarySensorEntityDescription):
    """Describes a Xiaomi Miio binary sensor entity."""

    attrs: tuple[str, ...]


BINARY_SENSOR_DESCRIPTIONS: tuple[XiaomiMiioBinarySensorDescription, ...] = (
    XiaomiMiioBinarySensorDescription(
        key="no_water",
        translation_key="no_water",
        attrs=("water_shortage_fault", "no_water"),
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:water-alert",
    ),
    XiaomiMiioBinarySensorDescription(
        key="water_tank_detached",
        translation_key="water_tank_detached",
        attrs=("water_tank_detached", "tank_filed"),
        device_class=BinarySensorDeviceClass.PROBLEM,
        entity_category=EntityCategory.DIAGNOSTIC,
        icon="mdi:water-off",
    ),
    XiaomiMiioBinarySensorDescription(
        key="lid_opened",
        translation_key="lid_opened",
        attrs=("lid_opened",),
        device_class=BinarySensorDeviceClass.OPENING,
        entity_category=EntityCategory.DIAGNOSTIC,
    ),
    XiaomiMiioBinarySensorDescription(
        key="tank_full",
        translation_key="tank_full",
        attrs=("tank_full",),
        device_class=BinarySensorDeviceClass.PROBLEM,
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
    """Set up Xiaomi Miio binary sensor entities from a config entry."""
    coordinator: XiaomiMiioCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    state = coordinator.data
    if state is None:
        return

    entities: list[XiaomiMiioBinarySensor] = []
    for description in BINARY_SENSOR_DESCRIPTIONS:
        attr = _find_attr(state, description.attrs)
        if attr is not None:
            entities.append(XiaomiMiioBinarySensor(coordinator, description, attr))

    if entities:
        async_add_entities(entities)


class XiaomiMiioBinarySensor(
    CoordinatorEntity[XiaomiMiioCoordinator], BinarySensorEntity
):
    """Representation of a Xiaomi Miio binary sensor."""

    _attr_has_entity_name = True
    entity_description: XiaomiMiioBinarySensorDescription

    def __init__(
        self,
        coordinator: XiaomiMiioCoordinator,
        description: XiaomiMiioBinarySensorDescription,
        attr: str,
    ) -> None:
        """Initialize the binary sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr = attr
        self._attr_unique_id = f"{coordinator.unique_id}_{description.key}"
        self._attr_device_info = coordinator.device_info

    @property
    def is_on(self) -> bool | None:
        """Return true if the binary sensor is on."""
        if self.coordinator.data is None:
            return None
        val = getattr(self.coordinator.data, self._attr, None)
        return None if val is None else bool(val)
