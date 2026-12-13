#!/usr/bin/env python3
"""quality checks for a font you are designing or about to ship.

usage: fontcheck.py FONT [--strict]

checks the things that make a typeface look uneven or break on a platform:
missing glyphs, empty glyphs, baseline and height consistency, overshoot of
round letters, side bearings, space width, figure widths, vertical metrics
that disagree between macos and windows, clipping on windows.
exit code 1 on errors (and on warnings with --strict). needs fontTools.
"""
import argparse
import sys

import typelib as tl

ERROR, WARN, INFO = "error", "warn", "info"
ORDER = {ERROR: 0, WARN: 1, INFO: 2}

REQUIRED = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,:;!?'\"()-"
RECOMMENDED = "&@#%*+=/_[]{}<>|\\~^$€£‘’“”–—…•"
FLAT_LOWER, ROUND_LOWER = "xvwz", "oce"
FLAT_UPPER, ROUND_UPPER = "HEITZ", "OCG"
SYMMETRIC = "oOH08"
BASELINE_LETTERS = "xzHEIZn"
BASIC_TALL, BASIC_DEEP = "bdfhklHT", "gjpqy"
HEIGHT_TOLERANCE = 0.012
BASELINE_TOLERANCE = 0.006
OVERSHOOT_MIN, OVERSHOOT_MAX = 0.004, 0.05
SYMMETRY_TOLERANCE = 0.012
SPACE_RANGE = (0.14, 0.36)
METRIC_TOLERANCE = 0.04
MAX_LISTED = 14


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, code, message):
        self.items.append((level, code, message))

    def show(self):
        for level, code, message in sorted(self.items, key=lambda i: ORDER[i[0]]):
            print(f"{level.upper():5} {code:18} {message}")
        counts = {lvl: sum(1 for i in self.items if i[0] == lvl) for lvl in ORDER}
        print(f"\n{counts[ERROR]} error(s), {counts[WARN]} warning(s), {counts[INFO]} note(s)")
        return counts


def listed(chars):
    shown = " ".join(chars[:MAX_LISTED])
    return shown + (f" and {len(chars) - MAX_LISTED} more" if len(chars) > MAX_LISTED else "")


def box(font, char):
    return tl.char_bounds(font, char) if tl.glyph_for(font, char) else None


def check_coverage(font, report):
    missing = [c for c in REQUIRED if tl.glyph_for(font, c) is None]
    if missing:
        report.add(ERROR, "missing-glyphs", f"basic characters without a glyph: {listed(missing)}")
    if tl.glyph_for(font, " ") is None:
        report.add(ERROR, "no-space", "the font has no space character")
    extra = [c for c in RECOMMENDED if tl.glyph_for(font, c) is None]
    if extra:
        report.add(INFO, "thin-coverage", f"common characters without a glyph: {listed(extra)}")
    empty = [c for c in REQUIRED if tl.glyph_for(font, c) and box(font, c) is None]
    if empty:
        report.add(ERROR, "empty-glyphs", f"mapped but drawn empty: {listed(empty)}")
    stuck = [c for c in REQUIRED if tl.glyph_for(font, c) and tl.advance(font, tl.glyph_for(font, c)) <= 0]
    if stuck:
        report.add(ERROR, "zero-advance", f"advance width is 0, so these overprint the next letter: {listed(stuck)}")


def tops(font, chars):
    return {c: box(font, c)[3] for c in chars if box(font, c)}


def bottoms(font, chars):
    return {c: box(font, c)[1] for c in chars if box(font, c)}


