# Screens

Eight screens. Four carry the tab bar; three are steps in the arming task and deliberately do not; one is reference only and never ships.

Every number below is device pixels at 800 × 480 and matches the mockups exactly. Where this file and a mockup disagree, the mockup is right — open `mockups/index.html` and measure.

Shared page ids used throughout: `page_home`, `page_doors`, `page_lights`, `page_activity`, `page_arm_mode`, `page_arm_code`, `page_exit_delay`. Two more are specified here but not yet drawn: `page_entry_delay`, `page_triggered`.

---

## Shared chrome

### Header — 52 px, every screen

| Region | Content | Role |
|---|---|---|
| Left | 8 px dot + `ELK RIDGE` | dot = `secure` when the ESP is healthy and all sensors have reported inside their stale window, `unknown` otherwise. Text `label`, tracking 0.18em, `text_secondary`. |
| Centre | Time, then date | Time `mono` 19/500 `text_primary`. Date `body` 12 `text_muted`. |
| Right | Wi-Fi glyph, settings button | Both `text_muted`. Wi-Fi reflects link state and should show a disconnected variant, not vanish. Settings is a 34 px button, `aria-label` equivalent required. |

Bottom edge: 1 px `hairline`. Background `chrome`.

The header is identical on all eight screens. Build it once and reuse it.

### Tab bar — 88 px, tab screens only

Five tabs at 160 px each, flush, no padding between. Background `chrome`, 1 px `hairline` on top.

| Tab | Label | Page | Icon |
|---|---|---|---|
| 1 | `HOME` | `page_home` | house outline |
| 2 | `SECURITY` | `page_arm_mode` | shield outline |
| 3 | `DOORS` | `page_doors` | padlock, shackle closed |
| 4 | `LIGHTS` | `page_lights` | bulb |
| 5 | `ACTIVITY` | `page_activity` | list with leading dots |

Active tab: 3 px `ember` bar along the top edge, background `ember_tab_bg`, icon and label `ember`.
Inactive: 3 px transparent top bar (so nothing shifts), icon and label `text_muted`.

Icons are 25 px, 1.9 px stroke, round caps and joins, `currentColor`. Labels are `label` role, tracking 0.08em.

The tab bar is **absent** on `page_arm_mode`, `page_arm_code` and `page_exit_delay`. That absence is the signal that the user is inside a task, and it is why each of those screens carries an explicit Cancel.

---

## page_home

The screen the panel sits on. Everything here is designed to be read from across the room without touching anything.

Body: 340 px, padding 14 / 16. Two columns: hero 456 px, rail 296 px, 16 px gap.

### Hero card — 456 × 312, radius 18

Top to bottom:

1. `SECURITY SYSTEM` — `label`, tracking 0.16em, `text_muted`.
2. State row, 10 px below: a 14 px dot with a 5 px halo at 16 % alpha, then the state word at `display` size. Dot and word both take the state colour.
3. Sub-line, 10 px below: `body`, `text_secondary`. One sentence, written for the state — see the table.
4. Flexible gap.
5. Last-event row: 1 px `hairline` above, 11 px padding, 15 px clock glyph + `body` 13 in `text_muted`. Format `<event> · <h:mm AM/PM>`.
6. Primary action, 10 px below: full width, 76 px, radius 14, `ember` fill with `ember_on` text, 26 px shield glyph + `title` label at tracking 0.07em.

State table — this is the whole visual language of the panel:

| State | Word | Colour | Sub-line | Primary action |
|---|---|---|---|---|
| `disarmed` | DISARMED | `secure` | All 12 zones clear. Ready to arm. | ARM SYSTEM → `page_arm_mode` |
| `armed_stay` | ARMED STAY | `armed` | Perimeter armed. Motion off. | DISARM → `page_arm_code` |
| `armed_away` | ARMED AWAY | `armed` | Everything armed. | DISARM → `page_arm_code` |
| `armed_night` | ARMED NIGHT | `armed` | Perimeter and downstairs motion. | DISARM → `page_arm_code` |
| `arming` | ARMING | `armed` | Exit delay running. | the panel is on `page_exit_delay`, not here |
| `pending` | ENTRY DELAY | `alarm` | Enter your code. | the panel is on `page_entry_delay` |
| `triggered` | ALARM | `alarm` | Deck Slider opened at 2:14 AM. | the panel is on `page_triggered` |

