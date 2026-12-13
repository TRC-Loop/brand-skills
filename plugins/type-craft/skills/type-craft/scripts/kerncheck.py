#!/usr/bin/env python3
"""find the letter pairs that fall apart without kerning, and see what a font does about them.

usage:
  kerncheck.py FONT                         the classic problem pairs: kerned or not, how loose
  kerncheck.py FONT --text "AVATAR Type"    the pairs of your own text
  kerncheck.py FONT --suggest [-o kern.json] starting kern values for unkerned loose pairs
  kerncheck.py FONT --preview pairs.png      each pair drawn without and with kerning

the percentage is measured: the average white gap between the two outlines without
kerning, compared with the font's own rhythm (HH, HO, OO for capitals; nn, no, oo for
lowercase). it is a model, not a verdict. a font that has kerning is never marked as
wrong: its unkerned pairs are listed for you to look at. only a font with no kerning
at all gets its wide pairs marked LOOSE.
needs fontTools.
"""
import argparse
import json
import sys

import typelib as tl

# pairs that open a visible hole when the font has no kerning for them
CLASSIC_PAIRS = {
    "capitals": "AV AW AY AT AC AO AU VA WA YA TA LT LV LW LY PA FA RT RV RY KO OV OW OY OT DY",
    "capital + lowercase": "To Ta Te Tr Tu Ty Tw Tc Va Ve Vo Vu Wa We Wo Ya Ye Yo Yu Fa Fe Fo Pa Pe Po Ka Ko Ky",
    "lowercase": "av aw ay ev ew ey ov ow oy ry rv rw ra ro re rc rg ky ya yo va wa fa fo ff",
    "with punctuation": "T. T, V. V, W. W, Y. Y, P. P, F. F, r. r, v. v, w. w, y. y, f. f, L' A' 'A T- Y- -T -Y 7. 7,",
    "figures": "17 74 71 47",
}
REFERENCE = {"upper": ("HH", "HO", "OH", "OO"), "lower": ("nn", "no", "on", "oo"), "mixed": ("Hn", "Ho", "On", "Oo")}
BANDS = 24
DEPTH_SHARE = 0.15
TALL_FACTOR = 1.15
LOOSE_PERCENT = 25
ROUNDING_SHARE = 200
MAX_PAIRS_IN_PREVIEW = 48
# at 44px a -50/1000 kern moves a letter 2px, which nobody can judge by eye; at 96px it is 5px
PREVIEW_SIZE = 96
PREVIEW_COLUMNS = 4
LINE_STEP = 1.15  # baseline of the kerned line, in font sizes below the first
LABEL_GAP = 20
CELL_W, PAD, CELL_GAP = 120, 16, 32
CELL_H = int(PREVIEW_SIZE * (1 + LINE_STEP) + LABEL_GAP + 24)
INK, FAINT, PAPER, ACCENT = "#111111", "#888888", "#ffffff", "#c2410c"


