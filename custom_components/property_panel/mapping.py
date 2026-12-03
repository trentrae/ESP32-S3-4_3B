"""Pure translation between Home Assistant state and the panel protocol.

Nothing in this module imports Home Assistant, so it can be unit-tested on
its own (tests/test_mapping.py). docs/PROTOCOL.md is the contract.

The integration is deliberately a relay: it forwards raw state strings and
lets the panel decide what a card looks like. The only decisions made here
are which slot an entity goes in and which Home Assistant action a tap means.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

from .const import (
    CLIMATE_SLOTS,
    CONF_CLIMATE_MAX,
    CONF_CLIMATE_MIN,
    CONF_CODE_LENGTH,
    CONF_EXIT_AWAY,
    CONF_EXIT_STAY,
    CONF_IDLE_RETURN,
    CONF_LUX_DAY,
    CONF_LUX_NIGHT,
    CONF_PROPANE_AMBER,
    CONF_PROPANE_RED,
    CONF_SLEEP_AFTER,
    CONF_SLEEP_BACKLIGHT,
    CONF_STALE_AFTER,
    CONF_ZONE_COUNT,
    DEFAULTS,
    DIMMABLE_SLOTS,
    DOOR_SLOTS,
    KIND_CONTACT,
    KIND_COVER,
    KIND_LOCK,
    KIND_UNUSED,
    LIGHT_SLOTS,
    NAME_MAX,
    NO_VALUE,
    PROTOCOL_VERSION,
)

UNAVAILABLE = ("unavailable", "unknown", "")


@dataclass(frozen=True)
class Snap:
    """The part of a Home Assistant State the panel needs."""

    state: str
    attributes: Mapping[str, Any] = field(default_factory=dict)
    last_changed: float = 0.0  # unix seconds


@dataclass(frozen=True)
class Call:
    """One Home Assistant action call."""

    domain: str
    service: str
    data: dict[str, Any]


# -----------------------------------------------------------------------------
# Names and slots
# -----------------------------------------------------------------------------


def clip_name(name: str) -> str:
    """Trim a name to what the panel keeps, without splitting a UTF-8 char."""
    name = " ".join(name.split())
    raw = name.encode("utf-8")
    if len(raw) <= NAME_MAX:
        return name
    return raw[:NAME_MAX].decode("utf-8", errors="ignore").rstrip()


def door_kind(entity_id: str) -> int:
    """Door kind from the entity's domain."""
    domain = entity_id.split(".", 1)[0]
    if domain == "lock":
        return KIND_LOCK
    if domain == "cover":
        return KIND_COVER
    return KIND_CONTACT


def supports_brightness(entity_id: str, attributes: Mapping[str, Any]) -> bool:
    """True for a light.* whose colour modes include brightness.

    Anything else - a switch, or a light that is only on/off - goes in an
    on/off slot.
    """
    if not entity_id.startswith("light."):
        return False
    modes = attributes.get("supported_color_modes") or []
    return any(mode != "onoff" for mode in modes)


def assign_light_slots(
    lights: Sequence[tuple[str, str, bool]],
) -> list[tuple[str, str] | None]:
    """Place lights into the twelve slots.

    lights: (entity_id, name, dimmable), in the order the user chose them.
    Dimmable lights fill slots 0-5 first (the cards with a brightness track);
    everything else, and any dimmable overflow, fills 6-11 and keeps working
    as on/off. Order within each group is preserved.
    """
    slots: list[tuple[str, str] | None] = [None] * LIGHT_SLOTS
    dimmable = [(e, n) for e, n, d in lights if d]
    plain = [(e, n) for e, n, d in lights if not d]
    for i, item in enumerate(dimmable[:DIMMABLE_SLOTS]):
        slots[i] = item
    rest = dimmable[DIMMABLE_SLOTS:] + plain
    for i, item in enumerate(rest[: LIGHT_SLOTS - DIMMABLE_SLOTS]):
        slots[DIMMABLE_SLOTS + i] = item
    return slots


# -----------------------------------------------------------------------------
# Home Assistant -> panel
# -----------------------------------------------------------------------------


