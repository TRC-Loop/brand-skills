#!/usr/bin/env python3
"""palettes for charts: categorical, sequential and diverging.

usage:
  dataviz.py categorical --set okabe-ito|tol-bright|tol-vibrant|tol-muted|tol-high-contrast [--n 5]
  dataviz.py categorical --generate 6 [--seed "#3b82f6"]
  dataviz.py sequential --seed "#3b82f6" [--n 7] [--hue-shift 40]   one hue (from a brand color), light to dark
  dataviz.py sequential --hue 250 [--n 7]                           the same from a hue in degrees
  dataviz.py sequential --preset viridis [--n 7]
  dataviz.py diverging --low "#3b82f6" --high "#e11d48" [--n 9]     two hues around a neutral middle (colors or degrees)

for up to 8 categories prefer a published set; they were tested with color-blind viewers.
"""
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402

# published color-blind safe categorical sets
SETS = {
    "okabe-ito": ("#E69F00", "#56B4E9", "#009E73", "#F0E442", "#0072B2", "#D55E00", "#CC79A7", "#000000"),
    "tol-bright": ("#4477AA", "#EE6677", "#228833", "#CCBB44", "#66CCEE", "#AA3377", "#BBBBBB"),
    "tol-vibrant": ("#EE7733", "#0077BB", "#33BBEE", "#EE3377", "#CC3311", "#009988", "#BBBBBB"),
    "tol-muted": ("#CC6677", "#332288", "#DDCC77", "#117733", "#88CCEE", "#882255", "#44AA99", "#999933", "#AA4499"),
    "tol-high-contrast": ("#004488", "#DDAA33", "#BB5566"),
}
PRESETS = {
    "viridis": ("#440154", "#482878", "#3E4A89", "#31688E", "#26828E", "#1F9E89", "#35B779", "#6DCD59", "#B4DE2C", "#FDE725"),
}
MAX_GENERATED = 12
GENERATED_LIGHTNESS = (0.60, 0.78)
GENERATED_CHROMA = 0.14
SEQ_LIGHT, SEQ_DARK = 0.96, 0.28
SEQ_CHROMA_SHARE = 0.85
SEQ_END_DAMPING = 0.35
DIV_MID_LIGHTNESS, DIV_END_LIGHTNESS = 0.96, 0.38
DIV_MID_CHROMA = 0.01
MIN_STEP_DIFFERENCE = 0.035


def numbered(colors, stem):
    return {f"{stem}-{i}": c for i, c in enumerate(colors, 1)}


def categorical_set(name, count):
    colors = [cl.parse(h) for h in SETS[name]]
    if count and count > len(colors):
        ex.fail(f"{name} has {len(colors)} colors; do not extend a published set, use fewer categories or direct labels")
    return colors[:count] if count else colors