class Analyzer:
    """measures the white space between pairs of glyphs."""

    def __init__(self, font):
        self.font = font
        self.metrics = tl.metrics(font)
        self.kerning = tl.Kerning(font)
        self.depth = DEPTH_SHARE * self.metrics.upm
        self.cache = {}
        self.reference = {key: self.mean_reference(pairs) for key, pairs in REFERENCE.items()}

    def mean_reference(self, pairs):
        gaps = [self.gap(a, b, 0)[0] for a, b in pairs if self.has(a) and self.has(b)]
        return sum(gaps) / len(gaps) if gaps else 0.0

    def has(self, char):
        return tl.glyph_for(self.font, char) is not None

    def top(self, char):
        box = tl.char_bounds(self.font, char)
        return box[3] if box else 0.0

    def zone_top(self, a, b):
        """compare over the x-height band unless one of the two reaches higher."""
        tall = max(self.top(a), self.top(b)) > self.metrics.x_height * TALL_FACTOR
        return self.metrics.cap_height if tall else self.metrics.x_height

    def profile(self, char, top):
        key = (char, top)
        if key not in self.cache:
            glyph = tl.glyph_for(self.font, char)
            levels = [top * (i + 0.5) / BANDS for i in range(BANDS)]
            self.cache[key] = (tl.side_profile(tl.polylines(self.font, glyph), levels), tl.advance(self.font, glyph))
        return self.cache[key]

    def gap(self, a, b, kern):
        """(mean gap, smallest real gap) between a and b with the given kern value."""
        top = self.zone_top(a, b)
        left, left_advance = self.profile(a, top)
        right, _ = self.profile(b, top)
        total, tightest = 0.0, None
        for la, rb in zip(left, right):
            open_left = self.depth if la is None else min(self.depth, left_advance - la[1])
            open_right = self.depth if rb is None else min(self.depth, rb[0])
            total += max(0.0, open_left + open_right + kern)
            if la is not None and rb is not None:
                real = left_advance - la[1] + rb[0] + kern
                tightest = real if tightest is None else min(tightest, real)
        return total / BANDS, tightest

    def reference_for(self, a, b):
        if self.zone_top(a, b) == self.metrics.x_height:
            return self.reference["lower"]
        upper_right = b.isupper() or (not b.isalpha() and a.isupper())
        return self.reference["upper" if upper_right else "mixed"]

    def kern_value(self, a, b):
        return self.kerning.value(tl.glyph_for(self.font, a), tl.glyph_for(self.font, b))

    def looseness(self, a, b, kern):
        """percent more (or less) white than the font's normal rhythm."""
        reference = self.reference_for(a, b)
        return (self.gap(a, b, kern)[0] / reference - 1) * 100 if reference else 0.0

    def suggestion(self, a, b):
        """kern value that brings the pair back to the reference gap, by bisection."""
        reference = self.reference_for(a, b)
        low, high = -self.metrics.upm * 0.3, 0.0
        for _ in range(24):
            mid = (low + high) / 2
            if self.gap(a, b, mid)[0] > reference:
                high = mid
            else:
                low = mid
        step = max(1, self.metrics.upm // ROUNDING_SHARE)
        return int(round(high / step) * step)

    def study(self, a, b):
        kern = self.kern_value(a, b)
        loose = self.looseness(a, b, 0)
        wide = not kern and loose > LOOSE_PERCENT
        if kern:
            verdict = "kerned"
        elif not wide:
            verdict = "fine without"
        else:
            verdict = "not kerned, measures wide" if self.kerning.present else "LOOSE"
        return {"pair": a + b, "kern": kern, "loose": loose, "verdict": verdict, "wide": wide,
                "suggest": self.suggestion(a, b) if wide else 0}


def classic_pairs():
    return [(group, pair) for group, text in CLASSIC_PAIRS.items() for pair in text.split()]


def text_pairs(text):
    seen, out = set(), []
    for a, b in zip(text, text[1:]):
        if not a.isspace() and not b.isspace() and a + b not in seen:
            seen.add(a + b)
            out.append(("your text", a + b))
    return out


def study_all(analyzer, pairs):
    rows, skipped = [], []
    for group, pair in pairs:
        if analyzer.has(pair[0]) and analyzer.has(pair[1]):
            rows.append({"group": group, **analyzer.study(pair[0], pair[1])})
        else:
            skipped.append(pair)
    return rows, skipped


def print_rows(rows, show_suggest):
    group = None
    for row in rows:
        if row["group"] != group:
            group = row["group"]
            print(f"\n{group}")
        hint = f"  try {row['suggest']}" if show_suggest and row["suggest"] else ""
        print(f"  {row['pair']:<3} kern {row['kern']:>5}   {row['loose']:+5.0f}% without kerning   {row['verdict']}{hint}")


def summary(analyzer, rows):
    """one plain paragraph: what the numbers add up to."""
    kerned = sum(1 for r in rows if r["kern"])
    loose = sorted((r for r in rows if r["wide"]), key=lambda r: -r["loose"])
    lines = [f"\n{kerned} of {len(rows)} pairs are kerned ({analyzer.kerning.kind})."]
    if not analyzer.kerning.present:
        lines.append("this font has no kerning at all. pairs that open up the most: "
                     + " ".join(r["pair"] for r in loose[:12]) + ". run with --suggest for starting values.")
    elif loose:
        lines.append(f"{len(loose)} unkerned pairs measure wide, widest first: " + " ".join(r["pair"] for r in loose)
                     + ".\nthis is not a defect list. the font is kerned, and designers leave some pairs alone on purpose. "
                     "compare them in --preview and change nothing that looks even.")
    else:
        lines.append("no unkerned pair measures wide.")
    lines.append(f"reference rhythm is the font's own HH/HO/OO and nn/no/oo. upm {analyzer.metrics.upm}.")
    return "\n".join(lines)


def draw_word(font, text, x, baseline, scale, kerning, color):
    """svg paths for a short string, with or without kerning."""
    parts, pen_x, previous = [], x, None
    for char in text:
        glyph = tl.glyph_for(font, char)
        if glyph is None:
            continue
        if previous and kerning:
            pen_x += kerning.value(previous, glyph) * scale
        parts.append(f'<path d="{tl.svg_path(font, glyph, scale, pen_x, baseline)}" fill="{color}"/>')
        pen_x += tl.advance(font, glyph) * scale
        previous = glyph
    return "".join(parts)


def label(x, y, text, color=FAINT):
    safe = text.replace("&", "&amp;").replace("<", "&lt;").replace('"', "&quot;")
    return f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="11" fill="{color}">{safe}</text>'


def sample_word(pair):
    """the pair between neutral letters, so its spacing can be compared with normal rhythm."""
    frame = "n" if pair[0].islower() or pair[1].islower() else "H"
    return frame + pair + frame


def word_width(font, text, scale):
    return sum(tl.advance(font, g) for g in (tl.glyph_for(font, c) for c in text) if g) * scale


def preview_svg(analyzer, rows):
    """a grid of cells: pair without kerning on top, with kerning below."""
    font, scale = analyzer.font, PREVIEW_SIZE / analyzer.metrics.upm
    rows = rows[:MAX_PAIRS_IN_PREVIEW]
    columns = min(PREVIEW_COLUMNS, max(1, len(rows)))
    cell_w = max(CELL_W, max(word_width(font, sample_word(r["pair"]), scale) for r in rows) + CELL_GAP)
    height = PAD * 2 + 18 + ((len(rows) + columns - 1) // columns) * CELL_H
    width = PAD * 2 + columns * cell_w
    body = [label(PAD, PAD + 10, f"{tl.family_name(font)} {tl.style_name(font)}: top line without kerning, "
                                 "bottom line with the font's kerning. orange = no kerning and measures wide; judge by eye.", INK)]
    for index, row in enumerate(rows):
        x = PAD + (index % columns) * cell_w
        y = PAD + 18 + (index // columns) * CELL_H
        sample = sample_word(row["pair"])
        color = ACCENT if row["wide"] else INK
        top = y + PREVIEW_SIZE
        bottom = top + PREVIEW_SIZE * LINE_STEP
        body.append(draw_word(font, sample, x, top, scale, None, color))
        body.append(draw_word(font, sample, x, bottom, scale, analyzer.kerning, INK))
        body.append(label(x, bottom + LABEL_GAP, f"{row['pair']}  kern {row['kern']}, {row['loose']:+.0f}%"))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'<rect width="100%" height="100%" fill="{PAPER}"/>{"".join(body)}</svg>')


def write_suggestions(rows, path, upm):
    pairs = {r["pair"]: r["suggest"] for r in rows if r["suggest"]}
    tl.write_text(path, json.dumps({"unitsPerEm": upm, "kerning": pairs}, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {len(pairs)} suggested pairs to {path}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="kerning check for problem pairs")
    parser.add_argument("font")
    parser.add_argument("--text", help="check the pairs of this text instead of the classic list")
    parser.add_argument("--suggest", action="store_true", help="propose kern values for unkerned loose pairs")
    parser.add_argument("-o", "--output", help="with --suggest: write the values as json (usable by buildfont.py)")
    parser.add_argument("--preview", help="draw the pairs without and with kerning (.png or .svg)")
    args = parser.parse_args()
    font = tl.load_font(args.font)
    analyzer = Analyzer(font)
    if analyzer.metrics.monospace:
        print("monospace font: every glyph has the same advance, so kerning does not apply.")
        return
    if not analyzer.reference["lower"] and not analyzer.reference["upper"]:
        tl.fail("the font lacks the reference letters H, O, n, o; cannot measure its rhythm")
    rows, skipped = study_all(analyzer, text_pairs(args.text) if args.text else classic_pairs())
    if not rows:
        tl.fail("none of the pairs exist in this font")
    print(f"{tl.family_name(font)} {tl.style_name(font)}")
    print_rows(rows, args.suggest)
    print(summary(analyzer, rows))
    if skipped:
        print(f"skipped (glyph missing): {' '.join(skipped)}")
    if args.suggest:
        print("suggested values close the measured gap to the font's rhythm. they are starting points: "
              "set them, render, and adjust by eye.")
        if args.output:
            write_suggestions(rows, args.output, analyzer.metrics.upm)
    if args.preview:
        print(f"preview: {tl.save_image(preview_svg(analyzer, rows), args.preview)}")


if __name__ == "__main__":
    main()
