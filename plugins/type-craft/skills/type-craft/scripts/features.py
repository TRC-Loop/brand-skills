#!/usr/bin/env python3
"""list what a font can switch on, with the css that does it.

usage: features.py FONT [--css]

prints every opentype feature in the font with its meaning, the names the designer
gave to stylistic sets and character variants, whether it is on by default, and the
css to turn it on. also lists variable axes with their css. --css prints a ready
block of utility classes. needs fontTools.
"""
import argparse

import typelib as tl

# tag: (meaning, css that enables it, on by default)
FEATURES = {
    "kern": ("kerning between letter pairs", "font-kerning: normal", True),
    "liga": ("standard ligatures such as fi, fl", "font-variant-ligatures: common-ligatures", True),
    "clig": ("contextual ligatures", "font-variant-ligatures: contextual", True),
    "calt": ("contextual alternates", "font-variant-ligatures: contextual", True),
    "rlig": ("required ligatures", "", True),
    "ccmp": ("glyph composition", "", True),
    "locl": ("language-specific forms (needs a lang attribute)", "", True),
    "mark": ("accent positioning", "", True),
    "mkmk": ("accent on accent positioning", "", True),
    "rvrn": ("required variation alternates", "", True),
    "dlig": ("discretionary ligatures, decorative", "font-variant-ligatures: discretionary-ligatures", False),
    "hlig": ("historical ligatures", "font-variant-ligatures: historical-ligatures", False),
    "smcp": ("small capitals for lowercase", "font-variant-caps: small-caps", False),
    "c2sc": ("small capitals for capitals too", "font-variant-caps: all-small-caps", False),
    "pcap": ("petite capitals", "font-variant-caps: petite-caps", False),
    "unic": ("unicase", "font-variant-caps: unicase", False),
    "titl": ("titling capitals", "font-variant-caps: titling-caps", False),
    "lnum": ("lining figures, cap height", "font-variant-numeric: lining-nums", False),
    "onum": ("oldstyle figures, lowercase rhythm", "font-variant-numeric: oldstyle-nums", False),
    "pnum": ("proportional figures", "font-variant-numeric: proportional-nums", False),
    "tnum": ("tabular figures, equal width", "font-variant-numeric: tabular-nums", False),
    "frac": ("diagonal fractions from 1/2", "font-variant-numeric: diagonal-fractions", False),
    "afrc": ("stacked fractions", "font-variant-numeric: stacked-fractions", False),
    "ordn": ("ordinals such as 1st, 2a", "font-variant-numeric: ordinal", False),
    "zero": ("slashed zero", "font-variant-numeric: slashed-zero", False),
    "sups": ("superscript glyphs", "font-variant-position: super", False),
    "subs": ("subscript glyphs", "font-variant-position: sub", False),
    "sinf": ("scientific inferiors", "font-feature-settings: \"sinf\"", False),
    "numr": ("numerators", "font-feature-settings: \"numr\"", False),
    "dnom": ("denominators", "font-feature-settings: \"dnom\"", False),
    "case": ("punctuation raised to fit all-caps text", "font-feature-settings: \"case\"", False),
    "cpsp": ("extra spacing for all-caps text", "font-feature-settings: \"cpsp\"", False),
    "salt": ("stylistic alternates", "font-feature-settings: \"salt\"", False),
    "swsh": ("swashes", "font-feature-settings: \"swsh\"", False),
    "hist": ("historical forms such as long s", "font-variant-alternates: historical-forms", False),
    "aalt": ("access to all alternates, for glyph pickers", "", False),
}
AXES = {
    "wght": ("weight", "font-weight: {value}"), "wdth": ("width", "font-stretch: {value}%"),
    "slnt": ("slant", "font-style: oblique {value}deg"), "ital": ("italic", "font-style: italic"),
    "opsz": ("optical size", "font-optical-sizing: auto"),
}
NUMBERED = ("ss", "cv")