def median(values):
    ordered = sorted(values)
    return ordered[len(ordered) // 2]


def check_heights(font, m, report, flat, label, height):
    """flat-topped letters of one kind should share a height. one outlier may be a design choice."""
    values = tops(font, flat)
    if not values or not height:
        return
    if len(values) < 3:
        # too few letters to compare with each other, which is exactly the state of a font in its
        # first rounds (control letters only). compare each with the height the font declares
        off = {c: v for c, v in values.items() if abs(v - height) > HEIGHT_TOLERANCE * m.upm}
        if off:
            detail = ", ".join(f"{c} {tl.fmt(v)}" for c, v in off.items())
            report.add(WARN, "off-declared-height", f"{label} {detail}: flat top is not at the declared {label} height "
                                                     f"{tl.fmt(height)}; fix the drawing or the metric in font.json")
        return
    middle = median(values.values())
    off = {c: v for c, v in values.items() if abs(v - middle) > HEIGHT_TOLERANCE * m.upm}
    if not off:
        return
    detail = ", ".join(f"{c} {tl.fmt(v)}" for c, v in values.items())
    if len(off) == 1:
        report.add(INFO, "height-outlier", f"{label} {listed(list(off))} differs from the others ({detail}); fine if intended")
    else:
        report.add(WARN, "uneven-height", f"{label} letters do not share a height ({detail}); flat tops should line up")


def check_baseline(font, m, report):
    """flat letters should stand on one line, normally y = 0."""
    # italic lowercase ends in exit strokes that dip under the line on purpose, so only capitals count there
    letters = "".join(c for c in BASELINE_LETTERS if c.isupper()) if m.italic else BASELINE_LETTERS
    values = bottoms(font, letters)
    if not values:
        return
    if len(values) < 3:
        # too few to find a shared line; the baseline itself is the reference
        off = {c: v for c, v in values.items() if abs(v) > BASELINE_TOLERANCE * m.upm}
        if off:
            detail = ", ".join(f"{c} {tl.fmt(v)}" for c, v in off.items())
            report.add(WARN, "off-baseline", f"these letters do not stand on the baseline y = 0: {detail}")
        return
    middle = median(values.values())
    off = {c: v for c, v in values.items() if abs(v - middle) > BASELINE_TOLERANCE * m.upm}
    if off:
        detail = ", ".join(f"{c} {tl.fmt(v)}" for c, v in off.items())
        report.add(WARN, "off-baseline", f"these letters do not stand on the same line as the others (y = {tl.fmt(middle)}): {detail}")
    if abs(middle) > BASELINE_TOLERANCE * m.upm:
        report.add(INFO, "baseline-offset", f"letters stand at y = {tl.fmt(middle)}, not on the baseline y = 0; "
                                            "text will sit off when mixed with other fonts")


def check_overshoot(font, m, report, flat, rounds, label):
    """round letters must reach slightly past flat ones, or they look too small."""
    flat_tops, round_tops, round_bottoms = tops(font, flat), tops(font, rounds), bottoms(font, rounds)
    declared = m.cap_height if label == "capital" else m.x_height
    if not round_tops:
        return
    if not flat_tops and not declared:
        return
    # with no flat letter drawn yet (only n and o, say), measure against the declared height
    height = sorted(flat_tops.values())[len(flat_tops) // 2] if flat_tops else declared
    low, high = OVERSHOOT_MIN * height, OVERSHOOT_MAX * height
    none = {c for c in round_tops if round_tops[c] - height < low and -round_bottoms[c] < low}
    much = {c for c in round_tops if round_tops[c] - height > high or -round_bottoms[c] > high}
    most = len(round_tops) / 2
    if none:
        report.add(WARN if len(none) > most else INFO, "no-overshoot",
                   f"{label} round letters {listed(sorted(none))} do not reach past the flat height {tl.fmt(height)} "
                   f"or below the baseline; rounds drawn to the same height as flat letters look smaller. overshoot "
                   f"by 1 to 3% ({tl.fmt(height * 0.01, 0)} to {tl.fmt(height * 0.03, 0)} units)")
    if much:
        report.add(WARN if len(much) > most else INFO, "big-overshoot",
                   f"{label} round letters {listed(sorted(much))} overshoot by more than {OVERSHOOT_MAX * 100:.0f}%")


def bearings(font, char):
    glyph, bounds = tl.glyph_for(font, char), box(font, char)
    if not glyph or not bounds:
        return None
    return bounds[0], tl.advance(font, glyph) - bounds[2]


def mid_bearings(font, char, height):
    """space left and right of the letter at half its height, so serifs do not count."""
    glyph = tl.glyph_for(font, char)
    if not glyph or not height:
        return None
    profile = tl.side_profile(tl.polylines(font, glyph), [height / 2])[0]
    return (profile[0], tl.advance(font, glyph) - profile[1]) if profile else None


def check_bearings(font, m, report):
    if m.italic:
        return
    lopsided = []
    for char in SYMMETRIC:
        sides = bearings(font, char)
        if sides and abs(sides[0] - sides[1]) > SYMMETRY_TOLERANCE * m.upm:
            lopsided.append(f"{char} {tl.fmt(sides[0])}/{tl.fmt(sides[1])}")
    if lopsided and not m.monospace:
        report.add(INFO, "uneven-bearings", "symmetric letters with different left/right side bearings: "
                                            + ", ".join(lopsided[:MAX_LISTED]) + ". fine if intended, otherwise center them")
    straight, rounded = mid_bearings(font, "H", m.cap_height), mid_bearings(font, "O", m.cap_height)
    if straight and rounded and not m.monospace and min(rounded) > max(straight) + SYMMETRY_TOLERANCE * m.upm:
        report.add(WARN, "round-bearings", f"O has more space beside it ({tl.fmt(rounded[0])}) than the stems of H "
                                           f"({tl.fmt(straight[0])}); round sides need less space than straight ones, "
                                           "or O will look isolated")
    negative = [c for c in "HnOo" if bearings(font, c) and min(bearings(font, c)) < 0]
    if negative and not m.monospace:
        report.add(WARN, "negative-bearings", f"{listed(negative)} stick out of their own advance width and will touch neighbors")


def check_space(font, m, report):
    glyph = tl.glyph_for(font, " ")
    if not glyph or m.monospace:
        return
    share = tl.advance(font, glyph) / m.upm
    low, high = SPACE_RANGE
    if not low <= share <= high:
        report.add(WARN, "space-width", f"the word space is {share:.2f} em; text fonts use about 0.2 to 0.3 em "
                                        f"({tl.fmt(0.2 * m.upm)} to {tl.fmt(0.3 * m.upm)} units)")


def check_figures(font, m, report):
    widths = {c: tl.advance(font, tl.glyph_for(font, c)) for c in "0123456789" if tl.glyph_for(font, c)}
    if len(widths) == 10 and len(set(widths.values())) > 1 and not m.monospace:
        has_tnum = "GSUB" in font and font["GSUB"].table.FeatureList and any(
            r.FeatureTag == "tnum" for r in font["GSUB"].table.FeatureList.FeatureRecord)
        if not has_tnum:
            report.add(INFO, "figures", "figures have different widths and there is no tnum feature; numbers in "
                                        "tables and counters will not line up")


def check_vertical_metrics(font, m, report):
    os2, hhea, head = font.get("OS/2"), font["hhea"], font["head"]
    if os2 is None:
        report.add(ERROR, "no-os2", "no OS/2 table; windows will reject or mis-space the font")
        return
    tolerance = METRIC_TOLERANCE * m.upm
    mac_total = hhea.ascent - hhea.descent + hhea.lineGap
    win_box = os2.usWinAscent + os2.usWinDescent
    # windows adds the part of the hhea line gap that the win box does not already cover
    win_total = win_box + max(0, hhea.lineGap - (win_box - (hhea.ascent - hhea.descent)))
    typo_total = os2.sTypoAscender - os2.sTypoDescender + os2.sTypoLineGap
    uses_typo = bool(os2.fsSelection & tl.USE_TYPO_METRICS)
    other, label = (typo_total, "typo metrics (use_typo_metrics is set)") if uses_typo else (win_total, "win metrics")
    if abs(mac_total - other) > tolerance:
        report.add(WARN, "line-height-differs", f"hhea gives a line of {tl.fmt(mac_total)} units, {label} give "
                                                f"{tl.fmt(other)}; line-height: normal will differ between platforms. "
                                                "make hhea, typo and win agree")
    highest = max((box(font, c)[3] for c in BASIC_TALL if box(font, c)), default=0)
    lowest = min((box(font, c)[1] for c in BASIC_DEEP if box(font, c)), default=0)
    if highest > os2.usWinAscent or -lowest > os2.usWinDescent:
        report.add(WARN, "win-clipping", f"basic letters reach {tl.fmt(highest)}/{tl.fmt(lowest)} but usWinAscent/Descent "
                                         f"are {os2.usWinAscent}/{os2.usWinDescent}; windows clips what lies outside")


def check_names(font, report):
    if not tl.name_of(font, 1) or not tl.name_of(font, 2):
        report.add(ERROR, "no-names", "family or style name is missing from the name table")


def run(path):
    font = tl.load_font(path)
    m = tl.metrics(font)
    report = Report()
    check_names(font, report)
    check_coverage(font, report)
    check_baseline(font, m, report)
    check_heights(font, m, report, FLAT_LOWER, "lowercase", m.x_height)
    check_heights(font, m, report, FLAT_UPPER, "capital", m.cap_height)
    if not m.italic:
        check_overshoot(font, m, report, FLAT_LOWER, ROUND_LOWER, "lowercase")
        check_overshoot(font, m, report, FLAT_UPPER, ROUND_UPPER, "capital")
    check_bearings(font, m, report)
    check_space(font, m, report)
    check_figures(font, m, report)
    check_vertical_metrics(font, m, report)
    kerning = tl.Kerning(font)
    if not kerning.present and not m.monospace:
        report.add(WARN, "no-kerning", "no kerning; pairs like AV, To, Ty, r. will show gaps. see kerncheck.py --suggest")
    print(f"{tl.family_name(font)} {tl.style_name(font)}")
    return report.show()


def main():
    parser = argparse.ArgumentParser(description="quality checks for a font")
    parser.add_argument("font")
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    args = parser.parse_args()
    counts = run(args.font)
    sys.exit(1 if counts[ERROR] or (args.strict and counts[WARN]) else 0)


if __name__ == "__main__":
    main()
