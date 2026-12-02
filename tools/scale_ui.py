#!/usr/bin/env python3
"""
scale_ui.py - generate the 1024 x 600 screens from the 800 x 480 source.

    python tools/scale_ui.py            # regenerate packages/ui_1024x600*
    python tools/scale_ui.py --check    # exit 1 if the generated copy is stale

packages/ui.yaml and packages/ui/ are the source of truth: their coordinates
came off the mockups, which are drawn at 800 x 480. The 7" board loads a scaled
copy, written by this script to packages/ui_1024x600.yaml and
packages/ui_1024x600/. Never edit the copy - edit the source and re-run.

How it scales
  Horizontal geometry (x, width, left/right padding, column gaps) x 1.28.
  Vertical geometry (y, height, top/bottom padding, row gaps)     x 1.25.
  Anything that is both or neither (pad_all, radius, letter
  spacing, shadow size)                                           x 1.25.
  A square (width == height in one mapping) scales x 1.25 both
  ways, so circles, rings and square keys stay round and square.
  Border widths stay as they are - a hairline is a hairline.
  radius >= 999 (a pill) stays 999.

Using the smaller factor for the symmetric values means an inner box never
loses room to its padding: content measured for 800 x 480 always still fits.
Font sizes are scaled by the board file (boards/waveshare-7b.yaml), not here.

The script edits text line by line rather than round-tripping YAML, so
comments, !include tags and key order survive untouched. It only rewrites a
known key followed by a plain integer (or a quoted integer, for !include vars),
so lambdas and text are never touched.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC_YAML = ROOT / "packages" / "ui.yaml"
SRC_DIR = ROOT / "packages" / "ui"

SRC_W, SRC_H = 800, 480
DST_W, DST_H = 1024, 600
SX = DST_W / SRC_W          # 1.28
SY = DST_H / SRC_H          # 1.25
SXY = min(SX, SY)           # 1.25

DST_TAG = f"{DST_W}x{DST_H}"
DST_YAML = ROOT / "packages" / f"ui_{DST_TAG}.yaml"
DST_DIR = ROOT / "packages" / f"ui_{DST_TAG}"

FACTOR = {
    # horizontal
    "x": SX, "width": SX, "pad_left": SX, "pad_right": SX, "pad_column": SX,
    "margin_left": SX, "margin_right": SX, "shadow_offset_x": SX,
    # vertical
    "y": SY, "height": SY, "pad_top": SY, "pad_bottom": SY, "pad_row": SY,
    "margin_top": SY, "margin_bottom": SY, "shadow_offset_y": SY,
    "text_line_space": SY,
    # both / neither
    "pad_all": SXY, "pad": SXY, "radius": SXY, "shadow_width": SXY,
    "shadow_spread": SXY, "text_letter_space": SXY,
}
PILL = 999

# key: 123   or   key: "123"   - the key must be a whole word and not part of
# a longer identifier (so `text_letter_space` does not match `space`), and the
# value must be a bare integer, optionally quoted with the same quote.
KEY_RE = re.compile(
    r"(?<![\w.])(?P<key>" + "|".join(sorted(FACTOR, key=len, reverse=True)) + r")"
    r"(?P<sep>:\s*)(?P<q>[\"']?)(?P<val>-?\d+)(?P=q)(?![\w.%])"
)


def scale_value(key: str, val: int, square: bool = False) -> int:
    if key == "radius" and val >= PILL:
        return val
    f = SXY if square and key in ("width", "height") else FACTOR[key]
    # Round half away from zero, so 0.5 never silently rounds a 1px gap to 0.
    v = val * f
    return int(v + 0.5) if v >= 0 else -int(-v + 0.5)


def scale_line(line: str, square: bool = False) -> str:
    # Leave comments alone: the numbers in them describe the 800 x 480 source.
    code, hash_, comment = _split_comment(line)
    code = KEY_RE.sub(
        lambda m: f"{m['key']}{m['sep']}{m['q']}"
                  f"{scale_value(m['key'], int(m['val']), square)}{m['q']}",
        code,
    )
    return code + hash_ + comment


WH_RE = re.compile(r"^\s*(?:-\s+)?(?P<key>width|height):\s*(?P<val>\d+)\s*(?:#.*)?$")
FLOW_W = re.compile(r"(?<![\w.])width:\s*(\d+)(?![\w.%])")
FLOW_H = re.compile(r"(?<![\w.])height:\s*(\d+)(?![\w.%])")


def _indent(line: str) -> int:
    # A "- key:" list item counts its key's column, so siblings line up.
    return len(line) - len(line.lstrip(" -"))


def square_lines(lines: list[str]) -> set[int]:
    """Indices of width/height lines that belong to a square widget.

    Block style: `width: N` and `height: N` at the same indent in the same
    mapping (no shallower line between them). Flow style: both on one line,
    e.g. `{ width: 8, height: 8 }`.
    """
    out: set[int] = set()
    for i, line in enumerate(lines):
        code = _split_comment(line)[0]
        w, h = FLOW_W.search(code), FLOW_H.search(code)
        if w and h:
            if w.group(1) == h.group(1):
                out.add(i)
            continue
        m = WH_RE.match(line)
        if not m or m["key"] != "width":
            continue
        ind = _indent(line)
        for step in (1, -1):
            j = i + step
            found = False
            while 0 <= j < len(lines):
                other = lines[j]
                stripped = other.strip()
                if stripped and not stripped.startswith("#"):
                    oind = _indent(other)
                    if oind < ind:
                        break
                    hm = WH_RE.match(other) if oind == ind else None
                    if hm and hm["key"] == "height":
                        if hm["val"] == m["val"]:
                            out.update((i, j))
                        found = True
                        break
                    if step == -1 and other.lstrip().startswith("- ") and oind == ind:
                        break      # walked back past the start of this item
                j += step
            if found:
                break
    return out


def _split_comment(line: str) -> tuple[str, str, str]:
    """Split on the first # that is not inside a quoted string."""
    quote = None
    for i, ch in enumerate(line):
        if quote:
            if ch == quote:
                quote = None
        elif ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1].isspace()):
            return line[:i], "#", line[i + 1:]
    return line, "", ""


