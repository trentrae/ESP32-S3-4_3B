# Property Panel

A wall-mounted security panel for rental properties: ESPHome and LVGL on
Waveshare ESP32-S3 touch displays, configured entirely from Home Assistant.

**One firmware for every property.** Nothing about a house is compiled in.
You flash the same binary everywhere, and the **Property Panel** integration
(installed from HACS) tells each panel which alarm, doors, lights,
thermostats and sensors it has. Change a light in Home Assistant and the panel
updates; nothing is reflashed.

| Board | Resolution |
|---|---|
| Waveshare ESP32-S3-Touch-LCD-4.3B | 800 × 480 |
| Waveshare ESP32-S3-Touch-LCD-7B | 1024 × 600 |

Open `mockups/index.html` to see the screens. The mockups are the layout
source of truth: every number in `packages/ui/` came off them.

---

## Installing at a property

Needs Home Assistant 2026.1 or newer with HACS, and the panel on the same
network.

1. **Flash the panel.** Open the installer page
   (`https://trentrae.github.io/ESP32-S3-4_3B/`) in Chrome or Edge, plug the
   panel in over USB, choose 4.3" or 7", and click Install. On the 7", use
   the USB-C port marked UART; the other one is not seen by the browser.
2. **Wi-Fi.** The installer asks straight after flashing. If you skip that,
   the panel opens a `property-panel-…` hotspot; join it from a phone and pick
   the network there.
3. **Add it to Home Assistant.** It appears under Settings → Devices &
   services as a discovered ESPHome device. Add it. Home Assistant generates
   the panel's encryption key and sets it. This has to happen within 15
   minutes of the panel powering on; after that, power-cycle it and add it
   again.
4. **Install the integration.** HACS → ⋮ → Custom repositories → this repo's
   URL, category *Integration* → install **Property Panel** → restart Home
   Assistant.
5. **Set it up.** Settings → Devices & services → Add integration → Property
   Panel. Pick the panel, then work through the forms: the property name and
   alarm, up to 4 doors, up to 12 lights, up to 3 thermostats, then the
   sensors. Each form uses Home Assistant's own entity pickers.

To change anything later, click **Configure** on the integration, edit a
section and choose **Save**. The panel redraws straight away.

**What the integration works out for you.** It reads a door's type (lock,
contact or garage cover) from the entity. It puts lights that dim on the cards
with a brightness slider, and switches and on/off lights on the toggle cards.
It uses Alarmo's own arm action, including Arm now, when the alarm entity
belongs to Alarmo, and the standard alarm actions otherwise.

**Slots you don't fill are hidden, not shown as faults.** Light and climate
cards close up, door cards move into the first grid positions, a house with
no thermostats loses the Climate tab, and with no propane sensor the other two
Home tiles grow into its space. A configured entity that stops reporting
still goes amber: that is a fault, not an absence.

**Updating firmware.** In the ESPHome Device Builder add-on the panel shows
as *discovered*; click **Adopt**. That gives you a short config that pulls
this repo, and from then on **Install → Wirelessly** updates it. Keep the
firmware and the integration on the same release. The panel ignores a
configuration from a mismatched protocol, and Home Assistant shows a repair
issue saying which side is behind.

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
property-panel-4.3b.yaml    prebuilt firmware - what the installer flashes and Adopt pulls
property-panel-7b.yaml
elk-ridge.yaml              a panel built from this checkout with secrets.yaml
emeraldtide.yaml            (Wi-Fi and key from secrets; still configured from HA)
boards/
  waveshare-4.3b.yaml       800 x 480: display, touch, PSRAM, backlight, font sizes
  waveshare-7b.yaml         1024 x 600: the same contract
components/property_panel/  panel.h - palette, state vocabulary, helpers, Config
custom_components/property_panel/
                            the Home Assistant integration (HACS)
packages/
  core.yaml                 boot, project id, the package list
  link.yaml                 the Home Assistant link: actions in, events out
  net_provisioned.yaml      prebuilt: Improv Wi-Fi, key provisioned by HA
  net_secrets.yaml          own build: Wi-Fi and key from secrets.yaml
  theme.yaml                the night palette as color:, eleven fonts, icons
  sensors.yaml              door state, staleness, the activity log
  alarm.yaml                Alarmo state, keypad, countdown
  lights.yaml, climate.yaml slot state and the debounced setpoint
  ui.yaml                   the lvgl: component - theme defaults and pages
  ui/                       one file per screen, plus the repeated cards (800 x 480)
  ui_1024x600.yaml, ui_1024x600/
                            GENERATED from ui.yaml + ui/ - do not edit
  ui_scripts.yaml           navigation, and everything binding state to the UI
  theme_switch.yaml         day / night