def config_payload(
    *,
    property_name: str,
    doors: Sequence[Mapping[str, Any]],
    light_slots: Sequence[tuple[str, str] | None],
    climates: Sequence[Mapping[str, Any]],
    options: Mapping[str, Any],
    has_propane: bool,
) -> dict[str, Any]:
    """The pp_config action's fields."""

    def opt(key: str) -> Any:
        return options.get(key, DEFAULTS[key])

    door_names = [""] * DOOR_SLOTS
    door_kinds = [KIND_UNUSED] * DOOR_SLOTS
    for i, door in enumerate(list(doors)[:DOOR_SLOTS]):
        door_names[i] = clip_name(door["name"])
        door_kinds[i] = door_kind(door["entity"])

    light_names = [clip_name(s[1]) if s else "" for s in light_slots]
    light_names += [""] * (LIGHT_SLOTS - len(light_names))

    climate_names = [""] * CLIMATE_SLOTS
    for i, zone in enumerate(list(climates)[:CLIMATE_SLOTS]):
        climate_names[i] = clip_name(zone["name"])

    zone_count = int(opt(CONF_ZONE_COUNT))
    if zone_count <= 0:
        zone_count = sum(1 for n in door_names if n)

    return {
        "protocol": PROTOCOL_VERSION,
        "property": clip_name(property_name.upper()),
        "door_names": door_names,
        "door_kinds": door_kinds,
        "light_names": light_names[:LIGHT_SLOTS],
        "climate_names": climate_names,
        "code_length": int(opt(CONF_CODE_LENGTH)),
        "zone_count": zone_count,
        "exit_delay_stay": int(opt(CONF_EXIT_STAY)),
        "exit_delay_away": int(opt(CONF_EXIT_AWAY)),
        "idle_return": int(opt(CONF_IDLE_RETURN)),
        "sleep_after": int(opt(CONF_SLEEP_AFTER)),
        "sleep_backlight": bool(opt(CONF_SLEEP_BACKLIGHT)),
        "stale_after": int(opt(CONF_STALE_AFTER)),
        "climate_min": int(opt(CONF_CLIMATE_MIN)),
        "climate_max": int(opt(CONF_CLIMATE_MAX)),
        "has_propane": has_propane,
        "propane_amber": int(opt(CONF_PROPANE_AMBER)),
        "propane_red": int(opt(CONF_PROPANE_RED)),
        "lux_day": int(opt(CONF_LUX_DAY)),
        "lux_night": int(opt(CONF_LUX_NIGHT)),
    }


def _num(value: Any) -> float | None:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if number != number:  # NaN
        return None
    return number


def _num_or_none(snap: Snap | None) -> float:
    if snap is None or snap.state in UNAVAILABLE:
        return NO_VALUE
    number = _num(snap.state)
    return NO_VALUE if number is None else number


def weather_as_temperature(snap: Snap | None, entity_id: str) -> Snap | None:
    """A weather entity's state is the condition ("sunny"); its temperature is
    an attribute. Hand back a snapshot whose state is that temperature, so a
    weather entity works wherever a temperature sensor does."""
    if snap is None or not entity_id.startswith("weather."):
        return snap
    if snap.state in UNAVAILABLE:
        return snap
    return Snap(str(snap.attributes.get("temperature", "")), snap.attributes, snap.last_changed)


def door_payload(slot: int, door: Snap | None, contact: Snap | None) -> dict[str, Any]:
    """pp_door. A missing entity reads as "unavailable", which the panel
    shows as UNKNOWN - never as closed."""
    state = door.state if door is not None else "unavailable"
    battery = -1
    changed = 0
    if door is not None:
        level = _num(door.attributes.get("battery_level"))
        battery = int(level) if level is not None else -1
        changed = int(door.last_changed)
    contact_state = ""
    if contact is not None:
        contact_state = contact.state
        changed = max(changed, int(contact.last_changed))
    return {
        "slot": slot,
        "state": state,
        "contact": contact_state,
        "battery": battery,
        "changed": changed,
    }


def light_payload(slot: int, light: Snap | None) -> dict[str, Any]:
    """pp_light. Brightness is a percentage; 0 when off or not dimmable."""
    state = light.state if light is not None else "unavailable"
    brightness = 0
    if light is not None and state == "on":
        raw = _num(light.attributes.get("brightness"))
        if raw is not None:
            brightness = max(1, min(100, round(raw / 255 * 100)))
    return {"slot": slot, "state": state, "brightness": brightness}


def climate_payload(slot: int, zone: Snap | None) -> dict[str, Any]:
    """pp_climate."""
    if zone is None or zone.state in UNAVAILABLE:
        return {"slot": slot, "mode": "", "action": "", "current": NO_VALUE, "target": NO_VALUE}
    attrs = zone.attributes
    current = _num(attrs.get("current_temperature"))
    target = _num(attrs.get("temperature"))
    return {
        "slot": slot,
        "mode": zone.state,
        "action": str(attrs.get("hvac_action") or ""),
        "current": NO_VALUE if current is None else current,
        "target": NO_VALUE if target is None else target,
    }


