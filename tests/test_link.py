"""The live link: pushes to the panel, and panel events to actions.

The panel's ESPHome actions are stood in for by mocked services named the
way Home Assistant names them: esphome.<node>_<action>.
"""

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers import entity_registry as er
from pytest_homeassistant_custom_component.common import MockConfigEntry, async_mock_service

from custom_components.property_panel.const import DOMAIN, PANEL_EVENT

NODE = "property-panel-abc123"
SVC = "property_panel_abc123"


async def _setup(hass: HomeAssistant, options: dict) -> tuple[MockConfigEntry, str, dict]:
    hass.config.components.add("esphome")
    esphome_entry = MockConfigEntry(domain="esphome", data={"device_name": NODE})
    esphome_entry.add_to_hass(hass)
    device = dr.async_get(hass).async_get_or_create(
        config_entry_id=esphome_entry.entry_id,
        connections={(dr.CONNECTION_NETWORK_MAC, "aa:bb:cc:dd:ee:ff")},
        manufacturer="trentrae",
        model="property_panel",
    )
    sent = {
        action: async_mock_service(hass, "esphome", f"{SVC}_{action}")
        for action in ("pp_config", "pp_door", "pp_light", "pp_climate", "pp_alarm", "pp_env", "pp_wake")
    }
    entry = MockConfigEntry(
        domain=DOMAIN, unique_id=device.id, data={"device_id": device.id}, options=options, title="Elk Ridge"
    )
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry, device.id, sent


OPTIONS = {
    "property_name": "Elk Ridge",
    "alarm_entity": "alarm_control_panel.alarmo",
    "doors": [
        {"entity": "lock.front", "name": "Front Door", "contact": "binary_sensor.front"},
        {"entity": "cover.garage", "name": "Garage", "contact": None},
    ],
    "lights": [
        {"entity": "switch.fireplace", "name": "Fireplace"},
        {"entity": "light.kitchen", "name": "Kitchen"},
    ],
    "climates": [],
    "presence": "binary_sensor.hall_motion",
}


def _states(hass: HomeAssistant) -> None:
    hass.states.async_set("lock.front", "locked", {"battery_level": 80})
    hass.states.async_set("binary_sensor.front", "off")
    hass.states.async_set("cover.garage", "closed")
    hass.states.async_set("switch.fireplace", "off")
    hass.states.async_set("light.kitchen", "on", {"brightness": 128, "supported_color_modes": ["brightness"]})
    hass.states.async_set("alarm_control_panel.alarmo", "disarmed")
    hass.states.async_set("binary_sensor.hall_motion", "off")


async def test_pushes_everything_on_setup(hass: HomeAssistant) -> None:
    _states(hass)
    _, _, sent = await _setup(hass, OPTIONS)

    config = sent["pp_config"][-1].data
    assert config["property"] == "ELK RIDGE"
    assert config["door_names"] == ["Front Door", "Garage", "", ""]
    assert config["door_kinds"] == [0, 2, -1, -1]
    # The dimmable light takes slot 0; the switch goes to the on/off half.
    assert config["light_names"][0] == "Kitchen"
    assert config["light_names"][6] == "Fireplace"

    doors = {c.data["slot"]: c.data for c in sent["pp_door"]}
    assert doors[0]["state"] == "locked" and doors[0]["contact"] == "off" and doors[0]["battery"] == 80
    assert doors[1]["state"] == "closed" and doors[1]["contact"] == ""
    lights = {c.data["slot"]: c.data for c in sent["pp_light"]}
    assert lights[0] == {"slot": 0, "state": "on", "brightness": 50}
    assert lights[6]["state"] == "off"
    assert sent["pp_alarm"][-1].data["state"] == "disarmed"


async def test_state_change_pushes_one_slot(hass: HomeAssistant) -> None:
    _states(hass)
    _, _, sent = await _setup(hass, OPTIONS)
    before = len(sent["pp_door"])

    hass.states.async_set("binary_sensor.front", "on")
    await hass.async_block_till_done()
    assert len(sent["pp_door"]) == before + 1
    assert sent["pp_door"][-1].data["slot"] == 0
    assert sent["pp_door"][-1].data["contact"] == "on"

    hass.states.async_set("binary_sensor.hall_motion", "on")
    await hass.async_block_till_done()
    assert len(sent["pp_wake"]) == 1


