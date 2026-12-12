#!/usr/bin/env python3
"""build a light and dark ui theme (semantic roles) from one brand color.

usage:
  theme.py SEED [--method oklch|hsl] [--neutral pure|tinted|strong] [--mono]
                [--keep-seed] [--skip-checks] [--strict]

method oklch (default) solves text, border and on-colors for contrast.
method hsl is the fixed-offset recipe: one hue, saturation 10 for neutrals,
lightness steps of 4. quick and predictable, not perceptually even.
the contrast report goes to stderr; --skip-checks turns it off.
"""
import argparse
import os
import sys
from dataclasses import dataclass

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402

NEUTRAL_CHROMA = {"pure": 0.0, "tinted": 0.012, "strong": 0.025}
SEMANTIC_HUES = {"success": (150, 0.15), "warning": (80, 0.15), "danger": (27, 0.19), "info": (245, 0.14)}
TEXT_CHROMA_BOOST = 1.5
MAX_TEXT_CHROMA = 0.03
STATE_STEP = 0.045
SUBTLE_CHROMA_SHARE = 0.3

# hsl recipe, lightness in percent
HSL_PRIMARY_SAT, HSL_PRIMARY_LIGHT = 85, 62
HSL_NEUTRAL_SAT = 10
APCA_TEXT_FLOOR = 60  # apca lc below this is weak for text, even when wcag 2 passes
APCA_UI_FLOOR = 45  # same for borders, focus rings and other non-text
HSL_STEP = 4
HSL_BORDER_STEP = 6
HSL_BG = {ex.LIGHT: 96, ex.DARK: 8}
HSL_TEXT = {ex.LIGHT: 8, ex.DARK: 94}
HSL_SEMANTIC_SAT = 70
HSL_SEMANTIC_LIGHT = {ex.LIGHT: 42, ex.DARK: 62}
HSL_SEMANTIC_HUES = {"success": 145, "warning": 40, "danger": 0, "info": 215}


@dataclass(frozen=True)
class Mode:
    """lightness plan for one mode of the oklch method."""
    name: str
    background: float
    surface: float
    surface_2: float
    border: float
    text: float
    subtle: float
    subtle_chroma_cap: float
    semantic: float
    semantic_warning: float
    primary_range: tuple
    primary_chroma: float


LIGHT_MODE = Mode(ex.LIGHT, 0.985, 0.965, 0.94, 0.895, 0.21, 0.95, 0.05, 0.53, 0.80, (0.0, 1.0), 1.0)
DARK_MODE = Mode(ex.DARK, 0.165, 0.205, 0.245, 0.30, 0.93, 0.26, 0.06, 0.72, 0.80, (0.62, 0.80), 0.9)


def solid_pair(hue, chroma, lightness, keep=False):
    """a solid color and the text color for it, moved until the pair reaches 4.5:1."""
    solid = cl.gamut_map(cl.Color(lightness, chroma, hue))
    on = cl.best_on(solid)
    if keep or cl.wcag_ratio(on, solid) >= cl.WCAG_TEXT:
        return solid, on, False
    direction = "darker" if on.l > solid.l else "lighter"
    fixed = cl.solve_lightness(hue, chroma, on, cl.WCAG_TEXT, direction)
    return (fixed or solid), on, fixed is not None


def states(solid, on):
    """hover and active move away from the text color, so contrast only goes up."""
    away = -1 if on.l > solid.l else 1
    return (cl.gamut_map(solid.with_(l=solid.l + away * STATE_STEP)),
            cl.gamut_map(solid.with_(l=solid.l + away * 2 * STATE_STEP)))


def readable_on(hue, chroma, backgrounds, ratio):
    """one color that reaches the ratio on every listed background."""
    options = [cl.solve_contrast(hue, chroma, bg, ratio) for bg in backgrounds]
    options = [o for o in options if o]
    if not options:
        return cl.best_on(backgrounds[0], hue)
    dark_text = backgrounds[0].l > 0.5
    return min(options, key=lambda c: c.l) if dark_text else max(options, key=lambda c: c.l)


def neutrals(mode, hue, chroma):
    def gray(lightness, c=chroma):
        return cl.gamut_map(cl.Color(lightness, c, hue))

    tokens = {"background": gray(mode.background), "surface": gray(mode.surface),
              "surface-2": gray(mode.surface_2), "border": gray(mode.border)}
    tokens["border-strong"] = readable_on(hue, chroma, [tokens["background"]], cl.WCAG_UI)
    tokens["text"] = gray(mode.text, min(chroma * TEXT_CHROMA_BOOST, MAX_TEXT_CHROMA))
    tokens["text-muted"] = readable_on(hue, chroma, [tokens["surface-2"], tokens["background"]], cl.WCAG_TEXT)
    return tokens


