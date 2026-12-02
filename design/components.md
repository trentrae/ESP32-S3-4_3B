# Components

Eleven pieces make up every screen. Build each one once, style it once, and reuse it — in LVGL terms, a `style_definitions:` entry plus a widget shape, not a copy-paste per screen.

Colour names below are the semantic names from `tokens.json`. Never write a hex into a widget.

---

## 1. Card

The base surface. `card` fill, 1 px `hairline` border, radius per `tokens.geometry.radius`.

Day theme adds a single 1 px shadow at 5 % of `text_primary`. Night theme has none — the card is already lighter than its ground.

Four tint variants, used by everything that has a state:

| Variant | Background | Border | When |
|---|---|---|---|
| plain | `card` | `hairline` | normal |
| attention | `amber_tint_bg` | `amber_tint_border` | something needs a human |
| critical | `red_tint_bg` | `red_tint_border` | open while armed, jammed, alarm |
| offline | `ground` +2 | 1 px **dashed** `border_strong` | stale, last value shown greyed |

A card never tints for a value crossing a threshold — see the tile below.

---

## 2. Status tile

A card with a label row and a value. Used for the three rail tiles on `page_home`.

```
┌──────────────────────────────────┐
│ [glyph] LABEL          meta-right│   ← label row: 15px glyph, label role, right meta
│ 78.4°F                           │   ← value_lg, plus a row-sized unit
│ ▓▓▓▓▓░░░░░░░░░░░░                │   ← optional 6px track
└──────────────────────────────────┘
```

**Threshold vs attention.** These are different and the difference matters:

- *threshold* — a number crossed a configured line. The **value** takes the state colour; the card stays plain. Propane at 35 % is this.
- *attention* — something needs a person. The **whole card** tints. The doors tile with a stale sensor is this.

If everything tints, nothing reads as urgent.

---

## 3. State chip

Pill, `label` role at weight 700, tracking 0.1em, 4 px vertical / 10 px horizontal padding.

Background is the state colour at 12–18 % alpha; text is the state colour at full strength (day theme uses `amber_text` rather than `amber` for the text, since `amber` alone fails contrast on a pale fill).

Vocabulary: `LOCKED` `UNLOCKED` `CLOSED` `OPEN` `UNKNOWN` `JAMMED` `OFFLINE`.

---

## 4. Buttons

Four kinds. All at least 44 px tall; primary actions 64–76 px.

| Kind | Fill | Border | Text | Used for |
|---|---|---|---|---|
| primary | `primary_action` | none | `ember_on` | ARM SYSTEM, Arm now, active filter chip |
| secondary | `card` (night: a raised grey) | 1 px `border_strong` | `text_primary` | Unlock, Open, Lock all, Cancel |
| destructive | `alarm` | none | `red_on` | Lock a slider that is open while armed |
| quiet | transparent | 1 px `hairline` | `text_muted` | Clear, backspace, inactive filter chips |

A fifth shape appears once: the amber outlined `Retry` on an unknown door — `card` fill, amber border, amber text. Treat it as a secondary button with the state colour applied, not a new kind.

Pressed state for all: fill moves to `card_pressed`, border to `border_strong`. LVGL gives you this for free with a pressed style; do not animate it.

---

## 5. Tab bar

See `screens.md`. One widget, five children, an active index. The only thing that changes between pages is which child carries the active style.

Build it as a single reusable object and place it on the four tab pages, rather than as an LVGL `tabview` — a `tabview` puts its own bar at the container edge and claims the swipe area, and the three task pages need to omit the bar entirely.

---

## 6. Toggle pill

46 × 26, radius 13, knob 20 px with a 3 px inset.

On: `ember` track, knob in `ember_on` (night) or white (day), knob right.
Off: neutral track (`track`), white or grey knob, knob left.

The pill itself is only 46 px wide, which is under the touch minimum in one axis — so **the whole light card is the tap target** and the pill is decoration that reflects state. Do not put a separate hit area on the pill.

---

## 7. Slider / progress track

Two uses, same shape, different behaviour:

- **Progress** — 6 px, radius 3, `track` background, fill at the value. Read-only. Propane.
- **Brightness** — 10 px, radius 5, same colours, draggable. Lights.

Neither has a visible knob. The 10 px height plus the 124 px card gives enough of a target; if testing says otherwise, grow the track before adding a knob.

---

## 8. Keypad

3 × 4 grid of 140 × 89 keys, 12 px gaps. Digits at `value_md`. See `screens.md` for the layout and the no-Enter rule.

Keys are plain cards with a pressed style. `Clear` and backspace are quiet buttons in the same footprint.

---

## 9. Code dots

Six 22 px circles, 13 px apart. Filled `ember` for an entered digit, 2 px `border_strong` ring for an empty one.

On a wrong code: clear all six, shake the row once (±6 px, ~300 ms), then leave them empty. No colour change — the attempts line underneath carries the message.

---

## 10. Log row

48 px, radius 10, `card` fill with a 1 px `hairline` (day) or no border (night).

Timestamp in `meta` at a fixed 68 px so the dots line up into a column. Then an 8 px category dot, the event at `body`, the source right-aligned in `body` 12 `text_muted`.

A fault row takes the attention tint across its whole background.

---

## 11. Mode card

244 × 296, radius 18. Badge, name, description, delay pill — see `screens.md`.

The selected/primary variant carries a 2 px `ember` border and the ember tint background, with its padding reduced by 1 px so the inner box does not shift.

---

## Icons

Every glyph in the mockups is a 24 × 24 stroke icon: 1.75–1.9 px stroke, round caps, round joins, no fill, `currentColor`. Rendered at 15 px (inline), 18–21 px (rows), 25 px (tabs), 27 px (mode badges).

There are no emoji anywhere and there should never be.

Options for the device, in order of preference:

1. Render the same stroke set as an LVGL image font or symbol font, so `currentColor` behaviour survives.
2. Use the built-in LVGL symbols where one matches exactly, and draw the rest.

The set needed: house, shield, shield-check, padlock closed, padlock open, door, garage, bulb, list, thermometer, propane tank, wifi, gear, clock, warning triangle, chevron-right, backspace, moon, exit-arrow, house-with-person.

---

## What is shared between themes

Everything except the eleven colour roles. Same geometry, same ten font objects, same icons, same copy. One theme variable drives the palette; nothing is laid out twice.