When a zone is open and the system is disarmed, the sub-line says what is open instead of "All 12 zones clear" — e.g. "11 of 12 clear. Deck Slider is open."

### Rail — 296 px wide, three tiles, 12 px gaps, ~104 px each

**Outside temperature.** Thermometer glyph + `OUTSIDE` label + right-aligned "Feels NN°" in `body` 12. Value below at `value_lg` with a `row`-sized unit suffix. Colour stays `text_primary` — temperature has no alarm state.

**Propane.** Tank glyph + `PROPANE` label + right-aligned `4.3 in · 84.2°` in `meta`. Value at `value_lg`, then "order at NN%" in `body` 12 `text_muted`, then a 6 px track with a fill at the percentage. Value and fill take `unknown` below the reorder threshold and `text_primary` / `ember` above it. This is a **threshold** state: the value tints, the card does not.

**Doors & garage.** Tappable, whole tile is the target, navigates to `page_doors`. Three faces:

- all secure — plain card, `DOORS & GARAGE` label, "All secure" in `row` `secure`, chevron
- something needs attention — the whole card tints (`amber_tint_bg` / `amber_tint_border`), 40 px rounded badge with a warning glyph, "N not reporting" or "N unlocked" in `row`
- something open while armed — same shape in the red tint set

---

## page_doors

Body: 340 px, padding 14 / 16.

Header row, 40 px: title "Doors & Locks" at `title`, then a summary in `body` 13 `text_muted` ("3 secure · 1 unknown"), then a `Lock all` secondary button, 40 px.

Below: a 2 × 2 grid of door cards, 16 px column gap, 12 px row gap, each 376 × 124, radius 15.

Card anatomy:

1. Row: 20 px glyph in the state colour, name at `row`, state chip pushed right.
2. Sub-line 5 px below at `body` 13 — the *reason*, not a repeat of the chip.
3. Flexible gap.
4. Action button, right-aligned, 44 px tall, 22 px horizontal padding.

| Door state | Card | Chip | Sub-line example | Action |
|---|---|---|---|---|
| locked / closed | plain card | `secure` chip on a 16 % tint | "Locked at 6:04 PM · battery 82%" | `Unlock` / `Open`, secondary |
| unlocked / open | red tint set | `alarm` chip | "Open 3h 20m · blocks Away arming" | `Lock`, filled `red` |
| unknown / stale | amber tint set | `unknown` chip | "No report since 5:58 PM · sensor offline" | `Retry`, outlined amber |
| jammed | red tint set | `alarm` chip reading `JAMMED` | "Motor stalled at 6:04 PM" | `Retry`, filled `red` |

The chip is `label` weight 700, tracking 0.1em, 4 / 10 px padding, pill radius.

**Never render the word "Unknown" alone.** The chip may say UNKNOWN, but the sub-line must say what is missing and the button must offer the next move.

---

## page_lights

Body: 340 px, padding 14 / 16. Header row 40 px: "Lights", an "N on" summary, an `All off` secondary button.

Below: a 3 × 2 grid, 15 px column gap, 12 px row gap, each 246 × 124, radius 15. Each card is one control — the whole card is the tap target, and it is a real button.

1. Row: 18 px bulb glyph, name at `row` 15, toggle pill pushed right (46 × 26, knob 20 px, 3 px inset).
2. Flexible gap.
3. Brightness at `value_md`, or the word `Off`.
4. A 10 px track with a fill at the brightness.

On: `ember_tint_bg` card, `ember_tint_border`, `ember` glyph and toggle fill, knob in `ember_on` (night) or white (day), track `EFDCC5` / `33291D` with an `ember` fill.
Off: plain card, `text_disabled` glyph and value, neutral toggle, empty track.

Dragging the track is the brightness control; tapping the pill toggles. Both need to work — the card is 124 px tall precisely so the track is comfortably reachable without hitting the toggle.

---

## page_activity

Body: 340 px, padding 14 / 16. Header row 40 px: "Activity", then four filter chips — `All`, `Security`, `Doors`, `Lights` — each 40 px tall, 16 px padding, radius 10. Active chip is `ember` filled; the rest are outlined.

Below: five rows, 48 px each, 5 px gaps, radius 10.

Row anatomy: timestamp in `meta` fixed at 68 px wide, an 8 px dot, the event at `body` 15, the source right-aligned in `body` 12 `text_muted`.