installer/                  the ESP Web Tools page (published by CI)
design/                     tokens.json, screens.md, flows.md, components.md
mockups/                    sixteen standalone screens - open index.html
docs/PROTOCOL.md            the panel <-> integration contract
docs/DIVERGENCES.md         where the build departs from the design, and why
docs/MIGRATION.md           what changed from the previous configs
tests/                      integration tests (pytest-homeassistant-custom-component)
tools/scale_ui.py           regenerates the 1024 x 600 screens
tools/check-palette.py      keeps the two copies of the palette in step
```

---

## Building it yourself

The prebuilt firmware is built by `.github/workflows/firmware.yml` and needs
no local tooling. To build from a checkout instead:

```bash
cp secrets.yaml.example secrets.yaml      # Wi-Fi, fallback password, API key
python -m venv venv
. venv/bin/activate                        # Windows: .\venv\Scripts\Activate.ps1
pip install esphome==2026.9.0
esphome run elk-ridge.yaml                 # USB the first time, OTA after
```

`elk-ridge.yaml` and `emeraldtide.yaml` are examples of that: a board, the
core, and `packages/net_secrets.yaml`. They are configured from Home Assistant
like any other panel. Copy one to add another self-built panel.

Generate an API key with:

```bash
python -c "import secrets, base64; print(base64.b64encode(secrets.token_bytes(32)).decode())"
```

Built on **ESPHome 2026.9.0**. It needs `mipi_rgb`, the
`waveshare_io_ch32v003` component for the 7B, and runtime key provisioning
for the prebuilt build. On Windows, compile from PowerShell, not Git Bash:
ESP-IDF refuses an MSYS shell and `esphome compile` then reports success
without producing a binary. Keep the checkout near the drive root too, because
ESP-IDF hits `CMAKE_OBJECT_PATH_MAX` in deep paths.

The first compile downloads IBM Plex Sans, IBM Plex Mono and the Material
Design Icons webfont.

## Adding a board

Copy the nearest `boards/*.yaml`. A board provides the chip and display
config, `lvgl_buffer_size`, the fifteen `fs_*` font sizes and four backlight
scripts (`backlight_on`, `backlight_off`, `backlight_follow`,
`backlight_max`), and it includes the build of the screens for its
resolution. A new resolution means a new target in `tools/scale_ui.py`, plus
a `property-panel-<board>.yaml` and a matrix entry in the firmware workflow.

---

## Where the logic lives

**Alarmo owns the alarm.** The panel is a keypad and a display. It forwards
the typed code and shows whatever state Alarmo reports. No code is stored on
the panel.

**The integration owns the mapping**: which entity is door 1, which lights go
on which cards, and which Home Assistant action a tap means.

**The panel owns how things look.** Raw states such as `unlocked`,
`armed_away` and `heat_cool` arrive exactly as Home Assistant wrote them, and
`panel.h` and the refresh scripts decide what card face that is. See
`docs/PROTOCOL.md`.

The panel keeps the last configuration it was sent in flash. A reboot with
Home Assistant down still draws the right cards with the right names, marked
as not reporting.

---

## Two rules worth knowing before you edit

**Never write a hex value into a widget.** Every colour goes through a named
role — a `c_*` id from `packages/theme.yaml` at build time, or
`panel::col(ROLE)` from `components/property_panel/panel.h` at runtime. This is not tidiness; it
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
esphome config elk-ridge.yaml    # 4.3B - schema and ids, no compile
esphome config emeraldtide.yaml  # 7B
python tools/check-palette.py    # the palette agrees in all three places
pytest tests                     # the integration
```

`python tools/scale_ui.py --check` exits non-zero if the 1024 × 600 copy is
behind its source.

The second one guards the duplication the design forces: the night palette
exists both as `color:` ids in `packages/theme.yaml` and in the tables in
`components/property_panel/panel.h`. Drift there shows up as a widget that changes colour the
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
