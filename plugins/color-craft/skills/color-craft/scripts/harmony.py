#!/usr/bin/env python3
"""derive a harmonious set of colors from one seed by rotating hue.

usage: harmony.py SEED --scheme complementary|analogous|split|triadic|tetradic|square|mono
                  [--wheel oklch|hsl|ryb] [--angle 30]

wheels: oklch keeps perceived lightness and chroma steady (best for ui),
hsl is the rgb wheel, ryb is the painter's wheel of traditional color theory
(red opposite green, blue opposite orange, yellow opposite purple).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402

# scheme: hue offsets in degrees, base color first
SCHEMES = {
    "complementary": (0, 180),
    "split": (0, 150, 210),
    "triadic": (0, 120, 240),
    "tetradic": (0, 60, 180, 240),
    "square": (0, 90, 180, 270),
}
ROLE_NAMES = {
    "complementary": ("base", "complement"),
    "split": ("base", "split-1", "split-2"),
    "triadic": ("base", "triad-1", "triad-2"),
    "tetradic": ("base", "accent-1", "complement", "accent-2"),
    "square": ("base", "square-1", "complement", "square-2"),
}
WHEELS = ("oklch", "hsl", "ryb")
DEFAULT_ANALOGOUS_ANGLE = 30
MONO_LIGHTNESS = (0.95, 0.80, 0.50, 0.30)
MONO_CHROMA_SHARE = (0.25, 0.7, 0.8, 0.5)
# painter's wheel position -> rgb wheel hue
RYB_STOPS = ((0, 0), (60, 30), (120, 60), (180, 120), (240, 240), (300, 280), (360, 360))
USAGE_HINT = ("60-30-10: let one color (usually a neutral) take about 60% of the area, a second about 30%, "
              "and keep the strongest accent to about 10%. harmony picks hues; lightness and area make them work.")


def piecewise(value, stops):
    for (x0, y0), (x1, y1) in zip(stops, stops[1:]):
        if x0 <= value <= x1:
            return y0 + (y1 - y0) * (value - x0) / (x1 - x0)
    return value


def ryb_to_rgb_hue(hue):
    return piecewise(hue % 360, RYB_STOPS)


def rgb_to_ryb_hue(hue):
    return piecewise(hue % 360, tuple((y, x) for x, y in RYB_STOPS))


def rotate(seed, offset, wheel):
    """the seed with its hue turned by offset degrees on the chosen wheel."""
    if offset == 0:
        return cl.gamut_map(seed)
    if wheel == "oklch":
        return cl.gamut_map(seed.with_(h=seed.h + offset))
    hue, sat, light = cl.to_hsl(seed)
    if wheel == "ryb":
        hue = ryb_to_rgb_hue(rgb_to_ryb_hue(hue) + offset)
    else:
        hue += offset
    return cl.from_hsl(hue, sat / 100, light / 100)


def monochrome(seed):
    """one hue, varied only in lightness and chroma."""
    tokens = {"base": cl.gamut_map(seed)}
    for index, (lightness, share) in enumerate(zip(MONO_LIGHTNESS, MONO_CHROMA_SHARE), 1):
        tokens[f"tone-{index}"] = cl.gamut_map(cl.Color(lightness, seed.c * share, seed.h))
    return tokens


def build(seed, scheme, wheel, angle):
    if scheme == "mono":
        return monochrome(seed)
    if scheme == "analogous":
        offsets, names = (0, -angle, angle), ("base", "analogous-1", "analogous-2")
    else:
        offsets, names = SCHEMES[scheme], ROLE_NAMES[scheme]
    return {name: rotate(seed, offset, wheel) for name, offset in zip(names, offsets)}


def lightness_note(tokens):
    spread = max(c.l for c in tokens.values()) - min(c.l for c in tokens.values())
    if spread < 0.08:
        return ("all colors have nearly the same lightness, so they will not separate in grayscale or for "
                "color-blind users; vary lightness when they sit next to each other")
    return f"lightness spread is {spread:.2f}"


def main():
    parser = argparse.ArgumentParser(description="color harmonies from one seed")
    parser.add_argument("seed")
    parser.add_argument("--scheme", choices=(*SCHEMES, "analogous", "mono"), default="complementary")
    parser.add_argument("--wheel", choices=WHEELS, default="oklch")
    parser.add_argument("--angle", type=float, default=DEFAULT_ANALOGOUS_ANGLE, help="analogous only: step in degrees")
    ex.add_output_args(parser)
    args = parser.parse_args()
    try:
        seed = cl.parse(args.seed)
    except cl.ColorError as exc:
        ex.fail(exc)
    if cl.is_gray(seed) and args.scheme != "mono":
        # rotating the hue of a gray returns the same gray every time
        ex.fail(f"{args.seed} is a gray with no hue, so a {args.scheme} harmony would repeat it; "
                "pick a colored seed, or use --scheme mono for tints and shades")
    tokens = build(seed, args.scheme, args.wheel, args.angle)
    ex.emit(ex.new_palette({ex.BASE: tokens}, seed=args.seed, scheme=args.scheme, wheel=args.wheel), args)
    print(f"# {lightness_note(tokens)}", file=sys.stderr)
    print(f"# {USAGE_HINT}", file=sys.stderr)


if __name__ == "__main__":
    main()
