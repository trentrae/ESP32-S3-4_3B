"""The pure Home Assistant <-> panel translation (no hass needed)."""

from custom_components.property_panel import mapping
from custom_components.property_panel.const import NO_VALUE, PROTOCOL_VERSION


def test_clip_name_keeps_utf8_whole():
    assert mapping.clip_name("  Front   Door ") == "Front Door"
    long = "Ä" * 20  # 40 bytes
    clipped = mapping.clip_name(long)
    assert len(clipped.encode()) <= 23
    assert clipped == "Ä" * 11


def test_door_kind():
    assert mapping.door_kind("lock.front") == 0
    assert mapping.door_kind("binary_sensor.back") == 1
    assert mapping.door_kind("cover.garage") == 2


def test_supports_brightness():
    assert mapping.supports_brightness("light.k", {"supported_color_modes": ["brightness"]})
    assert not mapping.supports_brightness("light.k", {"supported_color_modes": ["onoff"]})
    assert not mapping.supports_brightness("switch.k", {"supported_color_modes": ["brightness"]})


def test_light_slots_dimmable_first_then_rest():
    lights = [
        ("switch.fireplace", "Fireplace", False),
        ("light.kitchen", "Kitchen", True),
        ("light.living", "Living", True),
    ]
    slots = mapping.assign_light_slots(lights)
    assert slots[0] == ("light.kitchen", "Kitchen")
    assert slots[1] == ("light.living", "Living")
    assert slots[2] is None
    assert slots[6] == ("switch.fireplace", "Fireplace")
    assert len(slots) == 12


def test_light_slots_dimmable_overflow_goes_to_onoff():
    lights = [(f"light.l{i}", f"L{i}", True) for i in range(8)]
    slots = mapping.assign_light_slots(lights)
    assert [s[0] for s in slots[:6]] == [f"light.l{i}" for i in range(6)]
    assert slots[6] == ("light.l6", "L6")
    assert slots[7] == ("light.l7", "L7")


def test_config_payload_shapes_and_zone_fallback():
    payload = mapping.config_payload(
        property_name="Elk Ridge",
        doors=[{"entity": "lock.front", "name": "Front Door"}, {"entity": "cover.garage", "name": "Garage"}],
        light_slots=mapping.assign_light_slots([("light.k", "Kitchen", True)]),
        climates=[{"entity": "climate.down", "name": "Downstairs"}],
        options={},
        has_propane=False,
    )
    assert payload["protocol"] == PROTOCOL_VERSION
    assert payload["property"] == "ELK RIDGE"
    assert payload["door_names"] == ["Front Door", "Garage", "", ""]
    assert payload["door_kinds"] == [0, 2, -1, -1]
    assert payload["light_names"][0] == "Kitchen" and len(payload["light_names"]) == 12
    assert payload["climate_names"] == ["Downstairs", "", ""]
    assert payload["zone_count"] == 2  # 0 -> count the doors
    assert payload["code_length"] == 6
    assert payload["has_propane"] is False


def test_door_payload_missing_entity_is_unavailable_not_closed():
    assert mapping.door_payload(1, None, None) == {
        "slot": 1, "state": "unavailable", "contact": "", "battery": -1, "changed": 0,
    }


def test_door_payload_with_contact():
    door = mapping.Snap("locked", {"battery_level": 82}, 100.0)
    contact = mapping.Snap("on", {}, 200.0)
    p = mapping.door_payload(0, door, contact)
    assert p == {"slot": 0, "state": "locked", "contact": "on", "battery": 82, "changed": 200}


def test_light_payload_brightness_percent():
    assert mapping.light_payload(0, mapping.Snap("on", {"brightness": 255}))["brightness"] == 100
    assert mapping.light_payload(0, mapping.Snap("on", {"brightness": 1}))["brightness"] == 1
    assert mapping.light_payload(0, mapping.Snap("off", {"brightness": 200}))["brightness"] == 0


def test_climate_payload_unavailable():
    p = mapping.climate_payload(2, mapping.Snap("unavailable"))
    assert p["current"] == NO_VALUE and p["mode"] == ""


def test_alarm_payload_countdown_only_while_running():
    assert mapping.alarm_payload(mapping.Snap("arming", {"delay": 60}))["countdown"] == 60
    assert mapping.alarm_payload(mapping.Snap("armed_away", {"delay": 60}))["countdown"] == 0
    assert mapping.alarm_payload(None)["state"] == "unavailable"


def test_propane_inches_and_percent():
    inches = mapping.Snap("6.25", {"unit_of_measurement": "in"})
    temp = mapping.Snap("54.0", {})
    pct, meta = mapping.propane_values(inches, temp, 12.5)
    assert pct == 50.0
    assert meta == "6.2 in · 54.0°" or meta == "6.3 in · 54.0°"
    pct, meta = mapping.propane_values(mapping.Snap("40", {"unit_of_measurement": "%"}), None, 12.5)
    assert pct == 40.0 and meta == ""
    assert mapping.propane_values(mapping.Snap("unavailable"), None, 12.5) == (NO_VALUE, "")


def test_door_calls():
    assert mapping.door_call("unlock", "lock.front") == mapping.Call("lock", "unlock", {"entity_id": "lock.front"})
    assert mapping.door_call("open", "cover.g").service == "open_cover"
    # A command that does not fit the entity falls back to a refresh.
    assert mapping.door_call("lock", "binary_sensor.b").service == "update_entity"
    assert mapping.door_call("explode", "lock.front") is None


def test_arm_calls():
    alarmo = mapping.arm_call("alarm_control_panel.a", "away", "1234", alarmo=True)
    assert alarmo == mapping.Call("alarmo", "arm", {"entity_id": "alarm_control_panel.a", "mode": "armed_away", "code": "1234"})
    std = mapping.arm_call("alarm_control_panel.a", "night", "1234", alarmo=False)
    assert std.domain == "alarm_control_panel" and std.service == "alarm_arm_night"
    assert mapping.arm_call("alarm_control_panel.a", "vacation", "1", alarmo=True) is None
    assert mapping.arm_now_call("alarm_control_panel.a", "away", alarmo=False) is None
    assert mapping.arm_now_call("alarm_control_panel.a", "away", alarmo=True).data["skip_delay"] is True


def test_weather_entity_reads_temperature_attribute():
    weather = mapping.Snap("sunny", {"temperature": 71.5})
    assert mapping.weather_as_temperature(weather, "weather.home").state == "71.5"
    sensor = mapping.Snap("68.0")
    assert mapping.weather_as_temperature(sensor, "sensor.outside") is sensor
    assert mapping.env_payload(
        outside=mapping.weather_as_temperature(weather, "weather.home"),
        feels=None, lux=None, propane=None, propane_temp=None, propane_full=12.5,
    )["outside"] == 71.5


def test_parse_slots():
    assert mapping.parse_slots("0,3, 7,x,99,3", 12) == [0, 3, 7]
