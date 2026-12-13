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
FORMAT_ORDER = ("woff2", "woff", "truetype", "opentype")  # smallest first; the browser takes the first it supports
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
    metrics = tl.metrics(font)
    return {"path": path, "family": tl.family_name(font), "weight": weight_text, "sort": weight_number,
            "italic": metrics.italic, "monospace": metrics.monospace, "format": FORMATS[extension],
            "variable": "fvar" in font}


def group_faces(files):
    """one face per family, weight and style, its files best format first. the same face as
    woff2 and ttf must become one rule with two sources: two rules for one face override
    each other, and the later one (often the bigger ttf) is what the browser downloads."""
    faces = {}
    for item in files:
        key = (item["family"], item["weight"], item["italic"])
        faces.setdefault(key, []).append(item)
    out = []
    for files_of_face in faces.values():
        files_of_face.sort(key=lambda f: FORMAT_ORDER.index(f["format"]))
        out.append({**files_of_face[0], "sources": files_of_face})
    out.sort(key=lambda f: (f["family"], f["italic"], f["sort"]))
    return out


def url_for(base_url, path):
    return base_url.rstrip("/") + "/" + os.path.basename(path)


def rule(face, base_url, display, latin):
    sources = [f'url("{url_for(base_url, s["path"])}") format("{s["format"]}")' for s in face["sources"]]
    src = sources[0] if len(sources) == 1 else ",\n       ".join(sources)
    lines = ["@font-face {", f'  font-family: "{face["family"]}";', f"  src: {src};",
             f"  font-weight: {face['weight']};", f"  font-style: {'italic' if face['italic'] else 'normal'};",
             f"  font-display: {display};"]
    if latin:
        lines.append(f"  unicode-range: {LATIN_RANGE};")
    return "\n".join(lines + ["}"])


def hints(faces, base_url, latin):
    """notes on stderr: preload, conversion, subsetting."""
    out = []
    upright = [f for f in faces if f["format"] == "woff2" and not f["italic"]
               and (f["variable"] or f["sort"] == REGULAR_WEIGHT)]
    # prefer a text face: preloading a code font because it sorted first wastes the preload
    upright.sort(key=lambda f: f["monospace"])
    if upright:
        url = url_for(base_url, upright[0]["path"])
        out.append(f'preload one face, the one used for body text (here probably {upright[0]["family"]}): '
                   f'<link rel="preload" href="{url}" as="font" type="font/woff2" crossorigin>')
    for face in faces:
        if face["format"] != "woff2":
            source = face["path"]
            target = os.path.splitext(source)[0] + ".woff2"
            out.append(f"{os.path.basename(source)} has no woff2 version; convert it: pyftsubset \"{source}\" "
                       f"--flavor=woff2 --layout-features='*' --name-IDs='*' --unicodes='*' --output-file=\"{target}\" "
                       "(needs: pip install fonttools brotli), then list it first in src")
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
    files = [f for f in (describe(p) for p in tl.walk(args.paths, tuple(FORMATS))) if f]
    if not files:
        tl.fail("no font files found (.woff2, .woff, .ttf, .otf)")
    faces = group_faces(files)
    print("\n\n".join(rule(face, args.url, args.display, args.latin) for face in faces))
    for note in hints(faces, args.url, args.latin):
        print(f"# {note}", file=sys.stderr)


if __name__ == "__main__":
    main()
