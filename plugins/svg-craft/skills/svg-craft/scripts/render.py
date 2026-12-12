#!/usr/bin/env python3
"""render an svg to one contact sheet png for visual review.

the sheet shows the svg at several sizes on a light and a dark background,
one large view, and pixel-zoomed views of the smallest sizes.

usage: render.py file.svg [-o sheet.png] [--sizes 16,32,64,128] [--large 480] [--no-zoom]
needs rsvg-convert (librsvg) or the cairosvg python package.
"""
import argparse
import base64
import os
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
RSVG = "rsvg-convert"
LIGHT = {"bg": "#ffffff", "ink": "#111111", "label": "#666666"}
DARK = {"bg": "#111111", "ink": "#eeeeee", "label": "#999999"}
SHEET_BG = "#808080"
PAD = 16
LABEL_HEIGHT = 16
LABEL_SIZE = 11
ZOOM_TARGET = 256
ZOOM_SIZES = 2
DEFAULT_SIZES = "16,32,64,128"
DEFAULT_LARGE = 480

ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)


def read_root(path):
    return ET.parse(path).getroot()


def number(text):
    match = re.match(r"\s*([-+]?[\d.]+)", text or "")
    return float(match.group(1)) if match else 0.0


def view_size(root):
    """width and height of the viewBox, falling back to width/height."""
    parts = re.split(r"[\s,]+", root.get("viewBox", "").strip())
    if len(parts) == 4:
        return float(parts[2]), float(parts[3])
    width, height = number(root.get("width")), number(root.get("height"))
    if width <= 0 or height <= 0:
        sys.exit("svg has neither a viewBox nor width/height; cannot render")
    root.set("viewBox", f"0 0 {width} {height}")
    return width, height


def fit(view, size):
    """scale the view so its longer side equals size."""
    scale = size / max(view)
    return view[0] * scale, view[1] * scale


def nested(root, x, y, width, height):
    """serialize the svg as a nested element at the given place."""
    for key, value in (("x", x), ("y", y), ("width", width), ("height", height)):
        root.set(key, f"{value:.2f}")
    return ET.tostring(root, encoding="unicode")


def rsvg_png(svg_text, width):
    with tempfile.TemporaryDirectory() as tmp:
        src, out = os.path.join(tmp, "in.svg"), os.path.join(tmp, "out.png")
        with open(src, "w", encoding="utf-8") as handle:
            handle.write(svg_text)
        cmd = [RSVG, "-o", out, src] + (["-w", str(int(width))] if width else [])
        subprocess.run(cmd, check=True)
        with open(out, "rb") as handle:
            return handle.read()


def cairo_png(svg_text, width):
    import cairosvg
    return cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), output_width=int(width) if width else None)


def pick_backend():
    if shutil.which(RSVG):
        return rsvg_png
    try:
        import cairosvg  # noqa: F401
        return cairo_png
    except ImportError:
        sys.exit("no renderer found: install librsvg (rsvg-convert) or run: pip install cairosvg")


def label(x, y, text, color):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-family="sans-serif" font-size="{LABEL_SIZE}" '
            f'fill="{color}">{text}</text>')


def size_row(root, view, sizes, theme, x0, y):
    """one row of the svg at each size on a themed strip, returns (markup, width, height)."""
    tallest = max(fit(view, s)[1] for s in sizes)
    height = tallest + LABEL_HEIGHT + 2 * PAD
    parts, x = [], x0 + PAD
    for size in sizes:
        w, h = fit(view, size)
        parts.append(label(x, y + PAD + LABEL_SIZE, f"{size}px", theme["label"]))
        parts.append(nested(root, x, y + PAD + LABEL_HEIGHT + (tallest - h), w, h))
        x += max(w, 40) + PAD
    strip = f'<rect x="{x0:.2f}" y="{y}" width="{{C}}" height="{height}" fill="{theme["bg"]}"/>'
    group = f'<g color="{theme["ink"]}">{"".join(parts)}</g>'
    return strip + group, x - x0, height


def zoom_tile(backend, raw, view, size, x, y):
    """a small render blown up with hard pixels, to judge crispness at 1x."""
    png = backend(raw, fit(view, size)[0])
    factor = max(1, ZOOM_TARGET // size)
    w, h = (v * factor for v in fit(view, size))
    data = base64.b64encode(png).decode("ascii")
    markup = (label(x, y + LABEL_SIZE, f"{size}px at {factor}x", LIGHT["label"])
              + f'<image x="{x}" y="{y + LABEL_HEIGHT}" width="{w:.0f}" height="{h:.0f}" '
              f'style="image-rendering:pixelated" href="data:image/png;base64,{data}"/>')
    return markup, w, h + LABEL_HEIGHT


def build_sheet(path, sizes, large, zoom, backend):
    with open(path, encoding="utf-8") as handle:
        raw = handle.read()
    root = read_root(path)
    view = view_size(root)
    # layout: the large view fills the left column; the light and dark size rows and
    # the zoom tiles stack in the right column, so no strip runs across empty space
    large_w, large_h = fit(view, large)
    col_x = large_w + 2 * PAD
    rows, col_w, y = [], 0, 0
    for theme in (LIGHT, DARK):
        markup, row_width, row_height = size_row(root, view, sizes, theme, col_x, y)
        rows.append(markup)
        col_w, y = max(col_w, row_width), y + row_height
    tiles, x, tiles_h = [], col_x + PAD, 0
    if zoom:
        for size in sizes[:ZOOM_SIZES]:
            markup, w, h = zoom_tile(backend, raw, view, size, x, y + PAD)
            tiles.append(markup)
            x, tiles_h = x + w + PAD, max(tiles_h, h)
        col_w = max(col_w, x - col_x)
    width = col_x + col_w
    height = max(large_h + 2 * PAD, y + (tiles_h + 2 * PAD if tiles else 0))
    body = [f'<rect x="0" y="0" width="{col_x:.2f}" height="{height:.0f}" fill="{LIGHT["bg"]}"/>',
            f'<g color="{LIGHT["ink"]}">{nested(root, PAD, PAD, large_w, large_h)}</g>']
    body += rows
    if tiles:
        body.append(f'<rect x="{col_x:.2f}" y="{y}" width="{col_w:.2f}" height="{height - y:.2f}" '
                    f'fill="{LIGHT["bg"]}"/>')
        body += tiles
    inner = "".join(body).replace("{C}", f"{col_w:.2f}")
    return (f'<svg xmlns="{SVG_NS}" xmlns:xlink="{XLINK_NS}" width="{width:.0f}" height="{height:.0f}">'
            f'<rect width="100%" height="100%" fill="{SHEET_BG}"/>{inner}</svg>')


def main():
    parser = argparse.ArgumentParser(description="render an svg contact sheet for review")
    parser.add_argument("file")
    parser.add_argument("-o", "--output", help="png path, default <file>.sheet.png")
    parser.add_argument("--sizes", default=DEFAULT_SIZES, help="comma separated pixel sizes of the longer side")
    parser.add_argument("--large", type=int, default=DEFAULT_LARGE, help="size of the large view")
    parser.add_argument("--no-zoom", action="store_true", help="skip the pixel-zoomed tiles")
    args = parser.parse_args()
    sizes = [int(s) for s in args.sizes.split(",") if s.strip()]
    backend = pick_backend()
    sheet = build_sheet(args.file, sizes, args.large, not args.no_zoom, backend)
    output = args.output or os.path.splitext(args.file)[0] + ".sheet.png"
    with open(output, "wb") as handle:
        handle.write(backend(sheet, None))
    print(output)


if __name__ == "__main__":
    main()
