"""shared helpers for the type-craft scripts: files, numbers, font metrics, outlines, kerning.

only the font scripts need fontTools. it is imported lazily so the css scripts run without it.
"""
import os
import shutil
import signal
import subprocess
import sys
import tempfile
from dataclasses import dataclass

EXIT_BAD_INPUT = 2

# end quietly when the output is piped into head or a pager that closes early
if hasattr(signal, "SIGPIPE"):
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)

SKIP_DIRS = {"node_modules", "dist", "build", "vendor", "out", "target", "__pycache__"}
FONT_EXTENSIONS = (".ttf", ".otf", ".woff", ".woff2", ".ttc")
RSVG = "rsvg-convert"
CURVE_STEPS = 10
USE_TYPO_METRICS = 1 << 7
ITALIC_BIT = 1 << 0
MONOSPACE_PROBES = "ilmwMW.0"
MIN_MONOSPACE_PROBES = 4

# share of each character in running english text, space included
LETTER_FREQUENCY = {
    " ": 18.0, "e": 10.4, "t": 7.4, "a": 6.7, "o": 6.2, "i": 5.7, "n": 5.5, "s": 5.2, "h": 5.0, "r": 4.9,
    "d": 3.5, "l": 3.3, "c": 2.3, "u": 2.3, "m": 2.0, "w": 2.0, "f": 1.8, "g": 1.6, "y": 1.6, "p": 1.6,
    "b": 1.2, "v": 0.8, "k": 0.6, "j": 0.12, "x": 0.12, "q": 0.08, "z": 0.06,
}


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(EXIT_BAD_INPUT)


def fmt(value, digits=2):
    """number as short text: fixed decimals, trailing zeros dropped, never a locale comma."""
    text = f"{value:.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def walk(paths, extensions):
    """yield files with the given extensions; folders are searched, junk folders skipped."""
    for path in paths:
        if os.path.isfile(path):
            yield path
            continue
        if not os.path.isdir(path):
            fail(f"no such file or folder: {path}")
        for root, dirs, files in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            for name in sorted(files):
                if name.lower().endswith(extensions):
                    yield os.path.join(root, name)


# ---------- fonts ----------

def require_fonttools():
    try:
        import fontTools  # noqa: F401
    except ImportError:
        fail("this script needs fontTools. install it with: pip install fonttools")


def collection_size(path):
    """number of fonts in a .ttc/.otc collection, 1 for a single font."""
    try:
        with open(path, "rb") as handle:
            header = handle.read(12)
    except OSError:
        return 1
    if len(header) == 12 and header[:4] == b"ttcf":
        return int.from_bytes(header[8:12], "big")
    return 1


def load_font(path, number=0):
    """open a ttf, otf, woff, woff2 or ttc."""
    require_fonttools()
    from fontTools.ttLib import TTFont, TTLibError
    if os.path.isdir(path):
        fail(f"{path} is a folder; pass one font file")
    if not os.path.isfile(path):
        fail(f"no such font file: {path}")
    try:
        font = TTFont(path, fontNumber=number, lazy=False)
        count = collection_size(path)
        if count > 1:
            # a collection (.ttc) holds several fonts; say which one every result describes
            print(f"# {os.path.basename(path)} is a collection of {count} fonts; this reads font {number} "
                  f"({name_of(font, 4, 'unnamed')}). extract the one you need with: "
                  f"python3 -c \"from fontTools.ttLib import TTCollection as C; [f.save(f'font{{i}}.ttf') "
                  f"for i, f in enumerate(C('{path}'))]\"", file=sys.stderr)
        return font
    except ImportError:
        fail("reading woff2 needs the brotli package: pip install brotli")
    except (TTLibError, OSError, ValueError, KeyError) as exc:
        fail(f"cannot read {path} as a font: {exc}")


def name_of(font, name_id, default=""):
    record = font["name"].getDebugName(name_id) if "name" in font else None
    return record or default


def family_name(font):
    return name_of(font, 16) or name_of(font, 1, "Unknown")


def style_name(font):
    return name_of(font, 17) or name_of(font, 2, "Regular")


def glyph_for(font, char):
    """glyph name for a character, or None."""
    return font.getBestCmap().get(ord(char))


def advance(font, glyph):
    return font["hmtx"][glyph][0]


