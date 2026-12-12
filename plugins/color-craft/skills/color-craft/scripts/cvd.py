#!/usr/bin/env python3
"""check whether the colors of a palette stay distinguishable for color-blind viewers.

usage: cvd.py C1 C2 C3 ...      or      cvd.py palette.json [--mode light]

simulates protan, deutan and tritan dichromacy (machado 2009) plus grayscale,
and lists pairs that come too close. exit code 1 when a pair is confusable.
only pass colors that must be told apart: chart series, status colors, tags.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402

CONFUSABLE = 0.06
CLOSE = 0.10
VIEWS = ("normal", *cl.CVD_KINDS)
VIEW_NOTES = {"normal": "typical vision", "protan": "red-blind, about 1% of men", "deutan": "green-blind, about 5-6% of men incl. weak forms",
              "tritan": "blue-blind, rare", "gray": "grayscale print, e-ink"}


def seen(color, view):
    return color if view == "normal" else cl.simulate(color, view)


def pair_distances(tokens, view):
    names = list(tokens)
    out = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            out.append((cl.delta_e(seen(tokens[a], view), seen(tokens[b], view)), a, b))
    return sorted(out)


def report(tokens):
    """print the table and the weak pairs, return the number of confusable pairs."""
    width = max(len(n) for n in tokens)
    print(f"{'':<{width}}  " + "  ".join(f"{v:<8}" for v in VIEWS))
    for name, color in tokens.items():
        print(f"{name:<{width}}  " + "  ".join(f"{cl.fmt_hex(seen(color, v)):<8}" for v in VIEWS))
    print()
    confusable = 0
    for view in VIEWS:
        distances = pair_distances(tokens, view)
        if not distances:
            continue
        weak = [d for d in distances if d[0] < CLOSE]
        print(f"{view} ({VIEW_NOTES[view]}): smallest difference {distances[0][0]:.3f}")
        for distance, a, b in weak:
            level = "CONFUSABLE" if distance < CONFUSABLE else "close"
            confusable += distance < CONFUSABLE and view != "gray"
            print(f"  {level}: {a} / {b} ({distance:.3f})")
    return confusable


def main():
    parser = argparse.ArgumentParser(description="color vision deficiency check")
    parser.add_argument("colors", nargs="+", help="colors, name=color pairs, or one palette .json")
    parser.add_argument("--mode", help="mode of a palette file to check, default the first")
    args = parser.parse_args()
    try:
        palette = ex.read_input(args.colors)
    except (cl.ColorError, OSError, ValueError) as exc:
        ex.fail(exc)
    modes = palette["modes"]
    tokens = modes.get(args.mode) or next(iter(modes.values()))
    if len(tokens) < 2:
        ex.fail("need at least two colors to compare")
    confusable = report(tokens)
    print(f"\ndifference is oklab distance: under {CONFUSABLE} is confusable, under {CLOSE} is close. "
          "grayscale is reported but does not fail the check.")
    print("never let color be the only signal: add labels, icons, patterns or position.")
    sys.exit(1 if confusable else 0)


if __name__ == "__main__":
    main()
