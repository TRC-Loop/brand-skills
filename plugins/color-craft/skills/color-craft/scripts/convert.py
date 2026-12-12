#!/usr/bin/env python3
"""show a color in every notation, with gamut and lightness facts.

usage: convert.py COLOR [COLOR ...]
accepts hex, rgb(), hsl(), oklch(), oklab() and basic color names.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
from exporters import fail  # noqa: E402


def gamut_label(color):
    if cl.in_srgb(color):
        return "inside srgb"
    if cl.in_p3(color):
        return "outside srgb, inside display-p3 (chroma reduced for the srgb values below)"
    return "outside display-p3 (chroma reduced for the srgb values below)"


def describe(text):
    color = cl.parse(text)
    white, black = cl.parse("#fff"), cl.parse("#000")
    rows = [
        ("input", text),
        ("gamut", gamut_label(color)),
        ("hex", cl.fmt_hex(color)),
        ("rgb", cl.fmt_rgb(color)),
        ("hsl", cl.fmt_hsl(color)),
        ("oklch", cl.fmt_oklch(color)),
        ("display-p3", cl.fmt_p3(color)),
        ("cie tone (l*)", cl.num(cl.tone_of(color), 1)),
        ("max chroma here", cl.num(cl.max_chroma(min(1, max(0, color.l)), color.h), 3)),
        ("on white", f"{cl.wcag_ratio(color, white):.2f}:1, apca lc {cl.apca(color, white):.0f}"),
        ("on black", f"{cl.wcag_ratio(color, black):.2f}:1, apca lc {cl.apca(color, black):.0f}"),
    ]
    return "\n".join(f"{label:<16} {value}" for label, value in rows)


def main():
    parser = argparse.ArgumentParser(description="convert colors between notations")
    parser.add_argument("colors", nargs="+")
    args = parser.parse_args()
    try:
        print("\n\n".join(describe(text) for text in args.colors))
    except cl.ColorError as exc:
        fail(exc)


if __name__ == "__main__":
    main()
