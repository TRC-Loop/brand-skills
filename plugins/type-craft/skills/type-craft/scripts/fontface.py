#!/usr/bin/env python3
"""write @font-face rules for self-hosted font files.

usage: fontface.py FILE_OR_FOLDER [...] [--url /fonts/] [--display swap] [--latin]

reads family, weight and style from each file, so the css matches the fonts.
also prints a preload tag for the regular face and, for files that are not
woff2, the command that converts them. needs fontTools.
"""
import argparse
import os
import sys

import typelib as tl

FORMATS = {".woff2": "woff2", ".woff": "woff", ".ttf": "truetype", ".otf": "opentype"}
DISPLAY_VALUES = ("swap", "optional", "fallback", "block", "auto")
REGULAR_WEIGHT = 400
# the "latin" subset as served by google fonts
LATIN_RANGE = ("U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, "
               "U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD")


def weight_of(font):
    """a single weight, or a range for a variable font with a wght axis."""
    if "fvar" in font:
        for axis in font["fvar"].axes:
            if axis.axisTag == "wght":
                return f"{tl.fmt(axis.minValue)} {tl.fmt(axis.maxValue)}", REGULAR_WEIGHT
    weight = getattr(font.get("OS/2"), "usWeightClass", REGULAR_WEIGHT)
    return str(weight), weight


def describe(path):
    extension = os.path.splitext(path)[1].lower()
    if extension not in FORMATS:
        return None
    font = tl.load_font(path)
    weight_text, weight_number = weight_of(font)
    return {"path": path, "family": tl.family_name(font), "weight": weight_text, "sort": weight_number,
            "italic": tl.metrics(font).italic, "format": FORMATS[extension], "variable": "fvar" in font}


def rule(face, base_url, display, latin):
    url = base_url.rstrip("/") + "/" + os.path.basename(face["path"])
    lines = ["@font-face {", f'  font-family: "{face["family"]}";',
             f'  src: url("{url}") format("{face["format"]}");',
             f"  font-weight: {face['weight']};", f"  font-style: {'italic' if face['italic'] else 'normal'};",
             f"  font-display: {display};"]
    if latin:
        lines.append(f"  unicode-range: {LATIN_RANGE};")
    return "\n".join(lines + ["}"])


def hints(faces, base_url, latin):
    """notes on stderr: preload, conversion, subsetting."""
    out = []
    regular = next((f for f in faces if f["format"] == "woff2" and not f["italic"]
                    and (f["variable"] or f["sort"] == REGULAR_WEIGHT)), None)
    if regular:
        url = base_url.rstrip("/") + "/" + os.path.basename(regular["path"])
        out.append(f'preload only the face used for body text: <link rel="preload" href="{url}" as="font" '
                   'type="font/woff2" crossorigin>')
    for face in faces:
        if face["format"] != "woff2":
            name = os.path.splitext(os.path.basename(face["path"]))[0]
            out.append(f"{os.path.basename(face['path'])} is not woff2; convert it: pyftsubset \"{face['path']}\" "
                       f"--flavor=woff2 --layout-features='*' --name-IDs='*' --unicodes='*' --output-file=\"{name}.woff2\" "
                       "(needs: pip install fonttools brotli)")
    if latin:
        out.append("unicode-range only tells the browser when to download; to shrink the file, subset it with "
                   "pyftsubset --unicodes=<the same range>")
    if len({f['family'] for f in faces}) == 1 and len(faces) > 4 and not any(f["variable"] for f in faces):
        out.append(f"{len(faces)} static files for one family; load only the weights the design uses, "
                   "or one variable font")
    return out


def main():
    parser = argparse.ArgumentParser(description="write @font-face rules for font files")
    parser.add_argument("paths", nargs="+", help="font files or folders")
    parser.add_argument("--url", default="/fonts/", help="url prefix where the files are served")
    parser.add_argument("--display", choices=DISPLAY_VALUES, default="swap")
    parser.add_argument("--latin", action="store_true", help="add the latin unicode-range")
    args = parser.parse_args()
    faces = [f for f in (describe(p) for p in tl.walk(args.paths, tuple(FORMATS))) if f]
    if not faces:
        tl.fail("no font files found (.woff2, .woff, .ttf, .otf)")
    faces.sort(key=lambda f: (f["family"], f["italic"], f["sort"], f["format"] != "woff2"))
    print("\n\n".join(rule(face, args.url, args.display, args.latin) for face in faces))
    for note in hints(faces, args.url, args.latin):
        print(f"# {note}", file=sys.stderr)


if __name__ == "__main__":
    main()
