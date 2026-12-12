#!/usr/bin/env python3
"""check contrast of text/background pairs with wcag 2 and apca.

usage:
  contrast.py FG BG [--kind text|large|ui] [--level aa|aaa] [--fix]
  contrast.py --pairs pairs.txt        one "fg bg [kind] [label...]" per line
  contrast.py --matrix C1 C2 C3 ...    every color on every other color

wcag 2 decides pass or fail. apca lc is reported next to it as advice.
exit code 1 when a pair fails.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
from exporters import fail  # noqa: E402

KINDS = ("text", "large", "ui")
NEEDS = {"aa": {"text": cl.WCAG_TEXT, "large": cl.WCAG_LARGE, "ui": cl.WCAG_UI},
         "aaa": {"text": cl.WCAG_AAA, "large": cl.WCAG_TEXT, "ui": cl.WCAG_UI}}
KIND_NOTES = {"text": "body text", "large": "text 24px and up, or 18.66px bold", "ui": "icons, borders of controls, focus rings"}
APCA_WEAK_BODY = 60
BAD_DARK_LUMINANCE = 0.12


def judge(fg, bg, kind, level):
    """facts about one pair."""
    shown = cl.composite(fg, bg)
    ratio, need = cl.wcag_ratio(shown, bg), NEEDS[level][kind]
    lc = cl.apca(shown, bg)
    return {"ratio": ratio, "need": need, "ok": ratio >= need, "lc": lc, "apca": cl.apca_level(lc), "shown": shown}


def advice(result, bg, kind):
    """where wcag 2 and apca disagree, say so."""
    notes = []
    if result["ok"] and kind == "text" and abs(result["lc"]) < APCA_WEAK_BODY:
        notes.append("passes wcag 2 but apca rates it weak for body text; wcag 2 overrates contrast between dark colors")
    if not result["ok"] and abs(result["lc"]) >= 75:
        notes.append("fails wcag 2 although apca rates it readable; wcag 2 is still the legal baseline")
    if cl.luminance(bg) < BAD_DARK_LUMINANCE and result["ok"] and abs(result["lc"]) < 45:
        notes.append("dark on dark: trust your eyes and apca over the ratio")
    return notes


def suggest(fg, bg, need):
    """nearest lightness of the foreground that reaches the ratio."""
    fixed = cl.solve_contrast(fg.h, fg.c, bg, need)
    if fixed is None:
        return "no lightness of this hue reaches the ratio on this background; change the background"
    return f"fix: {cl.fmt_hex(fixed)}  {cl.fmt_oklch(fixed)}  ({cl.wcag_ratio(fixed, bg):.2f}:1)"


def report_pair(fg_text, bg_text, kind, level, fix, label=""):
    fg, bg = cl.parse(fg_text), cl.parse(bg_text)
    result = judge(fg, bg, kind, level)
    status = "ok  " if result["ok"] else "FAIL"
    head = f"{status} {label + ': ' if label else ''}{fg_text} on {bg_text}"
    lines = [f"{head}  {result['ratio']:.2f}:1 (needs {result['need']}:1 for {KIND_NOTES[kind]})",
             f"     apca lc {result['lc']:.0f}: {result['apca']}"]
    lines += [f"     note: {n}" for n in advice(result, bg, kind)]
    if fix and not result["ok"]:
        lines.append("     " + suggest(fg, bg, result["need"]))
    print("\n".join(lines))
    return result["ok"]


def read_pairs(path):
    pairs = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            parts = line.split()
            if len(parts) < 2 or line.lstrip().startswith("//"):
                continue
            kind = parts[2] if len(parts) > 2 and parts[2] in KINDS else "text"
            label = " ".join(parts[3:] if len(parts) > 2 and parts[2] in KINDS else parts[2:])
            pairs.append((parts[0], parts[1], kind, label))
    return pairs


def matrix(colors):
    """wcag ratio of every color as text on every other color."""
    parsed = [cl.parse(c) for c in colors]
    width = max(len(c) for c in colors) + 2
    print("text \\ bg".ljust(width) + "".join(c.rjust(width) for c in colors))
    for name, fg in zip(colors, parsed):
        cells = ["-".rjust(width) if fg is bg else f"{cl.wcag_ratio(fg, bg):.2f}".rjust(width) for bg in parsed]
        print(name.ljust(width) + "".join(cells))


def main():
    parser = argparse.ArgumentParser(description="wcag 2 and apca contrast checks")
    parser.add_argument("colors", nargs="*", help="FG BG, or a list with --matrix")
    parser.add_argument("--kind", choices=KINDS, default="text")
    parser.add_argument("--level", choices=tuple(NEEDS), default="aa")
    parser.add_argument("--fix", action="store_true", help="suggest the nearest passing foreground")
    parser.add_argument("--pairs", help="file with one pair per line")
    parser.add_argument("--matrix", action="store_true", help="all colors against each other")
    args = parser.parse_args()
    try:
        if args.matrix:
            matrix(args.colors)
            return
        pairs = read_pairs(args.pairs) if args.pairs else []
        if len(args.colors) == 2:
            pairs.append((args.colors[0], args.colors[1], args.kind, ""))
        if not pairs:
            parser.error("give FG BG, --pairs FILE, or --matrix with colors")
        results = [report_pair(fg, bg, kind, args.level, args.fix, label) for fg, bg, kind, label in pairs]
    except cl.ColorError as exc:
        fail(exc)
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
