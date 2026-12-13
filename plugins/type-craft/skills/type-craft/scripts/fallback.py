#!/usr/bin/env python3
"""make a fallback @font-face that takes the same space as a web font.

usage: fallback.py WEBFONT [--fallback arial|times|courier|PATH] [--name "Inter Fallback"]

while the web font loads, the browser shows a local font. size-adjust and the
metric overrides reshape that local font so lines break at the same places and
nothing jumps when the web font arrives. needs fontTools.
"""
import argparse
import os

import typelib as tl

# metrics of fonts present on windows and macos: upm, ascent, descent, line gap, average width
BUILT_IN = {
    "arial": ("Arial", 2048, 1854, 434, 67, 905.0),
    "times": ("Times New Roman", 2048, 1825, 443, 87, 820.0),
    "courier": ("Courier New", 2048, 1705, 615, 0, 1229.0),
}
GENERIC = {"arial": "sans-serif", "times": "serif", "courier": "monospace"}
PANOSE_LATIN_TEXT = 2
PANOSE_SANS_FROM = 11


def guess_fallback(font, metrics):
    """courier for monospace, times for serif faces (by panose), arial otherwise."""
    if metrics.monospace:
        return "courier"
    panose = getattr(font.get("OS/2"), "panose", None)
    if panose and panose.bFamilyType == PANOSE_LATIN_TEXT and 2 <= panose.bSerifStyle < PANOSE_SANS_FROM:
        return "times"
    return "arial"


def fallback_metrics(choice):
    """(local name, upm, ascent, descent, gap, average width, generic family)."""
    if choice in BUILT_IN:
        return (*BUILT_IN[choice], GENERIC[choice])
    font = tl.load_font(choice)
    m = tl.metrics(font)
    generic = "monospace" if m.monospace else "sans-serif"
    return (tl.family_name(font), m.upm, m.ascent, m.descent, m.line_gap, m.avg_width, generic)


def overrides(web, fallback_upm, fallback_avg):
    """size-adjust first, then metrics divided by it so the line box matches the web font."""
    if not web.avg_width or not fallback_avg:
        tl.fail("cannot measure letter widths; the font has no lowercase latin letters")
    size_adjust = (web.avg_width / web.upm) / (fallback_avg / fallback_upm)
    scale = web.upm * size_adjust
    return {"size-adjust": size_adjust, "ascent-override": web.ascent / scale,
            "descent-override": web.descent / scale, "line-gap-override": web.line_gap / scale}


def percent(value):
    return f"{tl.fmt(value * 100, 2)}%"


def render(family, name, local, generic, values):
    lines = ["@font-face {", f'  font-family: "{name}";', f'  src: local("{local}");']
    lines += [f"  {key}: {percent(value)};" for key, value in values.items()]
    lines += ["}", "", f'/* use it right after the web font: font-family: "{family}", "{name}", {generic}; */']
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="fallback font metric overrides")
    parser.add_argument("font", help="the web font file")
    parser.add_argument("--fallback", help="arial, times, courier, or a path to the local font; default is guessed")
    parser.add_argument("--name", help="family name for the adjusted fallback")
    args = parser.parse_args()
    font = tl.load_font(args.font)
    web = tl.metrics(font)
    choice = args.fallback or guess_fallback(font, web)
    if choice not in BUILT_IN and not os.path.isfile(choice):
        tl.fail(f"--fallback must be one of {', '.join(BUILT_IN)} or a font file path")
    local, upm, _, _, _, avg, generic = fallback_metrics(choice)
    family = tl.family_name(font)
    values = overrides(web, upm, avg)
    print(render(family, args.name or f"{family} Fallback", local, generic, values))
    print(f"\n/* {local} is on windows and macos. android and most linux systems lack it and fall through to "
          f"{generic}, unadjusted. */" if choice in BUILT_IN else "")
    if web.italic:
        print("/* this is an italic face; make a separate fallback rule with font-style: italic if you load both. */")


if __name__ == "__main__":
    main()
