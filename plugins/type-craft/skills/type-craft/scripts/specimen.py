#!/usr/bin/env python3
"""draw a specimen sheet from the real outlines of a font file.

usage: specimen.py FONT [-o specimen.png] [--text "your own sample"] [--dark]

the sheet shows: a large word with baseline, x-height, cap height, ascender and
descender marked; a size waterfall; a paragraph at reading size and measure;
the character set; and what the font offers (features, kerning, coverage).
glyphs are drawn from the font's outlines with its kerning, so the sheet works
for fonts that are not installed. ligatures and other substitutions are not
applied; that is said on the sheet. needs fontTools.
"""
import argparse
import html

import typelib as tl
from fontinfo import collect, describe_feature

WIDTH, PAD = 960, 28
BIG_SIZE = 132
WATERFALL = (56, 40, 28, 20, 16, 14, 12)
BODY_SIZE = 17
BODY_MEASURE = 64
CHARSET_SIZE = 26
LABEL_SIZE = 11
SECTION_GAP = 26
GUIDE_MERGE, LABEL_CLEARANCE, GUIDE_LABEL_ROOM, GUIDE_LABEL_SHIFT = 2, 13, 190, 96
SMALL_BODY_SIZE = 14
COLUMN_GAP = 40
FACT_LINE = 15
FACT_LABEL_WIDTH = 104
FACT_CHARS_NARROW = 58
FACT_CHARS_WIDE = 128
THEMES = {
    "light": {"paper": "#ffffff", "ink": "#16181d", "faint": "#7a7f8a", "guide": "#d9480f", "rule": "#e3e5ea"},
    "dark": {"paper": "#14161a", "ink": "#eceef2", "faint": "#8b919d", "guide": "#ff8a4c", "rule": "#2a2e36"},
}
BIG_WORDS = ("Hamburgefonstiv", "Handgloves", "Typography", "Hxbpgo", "Hnopx", "HOno")
PANGRAM = "Sphinx of black quartz, judge my vow. 0123456789"
PARAGRAPH = ("Typography is the craft of arranging type so that language becomes easy and pleasant to read. "
             "Good text has an even gray color on the page: no holes between letters, no rivers between words, "
             "and lines that the eye can follow back to the left edge without losing its place. Wave, Type, "
             "AVATAR, Yo-yo, 1974: pairs like these show whether a font is kerned.")
CHARSET = ("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz", "0123456789 .,:;!?'\"()[]-–—&@#%/*+=", "ÄÖÜäöüß éèêñçø „“‚‘’”«»…€")


class Sheet:
    """collects svg, defining each glyph outline once and reusing it."""

    def __init__(self, font, theme):
        self.font, self.theme = font, theme
        self.kerning = tl.Kerning(font)
        self.upm = font["head"].unitsPerEm
        self.ids, self.defs, self.body = {}, [], []

    def glyph_id(self, glyph):
        if glyph not in self.ids:
            self.ids[glyph] = f"g{len(self.ids)}"
            path = tl.svg_path(self.font, glyph, 1, 0, 0)
            self.defs.append(f'<path id="{self.ids[glyph]}" d="{path}"/>')
        return self.ids[glyph]

    def measure(self, text, size):
        """width of a string in px, with kerning; unknown characters are skipped."""
        scale, width, previous = size / self.upm, 0.0, None
        for char in text:
            glyph = tl.glyph_for(self.font, char)
            if glyph is None:
                continue
            width += (tl.advance(self.font, glyph) + (self.kerning.value(previous, glyph) if previous else 0)) * scale
            previous = glyph
        return width

    def text(self, content, x, baseline, size, color=None):
        """draw a string from the font's own outlines; returns the x after it."""
        scale, previous, parts = size / self.upm, None, []
        for char in content:
            glyph = tl.glyph_for(self.font, char)
            if glyph is None:
                continue
            if previous:
                x += self.kerning.value(previous, glyph) * scale
            if tl.bounds(self.font, glyph):
                parts.append(f'<use href="#{self.glyph_id(glyph)}" transform="translate({tl.fmt(x)} {tl.fmt(baseline)}) scale({tl.fmt(scale, 5)})"/>')
            x += tl.advance(self.font, glyph) * scale
            previous = glyph
        self.body.append(f'<g fill="{color or self.theme["ink"]}">{"".join(parts)}</g>')
        return x

    def label(self, content, x, y, anchor="start", color=None):
        self.body.append(f'<text x="{tl.fmt(x)}" y="{tl.fmt(y)}" font-family="sans-serif" font-size="{LABEL_SIZE}" '
                         f'text-anchor="{anchor}" fill="{color or self.theme["faint"]}">{html.escape(content)}</text>')

    def rule(self, y, x0=PAD, x1=WIDTH - PAD, color=None, dash=False):
        dashes = ' stroke-dasharray="4 3"' if dash else ""
        self.body.append(f'<line x1="{x0}" y1="{tl.fmt(y)}" x2="{x1}" y2="{tl.fmt(y)}" stroke="{color or self.theme["rule"]}" stroke-width="1"{dashes}/>')

    def svg(self, height):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{height:.0f}" viewBox="0 0 {WIDTH} {height:.0f}">'
                f'<rect width="100%" height="100%" fill="{self.theme["paper"]}"/><defs>{"".join(self.defs)}</defs>'
                f'{"".join(self.body)}</svg>')


