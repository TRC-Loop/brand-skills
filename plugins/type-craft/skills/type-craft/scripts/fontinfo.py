#!/usr/bin/env python3
"""report what a font file contains and how it will behave on a page.

usage: fontinfo.py FONT [--json]

prints proportions (x-height, cap height), vertical metrics, average width,
variable axes, opentype features, ligatures, kerning and language coverage,
with a starting line height and size advice derived from the numbers.
needs fontTools.
"""
import argparse
import json
import os
import sys

import typelib as tl

FEATURE_NAMES = {
    "kern": "kerning", "liga": "standard ligatures", "dlig": "discretionary ligatures", "clig": "contextual ligatures",
    "calt": "contextual alternates", "tnum": "tabular figures", "pnum": "proportional figures",
    "lnum": "lining figures", "onum": "oldstyle figures", "smcp": "small caps", "c2sc": "caps to small caps",
    "frac": "fractions", "zero": "slashed zero", "case": "case-sensitive forms", "sups": "superscript",
    "subs": "subscript", "ordn": "ordinals", "cpsp": "capital spacing", "salt": "stylistic alternates",
    "swsh": "swashes", "locl": "localized forms", "ccmp": "glyph composition", "mark": "mark positioning",
    "mkmk": "mark to mark", "numr": "numerators", "dnom": "denominators", "titl": "titling forms",
    "hist": "historical forms", "aalt": "access all alternates", "sinf": "scientific inferiors",
}
COVERAGE_SETS = {
    "basic latin": "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?'\"()-&@",
    "german": "ÄÖÜäöüßẞ„“‚‘–",
    "western european": "ÀÁÂÃÄÅÆÇÈÉÊËÌÍÎÏÑÒÓÔÕÖØÙÚÛÜÝàáâãäåæçèéêëìíîïñòóôõöøùúûüýÿŒœ¿¡«»",
    "central european": "ĄĆĘŁŃÓŚŹŻąćęłńśźżČĎĚŇŘŠŤŮŽčďěňřšťůžŐŰőű",
    "typographic punctuation": "‘’“”–—…•·×€",
    "cyrillic": "АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдежзийклмнопрстуфхцчшщъыьэюя",
    "greek": "ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩαβγδεζηθικλμνξοπρστυφχψω",
}
EMBEDDING_MASK = 0x000E
EMBEDDING = ((0x0002, "restricted: the font may not be embedded"), (0x0004, "preview and print embedding only"),
             (0x0008, "editable embedding allowed"))
LARGE_X_HEIGHT = 0.52
SMALL_X_HEIGHT = 0.46
MAX_LIGATURES_SHOWN = 16
MAX_MISSING_SHOWN = 12
BASE_LINE_HEIGHT = 1.5
X_HEIGHT_REFERENCE = 0.5
LINE_HEIGHT_PER_X = 1.2
WIDE_AVERAGE, NARROW_AVERAGE = 0.52, 0.43


def feature_tags(font):
    tags = {}
    for table in ("GSUB", "GPOS"):
        if table in font and font[table].table.FeatureList:
            for record in font[table].table.FeatureList.FeatureRecord:
                tags[record.FeatureTag] = table
    return dict(sorted(tags.items()))


def describe_feature(tag):
    if tag.startswith("ss") and tag[2:].isdigit():
        return f"stylistic set {int(tag[2:])}"
    if tag.startswith("cv") and tag[2:].isdigit():
        return f"character variant {int(tag[2:])}"
    return FEATURE_NAMES.get(tag, "")


def ligatures(font, tags=("liga", "dlig")):
    """glyph sequences replaced by ligatures, per feature tag."""
    found = {tag: [] for tag in tags}
    gsub = font.get("GSUB")
    if gsub is None or not gsub.table.FeatureList:
        return found
    for record in gsub.table.FeatureList.FeatureRecord:
        if record.FeatureTag not in found:
            continue
        for index in record.Feature.LookupListIndex:
            for sub in gsub.table.LookupList.Lookup[index].SubTable:
                sub = getattr(sub, "ExtSubTable", sub)
                for first, items in getattr(sub, "ligatures", {}).items():
                    for item in items:
                        sequence = "+".join([first] + list(item.Component))
                        if sequence not in found[record.FeatureTag]:
                            found[record.FeatureTag].append(sequence)
    return found


def axes(font):
    if "fvar" not in font:
        return []
    return [{"tag": a.axisTag, "min": a.minValue, "default": a.defaultValue, "max": a.maxValue} for a in font["fvar"].axes]


def coverage(font):
    cmap = font.getBestCmap()
    return {name: [c for c in chars if ord(c) not in cmap] for name, chars in COVERAGE_SETS.items()}


def figure_style(font):
    widths = {tl.advance(font, g) for g in (tl.glyph_for(font, c) for c in "0123456789") if g}
    return "tabular (equal width)" if len(widths) == 1 else "proportional" if widths else "none"


def embedding(font):
    """what the font's own embedding flag (os/2 fsType) allows."""
    flag = getattr(font.get("OS/2"), "fsType", 0) & EMBEDDING_MASK
    return next((label for bit, label in EMBEDDING if flag & bit), "installable: no embedding restriction set")


def suggested_line_height(x_ratio):
    """taller x-height fills the line more, so it needs more leading."""
    return round((BASE_LINE_HEIGHT + (x_ratio - X_HEIGHT_REFERENCE) * LINE_HEIGHT_PER_X) * 20) / 20


