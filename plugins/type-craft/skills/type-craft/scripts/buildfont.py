#!/usr/bin/env python3
"""build a working font file from one svg per glyph.

usage: buildfont.py GLYPH_FOLDER [-o MyFont.ttf] [--kerning kern.json]

the folder holds font.json and the glyph drawings:
  u0041.svg          the letter A (hex code point; anything after a dash is ignored: u0041-A.svg)
  u0066_u0069.svg    a ligature that replaces f followed by i

each svg uses the same vertical frame: viewBox="0 0 WIDTH HEIGHT" where HEIGHT is the
distance from ascender to descender and the baseline sits at y = ascender. WIDTH is the
advance width, so the empty space left and right of the drawing is the side bearing.
shapes must be filled outlines (convert strokes to outlines in your editor first).

font.json: {"family", "style", "unitsPerEm", "ascender", "descender", "xHeight", "capHeight",
            "lineGap", "weight", "spaceWidth", "kerning": {"AV": -80}}
writes a .ttf, plus a .woff2 when the brotli package is installed. needs fontTools.
"""
import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

import typelib as tl

DEFAULTS = {"family": "Untitled", "style": "Regular", "unitsPerEm": 1000, "ascender": 800, "descender": -200,
            "xHeight": 500, "capHeight": 700, "lineGap": 0, "weight": 400, "spaceWidth": None, "kerning": {},
            "version": "1.000", "designer": "", "license": ""}
SPACE_SHARE = 0.25
NOTDEF_SHARE = 0.5
NOTDEF_INSET = 0.08
CURVE_ERROR_SHARE = 0.001
STEM_NAME = re.compile(r"^u([0-9a-fA-F]{4,6})((?:_u[0-9a-fA-F]{4,6})*)(?:-.*)?$")
TRANSFORM_RE = re.compile(r"(matrix|translate|scale|rotate)\s*\(([^)]*)\)")
NUMBER_RE = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")
SHAPES = ("path", "rect", "circle", "ellipse", "polygon")
NO_PAINT = ("none", "transparent")
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
USE_TYPO_AND_REGULAR = (1 << 7) | (1 << 6)


def local(tag):
    return tag.rsplit("}", 1)[-1]


def numbers(text):
    return [float(n) for n in NUMBER_RE.findall(text or "")]


def multiply(m, n):
    return (m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1], m[0] * n[2] + m[2] * n[3],
            m[1] * n[2] + m[3] * n[3], m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5])


def one_transform(name, a):
    if name == "matrix" and len(a) == 6:
        return tuple(a)
    if name == "translate" and a:
        return (1, 0, 0, 1, a[0], a[1] if len(a) > 1 else 0)
    if name == "scale" and a:
        return (a[0], 0, 0, a[1] if len(a) > 1 else a[0], 0, 0)
    if name == "rotate" and a:
        cos, sin = math.cos(math.radians(a[0])), math.sin(math.radians(a[0]))
        turn = (cos, sin, -sin, cos, 0, 0)
        if len(a) == 3:
            return multiply(multiply((1, 0, 0, 1, a[1], a[2]), turn), (1, 0, 0, 1, -a[1], -a[2]))
        return turn
    return IDENTITY


def parse_transform(text):
    matrix = IDENTITY
    for name, raw in TRANSFORM_RE.findall(text or ""):
        matrix = multiply(matrix, one_transform(name, numbers(raw)))
    return matrix


def style_of(el, inherited):
    """fill and stroke as they apply to this element."""
    style = dict(inherited)
    own = dict(el.attrib)
    for part in own.get("style", "").split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            own[key.strip()] = value.strip()
    style.update({k: own[k] for k in ("fill", "stroke") if k in own})
    return style


def shape_path(el):
    """path data for a path or a basic shape."""
    tag, a = local(el.tag), el.attrib
    num = lambda key: float(NUMBER_RE.match(a.get(key, "0") or "0").group())  # noqa: E731
    if tag == "path":
        return a.get("d", "")
    if tag == "rect":
        x, y, w, h = num("x"), num("y"), num("width"), num("height")
        return f"M{x} {y}H{x + w}V{y + h}H{x}Z"
    if tag in ("circle", "ellipse"):
        rx = num("r") if tag == "circle" else num("rx")
        ry = num("r") if tag == "circle" else num("ry")
        cx, cy = num("cx"), num("cy")
        return f"M{cx - rx} {cy}A{rx} {ry} 0 1 0 {cx + rx} {cy}A{rx} {ry} 0 1 0 {cx - rx} {cy}Z"
    points = numbers(a.get("points", ""))
    pairs = [f"{points[i]} {points[i + 1]}" for i in range(0, len(points) - 1, 2)]
    return "M" + "L".join(pairs) + "Z" if len(pairs) > 2 else ""