def supported(font, text):
    return "".join(c for c in text if c.isspace() or tl.glyph_for(font, c))


def pick_big_word(sheet, custom):
    """the first sample word the font can fully draw and that fits the sheet."""
    candidates = ([custom] if custom else []) + list(BIG_WORDS)
    room = WIDTH - 2 * PAD - GUIDE_LABEL_ROOM - 16
    for word in candidates:
        if all(tl.glyph_for(sheet.font, c) for c in word if not c.isspace()) and sheet.measure(word, BIG_SIZE) <= room:
            return word
    word = supported(sheet.font, candidates[0])
    while word and sheet.measure(word, BIG_SIZE) > room:
        word = word[:-1]
    return word


def header(sheet, info, y):
    sheet.label(f"{info['family']} {info['style']}", PAD, y + 12, color=sheet.theme["ink"])
    facts = (f"x-height {info['xHeightRatio']} em  ·  cap height {info['capHeightRatio']} em  ·  average width "
             f"{info['avgWidthRatio']} em  ·  line-height normal {info['vertical']['normalLineHeight']}  ·  "
             f"{info['glyphs']} glyphs  ·  {info['bytes'] / 1024:.0f} kB")
    sheet.label(facts, WIDTH - PAD, y + 12, "end")
    sheet.rule(y + 22)
    return y + 22


def anatomy(sheet, info, word, y):
    """the big word with its vertical measures marked."""
    scale = BIG_SIZE / sheet.upm
    ascender = max(info["ascenderHeight"], info["capHeight"]) * scale
    descender = info["descenderDepth"] * scale
    baseline = y + SECTION_GAP + ascender
    right = WIDTH - PAD
    lines = [("baseline", 0), ("x-height", info["xHeight"]), ("cap height", info["capHeight"]),
             ("ascender", info["ascenderHeight"]), ("descender", -info["descenderDepth"])]
    used = []
    for name, units in lines:
        line_y = baseline - units * scale
        if (units == 0 and name != "baseline") or any(abs(line_y - other) < GUIDE_MERGE for other in used):
            continue
        # a label too close to another one moves left instead of printing over it
        crowded = any(abs(line_y - other) < LABEL_CLEARANCE for other in used)
        used.append(line_y)
        sheet.rule(line_y, PAD, right - GUIDE_LABEL_ROOM, sheet.theme["guide"], dash=name != "baseline")
        sheet.label(f"{name} {tl.fmt(units, 0)}", right - (GUIDE_LABEL_SHIFT if crowded else 0), line_y + 4, "end")
    sheet.text(word, PAD + 8, baseline, BIG_SIZE)
    return baseline + descender + 10


def waterfall(sheet, sample, y):
    for size in WATERFALL:
        y += size * 1.32
        sheet.label(f"{size}px", PAD, y, color=sheet.theme["faint"])
        line = sample
        while " " in line and sheet.measure(line, size) > WIDTH - 2 * PAD - 48:
            line = line.rsplit(" ", 1)[0]
        sheet.text(line, PAD + 48, y, size)
    return y + 8


def wrap(sheet, text, size, width):
    lines, current = [], ""
    for word in text.split():
        trial = (current + " " + word).strip()
        if current and sheet.measure(trial, size) > width:
            lines.append(current)
            current = word
        else:
            current = trial
    return lines + ([current] if current else [])


def column(sheet, info, text, x, y, size):
    """one block of running text; returns the y below it."""
    width = min((WIDTH - 2 * PAD - COLUMN_GAP) / 2, BODY_MEASURE * info["avgWidthRatio"] * size)
    leading = size * suggested_leading(info)
    sheet.label(f"{size}px, line-height {tl.fmt(suggested_leading(info))}, about {BODY_MEASURE} characters per line "
                f"({tl.fmt(width, 0)}px)", x, y + 12)
    y += 18
    for line in wrap(sheet, text, size, width):
        y += leading
        sheet.text(line, x, y, size)
    return y + 10


