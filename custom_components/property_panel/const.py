"""Constants for the Property Panel integration."""

from __future__ import annotations

DOMAIN = "property_panel"

# docs/PROTOCOL.md. Must equal PROTOCOL in components/property_panel/panel.h.
PROTOCOL_VERSION = 1

# The ESPHome project the panel firmware declares (packages/core.yaml).
# Home Assistant turns "trentrae.property_panel" into manufacturer/model.
PROJECT_MANUFACTURER = "trentrae"
PROJECT_MODEL = "property_panel"

# The one event the panel fires; Home Assistant adds device_id.
PANEL_EVENT = "esphome.property_panel"

# Slot counts - fixed by the screens.
DOOR_SLOTS = 4
LIGHT_SLOTS = 12
DIMMABLE_SLOTS = 6  # light slots 0-5 draw a brightness track
CLIMATE_SLOTS = 3

# Name length the panel keeps (23 bytes + NUL).
NAME_MAX = 23

# Floats sent as "no value" (docs/PROTOCOL.md).
NO_VALUE = -1000.0

# --- config entry -------------------------------------------------------------
CONF_DEVICE_ID = "device_id"
CONF_NODE = "node"  # learned from the panel's hello

# --- options --------------------------------------------------------------------
CONF_PROPERTY = "property_name"

CONF_ALARM = "alarm_entity"
CONF_CODE_LENGTH = "code_length"
CONF_ZONE_COUNT = "zone_count"
CONF_EXIT_STAY = "exit_delay_stay"
CONF_EXIT_AWAY = "exit_delay_away"

CONF_DOORS = "doors"  # list[{entity, contact, name}]
CONF_LIGHTS = "lights"  # list[{entity, name}]
CONF_CLIMATES = "climates"  # list[{entity, name}]

CONF_OUTSIDE = "outside_temp"
CONF_FEELS = "feels_like"
CONF_PROPANE = "propane_level"
CONF_PROPANE_TEMP = "propane_temp"
CONF_PROPANE_FULL = "propane_full"
CONF_LUX = "ambient_lux"
CONF_PRESENCE = "presence"

CONF_IDLE_RETURN = "idle_return"
CONF_SLEEP_AFTER = "sleep_after"
CONF_SLEEP_BACKLIGHT = "sleep_backlight"
CONF_STALE_AFTER = "stale_after"
CONF_CLIMATE_MIN = "climate_min"
CONF_CLIMATE_MAX = "climate_max"
CONF_PROPANE_AMBER = "propane_amber"
CONF_PROPANE_RED = "propane_red"
CONF_LUX_DAY = "lux_day"
CONF_LUX_NIGHT = "lux_night"

# Defaults - the values the per-house substitutions used to carry.
DEFAULTS: dict[str, object] = {
    CONF_CODE_LENGTH: 6,
    CONF_ZONE_COUNT: 0,  # 0 = count the doors on the panel
    CONF_EXIT_STAY: 30,
    CONF_EXIT_AWAY: 60,
    CONF_PROPANE_FULL: 12.5,
    CONF_IDLE_RETURN: 60,
    CONF_SLEEP_AFTER: 180,
    CONF_SLEEP_BACKLIGHT: True,
    CONF_STALE_AFTER: 900,
    CONF_CLIMATE_MIN: 55,
    CONF_CLIMATE_MAX: 85,
    CONF_PROPANE_AMBER: 30,
    CONF_PROPANE_RED: 15,
    CONF_LUX_DAY: 80,
    CONF_LUX_NIGHT: 40,
}

# Door kinds - panel.h KIND_*.
KIND_LOCK = 0
KIND_CONTACT = 1
KIND_COVER = 2
KIND_UNUSED = -1