def collect_shapes(el, matrix, inherited, out, problems):
    """walk the svg and gather (path data, matrix) for every filled shape."""
    tag = local(el.tag)
    if tag in ("defs", "clipPath", "mask", "metadata", "title", "desc", "style"):
        return
    style = style_of(el, inherited)
    matrix = multiply(matrix, parse_transform(el.get("transform")))
    if tag in SHAPES:
        filled = style.get("fill", "black") not in NO_PAINT
        stroked = style.get("stroke", "none") not in NO_PAINT
        if stroked:
            problems.append("has stroked shapes; a font stores filled outlines only, so convert strokes to "
                            "outlines (inkscape: path > stroke to path)")
        if filled and shape_path(el):
            out.append((shape_path(el), matrix))
    for child in el:
        collect_shapes(child, matrix, style, out, problems)


def flatten(segments):
    """rough polygon of one recorded contour, for area and containment tests."""
    points = []
    for op, args in segments:
        if op in ("moveTo", "lineTo"):
            points.append(args[0])
        elif op in ("curveTo", "qCurveTo"):
            start = points[-1]
            controls = [start] + [p for p in args if p is not None]
            for i in range(1, 7):
                t = i / 6
                points.append(de_casteljau(controls, t))
    return points


def de_casteljau(points, t):
    while len(points) > 1:
        points = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(points, points[1:])]
    return points[0]


def area(points):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(points, points[1:] + points[:1])) / 2


