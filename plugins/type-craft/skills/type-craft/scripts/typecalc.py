#!/usr/bin/env python3
"""the arithmetic of type sizes.

usage:
  typecalc.py convert 18px                      px, rem, em, pt
  typecalc.py ratio 16 --ratio golden --steps 5 sizes of a modular scale, with the formula
  typecalc.py measure --size 17 [--chars 66] [--font FONT]     column width for a line length
  typecalc.py leading --size 17 --width 600     line height for a size and column width
  typecalc.py match FONT_A FONT_B [--size 16]   size at which font b looks as big as font a
  typecalc.py distance --meters 3 [--font FONT] smallest readable size at a viewing distance

only the --font options and match need fontTools.
"""
import argparse
import math

import typelib as tl
from scale import RATIOS, parse_ratio

ROOT_PX = 16
PT_PER_PX = 0.75
GOLDEN = (1 + math.sqrt(5)) / 2
DEFAULT_CHARS = 66
GOOD_CHARS = (45, 75)
TYPICAL_AVG_WIDTH = 0.47
TYPICAL_CAP = 0.7
BODY_LEADING = (1.4, 1.6)
ARCMIN_MIN, ARCMIN_GOOD = 16, 22
MM_PER_INCH = 25.4
CSS_PX_PER_INCH = 96
UNITS = {"px": 1.0, "rem": ROOT_PX, "em": ROOT_PX, "pt": 1 / PT_PER_PX}


def convert(args):
    text = args.value.strip().lower()
    unit = next((u for u in sorted(UNITS, key=len, reverse=True) if text.endswith(u)), "px")
    try:
        px = float(text[:-len(unit)] if text.endswith(unit) else text) * UNITS[unit]
    except ValueError:
        tl.fail(f"cannot read {args.value!r}; write a size like 18px, 1.25rem or 12pt")
    print(f"{tl.fmt(px, 3)}px = {tl.fmt(px / ROOT_PX, 4)}rem = {tl.fmt(px * PT_PER_PX, 3)}pt "
          f"(1rem = {ROOT_PX}px, the browser default; em equals rem only at the root size)")


def ratio(args):
    value = parse_ratio(args.ratio)
    print(f"size(n) = base x ratio^n = {tl.fmt(args.base)} x {tl.fmt(value, 3)}^n")
    for step in range(-2, args.steps + 1):
        size = args.base * value ** step
        print(f"  n = {step:>2}   {tl.fmt(size, 2):>7}px   {tl.fmt(size / ROOT_PX, 3)}rem")
    names = ", ".join(f"{name} {tl.fmt(number, 3)}" for name, number in RATIOS.items())
    print(f"\nnamed ratios: {names}")
    print("small ratios (1.125 to 1.2) suit dense interfaces and phones; 1.25 to 1.333 suit reading and marketing "
          "pages; 1.5 and the golden ratio 1.618 jump so far that only 3 or 4 steps are usable.")


def average_width(font_path):
    if not font_path:
        return TYPICAL_AVG_WIDTH, "a typical text font"
    font = tl.load_font(font_path)
    m = tl.metrics(font)
    return m.avg_width / m.upm, tl.family_name(font)


def measure(args):
    width_em, source = average_width(args.font)
    width = args.chars * width_em * args.size
    low, high = (c * width_em * args.size for c in GOOD_CHARS)
    print(f"average character width {tl.fmt(width_em, 3)} em ({source})")
    print(f"{args.chars} characters at {tl.fmt(args.size)}px = {tl.fmt(width, 0)}px = {tl.fmt(width / ROOT_PX, 2)}rem")
    print(f"comfortable range, {GOOD_CHARS[0]} to {GOOD_CHARS[1]} characters: {tl.fmt(low, 0)} to {tl.fmt(high, 0)}px")
    print(f"in css: max-width: {tl.fmt(width / ROOT_PX, 2)}rem. the ch unit is the width of the digit 0, which is wider "
          f"than the average letter, so {args.chars} characters is roughly {tl.fmt(args.chars * width_em / 0.55, 0)}ch.")