def alarm_payload(alarm: Snap | None, trigger_names: Sequence[str] = ()) -> dict[str, Any]:
    """pp_alarm. `countdown` is Alarmo's `delay` attribute while it runs."""
    if alarm is None:
        return {"state": "unavailable", "countdown": 0, "trigger": ""}
    delay = _num(alarm.attributes.get("delay"))
    return {
        "state": alarm.state,
        "countdown": int(delay) if delay and alarm.state in ("arming", "pending") else 0,
        "trigger": ", ".join(trigger_names)[:60],
    }


def propane_values(
    level: Snap | None, temp: Snap | None, full_depth: float
) -> tuple[float, str]:
    """(percent, meta line) for the propane tile.

    A level reported in % is used as it is. Anything else is taken as a depth
    and divided by the full-tank depth - the tank monitor this was built for
    reports inches.
    """
    value = _num_or_none(level)
    if value == NO_VALUE:
        return NO_VALUE, ""
    unit = str(level.attributes.get("unit_of_measurement") or "") if level else ""
    if unit == "%":
        percent = value
        meta_parts: list[str] = []
    else:
        percent = value / full_depth * 100 if full_depth > 0 else NO_VALUE
        meta_parts = [f"{value:.1f} {unit}".strip()]
    temperature = _num_or_none(temp)
    if temperature != NO_VALUE:
        meta_parts.append(f"{temperature:.1f}°")
    if percent != NO_VALUE:
        percent = max(0.0, min(100.0, percent))
    return percent, " · ".join(meta_parts)


def env_payload(
    *,
    outside: Snap | None,
    feels: Snap | None,
    lux: Snap | None,
    propane: Snap | None,
    propane_temp: Snap | None,
    propane_full: float,
) -> dict[str, Any]:
    """pp_env."""
    percent, meta = propane_values(propane, propane_temp, propane_full)
    return {
        "outside": _num_or_none(outside),
        "feels": _num_or_none(feels),
        "lux": _num_or_none(lux),
        "propane": percent,
        "propane_meta": meta,
    }


# -----------------------------------------------------------------------------
# Panel -> Home Assistant
# -----------------------------------------------------------------------------

ARM_MODES = {"away": "away", "home": "home", "night": "night"}


def door_call(command: str, entity_id: str) -> Call | None:
    """The action behind a door card's button. The panel already chose the
    command from the card's state and kind."""
    table = {
        "lock": ("lock", "lock"),
        "unlock": ("lock", "unlock"),
        "open": ("cover", "open_cover"),
        "close": ("cover", "close_cover"),
        "refresh": ("homeassistant", "update_entity"),
    }
    if command not in table:
        return None
    domain, service = table[command]
    if domain != "homeassistant" and not entity_id.startswith(f"{domain}."):
        # A command that does not fit the entity - fall back to a refresh
        # rather than asking Home Assistant for something it will reject.
        domain, service = "homeassistant", "update_entity"
    return Call(domain, service, {"entity_id": entity_id})


def arm_call(alarm_entity: str, mode: str, code: str, *, alarmo: bool) -> Call | None:
    """Arm in a mode. Alarmo's own action carries the mode in one call; any
    other alarm gets the standard alarm_arm_<mode> action."""
    if mode not in ARM_MODES:
        return None
    if alarmo:
        # Alarmo accepts the armed_* state names; the panel's previous
        # firmware called it exactly this way.
        return Call(
            "alarmo",
            "arm",
            {"entity_id": alarm_entity, "mode": f"armed_{mode}", "code": code},
        )
    data: dict[str, Any] = {"entity_id": alarm_entity}
    if code:
        data["code"] = code
    return Call("alarm_control_panel", f"alarm_arm_{mode}", data)


def arm_now_call(alarm_entity: str, mode: str, *, alarmo: bool) -> Call | None:
    """Skip the rest of an exit delay. Only Alarmo has a way to do that."""
    if not alarmo or mode not in ARM_MODES:
        return None
    return Call(
        "alarmo",
        "arm",
        {"entity_id": alarm_entity, "mode": f"armed_{mode}", "skip_delay": True},
    )


def disarm_call(alarm_entity: str, code: str) -> Call:
    data: dict[str, Any] = {"entity_id": alarm_entity}
    if code:
        data["code"] = code
    return Call("alarm_control_panel", "alarm_disarm", data)


def parse_slots(text: str, limit: int) -> list[int]:
    """'0,3,7' -> [0, 3, 7], dropping anything out of range or malformed."""
    out: list[int] = []
    for part in str(text).split(","):
        part = part.strip()
        if part.isdigit() and int(part) < limit and int(part) not in out:
            out.append(int(part))
    return out
