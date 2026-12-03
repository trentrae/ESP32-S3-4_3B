# Panel ↔ Home Assistant protocol

How the panel firmware and the Property Panel integration
(`custom_components/property_panel/`) talk. Both live in this repo and are
released together; this file is the contract between them.

**Protocol version: 1.** Bump it on any change below that is not purely
additive, in both `PROTOCOL` in `components/property_panel/panel.h` and
`PROTOCOL_VERSION` in `custom_components/property_panel/const.py`.

---

## Why it is shaped like this

One firmware runs at every property. Nothing about a house - not a name, not
an entity id, not how many doors - is compiled in. The integration owns the
mapping from a house's entities to the panel's slots; the panel owns
everything about how those slots look and behave.

- **Home Assistant → panel: device actions.** The firmware declares API
  actions; Home Assistant exposes each as `esphome.<node>_<action>`, and the
  integration calls them. `<node>` is the device's node name with `-` turned
  into `_` (the panel reports it in `hello`).
- **Panel → Home Assistant: one event.** Every tap that should change
  something fires `esphome.property_panel`. Home Assistant adds `device_id`.
  Events are not gated by the ESPHome "Allow the device to perform Home
  Assistant actions" option, so nothing has to be switched on.
- **The integration forwards raw states.** `"locked"`, `"armed_away"`,
  `"heat_cool"` arrive at the panel as Home Assistant wrote them. Turning a
  raw state into a card face is the panel's job (`panel.h`), so the UI rules
  in `CLAUDE.md` still hold and the integration stays a relay.

---

## Slots

| Kind | Slots | Notes |
|---|---|---|
| door | 0-3 | 2 × 2 grid. Kind 0 lock, 1 contact, 2 cover, -1 unused. |
| light | 0-11 | 0-5 draw a brightness track, 6-11 a toggle only. The integration puts lights that support brightness in 0-5 first. |
| climate | 0-2 | Hidden when unused; no zones hides the CLIMATE tab. |

An unused slot has an empty name. It is hidden and left out of every count.

---

## Actions (Home Assistant → panel)

All fields are required; ESPHome actions have no optional fields.
Floats use **-1000** for "no value".

### `pp_config` - layout, names, settings

Saved to flash. The panel draws the last configuration it received at boot,
before Home Assistant connects.

| Field | Type | |
|---|---|---|
| `protocol` | int | Must equal the panel's; a mismatch is logged and ignored. |
| `property` | string | Header, uppercased by the integration. |
| `door_names` | string[4] | `""` = unused slot. |
| `door_kinds` | int[4] | 0 lock, 1 contact, 2 cover, -1 unused. |
| `light_names` | string[12] | |
| `climate_names` | string[3] | |
| `code_length` | int | Keypad submits after this many digits. 4-8. |
| `zone_count` | int | What the Home sub-line counts. |
| `exit_delay_stay` | int | Seconds. Display label only; Alarmo owns the delay. |
| `exit_delay_away` | int | |
| `idle_return` | int | Seconds before a tab page returns to Home. |
| `sleep_after` | int | Seconds; 0 never sleeps. |
| `sleep_backlight` | bool | Turn the backlight off while asleep. |
| `stale_after` | int | Seconds without Home Assistant before doors read UNKNOWN. |
| `climate_min`, `climate_max` | int | Setpoint clamp. |
| `has_propane` | bool | Show the propane tile. |
| `propane_amber`, `propane_red` | int | Percent bands. |
| `lux_day`, `lux_night` | int | Theme thresholds. Ignored if no lux is sent. |

Names longer than 23 bytes are truncated by the panel.

### `pp_door`

| Field | Type | |
|---|---|---|
| `slot` | int | 0-3 |
| `state` | string | Raw state of the door's entity. |
| `contact` | string | Raw state of its contact sensor, or `""` if none. |
| `battery` | int | Percent, or -1. |
| `changed` | int | Unix time of the entity's last state change. |

### `pp_light`

`slot` int · `state` string (`on` / `off` / `unavailable`) · `brightness` int
(0-100; 0 for on/off lights).

### `pp_climate`

`slot` int · `mode` string (hvac mode) · `action` string (hvac_action, or
`""`) · `current` float · `target` float.

### `pp_alarm`

`state` string (raw alarm_control_panel state) · `countdown` int (seconds
of the running exit/entry delay - Alarmo's `delay` attribute - else 0) · `trigger` string (what tripped it,
for the alarm screen; `""` if unknown).

### `pp_env`

`outside` float · `feels` float · `lux` float · `propane` float (percent) ·
`propane_meta` string (the small line under the propane value, already
formatted, e.g. `"8.2 in · 54°"`).

### `pp_wake`

No fields. Presence near the panel; wakes it from sleep.

---

## Event (panel → Home Assistant)

`esphome.property_panel`. Every value is a string; `device_id` is added by
Home Assistant. The integration ignores events from devices it does not
manage.

| `action` | Other fields | The integration does |
|---|---|---|
| `hello` | `node`, `protocol`, `board`, `version` | Sends `pp_config`, then every slot. |
| `door` | `slot`, `command` (`lock` `unlock` `open` `close` `refresh`) | The matching lock / cover / `homeassistant.update_entity` call. |
| `lock_all` | | `lock.lock` on every lock-kind door. |
| `light_toggle` | `slot` | `homeassistant.toggle` |
| `light_level` | `slot`, `value` (percent) | `light.turn_on` with `brightness_pct` |
| `lights_off` | `slots` (comma-separated) | `homeassistant.turn_off` on those slots |
| `climate_target` | `slot`, `value` | `climate.set_temperature` |
| `climate_mode` | `slot`, `value` (hvac mode) | `climate.set_hvac_mode` |
| `arm` | `mode` (`away` `home` `night`), `code` | `alarmo.arm` if the alarm entity is Alarmo's, else `alarm_control_panel.alarm_arm_*` |
| `disarm` | `code` | `alarm_control_panel.alarm_disarm` |
| `arm_now` | `mode` | `alarmo.arm` with `skip_delay` (Alarmo only) |

The panel sends `hello` a few seconds after the API connects and then every
15 s until a `pp_config` arrives, so a Home Assistant restart or a late
integration load never leaves the panel blank.

**The code travels in event data**, as it did in the service-call data before
this protocol. Anything subscribed to Home Assistant's event bus can see it.
The panel stores no code.
