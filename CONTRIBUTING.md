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
tables in `components/property_panel/panel.h` (runtime). If those drift, a widget changes colour
the first time anything touches it, which is miserable to find by eye.

Neither will catch a widget that is 12 px off. For that, put the mockup and the
panel side by side.

If you add a widget, check all four places: the page file in `packages/ui/`,
the refresh script that owns its state, `apply_theme` in
`packages/theme_switch.yaml` if its colour is static, and the 44 px minimum if
it is tappable.

## Adding an entity

Entities are chosen in Home Assistant, in the Property Panel integration -
there is nothing to add in YAML for a new house. If a property needs a value
the panel does not have yet, it goes in four places: a field in
`panel::Config` (`components/property_panel/panel.h`), a variable on
`pp_config` (`packages/link.yaml`), the payload in
`custom_components/property_panel/mapping.py`, and a form field in
`config_flow.py` - and a line in `docs/PROTOCOL.md`.

The slot counts - four doors, twelve lights, three climate zones - are fixed
because the mockups are. Fewer is free: the integration leaves them empty and
the panel hides them. More means a new card in the page file, a new slot in
the globals, loops and `Config`, the integration's limits, and a re-run of
`tools/scale_ui.py`.

## Commits

Say what changed and why. If it touches a screen, name the screen and the
design file it follows.
