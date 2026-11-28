"""Select platform for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

from enum import Enum

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import XiaomiMiioCoordinator


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Xiaomi Miio select entities from a config entry."""
    coordinator: XiaomiMiioCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    state = coordinator.data
    device = coordinator.device
    if state is None:
        return

    entities: list[SelectEntity] = []
    if (
        hasattr(state, "led_brightness")
        and isinstance(state.led_brightness, Enum)
        and hasattr(device, "set_led_brightness")
    ):
        entities.append(
            XiaomiMiioLedBrightnessSelect(coordinator, type(state.led_brightness))
        )

    if entities:
        async_add_entities(entities)


class XiaomiMiioLedBrightnessSelect(
    CoordinatorEntity[XiaomiMiioCoordinator], SelectEntity
):
    """Select entity for LED brightness."""

    _attr_has_entity_name = True
    _attr_translation_key = "led_brightness"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:brightness-6"

    def __init__(
        self, coordinator: XiaomiMiioCoordinator, enum_cls: type[Enum]
    ) -> None:
        """Initialize the LED brightness select entity."""
        super().__init__(coordinator)
        self._enum_cls = enum_cls
        self._optimistic_option: str | None = None
        self._attr_options = [member.name for member in enum_cls]
        self._attr_unique_id = f"{coordinator.unique_id}_led_brightness"
        self._attr_device_info = coordinator.device_info

    def _handle_coordinator_update(self) -> None:
        """Clear optimistic option when fresh device state arrives."""
        self._optimistic_option = None
        super()._handle_coordinator_update()

    @property
    def current_option(self) -> str | None:
        """Return the current LED brightness option."""
        if self._optimistic_option is not None:
            return self._optimistic_option
        if self.coordinator.data is None:
            return None
        val = getattr(self.coordinator.data, "led_brightness", None)
        if isinstance(val, Enum):
            return val.name
        return None

    async def async_select_option(self, option: str) -> None:
        """Set a new LED brightness option."""
        self._optimistic_option = option
        self.async_write_ha_state()
        ok = await self.coordinator.async_send_command(
            "Setting LED brightness failed: %s",
            self.coordinator.device.set_led_brightness,
            self._enum_cls[option],
        )
        if not ok:
            self._optimistic_option = None
            self.async_write_ha_state()