Dot colour by category: `secure` for a resolved door or lock event, `unknown` for a fault, `armed` for arm/disarm by a person, `automation` for anything a schedule or automation did, `informational` for sensor readings crossing a line.

A row about a fault takes the amber tint set for its whole background, so a problem in the log is visible while scrolling past.

Five rows fit. The list scrolls; the header row does not.

---

## page_arm_mode

No tab bar. Body is the full 428 px below the header, padding 18.

Header row 40 px: "Choose a mode" at `title`, `Cancel` secondary button on the right → `page_home`.

Three cards in a row, 16 px gaps, each 244 × 296, radius 18. Each card is a link to `page_arm_code`.

1. 52 px rounded badge, radius 15, tinted background, 27 px glyph.
2. Mode name at `headline`, 14 px below.
3. Description at `body` 14, line-height 1.45, 8 px below. Two or three lines. Say what is armed and what is not.
4. Flexible gap.
5. A pill at the bottom left stating the exit delay, `meta` in a neutral pill.

| Mode | Badge | Description | Pill |
|---|---|---|---|
| Stay | `secure` tint | Doors and windows armed. Motion sensors stay off so you can move around. | Exit delay 30 s |
| Away | `ember` tint, **2 px `ember` border on the card** and the ember tint background | Everything armed — motion, doors, windows and the garage. | Exit delay 60 s |
| Night | `automation` tint | Perimeter plus downstairs motion. Upstairs is left unarmed. | Arms instantly |

Away is the visually primary option because it is the common one. The border is 2 px, so its padding drops to 17 px to keep the inner box identical.

Bottom row, 24 px: a 7 px `unknown` dot and one line of `body` 13 naming anything that will need bypassing. Hide the row entirely when there is nothing to say — do not render an empty reassurance.

---

## page_arm_code

No tab bar. Same 428 px body, padding 18. Two columns: context 300 px, keypad 444 px, 20 px gap.

### Context column

1. `ARMING` or `DISARMING` at `label`, `text_muted`.
2. The mode name at `headline` 32 in `ember`, 6 px below.
3. One sentence at `body` 14: "Enter your 6-digit code. The system arms as soon as the last digit lands."
4. Six code dots, 22 px, 13 px apart, 26 px below. Filled dots are `ember`; empty are a 2 px `border_strong` ring.
5. Flexible gap.
6. A padlock glyph + "N attempts left before lockout" at `body` 13 `text_muted`, 14 px above the button.
7. `Cancel`, full width, 64 px, secondary → back to `page_arm_mode` (arming) or `page_home` (disarming).

### Keypad

3 × 4 grid, 12 px gaps, each key 140 × 89. Radius 14, 1 px `hairline` border, `card` fill, digits at `value_md` 30.

Row 4 is `Clear` (ghost, `body` 16), `0`, and backspace (ghost, 28 px glyph).

There is **no Enter key**. The code commits on the sixth digit. A wrong code clears the dots, shakes them once, decrements the attempt counter and re-renders line 6.

Pressed state: `card_pressed` fill with `border_strong`. The mockup shows key 5 pressed.

After the configured number of failures the keypad locks out: keys go to `text_disabled`, the context column shows the remaining lockout time at `value_lg`, and Cancel stays live.

---

## page_exit_delay

No tab bar, no header either — the whole 800 × 480 is one message. Background `exit_ground`.

Centred column, 20 px gaps:

1. `ARMING AWAY` at `label` 12, tracking 0.22em, `ember`.
2. A 156 px circle, 7 px `ember` border, with the seconds remaining at `value_xl` centred. On the day theme the circle is filled white so the number stays legible. A 1 s pulse animates an expanding ring at 26–32 % alpha out to 18 px, then fades.
3. "Leave now" at `headline` 32, then one line at `body` 16 stating the mode and the remaining seconds, plus any bypassed zone.
4. Two buttons, 230 × 66, 16 px apart: `Cancel` secondary → `page_home` (cancels the arming), and `Arm now` filled `ember` with a shield glyph → skips the remainder of the delay.

`page_entry_delay` is the same layout in the red set: `alarm` ring, "Enter your code", and a single full-width button to `page_arm_code`.

`page_triggered` is the same layout again, red, with the triggering zone named, no countdown, and one button: `Disarm` → `page_arm_code`.

---

## tokens (reference only)

`mockups/*/tokens.html` are 1680 × 640 reference sheets, not panel screens. They carry the palette, the tile states, the control styles and the theme-switching rules. They never ship to the device.
