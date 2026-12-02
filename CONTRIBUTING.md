# Contributing

## Before you change anything visual

Open `mockups/index.html`. The mockups are the layout source of truth — if your
change and a mockup disagree about a number, the mockup is right.

If your change is a deliberate departure, add it to `docs/DIVERGENCES.md` with
the reason and the one-line way back. An undocumented departure is a bug that
looks like a decision.

## The rules that matter

They are in `CLAUDE.md`, and they are short: no hex values in widgets, eleven
font objects, nothing tappable under 44 px, no `tabview`, and the UI stays
dumb.

## Checking your work

```bash
python tools/scale_ui.py         # regenerate the 1024 x 600 screens
esphome config elk-ridge.yaml    # 4.3B: schema, ids, substitutions - no compile
esphome config emeraldtide.yaml  # 7B
python tools/check-palette.py    # the palette agrees in all three places
```

`esphome config` catches structural mistakes in seconds. `check-palette.py`
guards the one piece of duplication the design forces: the night palette exists
both as ESPHome `color:` ids in `packages/theme.yaml` (build time) and in the
tables in `include/panel.h` (runtime). If those drift, a widget changes colour
the first time anything touches it, which is miserable to find by eye.

Neither will catch a widget that is 12 px off. For that, put the mockup and the
panel side by side.

If you add a widget, check all four places: the page file in `packages/ui/`,
the refresh script that owns its state, `apply_theme` in
`packages/theme_switch.yaml` if its colour is static, and the 44 px minimum if
it is tappable.

## Adding an entity

Everything about a house lives in `properties/<house>.yaml`; everything about
a board in `boards/`. If a change needs a number edited inside `packages/`,
that number probably belongs in one of those instead.

The slot counts - four doors, twelve lights, three climate zones - are fixed
because the mockups are. Fewer is free: point the spare slots at
`none.unused`. More means a new card in the page file, a new slot in the
globals and loops that own it, and a re-run of `tools/scale_ui.py`.

## Commits

Say what changed and why. If it touches a screen, name the screen and the
design file it follows.
