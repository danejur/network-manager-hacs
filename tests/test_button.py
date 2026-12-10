"""Tests for the power action buttons."""

import pytest
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.home_network_manager import client as client_module
from custom_components.home_network_manager.const import DOMAIN
from homeassistant.components.button import DOMAIN as BUTTON_DOMAIN, SERVICE_PRESS
from homeassistant.const import ATTR_ENTITY_ID, STATE_UNAVAILABLE
from homeassistant.core import HomeAssistant
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import entity_registry as er

from .conftest import INSTANCE_ID, PC_ID, FakeServer, computer, push_and_wait


def _button(hass: HomeAssistant, key: str) -> str:
    entity_id = er.async_get(hass).async_get_entity_id(
        "button", DOMAIN, f"{INSTANCE_ID}_{PC_ID}_{key}"
    )
    assert entity_id is not None, f"no button for {key}"
    return entity_id


async def _press(hass: HomeAssistant, entity_id: str) -> None:
    await hass.services.async_call(
        BUTTON_DOMAIN, SERVICE_PRESS, {ATTR_ENTITY_ID: entity_id}, blocking=True
    )


async def test_buttons_come_from_the_snapshot(
    hass: HomeAssistant, init_integration: MockConfigEntry
) -> None:
    restart = hass.states.get(_button(hass, "restart"))
    assert restart is not None
    assert restart.entity_id == "button.gaming_pc_restart"
    assert restart.attributes["device_class"] == "restart"

    sleep = hass.states.get(_button(hass, "sleep"))
    assert sleep is not None
    assert sleep.attributes["icon"] == "mdi:power-sleep"


async def test_a_press_sends_the_action(
    hass: HomeAssistant, init_integration: MockConfigEntry, fake_server: FakeServer
) -> None:
    await _press(hass, _button(hass, "restart"))

    assert len(fake_server.actions) == 1
    action = fake_server.actions[0]
    assert action["device"] == PC_ID
    assert action["action"] == "restart"
    assert isinstance(action["id"], str)


async def test_a_refusal_is_the_error_shown(
    hass: HomeAssistant, init_integration: MockConfigEntry, fake_server: FakeServer
) -> None:
    fake_server.refusals["sleep"] = "Gaming PC is offline, so it can't run commands."

    with pytest.raises(HomeAssistantError, match="can't run commands"):
        await _press(hass, _button(hass, "sleep"))


async def test_no_answer_times_out(
    hass: HomeAssistant,
    init_integration: MockConfigEntry,
    fake_server: FakeServer,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(client_module, "ACTION_TIMEOUT", 0.05)
    fake_server.answer_actions = False

    with pytest.raises(HomeAssistantError, match="didn't answer"):
        await _press(hass, _button(hass, "sleep"))


async def test_an_action_left_out_is_unavailable(
    hass: HomeAssistant, init_integration: MockConfigEntry, fake_server: FakeServer
) -> None:
    restart = _button(hass, "restart")

    fake_server.devices[0] = computer()
    fake_server.devices[0]["buttons"] = [{"key": "wake", "name": "Wake"}]
    await push_and_wait(hass, fake_server, init_integration)

    state = hass.states.get(restart)
    assert state is not None
    assert state.state == STATE_UNAVAILABLE
    assert hass.states.get(_button(hass, "wake")) is not None


async def test_a_server_without_buttons_still_works(
    hass: HomeAssistant, init_integration: MockConfigEntry, fake_server: FakeServer
) -> None:
    del fake_server.devices[0]["buttons"]
    await push_and_wait(hass, fake_server, init_integration)

    state = hass.states.get(_button(hass, "sleep"))
    assert state is not None
    assert state.state == STATE_UNAVAILABLE
