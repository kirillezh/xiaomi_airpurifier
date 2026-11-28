"""Switch platform for Xiaomi Mi Air Purifier, Air Humidifier, Air Fresh and Pedestal Fan (by Y')."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from homeassistant.components.switch import SwitchEntity, SwitchEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN
from .coordinator import XiaomiMiioCoordinator


@dataclass(frozen=True, kw_only=True)
class XiaomiMiioSwitchDescription(SwitchEntityDescription):
    """Describes a Xiaomi Miio switch entity."""

    attr_setter_pairs: tuple[tuple[str, str], ...]


SWITCH_DESCRIPTIONS: tuple[XiaomiMiioSwitchDescription, ...] = (
    XiaomiMiioSwitchDescription(
        key="buzzer",
        translation_key="buzzer",
        attr_setter_pairs=(("buzzer", "set_buzzer"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:volume-high",
    ),
    XiaomiMiioSwitchDescription(
        key="led",
        translation_key="led",
        attr_setter_pairs=(("led_light", "set_light"), ("led", "set_led")),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:led-on",
    ),
    XiaomiMiioSwitchDescription(
        key="child_lock",
        translation_key="child_lock",
        attr_setter_pairs=(("child_lock", "set_child_lock"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:lock",
    ),
    XiaomiMiioSwitchDescription(
        key="dry",
        translation_key="dry",
        attr_setter_pairs=(("dry", "set_dry"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:hair-dryer",
    ),
    XiaomiMiioSwitchDescription(
        key="wet_protection",
        translation_key="wet_protection",
        attr_setter_pairs=(
            ("overwet_protect", "set_overwet_protect"),
            ("wet_protection", "set_wet_protection"),
        ),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:water-check",
    ),
    XiaomiMiioSwitchDescription(
        key="clean_mode",
        translation_key="clean_mode",
        attr_setter_pairs=(("clean_mode", "set_clean_mode"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:shimmer",
    ),
    XiaomiMiioSwitchDescription(
        key="ptc",
        translation_key="ptc",
        attr_setter_pairs=(("ptc", "set_ptc"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:radiator",
    ),
    XiaomiMiioSwitchDescription(
        key="display",
        translation_key="display",
        attr_setter_pairs=(("display", "set_display"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:monitor",
    ),
    XiaomiMiioSwitchDescription(
        key="learn_mode",
        translation_key="learn_mode",
        attr_setter_pairs=(("learn_mode", "set_learn_mode"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:school",
    ),
    XiaomiMiioSwitchDescription(
        key="auto_detect",
        translation_key="auto_detect",
        attr_setter_pairs=(("auto_detect", "set_auto_detect"),),
        entity_category=EntityCategory.CONFIG,
        icon="mdi:auto-fix",
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Xiaomi Miio switch entities from a config entry."""
    coordinator: XiaomiMiioCoordinator = hass.data[DOMAIN][entry.entry_id][
        "coordinator"
    ]
    state = coordinator.data
    device = coordinator.device
    if state is None:
        return

    entities: list[XiaomiMiioSwitch] = []
    for description in SWITCH_DESCRIPTIONS:
        for attr, setter in description.attr_setter_pairs:
            if (
                hasattr(state, attr)
                and getattr(state, attr) is not None
                and hasattr(device, setter)
            ):
                entities.append(
                    XiaomiMiioSwitch(coordinator, description, attr, setter)
                )
                break

    if entities:
        async_add_entities(entities)


class XiaomiMiioSwitch(CoordinatorEntity[XiaomiMiioCoordinator], SwitchEntity):
    """Representation of a Xiaomi Miio switch."""

    _attr_has_entity_name = True
    entity_description: XiaomiMiioSwitchDescription

    def __init__(
        self,
        coordinator: XiaomiMiioCoordinator,
        description: XiaomiMiioSwitchDescription,
        attr: str,
        setter: str,
    ) -> None:
        """Initialize the switch."""
        super().__init__(coordinator)
        self.entity_description = description
        self._attr = attr
        self._setter = setter
        self._optimistic_state: bool | None = None
        self._attr_unique_id = f"{coordinator.unique_id}_{description.key}"
        self._attr_device_info = coordinator.device_info

    def _handle_coordinator_update(self) -> None:
        """Clear optimistic state when fresh device state arrives."""
        self._optimistic_state = None
        super()._handle_coordinator_update()

    @property
    def is_on(self) -> bool | None:
        """Return true if switch is on."""
        if self._optimistic_state is not None:
            return self._optimistic_state
        if self.coordinator.data is None:
            return None
        val = getattr(self.coordinator.data, self._attr, None)
        return None if val is None else bool(val)

    async def async_turn_on(self, **kwargs: Any) -> None:
        """Turn the switch on."""
        self._optimistic_state = True
        self.async_write_ha_state()
        ok = await self.coordinator.async_send_command(
            f"Turning {self.entity_description.key} on failed: %s",
            getattr(self.coordinator.device, self._setter),
            True,
        )
        if not ok:
            self._optimistic_state = None
            self.async_write_ha_state()

    async def async_turn_off(self, **kwargs: Any) -> None:
        """Turn the switch off."""
        self._optimistic_state = False
        self.async_write_ha_state()
        ok = await self.coordinator.async_send_command(
            f"Turning {self.entity_description.key} off failed: %s",
            getattr(self.coordinator.device, self._setter),
            False,
        )
        if not ok:
            self._optimistic_state = None
            self.async_write_ha_state()
