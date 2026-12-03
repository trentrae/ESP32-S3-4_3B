# Migration from the previous config

The repo before this one was `esphome-rental-display/` — a five-page LVGL
config against an Alarmo panel. This is what happened to every piece of it.

---

## The inventory it defined

That config was a contract: every sensor, switch, lock, light and automation in
it had to survive into the new UI or be named as dropped. Nothing was dropped.

| Old | Where it went |
|---|---|
| `living_room_light` | `light2_entity` — the Living Room card on `page_lights` |
| `front_door_lock` | `door1_entity` — the Front Door card on `page_doors` |
| `south_garage_door` (cover) | `door3_entity` — the Garage card |
| `south_garage_sensor` | folded into the Garage card's state |
| `front_door_sensor` | folded into the Front Door card's state |
| `back_door_sensor` | `door2_entity` — the Back Door card |
| `outside_temp` | the Outside tile on `page_home` |
| `alarm_panel` (Alarmo) | `packages/ha_mirror.yaml` — pushed to, no longer read |
| WiFi signal bars | the header Wi-Fi glyph, with a disconnected variant |
| `entered_code`, keypad | `page_arm_code`, checked on the panel |
| arm away/home/night/vacation/custom scripts | `begin_arm` → mode cards → `do_arm` |
| `disarm_script` | `begin_disarm` → `do_disarm` |
| open-sensors warning card | the Doors & Garage tile's attention face |

Two of the old arming modes have no home in the new design: **vacation** and
**custom bypass**. `design/screens.md` draws exactly three mode cards — Stay,
Away, Night — and `open-questions.md` does not raise the others. Flagging
rather than quietly dropping: if either is in use, `page_arm_mode` needs a
fourth card and the grid maths in `packages/ui/page_arm_mode.yaml` needs
redoing (three at 244 px, four at ~179 px).

## The slots the design added

`page_doors` draws four cards and `page_lights` draws six. The old config had
three door-ish entities and one light. The extra slots are in
`substitutions.yaml.example` (now `properties/_template.yaml`) marked `[NEW SLOT]`, pointed at plausible entity
ids that almost certainly do not exist yet:

- Deck Slider (door 4)
- Kitchen, Porch, Deck, Hallway, Loft (lights 1, 3, 4, 5, 6)
- propane level / inches / temperature
- outside apparent temperature ("Feels 80°")
- an ambient light sensor for the theme

A slot pointed at a missing entity sits on the amber "not reporting" face
forever. That is deliberate — it is the same treatment a genuinely dead sensor
gets, and it is loud. `properties/_template.yaml` explains how to shrink the
grids if the real counts are lower.

---

## What changed, and why

| Before | After | Why |
|---|---|---|
| Four equal status tiles across the top | One security hero + three rail tiles | The state read at the same visual weight as the propane level |
| `Front Door: Unknown` | Amber card, "No report since 5:58 PM", Retry button | "Unknown" alone tells you nothing and offers nothing |
| Garage tile with an icon and no state | A real state, or the amber face | An empty tile reads as a layout bug |
| `CONTROLS` and `LIGHT` buttons inside the security card | Gone — Lights is a tab, controls are on their own screens | They were unrelated to the security state they sat inside |
| Tabs: Status / Alarm / Locks / Lights / Logs | Home / Security / Doors / Lights / Activity | Names the destination rather than the subsystem |
| Logs page: "Coming Soon" | A real five-event ring buffer, written by the state machine and the door handler | A placeholder tab is worse than no tab |
| One theme | Night + day, ambient-driven | Daylight on a glossy 4.3" panel |
| Alarmo is the source of truth | The panel is; Alarmo is mirrored | The old panel stopped working when the Wi-Fi did |
| Hex values inline in every widget | Named roles, one palette | The day theme is a swap of fifty values, not a second UI |

---

## The hardware change

This is the one that needs a decision rather than a note.

The old `device.yaml` configured a **JC3248W535** — a 480 × 800 portrait QSPI
AMOLED panel with an AXS15231 touch controller. Its own layouts were written
for **800 × 480 landscape**, so the two never agreed; the display config and
the UI it was driving were for different devices.

