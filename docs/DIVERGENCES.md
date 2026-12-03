# Divergences from the design package

Every place the build departs from `design/` and `mockups/`, and why. The list
is short on purpose — where a mockup and this build disagree about a number
that is not listed here, the mockup is right and the build is a bug.

---

## Deliberate, with a reason

### 1. An eleventh font object

`design/tokens.json` allows ten and says adding one to match a mockup is the
wrong trade. There is one.

`type.snap_table` maps the 19 px header clock to the `meta` role, which is IBM
Plex Mono at 13 px. `screens.md` puts the date beside it at the `body` role,
which is 15 px. Applied literally, the clock renders *smaller* than the date —
the opposite of the hierarchy the same file asks for, and plainly not what the
mockups show.

`f_clock` is IBM Plex Mono 500 at 19 px with fifteen glyphs
(`0123456789:APM` and a space). It costs almost nothing in flash and it is the
only added face.

**To comply strictly instead:** point `hdr_time` at `f_meta` in
`packages/ui/chrome.yaml` and delete `f_clock` from `packages/theme.yaml`.

### 2. Material Design Icons instead of a custom stroke set

`design/components.md` asks for the mockups' own 24 × 24 stroke icons — 1.75–1.9
px stroke, round caps and joins, `currentColor` — rendered as an LVGL image or
symbol font, with the built-in LVGL symbols as second choice.

This build uses MDI's `-outline` variants at four sizes (15, 20, 25, 27). They
are already a font, so `currentColor` behaviour survives and every glyph takes
its widget's colour. They read as stroke icons but they are not the *same*
stroke icons: weights and corner radii differ slightly from the mockups.

Converting the mockups' SVGs to an LVGL font is the upgrade, and nothing else
has to change when it happens — every glyph goes through one of the four
`mdi_*` font ids.

### 3. Rail tile padding is 9, not 13

`screens.md` gives the rail tiles 13 px vertical padding. At the role font
sizes the design mandates (13 px labels rather than the mockups' 11, 15 px body
rather than 12), the propane tile's three rows do not fit in the resulting
68 px of content height.

Vertical padding is 9, giving 76 px of content for 72 px of rows. Horizontal
padding stays at 15. The alternative was shrinking the 34 px value, which is
the one thing on that tile meant to be read from across the room.

### 4. Fixed-width countdown buttons on the entry and alarm screens

`screens.md` specifies `page_entry_delay` with "a single full-width button".
This build shows the same 230 px button the exit screen uses, centred.

No mockup exists for either screen (`open-questions.md` #10), so there is
nothing to measure against; matching the exit screen it is a variant of seemed
better than inventing a width. Worth drawing properly before it ships —
the alarm screen is the one nobody sees until it matters.

### 5. The 5 px state-hero halo is a shadow, not a ring

The mockup draws it as `box-shadow: 0 0 0 5px` at 16 % alpha. LVGL will not
render a shadow at `shadow_width: 0`, so it is `shadow_width: 1` with
`shadow_spread: 5` — a 5 px ring with one pixel of blur on its edge rather than
a hard edge. Invisible at arm's length; noted so nobody goes looking.

---

## Forced by the hardware

### 6. No backlight dimming on the 4.3B

`tokens.json` sets `backlight_percent` to 35 at night and 100 by day, and
`theme_switching.backlight_follows_theme` is true.

The stock 4.3B drives its backlight from the panel enable line on the CH422G
expander, which is on/off. So on that board the day and night themes differ by
**palette alone**: `backlight_follow` only logs, and `backlight_max` (the
alarm's "wake to full") just turns the line on.

The 7B has a real PWM channel on its CH32V003 expander, and
`boards/waveshare-7b.yaml` honours both levels. To get the same on a 4.3B,
wire a PWM dimmer to a spare GPIO, uncomment the LEDC block at the bottom of
`boards/waveshare-4.3b.yaml`, and copy the four backlight scripts from the 7B
board file.

### 7. Staleness is link-based, not heartbeat-based

`design/flows.md` wants every sensor to carry a last-report timestamp and go
`unknown` past its window — 15 minutes for a battery sensor, 2 for a wired one.

Home Assistant pushes to ESPHome on change only. "No message for fifteen
minutes" cannot distinguish a quiet door from a dead one, so a naive timer
would paint every untouched door amber overnight.

What this build can tell is when the *link* is down. A door goes `unknown` when
Home Assistant reports it `unavailable` or `unknown`, when it has never
reported, or when the API has been disconnected for longer than that door's
`stale_after` window. The window is honoured; what it measures is different.

For true per-sensor staleness, expose a `last_seen` timestamp per sensor in
Home Assistant and feed it in as a numeric sensor — the state machine already
treats `unknown` as faulted for bypass, so nothing downstream changes.

---

### 8. The 7" build is scaled, not designed

The mockups and `tokens.json` are drawn for 800 × 480. The 7B is 1024 × 600,
and nobody drew it.

`tools/scale_ui.py` generates its screens from `packages/ui/`: horizontal
geometry × 1.28, vertical × 1.25, padding, radii and anything square × 1.25,
borders unchanged. The type scale goes up by the same 1.25 in
`boards/waveshare-7b.yaml` - fifteen `fs_*` sizes, still eleven font objects.

So on the 7B every number is the token value × 1.25 or 1.28, rounded, not a
token value. That is the second place the build departs from the
`tokens.json`-wins rule, alongside #1. The 2.4 % difference between the two
axes is below what the eye picks up, and the alternative - a second hand-laid
layout - would drift from the first within a month.

**If the 7B needs a real layout** (more cards per row rather than bigger
ones), that is a design question, not a scaling one: draw it, then give
`scale_ui.py` a per-file override rather than editing the generated copy.

### 9. Unused slots disappear

The mockups draw four doors, a fixed light grid, three climate zones and a
propane tile. Houses have other numbers (`open-questions.md` #1, #2). A slot
the Property Panel integration leaves empty is hidden: flex containers close
up, door cards move into the first grid cells, a house with no zones loses
the CLIMATE tab, and with no propane sensor the other two Home tiles grow into
its space. It happens again whenever a new configuration arrives.

None of those reduced layouts is drawn. A two-door Doors page leaves the
bottom row empty rather than growing the cards, which is the conservative
reading - the cards keep the size the mockups gave them.

## Not yet built

- **Settings.** The header gear cycles the theme override (Auto → Always day →
  Always night) because that is the one setting people reach for. Everything
  else `open-questions.md` #11 lists — backlight, timers, Wi-Fi status,
  firmware version — has no screen.
- **Activity filters.** The four chips on `page_activity` set the active chip
  and store the filter, but the log is not filtered by it yet. Five events fit
  on screen and the ring buffer holds five, so there is nothing to filter until
  the buffer grows.
- **Sleep / wake.** `open-questions.md` #9. Idle returns to Home after 60 s at
  tab level and that is all; there is no dim or sleep state.
- **Zone count.** The Home sub-line counts `${zone_count}`, which defaults to
  12 and is a number in a file, not a count of anything real
  (`open-questions.md` #4).
