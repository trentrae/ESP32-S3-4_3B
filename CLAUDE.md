# Elk Ridge panel — working notes

ESPHome/LVGL security panel. Waveshare ESP32-S3-Touch-LCD-4.3B, 800 × 480,
capacitive touch. Built to `design/`, which came from a UI design package; the
build brief that package shipped with is now this file.

**Look at `mockups/index.html` before changing anything visual.** Five minutes
there saves an hour of reading.

---

## Build and check

```bash
esphome config elk-ridge.yaml    # validate without compiling
esphome run elk-ridge.yaml       # USB first time, OTA after
```

Needs ESPHome 2024.12+ (`homeassistant.action`), the `lvgl` component, and the
`rpi_dpi_rgb` display platform. The first compile downloads IBM Plex and the
MDI webfont.

`substitutions.yaml` and `secrets.yaml` are gitignored; copy the `.example`
files.

---

## Where things are

| Path | What it is |
|---|---|
| `design/tokens.json` | Every number and colour, both themes. Machine-readable source of truth. |
| `design/screens.md` | Per-screen layout, regions, states, copy. |
| `design/flows.md` | Navigation graph and the alarm state machine. |
| `design/components.md` | The eleven reusable pieces every screen is built from. |
| `design/open-questions.md` | Where the design guessed. Read before assuming a number is real. |
| `docs/DIVERGENCES.md` | Where this build departs from the design, and why. |
| `docs/MIGRATION.md` | What changed from the previous config, and the entity inventory. |
| `mockups/night/`, `mockups/day/` | The sixteen screens. Open in any browser. |
| `packages/ui/` | One file per screen. Coordinates here came off the mockups. |
| `include/panel.h` | Runtime palette, state vocabulary, formatting helpers. |

---

## Rules

**The mockups are the layout source of truth.** Where a mockup and a markdown
file disagree, the mockup wins — open it and measure. Where `tokens.json` and a
mockup disagree on a *number*, `tokens.json` wins, because the mockups use a
few in-between values meant to snap to the scale (`type.snap_table`). The one
place this build breaks that rule is documented in `docs/DIVERGENCES.md` #1;
don't add a second without adding an entry.

**Never write a hex value into a widget or a lambda.** Build-time colours come
from a `c_*` id in `packages/theme.yaml`. Runtime colours come from
`panel::col(ROLE)` in `include/panel.h`. Both palettes live in `panel.h`; only
the night one exists as ESPHome `color:` ids, because that is all a widget
definition needs. Keep the two in step, and change `design/tokens.json` first.

**Eleven font objects, no more.** The mockups use more sizes than that;
`type.snap_table` says which role each one collapses to. The eleventh already
exists and is justified in `docs/DIVERGENCES.md`; a twelfth needs a better
reason than "the mockup says 18".

**Nothing tappable under 44 px.** Primary actions are 64–76 px. The light cards
are the tap target, not the toggle pill inside them — the pill is 46 × 26 and
exists to show state.

**Do not use LVGL's `tabview`.** It puts its own bar at a container edge,
claims the swipe region, and cannot be omitted — and three pages need it
omitted. The header and tab bar live on `top_layer` and are shown or hidden by
the nav scripts.

**The UI is dumb.** No widget decides anything. `packages/ui_scripts.yaml`
reads state and pushes text and colour out; one lambda maps `(state, kind)` to
a whole door card. If you find yourself adding a branch inside a widget, the
decision belongs in a refresh script or in `panel.h`.

**Ask rather than invent.** `design/open-questions.md` lists twelve places the
design guessed — how many door sensors, the propane threshold, the delay
timings. If the config answers one, use that answer. If nothing does, flag it;
don't quietly pick a number and build on it.

---

## Things that will bite

- **Adding a widget means four places.** Define it in `packages/ui/`, give it a
  colour in whichever refresh script owns its state, add it to `apply_theme` in
  `packages/theme_switch.yaml` if its colour is static, and check it is not
  under 44 px if it is tappable.
- **`apply_theme` repaints static widgets only.** Anything whose colour depends
  on state is repainted by its own `refresh_*` script, which `apply_theme`
  calls at the end. A new state-coloured widget that only appears in
  `apply_theme` will be right at boot and wrong after the first state change.
- **Guard redraws.** Repainting a full 800 × 480 page on every sensor tick will
  show, especially during the exit countdown.
- **Page coordinates are absolute and they sum.** Body is y=52 h=340 on tab
  pages, y=52 h=428 on task pages. Padding 14/16 on tab pages, 18 on task
  pages. If a card looks 12 px off, check the sum before moving it.

---

## The one idea behind the design

The screen this replaced gave four look-alike tiles and a half-empty card equal
weight, so the thing you walk up to check — whether the house is armed — read
no louder than the propane level.

Everything follows from fixing that. One state hero at 50 px in a state colour.
Three live tiles beside it. Tabs named for destinations rather than subsystems.
Arming as a real task that hides the tab bar so there is one way out. And no
sensor that reports nothing is allowed to just say "Unknown" — it says what is
missing and offers the next move.

If a decision comes up that this repo does not cover, that is the principle to
decide it by.
