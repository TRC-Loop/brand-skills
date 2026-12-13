"""color habits that make a page look generated, found in source text.

each detector reads one file's text and returns the line numbers where it saw the habit.
audit.py collects them across files and reports each kind once. see references/ai-tells.md.
none of these is an error: each is fine when it was chosen on purpose.
"""
import re

import colorlib as cl

COLOR_RE = re.compile(r"(?<![\w&/.])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b"
                      r"|\b(?:rgba?|hsla?|oklch|oklab)\([^()]*\)")

# ---------- stock purple-blue gradient ----------

GRADIENT_START = re.compile(r"\b(?:repeating-)?(?:linear|radial|conic)-gradient\(", re.I)
TAILWIND_STOP = re.compile(r"\b(from|via|to)-([a-z]+)-\d{2,3}\b")
TAILWIND_BAND = {"sky", "cyan", "blue", "indigo", "violet", "purple", "fuchsia", "pink"}
TAILWIND_VIOLET = {"indigo", "violet", "purple", "fuchsia"}

# ---------- tailwind's default accent as the brand ----------

# tailwind v3 hex values, plus the v4 oklch values: v4 accents reach past srgb, so after gamut
# mapping they land 0.02 to 0.03 away from the v3 hex, too far to match the v3 value alone
TAILWIND_DEFAULT_ACCENTS = {
    "indigo-500": "#6366f1", "indigo-600": "#4f46e5", "indigo-700": "#4338ca",
    "violet-500": "#8b5cf6", "violet-600": "#7c3aed", "violet-700": "#6d28d9",
    "v4 indigo-500": "oklch(58.5% 0.233 277.117)", "v4 indigo-600": "oklch(51.1% 0.262 276.966)",
    "v4 indigo-700": "oklch(45.7% 0.24 277.023)", "v4 violet-500": "oklch(60.6% 0.25 292.717)",
    "v4 violet-600": "oklch(54.1% 0.281 293.009)", "v4 violet-700": "oklch(49.1% 0.27 292.581)",
}
TAILWIND_SLATE = {
    "slate-50": "#f8fafc", "slate-100": "#f1f5f9", "slate-200": "#e2e8f0", "slate-300": "#cbd5e1",
    "slate-400": "#94a3b8", "slate-500": "#64748b", "slate-600": "#475569", "slate-700": "#334155",
    "slate-800": "#1e293b", "slate-900": "#0f172a", "slate-950": "#020617",
}
DEFAULT_MATCH = 0.012  # oklab distance: v3 hex and v4 oklch of one tailwind color are closer than this
ACCENT_CLASS = re.compile(r"\b(?:bg|text|border|ring|outline|fill|stroke|from|via|to|decoration|accent|caret|shadow)"
                          r"-(indigo|violet)-(500|600|700)\b")
SLATE_CLASS = re.compile(r"\b(?:bg|text|border|ring|divide)-slate-\d{2,3}\b")

# ---------- neon glow ----------

SHADOW_DECL = re.compile(r"\b(box-shadow|text-shadow|filter)\s*:\s*([^;{}]+)", re.I)
LENGTH = re.compile(r"(?<![\w.#-])(-?\d*\.?\d+)(?:px|rem|em)?(?![\w.%(])")
GLOW_MIN_BLUR = 12         # px; smaller blurs read as an outline or a crisp shadow
GLOW_MIN_CHROMA = 0.12     # tailwind cyan-400, the classic neon, sits at 0.134
GLOW_MIN_LIGHTNESS = 0.55
GLOW_MIN_ALPHA = 0.3       # a 20% tinted shadow is ordinary elevation, not a glow
GLOW_CENTERED = 0.25       # offsets at most this share of the blur: light around the element, not a cast shadow
GLOW_CLASS = re.compile(r"\b(?:shadow|drop-shadow)-(?:\[[^\]]*\]|(?:cyan|sky|blue|indigo|violet|purple|fuchsia|pink|"
                        r"emerald|green|lime|teal|rose)-\d{3}(?:/\d+)?)")
DARK_BACKGROUND_MAX_L = 0.2
# only the page background decides whether the page is dark, not one dark button somewhere
PAGE_RULE = re.compile(r"(?:^|[},])\s*(?:html|body|:root|main)\s*(?:,[^{]*)?\{([^{}]*)\}", re.I)
PAGE_BACKGROUND = re.compile(r"(?:\bbackground(?:-color)?|--(?:color-)?(?:bg|background|surface-0|page))\s*:\s*([^;{}]+)", re.I)
DARK_CLASS = re.compile(r"<(?:html|body|main)\b[^>]*\bbg-(?:black|(?:slate|gray|zinc|neutral|stone)-9[05]0)\b")