def leading(args):
    """line height from size and column width: longer lines need more."""
    chars = args.width / (TYPICAL_AVG_WIDTH * args.size)
    low, high = BODY_LEADING
    share = min(1.0, max(0.0, (chars - GOOD_CHARS[0]) / (GOOD_CHARS[1] - GOOD_CHARS[0])))
    rule_of_thumb = low + (high - low) * share
    # golden ratio typography (pearson): ideal width is (size x phi)^2; adjust phi by how far the width is from it
    ideal_width = (args.size * GOLDEN) ** 2
    golden = GOLDEN - (1 / (2 * GOLDEN)) * (1 - args.width / ideal_width)
    print(f"{tl.fmt(args.size)}px in a {tl.fmt(args.width)}px column is about {tl.fmt(chars, 0)} characters per line")
    print(f"rule of thumb:    line-height {tl.fmt(rule_of_thumb, 2)}  ({tl.fmt(rule_of_thumb * args.size, 1)}px)")
    print(f"golden ratio:     line-height {tl.fmt(golden, 2)}  ({tl.fmt(golden * args.size, 1)}px), "
          f"its ideal width for this size is {tl.fmt(ideal_width, 0)}px")
    if not GOOD_CHARS[0] <= chars <= GOOD_CHARS[1] + 10:
        print(f"note: {tl.fmt(chars, 0)} characters per line is outside the comfortable {GOOD_CHARS[0]} to "
              f"{GOOD_CHARS[1]}; change the size or the column before tuning line height.")
    print("both are starting points. fonts with a large x-height need more, headings need less (1.05 to 1.25).")


def match(args):
    first, second = tl.load_font(args.font_a), tl.load_font(args.font_b)
    a, b = tl.metrics(first), tl.metrics(second)
    if not a.x_height or not b.x_height:
        tl.fail("one of the fonts has no measurable x-height")
    ratio_a, ratio_b = a.x_height / a.upm, b.x_height / b.upm
    size_b = args.size * ratio_a / ratio_b
    print(f"{tl.family_name(first)}: x-height {tl.fmt(ratio_a, 3)} em")
    print(f"{tl.family_name(second)}: x-height {tl.fmt(ratio_b, 3)} em")
    print(f"at {tl.fmt(args.size)}px of the first, set the second to {tl.fmt(size_b, 2)}px "
          f"({tl.fmt(size_b / args.size * 100, 1)}%) so lowercase letters look the same size.")
    print(f"in css, font-size-adjust: {tl.fmt(ratio_a, 3)} on the element does this automatically for every fallback.")


def distance(args):
    """size from viewing distance: character height should cover 16 to 22 minutes of arc."""
    cap = TYPICAL_CAP
    if args.font:
        m = tl.metrics(tl.load_font(args.font))
        cap = m.cap_height / m.upm
    millimeters = args.meters * 1000
    print(f"viewing distance {tl.fmt(args.meters, 2)} m, cap height {tl.fmt(cap, 2)} em")
    for label, arcmin in (("minimum", ARCMIN_MIN), ("comfortable", ARCMIN_GOOD)):
        height_mm = millimeters * math.tan(math.radians(arcmin / 60))
        size_mm = height_mm / cap
        print(f"  {label:<12} capital letters {tl.fmt(height_mm, 1)} mm tall = font size {tl.fmt(size_mm, 1)} mm "
              f"= {tl.fmt(size_mm / MM_PER_INCH * 72, 0)} pt in print = {tl.fmt(size_mm / MM_PER_INCH * CSS_PX_PER_INCH, 0)} "
              "css px on a screen that shows 96 px per inch")
    print("based on character heights of 16 (minimum) to 22 (preferred) minutes of arc, the range display ergonomics "
          "standards work with. phones are held at about 0.3 m, laptops at 0.5 to 0.7 m, tv at 2 to 3 m.")


def main():
    parser = argparse.ArgumentParser(description="type size arithmetic")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("convert")
    p.add_argument("value")
    p = sub.add_parser("ratio")
    p.add_argument("base", type=float)
    p.add_argument("--ratio", default="1.25")
    p.add_argument("--steps", type=int, default=6)
    p = sub.add_parser("measure")
    p.add_argument("--size", type=float, default=16)
    p.add_argument("--chars", type=int, default=DEFAULT_CHARS)
    p.add_argument("--font")
    p = sub.add_parser("leading")
    p.add_argument("--size", type=float, required=True)
    p.add_argument("--width", type=float, required=True, help="column width in px")
    p = sub.add_parser("match")
    p.add_argument("font_a")
    p.add_argument("font_b")
    p.add_argument("--size", type=float, default=16)
    p = sub.add_parser("distance")
    p.add_argument("--meters", type=float, required=True)
    p.add_argument("--font")
    args = parser.parse_args()
    if getattr(args, "size", 1) <= 0 or getattr(args, "base", 1) <= 0 or getattr(args, "meters", 1) <= 0 \
            or getattr(args, "width", 1) <= 0 or getattr(args, "chars", 1) <= 0:
        tl.fail("sizes, widths and distances must be above 0")
    {"convert": convert, "ratio": ratio, "measure": measure, "leading": leading, "match": match, "distance": distance}[args.command](args)


if __name__ == "__main__":
    main()