def primary_tokens(mode, seed, tokens, keep, mono):
    low, high = mode.primary_range
    if mono:
        solid, on, moved = tokens["text"], tokens["background"], False
    else:
        lightness = min(high, max(low, seed.l))
        solid, on, moved = solid_pair(seed.h, seed.c * mode.primary_chroma, lightness, keep)
    hover, active = states(solid, on)
    subtle = cl.gamut_map(cl.Color(mode.subtle, min(seed.c * SUBTLE_CHROMA_SHARE, mode.subtle_chroma_cap), seed.h))
    if mono:
        subtle = tokens["surface-2"]
    visible = cl.wcag_ratio(solid, tokens["background"]) >= cl.WCAG_UI
    out = {"primary": solid, "primary-hover": hover, "primary-active": active, "on-primary": on,
           "primary-subtle": subtle,
           "primary-text": tokens["text"] if mono else readable_on(
               seed.h, seed.c, [subtle, tokens["surface-2"], tokens["background"]], cl.WCAG_TEXT),
           "focus": solid if visible else readable_on(seed.h, seed.c, [tokens["background"]], cl.WCAG_UI)}
    return out, moved


def white_text_note(mode, primary, on):
    """when the math picks dark text on a mid-tone brand color, say what white text would cost."""
    white = cl.Color(1.0, 0.0, 0.0)
    if on.l > 0.5 or cl.wcag_ratio(white, primary) >= cl.WCAG_TEXT:
        return None
    darker = cl.solve_lightness(primary.h, primary.c, white, cl.WCAG_TEXT, "darker")
    if darker is None:
        return None
    return (f"{mode}: text on primary is dark because white reaches only {cl.wcag_ratio(white, primary):.2f}:1; "
            f"for white text use primary {cl.fmt_hex(darker)}")


def semantic_tokens(mode, tokens):
    out = {}
    for name, (hue, chroma) in SEMANTIC_HUES.items():
        lightness = mode.semantic_warning if name == "warning" else mode.semantic
        solid, on, _ = solid_pair(hue, chroma, lightness)
        subtle = cl.gamut_map(cl.Color(mode.subtle, mode.subtle_chroma_cap, hue))
        out.update({name: solid, f"on-{name}": on, f"{name}-subtle": subtle,
                    f"{name}-text": readable_on(hue, chroma, [subtle, tokens["background"]], cl.WCAG_TEXT)})
    return out


def oklch_theme(seed, neutral_chroma, keep, mono):
    modes, notes = {}, []
    if cl.is_gray(seed) and neutral_chroma:
        # the hue of a gray is noise (0, which is pink); tinting toward it invents a color
        neutral_chroma = 0.0
        notes.append("seed is a gray with no hue, so neutrals stay pure gray; pass a colored seed to tint them")
    for mode in (LIGHT_MODE, DARK_MODE):
        tokens = neutrals(mode, seed.h, neutral_chroma)
        primary, moved = primary_tokens(mode, seed, tokens, keep, mono)
        if moved:
            notes.append(f"{mode.name}: primary moved to {cl.fmt_hex(primary['primary'])} so its text reaches 4.5:1 "
                         "(use --keep-seed to keep the exact brand color)")
        hint = None if mono else white_text_note(mode.name, primary["primary"], primary["on-primary"])
        notes += [hint] if hint else []
        tokens.update(primary)
        tokens.update(semantic_tokens(mode, tokens))
        modes[mode.name] = tokens
    return modes, notes


def hsl_color(hue, sat, light):
    return cl.from_hsl(hue, sat / 100, light / 100)


def hsl_muted(hue, neutral_sat, surface, direction):
    """step hsl lightness until muted text reaches 4.5:1 on the furthest surface."""
    light = 50
    while 0 < light < 100:
        candidate = hsl_color(hue, neutral_sat, light)
        if cl.wcag_ratio(candidate, surface) >= cl.WCAG_TEXT:
            return candidate
        light += direction
    return hsl_color(hue, neutral_sat, light)


def hsl_mode(mode, hue, sat, light, neutral_sat=HSL_NEUTRAL_SAT):
    step = -1 if mode == ex.LIGHT else 1
    bg = HSL_BG[mode]

    def neutral(lightness):
        return hsl_color(hue, neutral_sat, lightness)

    tokens = {"background": neutral(bg), "card": neutral(bg + step * HSL_STEP),
              "secondary": neutral(bg + step * 2 * HSL_STEP),
              "border": neutral(bg + step * (2 * HSL_STEP + HSL_BORDER_STEP)), "text": neutral(HSL_TEXT[mode])}
    tokens["text-muted"] = hsl_muted(hue, neutral_sat, tokens["secondary"], step)
    tokens["primary"] = hsl_color(hue, sat, light)
    tokens["on-primary"] = cl.best_on(tokens["primary"])
    for name, semantic_hue in HSL_SEMANTIC_HUES.items():
        tokens[name] = hsl_color(semantic_hue, HSL_SEMANTIC_SAT, HSL_SEMANTIC_LIGHT[mode])
        tokens[f"on-{name}"] = cl.best_on(tokens[name])
    return tokens