def banner(src: Path) -> str:
    rel = src.relative_to(ROOT).as_posix()
    return (
        "# " + "=" * 77 + "\n"
        f"# GENERATED by tools/scale_ui.py from {rel} - DO NOT EDIT.\n"
        f"# {SRC_W} x {SRC_H} -> {DST_W} x {DST_H}. Edit the source, then run:\n"
        "#     python tools/scale_ui.py\n"
        f"# Numbers in the comments below still describe the {SRC_W} x {SRC_H} source.\n"
    )


def render(src: Path) -> str:
    lines = src.read_text(encoding="utf-8").splitlines(keepends=True)
    squares = square_lines(lines)
    out = "".join(scale_line(l, i in squares) for i, l in enumerate(lines))
    if src == SRC_YAML:
        out = out.replace("!include ui/", f"!include ui_{DST_TAG}/")
    return banner(src) + out


def targets() -> dict[Path, str]:
    result = {DST_YAML: render(SRC_YAML)}
    for src in sorted(SRC_DIR.glob("*.yaml")):
        result[DST_DIR / src.name] = render(src)
    return result


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true",
                    help="do not write; exit 1 if the generated files are out of date")
    args = ap.parse_args()

    want = targets()
    existing = {p for p in DST_DIR.glob("*.yaml")} if DST_DIR.exists() else set()
    orphans = existing - set(want)

    stale = [p for p, body in want.items()
             if not p.exists() or p.read_text(encoding="utf-8") != body]

    if args.check:
        for p in stale:
            print(f"stale: {p.relative_to(ROOT).as_posix()}")
        for p in orphans:
            print(f"orphan: {p.relative_to(ROOT).as_posix()}")
        if stale or orphans:
            print("run: python tools/scale_ui.py")
            return 1
        print(f"{len(want)} files up to date")
        return 0

    DST_DIR.mkdir(exist_ok=True)
    for p, body in want.items():
        p.write_text(body, encoding="utf-8", newline="\n")
    for p in orphans:
        p.unlink()
    print(f"wrote {len(want)} files ({len(stale)} changed, {len(orphans)} removed) "
          f"-> {DST_DIR.relative_to(ROOT).as_posix()}/")
    return 0


if __name__ == "__main__":
    sys.exit(main())
