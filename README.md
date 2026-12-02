# Elk Ridge panel

An ESPHome/LVGL security panel for the Waveshare ESP32-S3-Touch-LCD-4.3B,
800 × 480. Seven pages, two themes, and an alarm state machine that runs on the
ESP32 rather than in Home Assistant.

```
esphome run elk-ridge.yaml
```

Open `mockups/index.html` first. The mockups are the layout source of truth —
every number in `packages/ui/` came off them, and if the build and a mockup
disagree, the mockup is right.

---

## What it looks like

Warm near-black ground (or warm off-white by day), IBM Plex Sans with IBM Plex
Mono for numerics, one ember accent, and green/amber/red reserved strictly for
state.

Security gets a 456 px hero card with the state word at 50 px; three live tiles
sit beside it. Five tabs named for destinations — Home, Security, Doors,
Lights, Activity — at 160 × 88 px each. Arming is a three-step task that hides
the tab bar so there is exactly one way out. Nothing tappable is under 44 px,
and no offline sensor is allowed to say only "Unknown".

| Screen | Page id | Tab bar |
|---|---|---|
| Home | `page_home` | yes |
| Doors & Locks | `page_doors` | yes |
| Lights | `page_lights` | yes |
| Activity | `page_activity` | yes |
| Choose a mode | `page_arm_mode` | no |
| Keypad | `page_arm_code` | no |
| Exit delay / entry delay / alarm | `page_countdown` | no, and no header |

Seven pages for eight screens: the exit delay, the entry delay and the alarm
are one layout in three colour sets, which is how `design/screens.md`
specifies them.

---

## The idea behind it

The screen this replaced gave four look-alike tiles and a half-empty card equal
weight, so the thing you walk up to check — whether the house is armed — read
no louder than the propane level.

Everything here follows from fixing that. One state hero at 50 px in a state
colour. Three live tiles beside it. Tabs named for destinations rather than
subsystems. Arming as a real task. And no sensor that reports nothing is
allowed to just say "Unknown" — it says what is missing and offers the next
move.

If a decision comes up that this repo does not cover, that is the principle to
decide it by.

---

## Layout

```
elk-ridge.yaml              board, network, packages, boot
substitutions.yaml.example  every entity id and every tunable number
secrets.yaml.example        wifi, api/ota encryption key, alarm code
include/panel.h             the runtime palette + formatting helpers
packages/
  hardware.yaml             display, touch, PSRAM, I/O expander
  theme.yaml                the night palette as color:, eleven fonts, icons
  sensors.yaml              doors, lights, propane, temperature, staleness
  alarm.yaml                the state machine, timers, bypass, code, lockout
  ui.yaml                   the lvgl: component - theme defaults and pages
  ui/                       one file per screen, plus the repeated cards
  ui_scripts.yaml           navigation, and everything binding state to the UI
  theme_switch.yaml         day / night
  ha_mirror.yaml            optional one-way push to Home Assistant
design/                     tokens.json, screens.md, flows.md, components.md
mockups/                    sixteen standalone screens - open index.html
docs/DIVERGENCES.md         where the build departs from the design, and why
docs/MIGRATION.md           what changed from the previous config
tools/check-palette.py      keeps the two copies of the palette in step
```

---

## First time

```bash
cp secrets.yaml.example secrets.yaml
cp substitutions.yaml.example substitutions.yaml
```

Fill in both. `substitutions.yaml` carries the entity ids and every tunable
number — timers, staleness windows, the propane threshold, the day/night lux
thresholds. Nothing in `packages/` should need editing to change a number.

Generate the API key with:

```bash
python -c "import secrets, base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
```

Then:

```bash
python3.11 -m venv venv
. venv/bin/activate          # Windows: .\venv\Scripts\Activate.ps1
pip install esphome
esphome run elk-ridge.yaml   # USB the first time, OTA after
```

Built and verified on **ESPHome 2026.9.0**: `esphome config` passes with no
warnings and the firmware compiles — RAM 36.7 %, flash 17.4 % of 8 MB, before
the LVGL draw buffers, which live in PSRAM. It needs a version with the
`mipi_rgb` display platform and the `ESP32-S3-TOUCH-LCD-4.3` model, and
`homeassistant.action` — 2025.x or newer.

**Nothing here has been flashed to hardware.** The layout numbers come off the
mockups and the arithmetic closes, but no pixel has been seen on a panel.

The first compile downloads IBM Plex Sans, IBM Plex Mono and the Material
Design Icons webfont, so it needs a working internet connection. They are
cached afterwards.

On Windows, keep the checkout near the drive root. The ESP-IDF build runs into
`CMAKE_OBJECT_PATH_MAX` (250 characters) from a deeply nested directory.

---

## Where the logic lives

On the ESP32. The panel owns the alarm state machine — arming modes, exit and
entry delays, code checking, lockout, bypass. Home Assistant may mirror the
state and it may issue commands, but **the panel works with the network down**,
which is why the code is checked here and not in Alarmo.

`packages/ha_mirror.yaml` pushes the panel's state to an Alarmo entity so that
everything built on top of it — automations, notifications, the mobile app —
keeps working. It is a one-way push; the panel never reads that entity back, so
the two cannot disagree about who is in charge. Delete the `mirror:` line from
`elk-ridge.yaml` if you do not want it. The panel also publishes a plain
`Panel alarm state` text sensor, which is the better thing to automate against
if you are starting fresh.

---

## Two rules worth knowing before you edit

**Never write a hex value into a widget.** Every colour goes through a named
role — a `c_*` id from `packages/theme.yaml` at build time, or
`panel::col(ROLE)` from `include/panel.h` at runtime. This is not tidiness; it
is the only thing that makes the day theme a swap of fifty values instead of a
second UI.

**The UI is dumb.** No widget decides anything for itself. The refresh scripts
in `packages/ui_scripts.yaml` read the alarm state and the sensor globals and
push text and colour out. One lambda maps `(state, kind)` to a tint variant, a
chip string, a sub-line and a button label — not a branch per widget.

Those refresh scripts drive LVGL directly rather than emitting dozens of
`lvgl.widget.update` actions. Four door cards and six light cards are the same
card four and six times over, so they are written as one loop.

---

## Before you commit

```bash
esphome config elk-ridge.yaml    # schema, ids, substitutions - no compile
python tools/check-palette.py    # the palette agrees in all three places
```

The second one guards the duplication the design forces: the night palette
exists both as `color:` ids in `packages/theme.yaml` and in the tables in
`include/panel.h`. Drift there shows up as a widget that changes colour the
first time anything touches it.

---

## Reading the design

`design/tokens.json` is machine-readable and carries every number and colour
for both themes. `design/screens.md` gives per-screen layout, states and copy;
`design/flows.md` the navigation graph and the alarm state machine;
`design/components.md` the eleven reusable pieces.

Before assuming a number is real, read `design/open-questions.md` — twelve
places where the design had to guess, including how many door sensors there
are, the propane threshold and the delay timings.