def hsl_theme(seed, sat, light):
    hue = cl.to_hsl(seed)[0]
    neutral_sat = HSL_NEUTRAL_SAT
    notes = []
    if cl.is_gray(seed):
        # a gray has no hue; hsl reports 0 (red), which would tint everything pink
        sat, neutral_sat = 0, 0
        notes.append("seed is a gray with no hue, so primary and neutrals stay gray; pass a colored seed for an accent")
    modes = {mode: hsl_mode(mode, hue, sat, light, neutral_sat) for mode in (ex.LIGHT, ex.DARK)}
    notes += [f"hsl method: hue {hue:.0f}, neutrals at saturation {neutral_sat}, surfaces step by {HSL_STEP}",
              "hsl lightness is not perceptually even; trust the contrast report over the numbers"]
    return modes, notes


def pairs_for(tokens):
    """(foreground, background, needed ratio) for every pair the theme promises."""
    surfaces = [n for n in ("background", "surface", "surface-2", "card", "secondary") if n in tokens]
    pairs = [("text", s, cl.WCAG_TEXT) for s in surfaces] + [("text-muted", s, cl.WCAG_TEXT) for s in surfaces]
    pairs += [(f"on-{n}", n, cl.WCAG_TEXT) for n in ("primary", *SEMANTIC_HUES) if n in tokens]
    pairs += [(f"{n}-text", f"{n}-subtle", cl.WCAG_TEXT) for n in ("primary", *SEMANTIC_HUES) if f"{n}-text" in tokens]
    pairs += [("primary-text", "background", cl.WCAG_TEXT), ("border-strong", "background", cl.WCAG_UI),
              ("focus", "background", cl.WCAG_UI)]
    return [p for p in pairs if p[0] in tokens and p[1] in tokens]


def advice(tokens):
    """things wcag does not fail but a designer should know."""
    notes = []
    edge = cl.wcag_ratio(tokens["primary"], tokens["background"])
    if edge < cl.WCAG_UI:
        notes.append(f"primary against background is only {edge:.2f}:1; a filled button will blend into the page, "
                     "so give it a border or shadow, or do not rely on its fill alone")
    return notes


def report(modes):
    """print the contrast table to stderr, return the number of failures."""
    failures = 0
    for mode, tokens in modes.items():
        print(f"# contrast, {mode}", file=sys.stderr)
        weak = []
        for fg, bg, need in pairs_for(tokens):
            ratio, lc = cl.wcag_ratio(tokens[fg], tokens[bg]), cl.apca(tokens[fg], tokens[bg])
            ok = ratio >= need
            failures += 0 if ok else 1
            # wcag 2 passes some pairs apca rates as weak (mid-tone colors, light text on dark).
            # flag them so the disagreement gets reported instead of hidden behind "ok"
            apca_floor = APCA_TEXT_FLOOR if need >= cl.WCAG_TEXT else APCA_UI_FLOOR
            if ok and abs(lc) < apca_floor:
                weak.append(fg)
            flag = "  <- apca weak" if ok and abs(lc) < apca_floor else ""
            print(f"#   {'ok  ' if ok else 'FAIL'} {fg} on {bg}: {ratio:.2f}:1 (needs {need}:1), apca lc {lc:.0f}{flag}",
                  file=sys.stderr)
        if weak:
            names = ", ".join(dict.fromkeys(weak))
            print(f"#   note wcag 2 passes but apca rates {len(weak)} pair(s) weak (under lc {APCA_TEXT_FLOOR} for text, "
                  f"{APCA_UI_FLOOR} for ui): {names}. tell the user; raise their contrast if apca matters to them",
                  file=sys.stderr)
        for note in advice(tokens):
            print(f"#   note {note}", file=sys.stderr)
    return failures


def main():
    parser = argparse.ArgumentParser(description="build a light and dark theme from a brand color")
    parser.add_argument("seed")
    parser.add_argument("--method", choices=("oklch", "hsl"), default="oklch")
    parser.add_argument("--neutral", choices=tuple(NEUTRAL_CHROMA), default="tinted", help="how much brand hue the grays carry")
    parser.add_argument("--mono", action="store_true", help="monochrome: primary is ink, hue only tints neutrals")
    parser.add_argument("--keep-seed", action="store_true", help="never move the primary, even if its text fails contrast")
    parser.add_argument("--sat", type=float, default=HSL_PRIMARY_SAT, help="hsl method: primary saturation")
    parser.add_argument("--light", type=float, default=HSL_PRIMARY_LIGHT, help="hsl method: primary lightness")
    parser.add_argument("--skip-checks", action="store_true", help="do not print the contrast report")
    parser.add_argument("--strict", action="store_true", help="exit 1 when a contrast check fails")
    ex.add_output_args(parser)
    args = parser.parse_args()
    try:
        seed = cl.parse(args.seed)
    except cl.ColorError as exc:
        ex.fail(exc)
    if args.method == "hsl":
        modes, notes = hsl_theme(seed, args.sat, args.light)
    else:
        modes, notes = oklch_theme(seed, NEUTRAL_CHROMA[args.neutral], args.keep_seed, args.mono)
    ex.emit(ex.new_palette(modes, seed=args.seed, method=args.method), args)
    for note in notes:
        print(f"# {note}", file=sys.stderr)
    failures = 0 if args.skip_checks else report(modes)
    if args.skip_checks:
        print("# contrast checks skipped on request", file=sys.stderr)
    sys.exit(1 if failures and args.strict else 0)


if __name__ == "__main__":
    main()
