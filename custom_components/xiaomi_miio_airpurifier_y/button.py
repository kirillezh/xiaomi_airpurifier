"""Button platform for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

from homeassistant.components.button import ButtonEntity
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
    """Set up Xiaomi Miio button entities from a config entry."""
    coordinator: XiaomiMiioCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    entities: list[ButtonEntity] = []
    if hasattr(coordinator.device, "reset_filter"):
        entities.append(XiaomiMiioResetFilterButton(coordinator))

    if entities:
        async_add_entities(entities)


class XiaomiMiioResetFilterButton(
    CoordinatorEntity[XiaomiMiioCoordinator], ButtonEntity
):
    """Button entity to reset filter lifetime."""

    _attr_has_entity_name = True
    _attr_translation_key = "reset_filter"
    _attr_entity_category = EntityCategory.CONFIG
    _attr_icon = "mdi:air-filter"

    def __init__(self, coordinator: XiaomiMiioCoordinator) -> None:
        """Initialize the reset filter button."""
        super().__init__(coordinator)
        self._attr_unique_id = f"{coordinator.unique_id}_reset_filter"
        self._attr_device_info = coordinator.device_info

    async def async_press(self) -> None:
        """Handle the button press."""
        await self.coordinator.async_send_command(
            "Resetting filter failed: %s",
            self.coordinator.device.reset_filter,
        )
