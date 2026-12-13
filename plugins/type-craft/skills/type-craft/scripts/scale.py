#!/usr/bin/env python3
"""build a type scale: sizes, line heights and tracking, fixed or fluid.

usage:
  scale.py [--base 16] [--ratio 1.25] [--down 2] [--up 6]
  scale.py --fluid 360:1280 [--max-base 18] [--max-ratio 1.333]
  scale.py ... --format table|css|scss|json|tailwind|ts [--prefix text] [-o FILE]

--ratio takes a number or a name (minor-third, major-third, perfect-fourth, ...).
fluid sizes are written as clamp(rem, rem + vw, rem) so browser zoom and the
user's default font size keep working.
"""
import argparse
import json
import math
import sys

from typelib import fail, fmt, write_text

RATIOS = {
    "minor-second": 1.067, "major-second": 1.125, "minor-third": 1.2, "major-third": 1.25,
    "perfect-fourth": 1.333, "augmented-fourth": 1.414, "perfect-fifth": 1.5, "golden": 1.618,
}
FORMATS = ("table", "css", "scss", "json", "tailwind", "ts")
ROOT_PX = 16
BODY_LINE_HEIGHT = 1.5
LINE_HEIGHT_DROP = 0.2
LINE_HEIGHT_RANGE = (1.1, 1.6)
LINE_HEIGHT_STEP = 0.05
TRACKING_PER_DOUBLING = -0.012
TRACKING_RANGE = (-0.03, 0.02)
MIN_READABLE_PX = 12
ZOOM_SAFE_RATIO = 2.5
MAX_STEPS = 24


def parse_ratio(text):
    if text in RATIOS:
        return RATIOS[text]
    try:
        value = float(text)
    except ValueError:
        fail(f"unknown ratio {text!r}; use a number above 1 or one of: {', '.join(RATIOS)}")
    if not 1.0 < value <= 2.0:
        fail("ratio must be above 1 and at most 2")
    return value


def parse_range(text, label):
    try:
        low, high = (float(p) for p in text.split(":"))
    except ValueError:
        fail(f"{label} must look like LOW:HIGH, for example 360:1280")
    if low >= high:
        fail(f"{label}: the first number must be smaller than the second")
    return low, high


def snap(value, grid):
    return round(value / grid) * grid if grid > 0 else value


def line_height(size, base):
    """looser for small text, tighter for large text. a starting point, not a law."""
    low, high = LINE_HEIGHT_RANGE
    raw = BODY_LINE_HEIGHT - LINE_HEIGHT_DROP * math.log2(size / base)
    return round(min(high, max(low, raw)) / LINE_HEIGHT_STEP) * LINE_HEIGHT_STEP


def tracking(size, base):
    """letter-spacing in em: large text a little tighter, small text a little wider."""
    low, high = TRACKING_RANGE
    return round(min(high, max(low, TRACKING_PER_DOUBLING * math.log2(size / base))), 3)


def clamp_css(low_px, high_px, vw_low, vw_high):
    """clamp() that grows from low_px at vw_low to high_px at vw_high, in rem plus vw."""
    small, large = sorted((low_px, high_px))
    slope = (high_px - low_px) / (vw_high - vw_low)
    intercept = low_px - slope * vw_low
    sign = "+" if slope >= 0 else "-"
    return (f"clamp({fmt(small / ROOT_PX, 4)}rem, {fmt(intercept / ROOT_PX, 4)}rem {sign} "
            f"{fmt(abs(slope) * 100, 4)}vw, {fmt(large / ROOT_PX, 4)}rem)")


def build(args):
    """one dict per step."""
    ratio, max_ratio = parse_ratio(args.ratio), parse_ratio(args.max_ratio or args.ratio)
    first, last = -args.down, args.up
    if args.down < 0 or args.up < 0 or last - first > MAX_STEPS:
        fail(f"--down and --up must be 0 or more, with at most {MAX_STEPS} steps in total")
    viewport = parse_range(args.fluid, "--fluid") if args.fluid else None
    max_base = args.max_base or args.base
    steps = []
    for step in range(first, last + 1):
        low = snap(args.base * ratio ** step, args.snap)
        high = snap(max_base * max_ratio ** step, args.snap) if viewport else low
        size = clamp_css(low, high, *viewport) if viewport and abs(high - low) > 1e-9 else f"{fmt(low / ROOT_PX, 4)}rem"
        steps.append({"step": step, "min_px": low, "max_px": high, "size": size,
                      "line_height": line_height(high, max_base), "tracking": tracking(high, max_base)})
    return steps