The repo directory is `ESP32-S3-4_3B` and the design brief names the Waveshare
ESP32-S3-Touch-LCD-4.3B, so `boards/waveshare-4.3b.yaml` is written for that board.

It does not spell out a pin list. ESPHome ships a driver model for this exact
panel, so the whole display block is:

```yaml
display:
  - platform: mipi_rgb
    model: ESP32-S3-TOUCH-LCD-4.3
```

and the RGB data pins, sync pins, porch timings and the CH422G lines for panel
reset and panel enable all come from that model. This matters more than it
looks: the 4.3 wants `hsync_front_porch: 210`, `pulse_width: 30`,
`back_porch: 30` and an inverted pixel clock, where the 5" and 7" boards that
look identical want 8/4/8 and a normal clock. A hand-copied pin list from a
forum post for "the Waveshare 800×480 board" is very likely to be the wrong
one, and the failure mode is a rolling or torn image rather than a clean error.

Only the I2C bus and the touch interrupt are set as substitutions, at the top of the board file.

If the panel you have really is the JC3248W535, the old `device.yaml` is in git
history at commit `1c28397` — but note that the whole design is laid out for
800 × 480 landscape and will not fit a 480 × 800 portrait panel without redoing
every screen.

---

## Something worth knowing about the old config

`layouts/pages/alarm_control.yaml` is not valid YAML. It opens with a `font:`
mapping at the top level and then continues with a bare widget list, which no
parser will accept — and `layouts/main.yaml` passed `color:` and `font:` as
keys *under* `lvgl:`, where they do not belong; both are top-level ESPHome
components.

So the previous config could not have compiled as committed. Worth knowing if
you were planning to diff behaviour against it: there is no working build on
the other side of this change to compare against.

---

## Later: one codebase, several houses and boards

After the redesign shipped on the 4.3B, the repo was split so the same panel
could run at other properties and on the 7B:

| Was | Now |
|---|---|
| `elk-ridge.yaml` (everything) | `elk-ridge.yaml` (three includes) + `packages/core.yaml` |
| `substitutions.yaml` | `properties/elk-ridge.yaml` - same values, minus the board pins |
| `packages/hardware.yaml` | `boards/waveshare-4.3b.yaml`, plus the backlight scripts from `sleep.yaml` / `theme_switch.yaml` |
| font ids `f_body_15`, `mdi_20`, ... | role names `f_body`, `mdi_row`, ...; sizes are `${fs_*}` from the board |
| `switch.toggle` / `switch.turn_off` on lights 7-12 | `homeassistant.toggle` / `homeassistant.turn_off`, so those slots take a `light.*` too |
| fixed slot counts | spare slots point at `none.unused` and are hidden |

The old `substitutions.yaml` is no longer read and can be deleted once
`properties/elk-ridge.yaml` is confirmed. The 7B's previous config lives in
the `esphome-rental-display` repo, `waveshare7b/`; `properties/emeraldtide.yaml`
was built from it.

---

## Later still: configured from Home Assistant (2.2)

The property files from 2.1 are gone. Each panel now runs the same prebuilt
firmware, and the Property Panel integration supplies everything a property
file used to:

| 2.1 property file | 2.2 |
|---|---|
| `door1_entity`, `door1_contact`, `door1_name`, `door1_kind` | Integration → Doors. Kind is read from the entity's domain. |
| `light1_entity` ... `light12_entity` | Integration → Lights. Dimmable lights go to the brightness cards automatically. |
| `climate1_entity` ... | Integration → Climate. |
| `alarm_panel`, `code_length`, `zone_count`, `exit_delay_*` | Integration → Property and alarm. |
| `outside_temp`, `propane_*`, `ambient_lux`, `presence_entity` | Integration → Sensors. |
| `idle_return_home`, `sleep_*`, `door*_stale_after`, `climate_*_temp`, `theme_*` | Integration → Behaviour. Staleness is one window for all doors now. |
| `all_locks` | Derived: every lock-type door. |
| `none.unused` | Leave the slot out. |

To move a panel across: flash it (or OTA a self-built `elk-ridge.yaml`
build), add the integration, and copy the values from your old
`properties/<house>.yaml` into the forms. The old files are gitignored and no
longer read.
