#!/usr/bin/env python3
"""build clean gradients: interpolation space, stops, easing, banding and grain.

usage:
  gradient.py C1 C2 [C3 ...] [--space oklab|oklch|srgb] [--hue shorter|longer]
              [--stops 9] [--ease linear|smooth] [--type linear|radial|conic] [--angle 90]
              [--length 800] [--grain] [--svg] [--preview sheet.png]
  gradient.py COLOR --scrim            eased fade of one color to transparent

prints modern css (the browser interpolates), a fallback with baked hex stops,
and warnings about gray dead zones, hue detours and banding.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import imaging  # noqa: E402
from exporters import fail  # noqa: E402

SPACES = ("oklab", "oklch", "srgb")
DEFAULT_STOPS = 9
SCRIM_STOPS = 9
SAMPLES = 512
DEAD_ZONE_SHARE = 0.45
BAND_WARN_PX = 4.0
HUE_DETOUR_DEG = 100
GRAIN_OPACITY = 0.08
GRAIN_FREQUENCY = 0.8
PREVIEW_WIDTH, STRIP_HEIGHT, LABEL_HEIGHT, PAD = 720, 56, 18, 16
PREVIEW_BG, PREVIEW_INK = "#ffffff", "#333333"
PREVIEW_STOPS = 129  # one stop every ~5px across the strip

GRAIN_SNIPPET = f"""/* grain: breaks up banding and adds texture. keep it subtle. */
<svg width="0" height="0" aria-hidden="true">
  <filter id="grain">
    <feTurbulence type="fractalNoise" baseFrequency="{GRAIN_FREQUENCY}" numOctaves="2" stitchTiles="stitch"/>
    <feColorMatrix type="saturate" values="0"/>
  </filter>
</svg>

