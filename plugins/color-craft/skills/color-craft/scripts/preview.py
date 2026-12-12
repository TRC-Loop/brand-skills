#!/usr/bin/env python3
"""draw a palette so it can be looked at: swatches, a small ui mock, color-blind views.

usage: preview.py palette.json [-o sheet.png] [--cvd]
       preview.py C1 C2 C3 ... [-o sheet.png] [--cvd]

writes png when rsvg-convert or cairosvg is available, otherwise svg.
numbers cannot show whether a palette looks right. open the sheet and look.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402
import imaging  # noqa: E402

WIDTH = 760
PAD = 16
TILE_W, TILE_H, TILE_GAP, PER_ROW = 115, 58, 6, 6
MOCK_H = 190
CVD_TILE_H = 26
LABEL_W = 70
FONT = 'font-family="sans-serif"'
SHEET_BG, SHEET_INK = "#f4f4f4", "#333333"
THEME_KEYS = ("background", "text", "primary")
SURFACE_NAMES = ("surface", "card")
STATUS = ("success", "warning", "danger", "info")


def text(x, y, content, fill, size=12, weight="400", anchor="start"):
    return (f'<text x="{x:.1f}" y="{y:.1f}" {FONT} font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}" fill="{fill}">{content}</text>')


def rect(x, y, w, h, fill, rx=0, stroke=None):
    edge = f' stroke="{stroke}" stroke-width="1"' if stroke else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}"{edge}/>'


def hexof(tokens, name, fallback):
    return cl.fmt_hex(tokens[name]) if name in tokens else fallback


def tile(x, y, name, color):
    ink = cl.fmt_hex(cl.best_on(color))
    return (rect(x, y, TILE_W, TILE_H, cl.fmt_hex(color), 6, "#00000022")
            + text(x + 8, y + 20, name[:17], ink, 11, "500") + text(x + 8, y + 38, cl.fmt_hex(color), ink, 11))


def swatches(tokens, y):
    """grid of named tiles, returns (markup, next y)."""
    parts = []
    for index, (name, color) in enumerate(tokens.items()):
        col, row = index % PER_ROW, index // PER_ROW
        parts.append(tile(PAD + col * (TILE_W + TILE_GAP), y + row * (TILE_H + TILE_GAP), name, color))
    rows = (len(tokens) + PER_ROW - 1) // PER_ROW
    return "".join(parts), y + rows * (TILE_H + TILE_GAP) + PAD


def button(x, y, w, label, fill, ink, stroke=None):
    return rect(x, y, w, 32, fill, 6, stroke) + text(x + w / 2, y + 20.5, label, ink, 13, "500", "middle")


def mock(tokens, y):
    """a tiny interface drawn with the theme's own tokens."""
    bg, ink = hexof(tokens, "background", "#fff"), hexof(tokens, "text", "#000")
    surface = next((cl.fmt_hex(tokens[n]) for n in SURFACE_NAMES if n in tokens), bg)
    muted, border = hexof(tokens, "text-muted", ink), hexof(tokens, "border", "#8884")
    inner = PAD + 20
    parts = [rect(PAD, y, WIDTH - 2 * PAD, MOCK_H, bg, 8, "#00000022"),
             rect(inner, y + 18, 360, MOCK_H - 36, surface, 8, border),
             text(inner + 18, y + 48, "Card title", ink, 16, "600"),
             text(inner + 18, y + 70, "Muted supporting text on the surface.", muted, 12),
             text(inner + 18, y + 92, "A link in body text", hexof(tokens, "primary-text", hexof(tokens, "primary", ink)), 12),
             button(inner + 18, y + 112, 110, "Primary", hexof(tokens, "primary", ink), hexof(tokens, "on-primary", bg)),
             button(inner + 138, y + 112, 110, "Secondary", surface, ink, hexof(tokens, "border-strong", border))]
    x = inner + 390
    parts.append(text(x, y + 36, "Text on background", ink, 13))
    parts.append(text(x, y + 56, "Muted text on background", muted, 12))
    for index, name in enumerate(n for n in STATUS if n in tokens):
        top = y + 72 + index * 27
        parts.append(rect(x, top, 92, 21, hexof(tokens, name, ink), 10))
        parts.append(text(x + 46, top + 14.5, name, hexof(tokens, f"on-{name}", bg), 11, "500", "middle"))
        if f"{name}-subtle" in tokens:
            parts.append(rect(x + 102, top, 110, 21, hexof(tokens, f"{name}-subtle", bg), 10))
            parts.append(text(x + 157, top + 14.5, f"{name} text", hexof(tokens, f"{name}-text", ink), 11, "500", "middle"))
    return "".join(parts), y + MOCK_H + PAD


def cvd_rows(tokens, y):
    """the same colors as seen with each kind of color blindness."""
    parts = []
    width = min(TILE_W, (WIDTH - 2 * PAD - LABEL_W) / max(len(tokens), 1))
    for view in ("normal", *cl.CVD_KINDS):
        parts.append(text(PAD, y + 17, view, SHEET_INK, 11))
        for index, color in enumerate(tokens.values()):
            shown = color if view == "normal" else cl.simulate(color, view)
            parts.append(rect(PAD + LABEL_W + index * width, y, width, CVD_TILE_H, cl.fmt_hex(shown)))
        y += CVD_TILE_H + 4
    return "".join(parts), y + PAD


def build(palette, with_cvd):
    body, y = [], PAD
    for mode, tokens in palette["modes"].items():
        if mode != ex.BASE:
            body.append(text(PAD, y + 12, mode, SHEET_INK, 13, "600"))
            y += 22
        if all(key in tokens for key in THEME_KEYS):
            markup, y = mock(tokens, y)
            body.append(markup)
        markup, y = swatches(tokens, y)
        body.append(markup)
        if with_cvd:
            markup, y = cvd_rows(tokens, y)
            body.append(markup)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{y:.0f}" viewBox="0 0 {WIDTH} {y:.0f}">'
            f'<rect width="100%" height="100%" fill="{SHEET_BG}"/>{"".join(body)}</svg>')


def main():
    parser = argparse.ArgumentParser(description="render a palette preview sheet")
    parser.add_argument("colors", nargs="+", help="colors, name=color pairs, or one palette .json")
    parser.add_argument("-o", "--output", default="palette.png")
    parser.add_argument("--cvd", action="store_true", help="add color-blind simulation rows")
    args = parser.parse_args()
    try:
        palette = ex.read_input(args.colors)
    except (cl.ColorError, OSError, ValueError) as exc:
        ex.fail(exc)
    print(imaging.save(build(palette, args.cvd), args.output))


if __name__ == "__main__":
    main()