# ---------- glassmorphism ----------

BACKDROP_BLUR = re.compile(r"backdrop-filter\s*:\s*[^;{}]*blur\(|\bbackdrop-blur(?:-\w+)?\b", re.I)
FILL_DECL = re.compile(r"\bbackground(?:-color)?\s*:\s*([^;{}]+)", re.I)
TRANSLUCENT_LIGHT_CLASS = re.compile(r"\bbg-white/\d+|\bbg-white/\[")
TRANSLUCENT_MAX_ALPHA = 0.5
TRANSLUCENT_MIN_L = 0.85

# ---------- rainbow badges ----------

SOFT_BADGE = re.compile(r"\bbg-([a-z]+)-(?:50|100|200)\b[^\"'`>]*?\btext-\1-(?:600|700|800|900)\b"
                        r"|\btext-([a-z]+)-(?:600|700|800|900)\b[^\"'`>]*?\bbg-\2-(?:50|100|200)\b")
NEUTRAL_FAMILIES = {"slate", "gray", "zinc", "neutral", "stone", "white", "black"}
RAINBOW_MIN_FAMILIES = 5


def colors_in(text):
    out = []
    for match in COLOR_RE.finditer(text):
        try:
            out.append(cl.parse(match.group()))
        except cl.ColorError:
            pass
    return out


def line_of(text, index):
    return text.count("\n", 0, index) + 1


def gradient_bodies(line):
    """the argument text of every *-gradient( ... ) on the line, nested parens included."""
    out = []
    for match in GRADIENT_START.finditer(line):
        depth, start = 1, match.end()
        for index in range(start, len(line)):
            depth += {"(": 1, ")": -1}.get(line[index], 0)
            if depth == 0:
                out.append(line[start:index])
                break
    return out


def stock_gradients(text):
    lines = []
    for number, line in enumerate(text.splitlines(), 1):
        if any(cl.looks_generated_gradient(colors_in(body)) for body in gradient_bodies(line)):
            lines.append(number)
            continue
        families = {m.group(2) for m in TAILWIND_STOP.finditer(line)}
        has_ends = re.search(r"\bfrom-", line) and re.search(r"\bto-", line)
        if has_ends and len(families) > 1 and families <= TAILWIND_BAND and families & TAILWIND_VIOLET:
            lines.append(number)
    return lines


_ACCENTS = [cl.parse(h) for h in TAILWIND_DEFAULT_ACCENTS.values()]
_SLATES = [cl.parse(h) for h in TAILWIND_SLATE.values()]


def near_any(color, references):
    return any(cl.delta_e(color, ref) < DEFAULT_MATCH for ref in references)


def default_accents(text):
    """(accent lines, slate lines): tailwind's stock indigo or violet, and its slate grays."""
    accent, slate = [], []
    for number, line in enumerate(text.splitlines(), 1):
        found = colors_in(line)
        if ACCENT_CLASS.search(line) or any(near_any(c, _ACCENTS) for c in found):
            accent.append(number)
        # one entry per slate use, so a :root line that defines four slates counts as four
        slate += [number] * (len(SLATE_CLASS.findall(line)) + sum(near_any(c, _SLATES) for c in found))
    return accent, slate


def top_level_split(value):
    """split a css list on commas outside parentheses: one entry per shadow."""
    parts, depth, start = [], 0, 0
    for index, char in enumerate(value):
        depth += {"(": 1, ")": -1}.get(char, 0)
        if char == "," and depth == 0:
            parts.append(value[start:index])
            start = index + 1
    return parts + [value[start:]]


def is_glow(shadow):
    """one shadow: vivid, light, mostly opaque, big blur, and centered on the element."""
    colors = colors_in(shadow)
    if not any(c.c >= GLOW_MIN_CHROMA and c.l >= GLOW_MIN_LIGHTNESS and c.alpha >= GLOW_MIN_ALPHA for c in colors):
        return False
    lengths = [float(m.group(1)) for m in LENGTH.finditer(COLOR_RE.sub(" ", shadow))]
    if len(lengths) < 3:  # x y blur [spread]; drop-shadow() inside filter has the same order
        return False
    x, y, blur = lengths[:3]
    return blur >= GLOW_MIN_BLUR and max(abs(x), abs(y)) <= blur * GLOW_CENTERED


