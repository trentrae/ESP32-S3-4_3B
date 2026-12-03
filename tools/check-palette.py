#!/usr/bin/env python3
"""Check that the palette agrees in all three places it is written down.

    design/tokens.json     the source of truth
    packages/theme.yaml    the night palette as ESPHome color: ids (build time)
    components/property_panel/panel.h        both palettes as uint32 tables (runtime)

The duplication is forced: a widget definition needs a literal colour at build
time, and a colour chosen at runtime needs to know which theme is live. What is
not forced is letting them drift - a build-time value that disagrees with the
runtime one shows up as a widget that changes colour the first time anything
touches it, which is a miserable thing to debug by eye.

    python tools/check-palette.py

Exits non-zero on any mismatch.
"""
import json
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main() -> int:
    tokens = json.load(open(f"{ROOT}/design/tokens.json", encoding="utf-8"))
    yaml_txt = open(f"{ROOT}/packages/theme.yaml", encoding="utf-8").read()
    hdr = open(f"{ROOT}/components/property_panel/panel.h", encoding="utf-8").read()

    build = dict(re.findall(r'id:\s*c_([a-z_0-9]+),\s*hex:\s*"([0-9A-Fa-f]{6})"', yaml_txt))

    def table(name):
        m = re.search(rf"static const uint32_t {name}\[ROLE_COUNT\] = \{{(.*?)\n\}};", hdr, re.S)
        if not m:
            raise SystemExit(f"could not find the {name} table in components/property_panel/panel.h")
        return {r.lower(): v.upper()
                for r, v in re.findall(r"/\*\s*([A-Z_]+)\s*\*/\s*0x([0-9A-Fa-f]{6})", m.group(1))}

    night, day = table("NIGHT"), table("DAY")
    problems = []

    for theme, runtime in (("night", night), ("day", day)):
        for role, val in tokens["themes"][theme].items():
            if role.startswith("$") or not isinstance(val, str) or len(val) != 6:
                continue
            if role not in runtime:
                problems.append(f"{theme:5s} {role}: in tokens.json, missing from panel.h")
            elif runtime[role] != val.upper():
                problems.append(f"{theme:5s} {role}: tokens.json={val.upper()} panel.h={runtime[role]}")

    for role, val in build.items():
        if role not in night:
            problems.append(f"build {role}: in theme.yaml, missing from panel.h")
        elif night[role] != val.upper():
            problems.append(f"build {role}: theme.yaml={val.upper()} panel.h NIGHT={night[role]}")
    for role in night:
        if role not in build:
            problems.append(f"build {role}: in panel.h, missing from theme.yaml")

    if set(night) != set(day):
        problems.append(f"panel.h NIGHT and DAY carry different roles: {sorted(set(night) ^ set(day))}")

    print(f"{len(night)} roles, both themes; {len(build)} build-time color ids")
    if problems:
        print(f"\n{len(problems)} mismatches:")
        for p in problems:
            print("  " + p)
        return 1
    print("palette is consistent across tokens.json, theme.yaml and panel.h")
    return 0


if __name__ == "__main__":
    sys.exit(main())
