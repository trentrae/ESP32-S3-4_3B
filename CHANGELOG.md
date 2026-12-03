# Changelog

## 2.2.1 — The 7" on real hardware

First install of the prebuilt firmware on a 7B, which found three faults.

- **The installer never asked for Wi-Fi on the 7".** Its USB-C goes to a
  CH343 USB-to-serial chip on UART0, but ESPHome puts an S3's logger - and
  Improv with it - on the chip's own USB. `boards/waveshare-7b.yaml` now sets
  `logger: hardware_uart: UART0`. The installer page says which port to use.
- **Touch did not work on the 7".** The GT911 answered on I2C until ESPHome
  pulsed its reset line through the CH32V003 expander, then never again, so
  setup failed with "Calibration error". The touchscreen no longer has a
  `reset_pin`; the expander starts the line high and the chip is ready from
  power-up. The I2C bus is back at ESPHome's default speed, as the previous
  7B config ran.
- **Every panel's setup hotspot had the same name.** `net_provisioned.yaml`
  set the SSID to plain `property-panel`. It now leaves it to ESPHome, which
  adds the MAC suffix (`property-panel-a1b2c3`), as the docs already said.

## 2.2.0 — Configured from Home Assistant

- **One firmware for every property.** Nothing about a house is compiled in
  any more. The new **Property Panel** integration
  (`custom_components/property_panel/`, installable from HACS) picks the
  alarm, doors, lights, thermostats and sensors with Home Assistant's entity
  pickers and pushes them to the panel; Configure changes them live.
- **Prebuilt firmware and a web installer.** `property-panel-4.3b.yaml` and
  `property-panel-7b.yaml` ship with no Wi-Fi or key: Wi-Fi comes from the
  installer (Improv) or a setup hotspot, and Home Assistant provisions the
  encryption key when the panel is added. `.github/workflows/firmware.yml`
  builds both and publishes `installer/` to GitHub Pages.
- **Device Builder adoption.** Prebuilt panels can be adopted, so firmware
  updates go over Wi-Fi from Home Assistant.
- The panel talks to Home Assistant through device actions in and one
  `esphome.property_panel` event out (`docs/PROTOCOL.md`). Events need no
  "allow actions" switch. The panel stores its last configuration in flash.
- `panel.h` moved to `components/property_panel/` as an external component.
- Removed: `properties/`, every per-house substitution, all `homeassistant`
  platform sensors in the firmware.

## 2.1.0 — Several houses, two boards

- **7" support.** `boards/waveshare-7b.yaml` runs the panel on the Waveshare
  ESP32-S3-Touch-LCD-7B at 1024 × 600, with PWM backlight dimming to the
  tokens' day and night levels. Its screens are generated from `packages/ui/`
  by `tools/scale_ui.py` (`docs/DIVERGENCES.md` #8).
- **One file per house.** `properties/<house>.yaml` holds identity, entities
  and tunables; `properties/_template.yaml` documents every key. A device file
  is property + board + `packages/core.yaml`. `elk-ridge.yaml` and
  `emeraldtide.yaml` are the first two.
- **Unused slots.** Any door, light or climate slot, or the propane tile,
  pointed at `none.unused` is hidden and left out of every count
  (`docs/DIVERGENCES.md` #9).
- On/off light slots accept a `light.*` as well as a `switch.*`.
- Font ids are role names (`f_body`, `mdi_row`); sizes come from the board.
- The fallback hotspot is named after `device_name`.

## 2.0.0 — Elk Ridge redesign

Rebuilt against the Elk Ridge UI design package. The previous five-page config
is replaced entirely; `docs/MIGRATION.md` accounts for every entity it defined.

### Screens

- Eight screens on seven pages, laid out to the mockups at 800 × 480:
  Home, Doors & Locks, Lights, Activity, Choose a mode, Keypad, and one
  countdown page serving the exit delay, the entry delay and the alarm.
- Security is a 456 px hero card with the state word at 50 px in a state
  colour, three live tiles beside it.
- Five tabs named for destinations — Home, Security, Doors, Lights, Activity —
  at 160 × 88. The header and tab bar are built once on LVGL's `top_layer`.
- Arming is a three-step task that hides the tab bar, so there is exactly one
  way out of it.
- Activity is a real five-event log written by the state machine and the door
  handler, not a "Coming Soon" placeholder.

### Behaviour

- **The alarm state machine now runs on the panel.** Arming modes, exit and
  entry delays, code checking, lockout and bypass are all local; the keypad
  keeps working with the network down. Alarmo is pushed to, never read from.
- Automatic bypass of faulted zones on arming, named on the countdown screen
  and in the Home sub-line while armed.
- A stale or unavailable sensor is `unknown`, counts as faulted when arming,
  and shows what is missing plus a Retry button — never the bare word
  "Unknown".
- Lockout after three failed codes, with the remaining time on the keypad and
  Cancel left live.
- Idle returns to Home after 60 s, but never at task level.

### Looks

- Night and day themes from one palette, swapped at runtime by an ambient light
  sensor with two thresholds and a debounce. A manual override persists.
- IBM Plex Sans and IBM Plex Mono, eleven font objects with narrowed glyph
  sets. Material Design Icons outline variants at four sizes.
- Every colour goes through a named role. No hex values in widgets.

### Hardware

- Retargeted to the Waveshare ESP32-S3-Touch-LCD-4.3B, using ESPHome's
  `mipi_rgb` driver model for the board rather than a hand-written pin list, so
  the RGB pins, sync pins, porch timings and CH422G lines come from the model.
  The previous config described a 480 × 800 portrait JC3248W535 while its own
  layouts were 800 × 480 landscape.
- OTA now reuses the API encryption key instead of a separate password, and the
  web server's plaintext `/update` endpoint is disabled.

### Verified

`esphome config` passes clean on ESPHome 2026.9.0, and the firmware compiles:
RAM 36.7 % (125 KB of 341 KB) and flash 17.4 % (1.41 MB of 8 MB), before the
LVGL draw buffers, which live in PSRAM.

Nothing has been flashed to hardware. The layout numbers come off the mockups
and the arithmetic closes, but no pixel has been seen on a panel.

### Known gaps

`docs/DIVERGENCES.md` has the full list. The short version: no backlight
dimming on the stock board, staleness is link-based rather than per-sensor, the
settings screen is one gear that cycles the theme, and the activity filter
chips do not filter yet.

---

## 1.0.0 — Rental property display

Five pages (Status, Alarm, Locks, Lights, Logs) against an Alarmo panel, with
a keypad popup and Material Design Icons. Retained in git history at `1c28397`.