def numbered_name(font, record):
    """the designer's own name for a stylistic set or character variant, when the font stores one."""
    params = getattr(record.Feature, "FeatureParams", None)
    name_id = getattr(params, "UINameID", None) or getattr(params, "FeatUILabelNameID", None)
    return tl.name_of(font, name_id) if name_id else ""


def collect(font):
    """features in the font as {tag: designer name}, from gsub and gpos."""
    found = {}
    for table in ("GSUB", "GPOS"):
        if table in font and font[table].table.FeatureList:
            for record in font[table].table.FeatureList.FeatureRecord:
                found.setdefault(record.FeatureTag, "")
                if record.FeatureTag[:2] in NUMBERED and not found[record.FeatureTag]:
                    found[record.FeatureTag] = numbered_name(font, record)
    return dict(sorted(found.items()))


def explain(tag, given_name):
    """(meaning, css, on by default) for any tag."""
    if tag[:2] in NUMBERED and tag[2:].isdigit():
        kind = "stylistic set" if tag.startswith("ss") else "character variant"
        label = f"{kind} {int(tag[2:])}" + (f": {given_name}" if given_name else " (unnamed; try it and look)")
        return label, f"font-feature-settings: \"{tag}\"", False
    return FEATURES.get(tag, ("", f"font-feature-settings: \"{tag}\"", False))


def print_features(font):
    features = collect(font)
    if not features:
        print("this font has no opentype features.")
        return features
    print(f"{'tag':<5} {'default':<8} what it does  ->  css")
    for tag, given in features.items():
        meaning, css, default = explain(tag, given)
        print(f"{tag:<5} {'on' if default else 'off':<8} {meaning or 'see the font documentation'}"
              + (f"  ->  {css};" if css else ""))
    return features


def print_axes(font):
    if "fvar" not in font:
        return
    print("\nvariable axes")
    for axis in font["fvar"].axes:
        name, css = AXES.get(axis.axisTag, ("custom axis", "font-variation-settings: \"" + axis.axisTag + "\" {value}"))
        example = css.format(value=tl.fmt(axis.defaultValue))
        print(f"{axis.axisTag:<5} {name}: {tl.fmt(axis.minValue)} to {tl.fmt(axis.maxValue)}, default "
              f"{tl.fmt(axis.defaultValue)}  ->  {example};")


def utility_css(features):
    """classes for the optional features. font-feature-settings lines are merged through variables,
    because a second font-feature-settings declaration replaces the first one entirely."""
    lines, low_level = [], []
    for tag, given in features.items():
        meaning, css, default = explain(tag, given)
        if default or not css or tag == "aalt":
            continue
        if css.startswith("font-feature-settings"):
            low_level.append(tag)
        else:
            lines.append(f".{tag} {{ {css}; }}  /* {meaning} */")
    if low_level:
        variables = ", ".join(f"\"{t}\" var(--{t}, 0)" for t in low_level)
        lines.append("\n/* low-level features share one declaration, re-evaluated on every element; "
                     "a class switches its variable on for itself and its children */")
        lines.append(f"* {{ font-feature-settings: {variables}; }}")
        lines += [f".{t} {{ --{t}: 1; }}" for t in low_level]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="opentype features of a font and the css to enable them")
    parser.add_argument("font")
    parser.add_argument("--css", action="store_true", help="print utility classes for the optional features")
    args = parser.parse_args()
    font = tl.load_font(args.font)
    if args.css:
        print(utility_css(collect(font)) or "/* no optional features in this font */")
        return
    print(f"{tl.family_name(font)} {tl.style_name(font)}\n")
    print_features(font)
    print_axes(font)
    print("\nprefer the font-variant-* properties: they combine. font-feature-settings replaces the whole list each "
          "time it is set, so use it only for features without a property (stylistic sets, case, cpsp).")


if __name__ == "__main__":
    main()
