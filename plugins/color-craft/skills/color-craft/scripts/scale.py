#!/usr/bin/env python3
"""build a numbered color scale from one seed color, in oklch.

usage:
  scale.py SEED --style tailwind [--name brand]            50..950
  scale.py SEED --style radix [--mode light|dark|both]     1..12, one job per step
  scale.py SEED --style material [--roles]                 tones 0..100, or the m3 role mapping

add --format, --notation, -o as in the other scripts.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402

STYLES = ("tailwind", "radix", "material")
MIN_RELATIVE_CHROMA = 0.0

# step: (oklch lightness, chroma damping)
TAILWIND_STEPS = {50: (0.975, 0.70), 100: (0.94, 0.80), 200: (0.885, 0.90), 300: (0.81, 1.0), 400: (0.715, 1.0),
                  500: (0.625, 1.0), 600: (0.545, 1.0), 700: (0.47, 0.95), 800: (0.40, 0.88), 900: (0.33, 0.80),
                  950: (0.235, 0.70)}

# step: (lightness, share of seed chroma). steps 9 and 10 come from the seed itself.
RADIX_LIGHT = {1: (0.993, 0.04), 2: (0.981, 0.08), 3: (0.955, 0.18), 4: (0.928, 0.28), 5: (0.897, 0.38),
               6: (0.858, 0.46), 7: (0.805, 0.56), 8: (0.738, 0.70), 11: (0.50, 1.0), 12: (0.25, 0.45)}
RADIX_DARK = {1: (0.178, 0.10), 2: (0.205, 0.15), 3: (0.245, 0.30), 4: (0.285, 0.40), 5: (0.325, 0.45),
              6: (0.37, 0.50), 7: (0.43, 0.55), 8: (0.52, 0.65), 11: (0.78, 0.70), 12: (0.93, 0.25)}
RADIX_SOLID, RADIX_HOVER, RADIX_LOW_TEXT, RADIX_HIGH_TEXT, RADIX_SUBTLE_BG = 9, 10, 11, 12, 2
RADIX_HOVER_SHIFT = 0.035
RADIX_DARK_SOLID_RANGE = (0.55, 0.80)
RADIX_JOBS = {1: "app background", 2: "subtle background", 3: "ui element background", 4: "hovered element background",
              5: "active or selected element background", 6: "subtle borders and separators",
              7: "ui element border, focus ring", 8: "hovered element border", 9: "solid background",
              10: "hovered solid background", 11: "low-contrast text", 12: "high-contrast text"}

MATERIAL_TONES = (0, 4, 6, 10, 12, 17, 20, 22, 24, 30, 40, 50, 60, 70, 80, 87, 90, 92, 94, 95, 96, 98, 99, 100)
MATERIAL_MIN_PRIMARY_CHROMA = 0.13
MATERIAL_SECONDARY_CHROMA = 0.045
MATERIAL_SECONDARY_SHARE = 0.5  # secondary never exceeds half the primary chroma at the same tone
MATERIAL_TERTIARY_CHROMA = 0.07
MATERIAL_TERTIARY_HUE_SHIFT = 60
MATERIAL_NEUTRAL_CHROMA = 0.012
MATERIAL_NEUTRAL_VARIANT_CHROMA = 0.022
MATERIAL_ERROR = (25, 0.20)
# role: (palette, light tone, dark tone)
MATERIAL_ROLES = {
    "primary": ("primary", 40, 80), "on-primary": ("primary", 100, 20),
    "primary-container": ("primary", 90, 30), "on-primary-container": ("primary", 10, 90),
    "secondary": ("secondary", 40, 80), "on-secondary": ("secondary", 100, 20),
    "secondary-container": ("secondary", 90, 30), "on-secondary-container": ("secondary", 10, 90),
    "tertiary": ("tertiary", 40, 80), "on-tertiary": ("tertiary", 100, 20),
    "tertiary-container": ("tertiary", 90, 30), "on-tertiary-container": ("tertiary", 10, 90),
    "error": ("error", 40, 80), "on-error": ("error", 100, 20),
    "error-container": ("error", 90, 30), "on-error-container": ("error", 10, 90),
    "surface": ("neutral", 98, 6), "on-surface": ("neutral", 10, 90),
    "surface-variant": ("neutral-variant", 90, 30), "on-surface-variant": ("neutral-variant", 30, 80),
    "surface-container-lowest": ("neutral", 100, 4), "surface-container-low": ("neutral", 96, 10),
    "surface-container": ("neutral", 94, 12), "surface-container-high": ("neutral", 92, 17),
    "surface-container-highest": ("neutral", 90, 22),
    "outline": ("neutral-variant", 50, 60), "outline-variant": ("neutral-variant", 80, 30),
    "inverse-surface": ("neutral", 20, 90), "inverse-on-surface": ("neutral", 95, 20),
    "inverse-primary": ("primary", 80, 40),
}


def relative_chroma(seed):
    """seed chroma as a share of the most chroma srgb allows at its lightness and hue."""
    limit = cl.max_chroma(seed.l, seed.h)
    return min(1.0, seed.c / limit) if limit > cl.EPS else 0.0


def shifted_hue(seed, lightness, hue_shift):
    """optional hue drift across the scale: light steps one way, dark steps the other."""
    return (seed.h + hue_shift * (lightness - seed.l)) % 360


def tailwind_scale(seed, hue_shift=0.0, anchor=True):
    """11 steps. chroma follows the gamut so every hue gets a full-looking scale."""
    share = relative_chroma(seed)
    steps = {}
    for step, (lightness, damping) in TAILWIND_STEPS.items():
        hue = shifted_hue(seed, lightness, hue_shift)
        steps[step] = cl.gamut_map(cl.Color(lightness, share * damping * cl.max_chroma(lightness, hue), hue))
    nearest = min(TAILWIND_STEPS, key=lambda s: abs(TAILWIND_STEPS[s][0] - seed.l))
    if anchor:
        steps[nearest] = cl.gamut_map(seed)
    return steps, nearest


def radix_solid(seed, dark):
    if not dark:
        return cl.gamut_map(seed)
    low, high = RADIX_DARK_SOLID_RANGE
    return cl.gamut_map(seed.with_(l=min(high, max(low, seed.l))))


def radix_text(seed, table, step, background, ratio):
    """text steps start from the table and move until they reach the ratio on the subtle background."""
    lightness, share = table[step]
    color = cl.gamut_map(cl.Color(lightness, seed.c * share, seed.h))
    if cl.wcag_ratio(color, background) >= ratio:
        return color
    return cl.solve_contrast(seed.h, seed.c * share, background, ratio) or color


def radix_scale(seed, dark=False):
    table = RADIX_DARK if dark else RADIX_LIGHT
    steps = {s: cl.gamut_map(cl.Color(l, seed.c * share, seed.h)) for s, (l, share) in table.items()}
    solid = radix_solid(seed, dark)
    on_solid = cl.best_on(solid)
    away = -1 if on_solid.l > solid.l else 1
    steps[RADIX_SOLID] = solid
    steps[RADIX_HOVER] = cl.gamut_map(solid.with_(l=solid.l + away * RADIX_HOVER_SHIFT))
    steps[RADIX_LOW_TEXT] = radix_text(seed, table, RADIX_LOW_TEXT, steps[RADIX_SUBTLE_BG], cl.WCAG_TEXT)
    steps[RADIX_HIGH_TEXT] = radix_text(seed, table, RADIX_HIGH_TEXT, steps[RADIX_SUBTLE_BG], cl.WCAG_AAA)
    return dict(sorted(steps.items())), on_solid


def material_palettes(seed):
    """key palettes as (hue, chroma). tones are cie l*, so tone gaps map to contrast."""
    if cl.is_gray(seed):
        # a gray seed has no hue (it reads as 0, pink); boosting its chroma would invent
        # a brand color. keep every key palette gray, only error stays red
        return {"primary": (0.0, 0.0), "secondary": (0.0, 0.0), "tertiary": (0.0, 0.0),
                "neutral": (0.0, 0.0), "neutral-variant": (0.0, 0.0), "error": MATERIAL_ERROR}
    return {
        "primary": (seed.h, max(seed.c, MATERIAL_MIN_PRIMARY_CHROMA)),
        "secondary": (seed.h, MATERIAL_SECONDARY_CHROMA),
        "tertiary": ((seed.h + MATERIAL_TERTIARY_HUE_SHIFT) % 360, MATERIAL_TERTIARY_CHROMA),
        "neutral": (seed.h, MATERIAL_NEUTRAL_CHROMA),
        "neutral-variant": (seed.h, MATERIAL_NEUTRAL_VARIANT_CHROMA),
        "error": MATERIAL_ERROR,
    }


def palette_tone(palettes, name, tone):
    """one tone of a key palette. secondary shares the primary hue, and near white or black
    the gamut squeezes both to the same chroma, which made secondary-container identical
    to primary-container. cap secondary at a share of what primary reaches at that tone."""
    hue, chroma = palettes[name]
    if name == "secondary":
        primary = cl.at_tone(*palettes["primary"], tone)
        chroma = min(chroma, primary.c * MATERIAL_SECONDARY_SHARE)
    return cl.at_tone(hue, chroma, tone)


def material_tones(seed):
    palettes = material_palettes(seed)
    return {f"{name}-{tone}": palette_tone(palettes, name, tone)
            for name in palettes for tone in MATERIAL_TONES}


def material_roles(seed):
    palettes = material_palettes(seed)
    light, dark = {}, {}
    for role, (palette, light_tone, dark_tone) in MATERIAL_ROLES.items():
        light[role] = palette_tone(palettes, palette, light_tone)
        dark[role] = palette_tone(palettes, palette, dark_tone)
    return {ex.LIGHT: light, ex.DARK: dark}


def named(steps, name):
    return {f"{name}-{step}": color for step, color in steps.items()}


def build_radix(seed, name, mode):
    modes, notes = {}, []
    for label, dark in ((ex.LIGHT, False), (ex.DARK, True)):
        if mode not in (label, "both"):
            continue
        steps, on_solid = radix_scale(seed, dark)
        tokens = named(steps, name)
        tokens[f"{name}-contrast"] = on_solid
        modes[label] = tokens
        notes.append(f"{label}: text on step 9 uses {cl.fmt_hex(on_solid)} "
                     f"({cl.wcag_ratio(on_solid, steps[RADIX_SOLID]):.2f}:1)")
    if len(modes) == 1:
        modes = {ex.BASE: next(iter(modes.values()))}
    notes += [f"step {s}: {job}" for s, job in RADIX_JOBS.items()]
    return modes, notes


def build(args):
    seed = cl.parse(args.seed)
    if args.style == "tailwind":
        steps, nearest = tailwind_scale(seed, args.hue_shift, not args.no_anchor)
        note = f"seed sits at step {nearest}" + ("" if not args.no_anchor else " (not pinned)")
        return {ex.BASE: named(steps, args.name)}, [note]
    if args.style == "radix":
        return build_radix(seed, args.name, args.mode)
    gray = (["seed is a gray with no hue, so primary, secondary and tertiary are the same gray scale; "
             "pass a colored seed for an accent"] if cl.is_gray(seed) else [])
    if args.roles:
        return material_roles(seed), gray + ["material-style roles computed in oklch with cie tone; close to, not identical with, google's hct"]
    return {ex.BASE: material_tones(seed)}, gray + ["tone is cie l*: a gap of 50 tones gives at least 4.5:1, a gap of 40 at least 3:1"]


def main():
    parser = argparse.ArgumentParser(description="build a color scale from a seed")
    parser.add_argument("seed")
    parser.add_argument("--style", choices=STYLES, default="tailwind")
    parser.add_argument("--name", default="brand", help="token name stem")
    parser.add_argument("--mode", choices=("light", "dark", "both"), default="both", help="radix only")
    parser.add_argument("--roles", action="store_true", help="material only: light and dark role mapping")
    parser.add_argument("--hue-shift", type=float, default=0.0, help="tailwind only: degrees of hue drift per unit of lightness")
    parser.add_argument("--no-anchor", action="store_true", help="tailwind only: do not pin the seed to its nearest step")
    ex.add_output_args(parser)
    args = parser.parse_args()
    try:
        modes, notes = build(args)
    except cl.ColorError as exc:
        ex.fail(exc)
    ex.emit(ex.new_palette(modes, seed=args.seed, style=args.style), args)
    for note in notes:
        print(f"# {note}", file=sys.stderr)


if __name__ == "__main__":
    main()