def advice(m, x_ratio):
    notes = []
    if x_ratio >= LARGE_X_HEIGHT:
        notes.append("large x-height: reads big and clear at small sizes; give it a little more line height")
    elif x_ratio <= SMALL_X_HEIGHT:
        notes.append("small x-height: looks smaller than its font size; set it 1 to 2px larger than you would another font")
    width = m.avg_width / m.upm
    if width >= WIDE_AVERAGE:
        notes.append("wide letters: fewer characters per line, so allow a wider column or a smaller size")
    elif width <= NARROW_AVERAGE and not m.monospace:
        notes.append("narrow letters: more characters per line, so narrow the column to keep lines under about 75 characters")
    notes.append(f"start body text at line-height {tl.fmt(suggested_line_height(x_ratio))}; "
                 f"a 66-character line is about {tl.fmt(66 * width, 1)}em wide")
    return notes


def collect(path):
    font = tl.load_font(path)
    m = tl.metrics(font)
    os2, hhea = font.get("OS/2"), font["hhea"]
    kerning = tl.Kerning(font)
    x_ratio = m.x_height / m.upm
    return {
        "file": os.path.basename(path), "bytes": os.path.getsize(path),
        "family": tl.family_name(font), "style": tl.style_name(font),
        "outlines": "cff (postscript)" if "CFF " in font or "CFF2" in font else "truetype",
        "glyphs": len(font.getGlyphOrder()), "unitsPerEm": m.upm, "weight": m.weight,
        "italic": m.italic, "monospace": m.monospace,
        "xHeight": m.x_height, "capHeight": m.cap_height,
        "xHeightRatio": round(x_ratio, 3), "capHeightRatio": round(m.cap_height / m.upm, 3),
        "xToCap": round(m.x_height / m.cap_height, 3) if m.cap_height else None,
        "ascenderHeight": tl.top_of(font, "b"), "descenderDepth": -(tl.char_bounds(font, "p") or (0, 0))[1],
        "avgWidthRatio": round(m.avg_width / m.upm, 3),
        "vertical": {
            "used": m.source, "ascent": m.ascent, "descent": m.descent, "lineGap": m.line_gap,
            "hhea": [hhea.ascent, hhea.descent, hhea.lineGap],
            "typo": [os2.sTypoAscender, os2.sTypoDescender, os2.sTypoLineGap] if os2 is not None else None,
            "win": [os2.usWinAscent, os2.usWinDescent] if os2 is not None else None,
            "normalLineHeight": round((m.ascent + m.descent + m.line_gap) / m.upm, 3),
        },
        "axes": axes(font), "features": feature_tags(font), "ligatures": ligatures(font),
        "kerning": kerning.kind, "figures": figure_style(font), "embedding": embedding(font),
        "license": tl.name_of(font, 13)[:160], "licenseUrl": tl.name_of(font, 14),
        "missing": coverage(font), "advice": advice(m, x_ratio),
    }


def print_report(info):
    v = info["vertical"]
    upm = info["unitsPerEm"]
    rows = [
        ("family", f"{info['family']} {info['style']}"),
        ("file", f"{info['file']}, {info['bytes'] / 1024:.0f} kB, {info['outlines']}, {info['glyphs']} glyphs"),
        ("weight", f"{info['weight']}{', italic' if info['italic'] else ''}{', monospace' if info['monospace'] else ''}"),
        ("units per em", upm),
        ("x-height", f"{tl.fmt(info['xHeight'])} = {info['xHeightRatio']} em, {info['xToCap']} of cap height"),
        ("cap height", f"{tl.fmt(info['capHeight'])} = {info['capHeightRatio']} em"),
        ("ascender, descender", f"{tl.fmt(info['ascenderHeight'])} / {tl.fmt(info['descenderDepth'])} (letters b and p)"),
        ("average width", f"{info['avgWidthRatio']} em (weighted by letter frequency)"),
        ("line metrics", f"{v['used']}: ascent {tl.fmt(v['ascent'])}, descent {tl.fmt(v['descent'])}, gap {tl.fmt(v['lineGap'])}; "
                         f"line-height: normal is {v['normalLineHeight']}"),
        ("figures", info["figures"]),
        ("kerning", info["kerning"]),
        ("embedding flag", info["embedding"]),
        ("license (in file)", (info["license"] + (" ..." if len(info["license"]) == 160 else "")) or "none stated"),
        ("license url", info["licenseUrl"] or "none stated"),
    ]
    for label, value in rows:
        print(f"{label:<20} {value}")
    if info["axes"]:
        print(f"{'variable axes':<20} " + ", ".join(f"{a['tag']} {tl.fmt(a['min'])}..{tl.fmt(a['max'])}" for a in info["axes"]))
    print("\nopentype features")
    for tag, table in info["features"].items():
        print(f"  {tag}  {describe_feature(tag)}".rstrip())
    if not info["features"]:
        print("  none")
    for tag, items in info["ligatures"].items():
        if items:
            more = f" and {len(items) - MAX_LIGATURES_SHOWN} more" if len(items) > MAX_LIGATURES_SHOWN else ""
            print(f"\n{tag} ligatures: " + ", ".join(items[:MAX_LIGATURES_SHOWN]) + more)
    print("\nlanguage coverage")
    for name, missing in info["missing"].items():
        if not missing:
            status = "complete"
        elif len(missing) == len(COVERAGE_SETS[name]):
            status = "not covered"
        else:
            status = "missing " + " ".join(missing[:MAX_MISSING_SHOWN]) + (" ..." if len(missing) > MAX_MISSING_SHOWN else "")
        print(f"  {name:<24} {status}")
    print("\nadvice")
    for note in info["advice"]:
        print(f"  - {note}")


def main():
    parser = argparse.ArgumentParser(description="report on a font file")
    parser.add_argument("font")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    info = collect(args.font)
    if args.json:
        json.dump(info, sys.stdout, indent=2, ensure_ascii=False)
        print()
    else:
        print_report(info)


if __name__ == "__main__":
    main()