def notes(steps, args):
    out = []
    seen = {}
    for s in steps:
        seen.setdefault((s["min_px"], s["max_px"]), []).append(s["step"])
    for same in (v for v in seen.values() if len(v) > 1):
        out.append(f"steps {same} come out identical after snapping; use a larger ratio or a finer --snap")
    small = [s["step"] for s in steps if s["min_px"] < MIN_READABLE_PX]
    if small:
        out.append(f"steps {small} are under {MIN_READABLE_PX}px; keep them for captions and labels, never body text")
    risky = [s["step"] for s in steps if max(s["min_px"], s["max_px"]) > ZOOM_SAFE_RATIO * min(s["min_px"], s["max_px"])]
    if risky:
        out.append(f"steps {risky} grow more than {ZOOM_SAFE_RATIO}x between viewports; zoom may not reach 200% "
                   "(wcag 1.4.4). narrow the range")
    if args.base < ROOT_PX:
        out.append(f"base {fmt(args.base)}px is below the browser default of {ROOT_PX}px; body text usually should not be")
    out.append("line height and tracking are starting values; tune them for the actual font (see fontinfo.py)")
    return out


def name_for(prefix, step):
    return f"{prefix}-{'n' + str(-step) if step < 0 else step}"


def px_label(s):
    same = abs(s["min_px"] - s["max_px"]) < 1e-9
    return f"{fmt(s['min_px'])}px" if same else f"{fmt(s['min_px'])}-{fmt(s['max_px'])}px"


def to_table(steps, prefix):
    lines = [f"{'token':<10} {'size':<16} {'line':<5} {'tracking':<9} css"]
    for s in steps:
        lines.append(f"{name_for(prefix, s['step']):<10} {px_label(s):<16} {fmt(s['line_height']):<5} "
                     f"{fmt(s['tracking'], 3) + 'em':<9} {s['size']}")
    return "\n".join(lines)


def css_lines(steps, prefix, lead, colon):
    lines = []
    for s in steps:
        name = name_for(prefix, s["step"])
        lines.append(f"{lead}{name}{colon} {s['size']};")
        lines.append(f"{lead}{name}-line{colon} {fmt(s['line_height'])};")
        lines.append(f"{lead}{name}-tracking{colon} {fmt(s['tracking'], 3)}em;")
    return lines


def to_css(steps, prefix):
    return ":root {\n" + "\n".join(css_lines(steps, prefix, "  --", ":")) + "\n}"


def to_scss(steps, prefix):
    return "\n".join(css_lines(steps, prefix, "$", ":"))


def to_tailwind(steps, prefix):
    """tailwind v4 theme variables; the --line-height companion sets the default leading."""
    lines = []
    for s in steps:
        name = name_for(prefix, s["step"])
        lines.append(f"  --{name}: {s['size']};")
        lines.append(f"  --{name}--line-height: {fmt(s['line_height'])};")
        lines.append(f"  --{name}--letter-spacing: {fmt(s['tracking'], 3)}em;")
    return "@theme {\n" + "\n".join(lines) + "\n}"


def as_dict(steps, prefix):
    return {name_for(prefix, s["step"]): {"size": s["size"], "minPx": s["min_px"], "maxPx": s["max_px"],
                                          "lineHeight": s["line_height"], "letterSpacing": f"{fmt(s['tracking'], 3)}em"}
            for s in steps}


def render(steps, fmt_name, prefix):
    if fmt_name == "json":
        return json.dumps(as_dict(steps, prefix), indent=2)
    if fmt_name == "ts":
        return f"export const typeScale = {json.dumps(as_dict(steps, prefix), indent=2)} as const;"
    return {"table": to_table, "css": to_css, "scss": to_scss, "tailwind": to_tailwind}[fmt_name](steps, prefix)


def main():
    parser = argparse.ArgumentParser(description="build a type scale")
    parser.add_argument("--base", type=float, default=16, help="body size in px at the small viewport")
    parser.add_argument("--ratio", default="1.25", help="scale ratio, number or name")
    parser.add_argument("--down", type=int, default=2, help="steps below the base size")
    parser.add_argument("--up", type=int, default=6, help="steps above the base size")
    parser.add_argument("--fluid", help="viewport range in px, MIN:MAX; turns sizes into clamp()")
    parser.add_argument("--max-base", type=float, help="fluid: body size at the large viewport")
    parser.add_argument("--max-ratio", help="fluid: ratio at the large viewport")
    parser.add_argument("--snap", type=float, default=0, help="round px sizes to this grid, for example 1 or 0.5")
    parser.add_argument("--format", choices=FORMATS, default="table")
    parser.add_argument("--prefix", default="text", help="token name prefix")
    parser.add_argument("-o", "--output", help="write to this file")
    args = parser.parse_args()
    if args.base <= 0 or (args.max_base is not None and args.max_base <= 0):
        fail("sizes must be above 0")
    if (args.max_base or args.max_ratio) and not args.fluid:
        fail("--max-base and --max-ratio need --fluid MIN:MAX")
    steps = build(args)
    text = render(steps, args.format, args.prefix)
    if args.output:
        write_text(args.output, text + "\n")
        print(f"wrote {args.output}", file=sys.stderr)
    else:
        print(text)
    for note in notes(steps, args):
        print(f"# {note}", file=sys.stderr)


if __name__ == "__main__":
    main()