def inside(point, polygon):
    hit, j = False, len(polygon) - 1
    for i in range(len(polygon)):
        (xi, yi), (xj, yj) = polygon[i], polygon[j]
        if (yi > point[1]) != (yj > point[1]) and point[0] < (xj - xi) * (point[1] - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def split_contours(recording):
    contours, current = [], []
    for op, args in recording:
        if op == "moveTo" and current:
            contours.append(current)
            current = []
        if op not in ("closePath", "endPath"):
            current.append((op, args))
    return contours + ([current] if current else [])


def draw_contours(contours, pen):
    """replay contours so outer shapes run clockwise and holes counter-clockwise (truetype rule)."""
    from fontTools.pens.reverseContourPen import ReverseContourPen
    polygons = [flatten(c) for c in contours]
    for index, (contour, polygon) in enumerate(zip(contours, polygons)):
        if len(polygon) < 3:
            continue
        depth = sum(1 for other, shape in enumerate(polygons) if other != index and len(shape) > 2 and inside(polygon[0], shape))
        want_clockwise = depth % 2 == 0
        is_clockwise = area(polygon) < 0
        target = pen if want_clockwise == is_clockwise else ReverseContourPen(pen)
        for op, args in contour:
            getattr(target, op)(*args)
        target.closePath()


class GlyphSource:
    """one svg file turned into font-unit contours."""

    def __init__(self, path, config):
        self.path, self.problems = path, []
        try:
            root = ET.parse(path).getroot()
        except ET.ParseError as exc:
            tl.fail(f"{os.path.basename(path)} is not valid svg: {exc}")
        box = numbers(root.get("viewBox", ""))
        if len(box) != 4 or box[2] <= 0 or box[3] <= 0:
            tl.fail(f"{os.path.basename(path)} needs viewBox=\"0 0 WIDTH HEIGHT\"")
        ascender, descender = config["ascender"], config["descender"]
        scale = (ascender - descender) / box[3]
        self.advance = round(box[2] * scale)
        # svg y grows downward from the ascender line; font y grows upward from the baseline
        frame = (scale, 0, 0, -scale, -box[0] * scale, ascender + box[1] * scale)
        shapes = []
        collect_shapes(root, IDENTITY, {}, shapes, self.problems)
        self.contours = self.record(shapes, frame)
        if not self.contours:
            self.problems.append("has no filled shapes")
        elif not shapes:
            self.problems.append("is empty")

    def record(self, shapes, frame):
        from fontTools.pens.recordingPen import RecordingPen
        from fontTools.pens.transformPen import TransformPen
        from fontTools.svgLib.path import parse_path
        contours = []
        for data, matrix in shapes:
            pen = RecordingPen()
            try:
                parse_path(data, TransformPen(pen, multiply(frame, matrix)))
            except Exception as exc:  # the svg path parser raises several unrelated types
                self.problems.append(f"has path data that cannot be read ({exc})")
                continue
            contours += split_contours(pen.value)
        return contours

    def glyph(self, upm):
        from fontTools.pens.cu2quPen import Cu2QuPen
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        pen = TTGlyphPen(None)
        draw_contours(self.contours, Cu2QuPen(pen, max_err=upm * CURVE_ERROR_SHARE))
        return pen.glyph()


def glyph_name(code):
    char = chr(code)
    return char if char.isascii() and char.isalpha() else f"uni{code:04X}"


def read_config(folder):
    path = os.path.join(folder, "font.json")
    config = dict(DEFAULTS)
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as handle:
                config.update(json.load(handle))
        except ValueError as exc:
            tl.fail(f"font.json is not valid json: {exc}")
    else:
        print("note: no font.json in the folder; using defaults (1000 units per em, ascender 800, descender -200)", file=sys.stderr)
    if config["ascender"] <= 0 or config["descender"] >= 0 or config["unitsPerEm"] <= 0:
        tl.fail("font.json: ascender must be above 0, descender below 0, unitsPerEm above 0")
    return config


def read_sources(folder, config):
    """(single glyphs by code point, ligatures by code sequence)."""
    singles, ligatures = {}, {}
    for name in sorted(os.listdir(folder)):
        stem, extension = os.path.splitext(name)
        match = STEM_NAME.match(stem)
        if extension.lower() != ".svg":
            continue
        if not match:
            print(f"note: skipped {name}; glyph files are named by code point, like u0041.svg", file=sys.stderr)
            continue
        codes = [int(match.group(1), 16)] + [int(c[1:], 16) for c in match.group(2).split("_") if c]
        source = GlyphSource(os.path.join(folder, name), config)
        for problem in source.problems:
            print(f"warning: {name} {problem}", file=sys.stderr)
        if not source.contours:
            print(f"warning: {name} left out of the font, nothing to draw", file=sys.stderr)
        elif len(codes) == 1:
            singles[codes[0]] = source
        else:
            ligatures[tuple(codes)] = source
    if not singles:
        tl.fail("no glyph files found; expected files like u0041.svg (hex code point) in the folder")
    return singles, ligatures


def notdef_glyph(config):
    """the box shown for missing characters."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    width, top = config["unitsPerEm"] * NOTDEF_SHARE, config["capHeight"]
    inset = config["unitsPerEm"] * NOTDEF_INSET
    pen = TTGlyphPen(None)
    for points in ([(inset, 0), (inset, top), (width - inset, top), (width - inset, 0)],
                   [(2 * inset, inset), (width - 2 * inset, inset), (width - 2 * inset, top - inset), (2 * inset, top - inset)]):
        pen.moveTo(points[0])
        for point in points[1:]:
            pen.lineTo(point)
        pen.closePath()
    return pen.glyph(), round(width)


def empty_glyph():
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    return TTGlyphPen(None).glyph()


def kerning_pairs(config, extra_path):
    """two-character keys mapped to units; an extra file is scaled to this font's units per em."""
    pairs = dict(config.get("kerning") or {})
    if extra_path:
        try:
            with open(extra_path, encoding="utf-8") as handle:
                extra = json.load(handle)
        except (OSError, ValueError) as exc:
            tl.fail(f"cannot read kerning file: {exc}")
        factor = config["unitsPerEm"] / extra.get("unitsPerEm", config["unitsPerEm"])
        pairs.update({k: round(v * factor) for k, v in extra.get("kerning", {}).items()})
    return pairs


def feature_code(names, ligatures, pairs):
    """opentype feature source for ligatures and kerning."""
    blocks, skipped = [], []
    if ligatures:
        rules = [f"  sub {' '.join(names[c] for c in codes)} by {'_'.join(names[c] for c in codes)};"
                 for codes in ligatures if all(c in names for c in codes)]
        if rules:
            blocks.append("feature liga {\n" + "\n".join(rules) + "\n} liga;")
    rules = []
    for pair, value in pairs.items():
        if len(pair) == 2 and ord(pair[0]) in names and ord(pair[1]) in names and value:
            rules.append(f"  pos {names[ord(pair[0])]} {names[ord(pair[1])]} {int(value)};")
        elif value:
            skipped.append(pair)
    if rules:
        blocks.append("feature kern {\n" + "\n".join(rules) + "\n} kern;")
    return "\n\n".join(blocks), skipped


def assemble(config, singles, ligatures, pairs):
    from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
    from fontTools.fontBuilder import FontBuilder
    upm = config["unitsPerEm"]
    names = {code: glyph_name(code) for code in singles}
    notdef, notdef_width = notdef_glyph(config)
    glyphs, advances = {".notdef": notdef}, {".notdef": notdef_width}
    if 0x20 not in singles:
        names[0x20] = "space"
        glyphs["space"] = empty_glyph()
        advances["space"] = round(config["spaceWidth"] or upm * SPACE_SHARE)
    for code, source in singles.items():
        glyphs[names[code]], advances[names[code]] = source.glyph(upm), source.advance
    for codes, source in ligatures.items():
        if all(c in names for c in codes):
            name = "_".join(names[c] for c in codes)
            glyphs[name], advances[name] = source.glyph(upm), source.advance
        else:
            print("warning: ligature skipped, its parts are not all in the font: "
                  + " ".join(f"u{c:04X}" for c in codes), file=sys.stderr)
    builder = FontBuilder(upm, isTTF=True)
    builder.setupGlyphOrder(list(glyphs))
    builder.setupCharacterMap({code: name for code, name in names.items()})
    builder.setupGlyf(glyphs)
    glyf = builder.font["glyf"]
    builder.setupHorizontalMetrics({n: (advances[n], getattr(glyf[n], "xMin", 0) if glyf[n].numberOfContours else 0)
                                    for n in glyphs})
    top = max([config["ascender"]] + [glyf[n].yMax for n in glyphs if glyf[n].numberOfContours])
    bottom = min([config["descender"]] + [glyf[n].yMin for n in glyphs if glyf[n].numberOfContours])
    builder.setupHorizontalHeader(ascent=config["ascender"], descent=config["descender"], lineGap=config["lineGap"])
    builder.setupNameTable({"familyName": config["family"], "styleName": config["style"],
                            "version": f"Version {config['version']}", "designer": config["designer"],
                            "licenseDescription": config["license"]})
    builder.setupOS2(sTypoAscender=config["ascender"], sTypoDescender=config["descender"],
                     sTypoLineGap=config["lineGap"], usWinAscent=top, usWinDescent=-bottom,
                     sxHeight=config["xHeight"], sCapHeight=config["capHeight"], usWeightClass=config["weight"],
                     fsSelection=USE_TYPO_AND_REGULAR, version=4)
    builder.setupPost()
    code, skipped = feature_code(names, ligatures, pairs)
    if code:
        addOpenTypeFeaturesFromString(builder.font, code)
    if skipped:
        print(f"warning: kerning pairs skipped (glyph missing or key is not two characters): {' '.join(skipped)}", file=sys.stderr)
    return builder.font, len(glyphs)


def save_woff2(font, path):
    try:
        import brotli  # noqa: F401
    except ImportError:
        print("note: woff2 not written; it needs the brotli package (pip install brotli). the .ttf is complete.", file=sys.stderr)
        return None
    font.flavor = "woff2"
    font.save(path)
    font.flavor = None
    return path


def main():
    parser = argparse.ArgumentParser(description="build a font from svg glyphs")
    parser.add_argument("folder", help="folder with font.json and uXXXX.svg files")
    parser.add_argument("-o", "--output", help="output .ttf path, default <family>-<style>.ttf")
    parser.add_argument("--kerning", help="json with a kerning map, for example from kerncheck.py --suggest -o")
    args = parser.parse_args()
    tl.require_fonttools()
    if not os.path.isdir(args.folder):
        tl.fail(f"no such folder: {args.folder}")
    config = read_config(args.folder)
    singles, ligatures = read_sources(args.folder, config)
    font, count = assemble(config, singles, ligatures, kerning_pairs(config, args.kerning))
    output = args.output or f"{config['family'].replace(' ', '')}-{config['style'].replace(' ', '')}.ttf"
    os.makedirs(os.path.dirname(os.path.abspath(output)), exist_ok=True)
    font.save(output)
    print(f"wrote {output} ({count} glyphs, {os.path.getsize(output)} bytes)")
    woff2 = save_woff2(font, os.path.splitext(output)[0] + ".woff2")
    if woff2:
        print(f"wrote {woff2} ({os.path.getsize(woff2)} bytes)")
    print("next: fontcheck.py, kerncheck.py --suggest and specimen.py on the result")


if __name__ == "__main__":
    main()