def bounds(font, glyph):
    """(xmin, ymin, xmax, ymax) of a glyph's outline, or None when it is empty."""
    from fontTools.pens.boundsPen import BoundsPen
    glyph_set = font.getGlyphSet()
    pen = BoundsPen(glyph_set)
    glyph_set[glyph].draw(pen)
    return pen.bounds


def char_bounds(font, char):
    glyph = glyph_for(font, char)
    return bounds(font, glyph) if glyph else None


@dataclass
class Metrics:
    upm: int
    ascent: float
    descent: float
    line_gap: float
    source: str
    x_height: float
    cap_height: float
    avg_width: float
    italic: bool
    monospace: bool
    weight: int


def top_of(font, char):
    box = char_bounds(font, char)
    return box[3] if box else 0.0


def vertical_metrics(font):
    """the ascent, descent and line gap browsers use: typo if the font says so, else hhea."""
    os2, hhea = font.get("OS/2"), font["hhea"]
    if os2 is not None and os2.fsSelection & USE_TYPO_METRICS:
        return os2.sTypoAscender, -os2.sTypoDescender, os2.sTypoLineGap, "typo"
    return hhea.ascent, -hhea.descent, hhea.lineGap, "hhea"


def average_width(font):
    """frequency-weighted advance of lowercase letters and space, in font units."""
    total = weight_sum = 0.0
    for char, weight in LETTER_FREQUENCY.items():
        glyph = glyph_for(font, char)
        if glyph:
            total += advance(font, glyph) * weight
            weight_sum += weight
    return total / weight_sum if weight_sum else 0.0


def metrics(font):
    os2 = font.get("OS/2")
    ascent, descent, gap, source = vertical_metrics(font)
    x_height = getattr(os2, "sxHeight", 0) or top_of(font, "x")
    cap_height = getattr(os2, "sCapHeight", 0) or top_of(font, "H")
    probes = [advance(font, g) for g in (glyph_for(font, c) for c in MONOSPACE_PROBES) if g]
    monospace = len(probes) >= MIN_MONOSPACE_PROBES and len(set(probes)) == 1
    italic = bool(os2 is not None and os2.fsSelection & ITALIC_BIT) or font["post"].italicAngle != 0
    return Metrics(font["head"].unitsPerEm, ascent, descent, gap, source, x_height, cap_height,
                   average_width(font), italic, monospace, getattr(os2, "usWeightClass", 400))


# ---------- outlines ----------

def flatten_pen_class():
    from fontTools.pens.basePen import BasePen

    class FlattenPen(BasePen):
        """collects a glyph as closed polylines."""

        def __init__(self, glyph_set):
            super().__init__(glyph_set)
            self.contours = []

        def _moveTo(self, pt):
            self.contours.append([pt])

        def _lineTo(self, pt):
            self.contours[-1].append(pt)

        def _curveToOne(self, c1, c2, pt):
            p0 = self.contours[-1][-1]
            for i in range(1, CURVE_STEPS + 1):
                t = i / CURVE_STEPS
                u = 1 - t
                self.contours[-1].append((
                    u ** 3 * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * pt[0],
                    u ** 3 * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * pt[1]))

    return FlattenPen


def polylines(font, glyph):
    """the glyph outline as a list of closed point lists, in font units."""
    glyph_set = font.getGlyphSet()
    pen = flatten_pen_class()(glyph_set)
    glyph_set[glyph].draw(pen)
    return [c for c in pen.contours if len(c) > 2]


