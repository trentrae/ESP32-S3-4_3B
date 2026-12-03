# Elk Ridge panel

An ESPHome/LVGL security panel for Waveshare ESP32-S3 touch displays. Seven
pages, two themes, and an alarm state machine that runs on the ESP32 rather
than in Home Assistant.

One codebase, any number of houses, two boards:

| Board | Resolution | Device file |
|---|---|---|
| Waveshare ESP32-S3-Touch-LCD-4.3B | 800 × 480 | `elk-ridge.yaml` |
| Waveshare ESP32-S3-Touch-LCD-7B | 1024 × 600 | `emeraldtide.yaml` |

```
esphome run elk-ridge.yaml
esphome run emeraldtide.yaml
```

A device file is three lines: a **property** (which house, which entities),
a **board** (which hardware), and the shared **core**. See
[Adding a property](#adding-a-property).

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
elk-ridge.yaml              a device: property + board + core
emeraldtide.yaml            another device
properties/
  _template.yaml            every entity id and tunable number - copy per house
  <house>.yaml              gitignored: one per house
boards/
  waveshare-4.3b.yaml       800 x 480: display, touch, PSRAM, backlight, font sizes
  waveshare-7b.yaml         1024 x 600: the same contract
secrets.yaml.example        wifi, api/ota encryption key
include/panel.h             the runtime palette + formatting helpers
packages/
  core.yaml                 network, api, ota, boot, and the package list
  theme.yaml                the night palette as color:, eleven fonts, icons
  sensors.yaml              doors, lights, propane, temperature, staleness
  alarm.yaml                the state machine, timers, bypass, code, lockout
  ui.yaml                   the lvgl: component - theme defaults and pages
  ui/                       one file per screen, plus the repeated cards (800 x 480)
  ui_1024x600.yaml, ui_1024x600/
                            GENERATED from ui.yaml + ui/ - do not edit
  ui_scripts.yaml           navigation, and everything binding state to the UI
  theme_switch.yaml         day / night
  ha_mirror.yaml            optional one-way push to Home Assistant
design/                     tokens.json, screens.md, flows.md, components.md
mockups/                    sixteen standalone screens - open index.html
docs/DIVERGENCES.md         where the build departs from the design, and why
docs/MIGRATION.md           what changed from the previous config
tools/check-palette.py      keeps the two copies of the palette in step
tools/scale_ui.py           regenerates the 1024 x 600 screens
```

---

## First time

```bash
cp secrets.yaml.example secrets.yaml
cp properties/_template.yaml properties/<house>.yaml
```

Fill in both. The property file carries the entity ids and every tunable
number — timers, staleness windows, the propane threshold, the day/night lux
thresholds. Nothing in `packages/` should need editing to change a number.
One `secrets.yaml` serves every device in the repo.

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

---

## Adding a property

1. `cp properties/_template.yaml properties/<house>.yaml` and fill it in.
   Every slot you do not have - a fourth door, lights 9-12, a second climate
   zone, a propane tank - is pointed at `none.unused`.
2. `cp elk-ridge.yaml <house>.yaml` and change the two paths: your property
   file, and `boards/waveshare-4.3b.yaml` or `boards/waveshare-7b.yaml`.
3. `esphome run <house>.yaml`.

**Unused slots are hidden, not shown as faults.** Lights and climate zones
close up; door cards move into the first grid positions; a house with no
climate zones loses the CLIMATE tab; a house with no tank loses the propane
tile and the other two Home tiles grow to fill the rail. A slot pointed at a
real entity that never reports still goes amber — that is a fault, not an
absence.

The on/off light slots (7-12) take a `switch.*` or a `light.*` you do not
need to dim; the dimmable slots (1-6) take `light.*` only.

`properties/*.yaml` is gitignored because this repository is public and a
property file is a map of a house's locks. Keep your copies somewhere backed
up, or make the repo private and drop the ignore rule.

## Adding a board

Copy the nearest `boards/*.yaml`. A board provides the chip and display
config, `lvgl_buffer_size`, the fifteen `fs_*` font sizes, and four backlight
scripts - `backlight_on`, `backlight_off`, `backlight_follow`,
`backlight_max` - and includes the build of the screens for its resolution.
A new resolution means a new target in `tools/scale_ui.py`.

Built on **ESPHome 2026.9.0**. It needs the `mipi_rgb` display platform,
the `waveshare_io_ch32v003` component for the 7B, and `homeassistant.action`.

The 4.3B build runs on hardware. The 7B build reuses the pins and timings
of a 7B config that ran on the same board, but the scaled layout and the new
display platform have not been seen on a panel yet.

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
`packages/core.yaml` if you do not want it. The panel also publishes a plain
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
python tools/scale_ui.py         # after any edit under packages/ui/
esphome config elk-ridge.yaml    # schema, ids, substitutions - no compile
esphome config emeraldtide.yaml  # the other board
python tools/check-palette.py    # the palette agrees in all three places
```

`python tools/scale_ui.py --check` exits non-zero if the 1024 × 600 copy is
behind its source.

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
