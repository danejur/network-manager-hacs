"""Buttons for the Home Network Manager integration: a computer's power actions.

The server lists the actions that can run now (Wake while a computer can be
woken, the power commands and the display while it is online); an action it
leaves out reads unavailable. A press starts the run on the server, through the
same checks as its own clients, and shows in its History as Home Assistant.
"""

from typing import override

from homeassistant.components.button import ButtonDeviceClass, ButtonEntity
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .client import ActionFailed, JsonDict, NetworkManagerConfigEntry
from .const import BUTTONS
from .entity import NetworkManagerEntity, async_add_snapshot_entities, enum_value

# Presses are independent requests; the server serializes what it must.
PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant,
    entry: NetworkManagerConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    """Set up every device's buttons as they arrive."""
    async_add_snapshot_entities(
        hass,
        entry,
        BUTTONS,
        NetworkManagerButton,
        async_add_entities,
        collection=BUTTONS,
    )


class NetworkManagerButton(NetworkManagerEntity, ButtonEntity):
    """One power action: Wake, Sleep, Restart, Turn off display, …."""

    _collection = BUTTONS

    @override
    def _describe(self, sensor: JsonDict) -> None:
        super()._describe(sensor)
        self._attr_device_class = enum_value(
            ButtonDeviceClass, sensor.get("deviceClass")
        )

    @override
    async def async_press(self) -> None:
        """Start the action; the server's refusal becomes the error shown."""
        try:
            await self._client.async_press(self._device_id, self._key)
        except ActionFailed as err:
            raise HomeAssistantError(str(err)) from err