def neon_glows(text):
    """lines with a vivid centered glow, and whether the page background is near black."""
    lines = []
    for match in SHADOW_DECL.finditer(text):
        if any(is_glow(s) for s in top_level_split(match.group(2))):
            lines.append(line_of(text, match.start()))
    for number, line in enumerate(text.splitlines(), 1):
        for match in GLOW_CLASS.finditer(line):
            token = match.group()
            if "[" not in token or is_glow(token[token.index("[") + 1:-1].replace("_", " ")):
                lines.append(number)
                break
    page_fills = [m.group(1) for rule in PAGE_RULE.finditer(text) for m in PAGE_BACKGROUND.finditer(rule.group(1))]
    dark = bool(DARK_CLASS.search(text)) or any(
        c.l <= DARK_BACKGROUND_MAX_L for fill in page_fills for c in colors_in(fill))
    return sorted(set(lines)), dark


def translucent_light(fill):
    return bool(TRANSLUCENT_LIGHT_CLASS.search(fill)) or any(
        c.alpha <= TRANSLUCENT_MAX_ALPHA and c.l >= TRANSLUCENT_MIN_L for c in colors_in(fill))


def glass(text):
    """a backdrop blur over a translucent light background, in one css rule or one class list.
    borders and shadows do not count: a dark tag with a faint white border over a photo is not glass."""
    lines = []
    for block in re.finditer(r"\{[^{}]*\}", text):
        body = block.group()
        if BACKDROP_BLUR.search(body) and any(translucent_light(m.group(1)) for m in FILL_DECL.finditer(body)):
            lines.append(line_of(text, block.start()))
    for number, line in enumerate(text.splitlines(), 1):
        if "{" not in line and BACKDROP_BLUR.search(line) and TRANSLUCENT_LIGHT_CLASS.search(line):
            lines.append(number)
    return sorted(set(lines))


def soft_badges(text):
    """{color family: [line numbers]} for tailwind soft badges such as bg-green-100 text-green-800."""
    families = {}
    for number, line in enumerate(text.splitlines(), 1):
        for match in SOFT_BADGE.finditer(line):
            family = match.group(1) or match.group(2)
            if family not in NEUTRAL_FAMILIES:
                families.setdefault(family, []).append(number)
    return families


class Tells:
    """collects places per habit across files and words the findings."""

    def __init__(self):
        self.gradient, self.accent, self.slate, self.glow, self.glass = [], [], [], [], []
        self.dark_page = False
        self.badges = {}

    def read(self, path, text):
        where = lambda numbers: [f"{path}:{n}" for n in numbers]  # noqa: E731
        self.gradient += where(stock_gradients(text))
        accent, slate = default_accents(text)
        self.accent += where(accent)
        self.slate += where(slate)
        glows, dark = neon_glows(text)
        self.glow += where(glows)
        self.dark_page = self.dark_page or dark
        self.glass += where(glass(text))
        for family, numbers in soft_badges(text).items():
            self.badges.setdefault(family, []).extend(where(numbers))

    def findings(self, show):
        out = []
        if self.gradient:
            out.append(f"stock purple-blue gradient, {len(self.gradient)} place(s) at {show(self.gradient)}: "
                       + cl.GENERATED_GRADIENT_NOTE)
        if len(self.accent) >= 3:
            slate = " together with tailwind's slate grays" if len(self.slate) >= 3 else ""
            out.append(f"tailwind's default indigo or violet used as the accent{slate}, {len(self.accent)} place(s) at "
                       f"{show(self.accent)}: the out-of-the-box tailwind look. derive the accent and tinted neutrals "
                       "from the brand color instead (theme.py, scale.py)")
        if self.glow and self.dark_page:
            out.append(f"neon glow: vivid blurred shadows on a near-black page, {len(self.glow)} place(s) at "
                       f"{show(self.glow)}. a generated-site staple that also smears text edges; use elevation through "
                       "lighter surfaces, or one subtle glow on the single most important element")
        if self.glass:
            out.append(f"glassmorphism: backdrop blur over a translucent light fill, {len(self.glass)} place(s) at "
                       f"{show(self.glass)}. it lowers text contrast in ways no checker can measure and reads as a "
                       "template; use a solid surface one step lighter or darker than the background")
        if len(self.badges) >= RAINBOW_MIN_FAMILIES:
            places = sorted({p for found in self.badges.values() for p in found})
            out.append(f"rainbow badges: soft tag colors in {len(self.badges)} hues ({', '.join(sorted(self.badges))}) at "
                       f"{show(places)}. color with no meaning is noise; use one neutral badge style and keep color for "
                       "status (success, warning, danger)")
        return out