async def test_hello_learns_node_and_repushes(hass: HomeAssistant) -> None:
    _states(hass)
    entry, device_id, sent = await _setup(hass, OPTIONS)
    before = len(sent["pp_config"])
    hass.bus.async_fire(PANEL_EVENT, {"device_id": device_id, "action": "hello", "node": NODE, "protocol": "1"})
    await hass.async_block_till_done()
    assert len(sent["pp_config"]) == before + 1
    assert entry.data["node"] == NODE


async def test_hello_protocol_mismatch_raises_issue(hass: HomeAssistant) -> None:
    from homeassistant.helpers import issue_registry as ir

    _states(hass)
    entry, device_id, sent = await _setup(hass, OPTIONS)
    before = len(sent["pp_config"])
    hass.bus.async_fire(PANEL_EVENT, {"device_id": device_id, "action": "hello", "node": NODE, "protocol": "99"})
    await hass.async_block_till_done()
    assert len(sent["pp_config"]) == before
    assert ir.async_get(hass).async_get_issue(DOMAIN, f"protocol_{entry.entry_id}") is not None


async def test_panel_taps_become_actions(hass: HomeAssistant) -> None:
    _states(hass)
    _, device_id, _ = await _setup(hass, OPTIONS)
    unlock = async_mock_service(hass, "lock", "unlock")
    lock = async_mock_service(hass, "lock", "lock")
    toggle = async_mock_service(hass, "homeassistant", "toggle")
    level = async_mock_service(hass, "light", "turn_on")
    off = async_mock_service(hass, "homeassistant", "turn_off")
    disarm = async_mock_service(hass, "alarm_control_panel", "alarm_disarm")
    arm_std = async_mock_service(hass, "alarm_control_panel", "alarm_arm_away")

    def fire(**data):
        hass.bus.async_fire(PANEL_EVENT, {"device_id": device_id, **data})

    fire(action="door", slot="0", command="unlock")
    fire(action="lock_all")
    fire(action="light_toggle", slot="6")
    fire(action="light_level", slot="0", value="40")
    fire(action="lights_off", slots="0,6,11")
    fire(action="disarm", code="123456")
    fire(action="arm", mode="away", code="123456")
    await hass.async_block_till_done()

    # Mocked services record the data exactly as the integration sent it.
    assert unlock[0].data["entity_id"] == "lock.front"
    assert lock[0].data["entity_id"] == ["lock.front"]  # only lock-kind doors
    assert toggle[0].data["entity_id"] == "switch.fireplace"
    assert level[0].data == {"entity_id": "light.kitchen", "brightness_pct": 40}
    assert sorted(off[0].data["entity_id"]) == ["light.kitchen", "switch.fireplace"]
    assert disarm[0].data["code"] == "123456"
    # Not registered as an Alarmo entity, so the standard action is used.
    assert arm_std[0].data == {"entity_id": "alarm_control_panel.alarmo", "code": "123456"}


async def test_alarmo_entity_uses_alarmo_arm(hass: HomeAssistant) -> None:
    # Registered before its state exists, so it keeps the plain entity id.
    entry = er.async_get(hass).async_get_or_create(
        "alarm_control_panel", "alarmo", "master", suggested_object_id="alarmo"
    )
    assert entry.entity_id == "alarm_control_panel.alarmo"
    _states(hass)
    _, device_id, _ = await _setup(hass, OPTIONS)
    arm = async_mock_service(hass, "alarmo", "arm")
    hass.bus.async_fire(PANEL_EVENT, {"device_id": device_id, "action": "arm", "mode": "night", "code": "1"})
    hass.bus.async_fire(PANEL_EVENT, {"device_id": device_id, "action": "arm_now", "mode": "away"})
    await hass.async_block_till_done()
    assert arm[0].data["mode"] == "armed_night"
    assert arm[1].data["skip_delay"] is True


async def test_events_from_other_devices_are_ignored(hass: HomeAssistant) -> None:
    _states(hass)
    await _setup(hass, OPTIONS)
    unlock = async_mock_service(hass, "lock", "unlock")
    hass.bus.async_fire(PANEL_EVENT, {"device_id": "someone-else", "action": "door", "slot": "0", "command": "unlock"})
    await hass.async_block_till_done()
    assert unlock == []