def crossings(contours, y):
    """x positions where the outline crosses the horizontal line at y."""
    hits = []
    for contour in contours:
        for (x0, y0), (x1, y1) in zip(contour, contour[1:] + contour[:1]):
            if (y0 > y) != (y1 > y):
                hits.append(x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return hits


def side_profile(contours, levels):
    """per level: (leftmost ink, rightmost ink), or None where the glyph has no ink."""
    out = []
    for y in levels:
        hits = crossings(contours, y)
        out.append((min(hits), max(hits)) if hits else None)
    return out


def svg_path(font, glyph, scale, x, baseline):
    """svg path data for a glyph placed with its origin at (x, baseline)."""
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    glyph_set = font.getGlyphSet()
    pen = SVGPathPen(glyph_set, ntos=lambda v: fmt(v, 2))
    glyph_set[glyph].draw(TransformPen(pen, (scale, 0, 0, -scale, x, baseline)))
    return pen.getCommands()


# ---------- kerning ----------

class Kerning:
    """pair adjustments from the gpos kern feature, or the legacy kern table."""

    def __init__(self, font):
        self.lookups = self.read_gpos(font)
        self.legacy = self.read_legacy(font) if not self.lookups else {}

    @staticmethod
    def read_legacy(font):
        if "kern" not in font:
            return {}
        pairs = {}
        for table in font["kern"].kernTables:
            pairs.update(getattr(table, "kernTable", {}))
        return pairs

    @staticmethod
    def read_gpos(font):
        gpos = font.get("GPOS")
        if gpos is None or not gpos.table.FeatureList or not gpos.table.LookupList:
            return []
        indexes = set()
        for record in gpos.table.FeatureList.FeatureRecord:
            if record.FeatureTag == "kern":
                indexes.update(record.Feature.LookupListIndex)
        lookups = []
        for index in sorted(indexes):
            subtables = [getattr(s, "ExtSubTable", s) for s in gpos.table.LookupList.Lookup[index].SubTable]
            pair_tables = [Kerning.index_subtable(s) for s in subtables if type(s).__name__ == "PairPos"]
            if pair_tables:
                lookups.append(pair_tables)
        return lookups

    @staticmethod
    def index_subtable(sub):
        """turn a pairpos subtable into plain dicts for fast lookup."""
        coverage = {g: i for i, g in enumerate(sub.Coverage.glyphs)}
        if sub.Format == 1:
            pairs = {}
            for glyph, index in coverage.items():
                for record in sub.PairSet[index].PairValueRecord:
                    pairs[(glyph, record.SecondGlyph)] = getattr(record.Value1, "XAdvance", 0) or 0
            return {"format": 1, "coverage": coverage, "pairs": pairs}
        rows = [[getattr(c.Value1, "XAdvance", 0) or 0 for c in row.Class2Record] for row in sub.Class1Record]
        return {"format": 2, "coverage": coverage, "class1": sub.ClassDef1.classDefs if sub.ClassDef1 else {},
                "class2": sub.ClassDef2.classDefs if sub.ClassDef2 else {}, "rows": rows}

    @staticmethod
    def lookup_value(tables, left, right):
        """first subtable that covers the pair wins, as in the opentype spec."""
        for table in tables:
            if left not in table["coverage"]:
                continue
            if table["format"] == 1:
                if (left, right) in table["pairs"]:
                    return table["pairs"][(left, right)]
                continue
            return table["rows"][table["class1"].get(left, 0)][table["class2"].get(right, 0)]
        return 0

    def value(self, left, right):
        if self.legacy:
            return self.legacy.get((left, right), 0)
        return sum(self.lookup_value(tables, left, right) for tables in self.lookups)

    @property
    def present(self):
        return bool(self.lookups or self.legacy)

    @property
    def kind(self):
        if self.lookups:
            return "gpos"
        return "legacy kern table" if self.legacy else "none"


# ---------- writing files ----------

def ensure_folder(path):
    """create the folder a file is about to be written into."""
    folder = os.path.dirname(path)
    if not folder:
        return
    try:
        os.makedirs(folder, exist_ok=True)
    except OSError as exc:
        fail(f"cannot create the folder {folder}: {exc.strerror}")


def write_text(path, text):
    ensure_folder(path)
    try:
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
    except OSError as exc:
        fail(f"cannot write {path}: {exc.strerror}")


# ---------- images ----------

def render_png(svg_text, path):
    if shutil.which(RSVG):
        with tempfile.NamedTemporaryFile("w", suffix=".svg", delete=False, encoding="utf-8") as handle:
            handle.write(svg_text)
        try:
            subprocess.run([RSVG, "-o", path, handle.name], check=True)
        finally:
            os.unlink(handle.name)
        return True
    try:
        import cairosvg
    except ImportError:
        return False
    cairosvg.svg2png(bytestring=svg_text.encode("utf-8"), write_to=path)
    return True


def save_image(svg_text, path):
    """write png when a renderer exists, otherwise svg. returns the path written."""
    ensure_folder(path)
    if path.lower().endswith(".png"):
        if render_png(svg_text, path):
            return path
        path = path[:-4] + ".svg"
        print("note: no png renderer found (rsvg-convert, or pip install cairosvg); wrote svg instead", file=sys.stderr)
    write_text(path, svg_text)
    return path