def spread_order(count):
    """visit hue slots so neighbors in the legend are far apart on the wheel."""
    step = next((s for s in range(count // 2, 0, -1) if math.gcd(s, count) == 1), 1)
    return [(i * step) % count for i in range(count)]


def categorical_generated(count, seed):
    """even hues with alternating lightness, so pairs differ in more than hue."""
    if count > MAX_GENERATED:
        ex.fail(f"{count} categories cannot stay distinguishable by color; group them, or label directly")
    colors = []
    for position, slot in enumerate(spread_order(count)):
        lightness = GENERATED_LIGHTNESS[position % 2]
        colors.append(cl.gamut_map(cl.Color(lightness, GENERATED_CHROMA, seed.h + 360 * slot / count)))
    return colors


def chroma_arc(t):
    """keep chroma through the light and middle steps, ease it off toward the dark end."""
    return 1 - SEQ_END_DAMPING * t * t


def sequential(hue, count, hue_shift):
    """light to dark in even lightness steps. lightness carries the data, hue is decoration."""
    colors = []
    for i in range(count):
        t = i / (count - 1)
        lightness = SEQ_LIGHT + (SEQ_DARK - SEQ_LIGHT) * t
        step_hue = hue + hue_shift * (t - 0.5)
        chroma = cl.max_chroma(lightness, step_hue) * SEQ_CHROMA_SHARE * chroma_arc(t)
        colors.append(cl.gamut_map(cl.Color(lightness, chroma, step_hue)))
    return colors


def resample(anchors, count):
    """pick count evenly spaced colors from a preset by oklab interpolation."""
    colors = [cl.parse(h) for h in anchors]
    out = []
    for i in range(count):
        scaled = i / (count - 1) * (len(colors) - 1)
        index = min(int(scaled), len(colors) - 2)
        out.append(cl.gamut_map(cl.mix_oklab(colors[index], colors[index + 1], scaled - index)))
    return out


def diverging_arm(hue, steps):
    """from near the neutral middle out to the saturated end of one hue."""
    arm = []
    for i in range(1, steps + 1):
        t = i / steps
        lightness = DIV_MID_LIGHTNESS + (DIV_END_LIGHTNESS - DIV_MID_LIGHTNESS) * t
        arm.append(cl.gamut_map(cl.Color(lightness, cl.max_chroma(lightness, hue) * SEQ_CHROMA_SHARE * t ** 0.8, hue)))
    return arm


def diverging(low_hue, high_hue, count):
    """two arms with matching lightness, so neither side looks more important."""
    half = count // 2
    middle = [cl.Color(DIV_MID_LIGHTNESS, DIV_MID_CHROMA, low_hue)] if count % 2 else []
    return list(reversed(diverging_arm(low_hue, half))) + middle + diverging_arm(high_hue, half)


def ramp_notes(colors, kind):
    """checks a ramp must pass to be read correctly."""
    notes = []
    steps = [b.l - a.l for a, b in zip(colors, colors[1:])]
    if kind == "sequential" and not (all(s < 0 for s in steps) or all(s > 0 for s in steps)):
        notes.append("lightness is not monotonic; readers will misjudge the order")
    weak = [i + 1 for i, (a, b) in enumerate(zip(colors, colors[1:])) if cl.delta_e(a, b) < MIN_STEP_DIFFERENCE]
    if weak:
        notes.append(f"steps {weak} are hard to tell apart; use fewer classes")
    if kind == "diverging":
        notes.append("put the neutral middle on a meaningful value (zero, target, average), not on the data midpoint by accident")
    return notes


def build(args):
    if args.kind == "categorical":
        if args.generate:
            colors = categorical_generated(args.generate, cl.parse(args.seed))
            notes = ["generated set: run cvd.py on it; prefer --set for 8 or fewer categories"]
        else:
            colors, notes = categorical_set(args.set, args.n), [f"published set {args.set}; use the colors in this order"]
        return numbered(colors, "cat"), notes
    if args.kind == "sequential":
        colors = resample(PRESETS[args.preset], args.n) if args.preset else sequential(args.hue, args.n, args.hue_shift)
        return numbered(colors, "seq"), ramp_notes(colors, "sequential")
    colors = diverging(args.low, args.high, args.n)
    return numbered(colors, "div"), ramp_notes(colors, "diverging")


def hue_arg(text):
    """a hue in degrees, or any color whose hue is used: 250, "#3b82f6", "oklch(60% 0.2 250)", "teal"."""
    try:
        return float(text)
    except ValueError:
        pass
    try:
        color = cl.parse(text)
    except cl.ColorError as exc:
        raise argparse.ArgumentTypeError(str(exc))
    if cl.is_gray(color):
        raise argparse.ArgumentTypeError(f"{text} is a gray with no hue; pass a colored brand color or a hue in degrees")
    return color.h


def main():
    parser = argparse.ArgumentParser(description="chart palettes")
    sub = parser.add_subparsers(dest="kind", required=True)
    cat = sub.add_parser("categorical")
    cat.add_argument("--set", choices=tuple(SETS), default="okabe-ito")
    cat.add_argument("--n", type=int, help="how many colors to take")
    cat.add_argument("--generate", type=int, help="generate this many colors instead of using a set")
    cat.add_argument("--seed", default="#3b82f6", help="generated sets start at this hue")
    seq = sub.add_parser("sequential")
    seq.add_argument("--hue", "--seed", dest="hue", type=hue_arg, default=250.0,
                     help="hue in degrees, or a brand color to take the hue from")
    seq.add_argument("--hue-shift", type=float, default=0.0, help="degrees of hue travel from light to dark")
    seq.add_argument("--preset", choices=tuple(PRESETS))
    seq.add_argument("--n", type=int, default=7)
    div = sub.add_parser("diverging")
    div.add_argument("--low", type=hue_arg, default=250.0, help="hue of the low end, in degrees or as a color")
    div.add_argument("--high", type=hue_arg, default=30.0, help="hue of the high end, in degrees or as a color")
    div.add_argument("--n", type=int, default=9)
    for p in (cat, seq, div):
        ex.add_output_args(p)
    args = parser.parse_args()
    if args.kind != "categorical" and args.n < 3:
        parser.error("--n must be at least 3")
    try:
        tokens, notes = build(args)
    except cl.ColorError as exc:
        ex.fail(exc)
    ex.emit(ex.new_palette({ex.BASE: tokens}, kind=args.kind), args)
    for note in notes:
        print(f"# {note}", file=sys.stderr)


if __name__ == "__main__":
    main()