def paragraph(sheet, info, text, y):
    """running text at a reading size and at a small size, side by side."""
    left = column(sheet, info, text, PAD, y, BODY_SIZE)
    right = column(sheet, info, text, PAD + (WIDTH - 2 * PAD + COLUMN_GAP) / 2, y, SMALL_BODY_SIZE)
    return max(left, right)


def suggested_leading(info):
    for note in info["advice"]:
        if "line-height" in note:
            return float(note.split("line-height ")[1].split(";")[0])
    return 1.5


def charset_rows(sheet):
    rows = []
    for row in CHARSET:
        row = supported(sheet.font, row)
        while row and sheet.measure(row, CHARSET_SIZE) > WIDTH - 2 * PAD:
            row = row[:-1]
        if row.strip():
            rows.append(row)
    return rows


def charset(sheet, rows, y):
    for row in rows:
        y += CHARSET_SIZE * 1.45
        sheet.text(row, PAD, y, CHARSET_SIZE)
    return y + 10


def fact_rows(info):
    features = [t for t in info["features"] if t not in ("aalt", "ccmp", "mark", "mkmk", "locl")]
    named = [f"{t} ({describe_feature(t)})" if describe_feature(t) and not t.startswith(("ss", "cv")) else t for t in features]
    covered = [name for name, missing in info["missing"].items() if not missing]
    return [("features", ", ".join(named) or "none"), ("kerning", info["kerning"]), ("figures", info["figures"]),
            ("complete coverage", ", ".join(covered) or "none of the tested sets"),
            ("note", "drawn from outlines with kerning; ligatures and alternates are not applied here")]


def facts(sheet, info, x, y, line_chars):
    for name, value in fact_rows(info):
        for index, chunk in enumerate(chunks(value, line_chars)):
            y += FACT_LINE
            if index == 0:
                sheet.label(name, x, y, color=sheet.theme["ink"])
            sheet.label(chunk, x + FACT_LABEL_WIDTH, y)
    return y + 6


def charset_and_facts(sheet, info, y):
    """character set on the left with the facts beside it; stacked when the rows are too wide for that."""
    rows = charset_rows(sheet)
    half = (WIDTH - 2 * PAD - COLUMN_GAP) / 2
    widest = max((sheet.measure(row, CHARSET_SIZE) for row in rows), default=0)
    if widest <= half:
        bottom = charset(sheet, rows, y)
        return max(bottom, facts(sheet, info, PAD + half + COLUMN_GAP, y + 12, FACT_CHARS_NARROW))
    y = charset(sheet, rows, y)
    sheet.rule(y)
    return facts(sheet, info, PAD, y + 4, FACT_CHARS_WIDE)


def chunks(text, size):
    words, lines, current = text.split(), [], ""
    for word in words:
        if len(current) + len(word) + 1 > size:
            lines.append(current)
            current = word
        else:
            current = (current + " " + word).strip()
    return lines + [current]


def build(path, custom, theme):
    info = collect(path)
    font = tl.load_font(path)
    sheet = Sheet(font, THEMES[theme])
    y = header(sheet, info, PAD - 10)
    word = pick_big_word(sheet, custom)
    if word:
        y = anatomy(sheet, info, word, y)
        sheet.rule(y)
    sample = supported(font, custom or PANGRAM)
    if sample.strip():
        y = waterfall(sheet, sample, y)
        sheet.rule(y)
    body = supported(font, " ".join([custom] * 12) if custom and len(custom) < 40 else custom or PARAGRAPH)
    if len(body.split()) > 3:
        y = paragraph(sheet, info, body, y + 6)
        sheet.rule(y)
    y = charset_and_facts(sheet, info, y)
    return sheet.svg(y + PAD - 8)


def main():
    parser = argparse.ArgumentParser(description="draw a font specimen sheet")
    parser.add_argument("font")
    parser.add_argument("-o", "--output", default="specimen.png", help=".png or .svg")
    parser.add_argument("--text", help="sample text to use in place of the built-in one")
    parser.add_argument("--dark", action="store_true", help="light text on a dark sheet")
    args = parser.parse_args()
    print(tl.save_image(build(args.font, args.text, "dark" if args.dark else "light"), args.output))


if __name__ == "__main__":
    main()
