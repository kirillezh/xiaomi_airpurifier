"""Number platform for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

from dataclasses import dataclass

from homeassistant.components.number import NumberEntity, NumberEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import REVOLUTIONS_PER_MINUTE, EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import XiaomiMiioCoordinator


@dataclass(frozen=True, kw_only=True)
class XiaomiMiioNumberDescription(NumberEntityDescription):
    """Describes a Xiaomi Miio number entity."""

    attr: str
    setter: str
    models: tuple[str, ...] | None = None


NUMBER_DESCRIPTIONS: tuple[XiaomiMiioNumberDescription, ...] = (
    XiaomiMiioNumberDescription(
        key="favorite_level",
        translation_key="favorite_level",
        attr="favorite_level",
        setter="set_favorite_level",
        native_min_value=0,
        native_max_value=16,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        icon="mdi:star",
    ),
    XiaomiMiioNumberDescription(
        key="fan_level",
        translation_key="fan_level",
        attr="fan_level",
        setter="set_fan_level",
        native_min_value=1,
        native_max_value=3,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        icon="mdi:fan",
    ),
    XiaomiMiioNumberDescription(
        key="motor_speed",
        translation_key="motor_speed",
        attr="motor_speed",
        setter="set_speed",
        native_min_value=200,
        native_max_value=2000,
        native_step=10,
        native_unit_of_measurement=REVOLUTIONS_PER_MINUTE,
        entity_category=EntityCategory.CONFIG,
        icon="mdi:speedometer",
        models=("zhimi.humidifier.ca4",),
    ),
    XiaomiMiioNumberDescription(
        key="volume",
        translation_key="volume",
        attr="volume",
        setter="set_volume",
        native_min_value=0,
        native_max_value=100,
        native_step=1,
        entity_category=EntityCategory.CONFIG,
        icon="mdi:volume-medium",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Xiaomi Miio number entities from a config entry."""
    coordinator: XiaomiMiioCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    state = coordinator.data
    device = coordinator.device
    if state is None:
        return

    entities: list[XiaomiMiioNumber] = []
    for description in NUMBER_DESCRIPTIONS:
        if description.models and coordinator.model not in description.models:
            continue
        if (
            hasattr(state, description.attr)
            and getattr(state, description.attr) is not None
            and hasattr(device, description.setter)
        ):
            entities.append(XiaomiMiioNumber(coordinator, description))

    if entities:
        async_add_entities(entities)


class XiaomiMiioNumber(CoordinatorEntity[XiaomiMiioCoordinator], NumberEntity):
    """Representation of a Xiaomi Miio number control."""

    _attr_has_entity_name = True
    entity_description: XiaomiMiioNumberDescription

    def __init__(
        self,
        coordinator: XiaomiMiioCoordinator,
        description: XiaomiMiioNumberDescription,
    ) -> None:
        """Initialize the number entity."""
        super().__init__(coordinator)
        self.entity_description = description
        self._optimistic_value: float | None = None
        self._attr_unique_id = f"{coordinator.unique_id}_{description.key}"
        self._attr_device_info = coordinator.device_info

    def _handle_coordinator_update(self) -> None:
        """Clear optimistic value when fresh device state arrives."""
        self._optimistic_value = None
        super()._handle_coordinator_update()

    @property
    def native_value(self) -> float | None:
        """Return the current numeric value."""
        if self._optimistic_value is not None:
            return self._optimistic_value
        if self.coordinator.data is None:
            return None
        val = getattr(self.coordinator.data, self.entity_description.attr, None)
        return None if val is None else float(val)

    async def async_set_native_value(self, value: float) -> None:
        """Set a new numeric value."""
        self._optimistic_value = float(value)
        self.async_write_ha_state()
        ok = await self.coordinator.async_send_command(
            f"Setting {self.entity_description.key} failed: %s",
            getattr(self.coordinator.device, self.entity_description.setter),
            int(value),
        )
        if not ok:
            self._optimistic_value = None
            self.async_write_ha_state()