.grain {{ position: relative; isolation: isolate; }}
.grain::after {{
  content: "";
  position: absolute;
  inset: 0;
  filter: url(#grain);
  opacity: {GRAIN_OPACITY};
  mix-blend-mode: overlay;
  pointer-events: none;
}}"""


def ease(t, kind):
    """smooth is smoothstep: slow at both ends, which hides the hard edge of a fade."""
    return t * t * (3 - 2 * t) if kind == "smooth" else t


def sample(colors, t, space, longer):
    """color at position t (0..1) of a multi-color gradient."""
    if len(colors) == 1:
        return colors[0]
    scaled = min(max(t, 0.0), 1.0) * (len(colors) - 1)
    index = min(int(scaled), len(colors) - 2)
    a, b, local = colors[index], colors[index + 1], scaled - index
    if space == "oklch":
        return cl.mix_oklch(a, b, local, longer)
    return cl.MIXERS[space](a, b, local)


def baked_stops(colors, count, space, longer, easing):
    """(position percent, color) pairs that reproduce the gradient in any renderer."""
    stops = []
    for i in range(count):
        position = i / (count - 1)
        stops.append((position * 100, cl.gamut_map(sample(colors, ease(position, easing), space, longer))))
    return stops


def scrim_stops(color, count):
    """fade to transparent along an eased curve; a linear alpha ramp shows a visible edge."""
    stops = []
    for i in range(count):
        position = i / (count - 1)
        stops.append((position * 100, color.with_(alpha=round(color.alpha * (1 - ease(position, "smooth")), 3))))
    return stops


def css_geometry(kind, angle):
    return {"linear": f"{cl.num(angle, 1)}deg", "radial": "circle at center", "conic": f"from {cl.num(angle, 1)}deg"}[kind]


def css_color(color):
    return cl.fmt_rgb(color) if color.alpha < 1 else cl.fmt_hex(color)


def css_baked(kind, angle, stops):
    parts = ", ".join(f"{css_color(c)} {cl.num(p, 1)}%" for p, c in stops)
    return f"{kind}-gradient({css_geometry(kind, angle)}, {parts})"


def css_modern(kind, angle, colors, space, longer):
    method = f"in {space}" + (" longer hue" if space == "oklch" and longer else "")
    parts = ", ".join(cl.fmt_oklch(c) for c in colors)
    return f"{kind}-gradient({css_geometry(kind, angle)} {method}, {parts})"


def svg_gradient(stops, ident="g"):
    lines = [f'<linearGradient id="{ident}" x1="0" y1="0" x2="1" y2="0">']
    for position, color in stops:
        opacity = f' stop-opacity="{cl.num(color.alpha, 3)}"' if color.alpha < 1 else ""
        lines.append(f'  <stop offset="{cl.num(position, 1)}%" stop-color="{cl.fmt_hex(color.with_(alpha=1.0))}"{opacity}/>')
    return "\n".join(lines + ["</linearGradient>"])


def dead_zone(colors, space, longer):
    """true when the middle loses most of the chroma the ends have (the gray or muddy middle)."""
    ends = min(colors[0].c, colors[-1].c)
    if ends < 0.04:
        return False
    lowest = min(cl.gamut_map(sample(colors, i / 32, space, longer)).c for i in range(33))
    return lowest < ends * DEAD_ZONE_SHARE


def hue_travel(colors):
    return max((abs(cl.hue_delta(a.h, b.h)) for a, b in zip(colors, colors[1:])
                if a.c > cl.ACHROMATIC_CHROMA and b.c > cl.ACHROMATIC_CHROMA), default=0.0)


def band_width(colors, space, longer, length):
    """average width in px of one flat 8-bit color step along the gradient."""
    distinct = len({cl.to_rgb8(sample(colors, i / (SAMPLES - 1), space, longer)) for i in range(SAMPLES)})
    return length / max(distinct, 1)


def warnings(colors, space, longer, length):
    notes = []
    if cl.looks_generated_gradient(colors):
        notes.append(cl.GENERATED_GRADIENT_NOTE)
    if len(colors) > 1 and dead_zone(colors, space, longer):
        notes.append(f"the middle of this gradient goes gray in {space}; use --space oklch, or add a vivid middle stop")
    if space == "oklch" and hue_travel(colors) > HUE_DETOUR_DEG:
        notes.append("oklch interpolation passes through other hues here (a rainbow arc); "
                     "use --space oklab for a direct blend if that is not wanted")
    if space == "srgb":
        notes.append("srgb interpolation darkens and dulls midpoints; prefer oklab or oklch")
    width = band_width(colors, space, longer, length)
    if width > BAND_WARN_PX:
        notes.append(f"banding risk: about {width:.1f}px per color step over {length:g}px. "
                     "add grain (--grain), increase the color difference, or shorten the gradient")
    return notes


def preview_svg(colors, longer, easing, count):
    """strips comparing the three interpolation spaces, drawn with baked stops."""
    rows, y = [], PAD
    defs = []
    for space in SPACES:
        # with few stops the straight segments between them show as faint mach bands,
        # which reads as banding that the real gradient does not have
        stops = baked_stops(colors, max(count, PREVIEW_STOPS), space, longer, easing)
        defs.append(svg_gradient(stops, f"g-{space}"))
        rows.append(f'<text x="{PAD}" y="{y + 12}" font-family="sans-serif" font-size="12" fill="{PREVIEW_INK}">{space}</text>')
        rows.append(f'<rect x="{PAD}" y="{y + LABEL_HEIGHT}" width="{PREVIEW_WIDTH - 2 * PAD}" height="{STRIP_HEIGHT}" fill="url(#g-{space})"/>')
        y += LABEL_HEIGHT + STRIP_HEIGHT + PAD
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{PREVIEW_WIDTH}" height="{y}" viewBox="0 0 {PREVIEW_WIDTH} {y}">'
            f'<rect width="100%" height="100%" fill="{PREVIEW_BG}"/><defs>{"".join(defs)}</defs>{"".join(rows)}</svg>')


def print_scrim(color, args):
    stops = scrim_stops(color, SCRIM_STOPS)
    print("/* eased scrim: fade to the same color at alpha 0, never to the keyword transparent */")
    print(f"background: {css_baked(args.type, args.angle, stops)};")
    if args.svg:
        print("\n" + svg_gradient(stops))


def print_gradient(colors, args):
    longer = args.hue == "longer"
    stops = baked_stops(colors, args.stops, args.space, longer, args.ease)
    print("/* fallback: baked stops, looks the same in every renderer */")
    print(f"background: {css_baked(args.type, args.angle, stops)};")
    if args.ease == "linear":
        print("/* modern: the browser interpolates */")
        print(f"background: {css_modern(args.type, args.angle, colors, args.space, longer)};")
    if args.svg:
        print("\n" + svg_gradient(stops))
    for note in warnings(colors, args.space, longer, args.length):
        print(f"# {note}", file=sys.stderr)
    if args.preview:
        print(f"# preview: {imaging.save(preview_svg(colors, longer, args.ease, args.stops), args.preview)}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="build clean gradients")
    parser.add_argument("colors", nargs="+")
    parser.add_argument("--space", choices=SPACES, default="oklab")
    parser.add_argument("--hue", choices=("shorter", "longer"), default="shorter", help="oklch only: which way round the wheel")
    parser.add_argument("--stops", type=int, default=DEFAULT_STOPS, help="number of baked stops")
    parser.add_argument("--ease", choices=("linear", "smooth"), default="linear")
    parser.add_argument("--type", choices=("linear", "radial", "conic"), default="linear")
    parser.add_argument("--angle", type=float, default=90)
    parser.add_argument("--length", type=float, default=800, help="rendered length in px, for the banding estimate")
    parser.add_argument("--scrim", action="store_true", help="fade one color to transparent with easing")
    parser.add_argument("--grain", action="store_true", help="print a noise overlay snippet")
    parser.add_argument("--svg", action="store_true", help="also print an svg linearGradient")
    parser.add_argument("--preview", help="write a comparison of interpolation spaces (.png or .svg)")
    args = parser.parse_args()
    if args.stops < 2:
        parser.error("--stops must be at least 2")
    try:
        colors = [cl.parse(c) for c in args.colors]
    except cl.ColorError as exc:
        fail(exc)
    if args.scrim:
        print_scrim(colors[0], args)
    elif len(colors) < 2:
        parser.error("give at least two colors, or one color with --scrim")
    else:
        print_gradient(colors, args)
    if args.grain:
        print("\n" + GRAIN_SNIPPET)


if __name__ == "__main__":
    main()
