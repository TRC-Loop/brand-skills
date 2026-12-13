"""color math shared by all scripts: parsing, spaces, gamut, contrast, cvd.

the source of truth for a color is oklch. everything else is derived.
"""
import colorsys
import math
import re
from dataclasses import dataclass

EPS = 1e-6
GAMUT_SLACK = 1e-4
SEARCH_STEPS = 24
MAX_CHROMA = 0.4
ACHROMATIC_CHROMA = 0.002
P3_WIDEN_FROM = 0.5    # share of the srgb chroma a color must use before it gets a p3 version. low enough that a
                       # primary and its hover and active states widen together; P3_MIN_GAIN drops the invisible ones
P3_SOLVE_ROUNDS = 4    # chroma and lightness are solved in turn; 4 rounds settle to well under 0.001
P3_BACKOFF = 0.99
P3_MIN_GAIN = 0.01     # oklab distance below which the p3 version would look the same

WCAG_COEFFS = (0.2126, 0.7152, 0.0722)
WCAG_TEXT = 4.5
WCAG_LARGE = 3.0
WCAG_UI = 3.0
WCAG_AAA = 7.0

# apca 0.0.98G-4g constants
APCA_COEFFS = (0.2126729, 0.7151522, 0.0721750)
APCA_EXP = 2.4
APCA_BLACK_THRESHOLD = 0.022
APCA_BLACK_CLAMP = 1.414
APCA_NORM_BG, APCA_NORM_TEXT = 0.56, 0.57
APCA_REV_BG, APCA_REV_TEXT = 0.65, 0.62
APCA_SCALE = 1.14
APCA_OFFSET = 0.027
APCA_LOW_CLIP = 0.1
APCA_MIN_DELTA = 0.0005
APCA_LEVELS = ((90, "preferred for body text"), (75, "minimum for body text"),
               (60, "content text 16px bold / 24px and up"), (45, "large headings, ui labels"),
               (30, "placeholder, disabled, non-essential"), (15, "barely visible"))

# machado, oliveira, fernandes 2009, severity 1.0, applied to linear rgb
CVD_MATRICES = {
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "tritan": ((1.255528, -0.076749, -0.178779), (-0.078411, 0.930809, 0.147602), (0.004733, 0.691367, 0.303900)),
}
CVD_KINDS = ("protan", "deutan", "tritan", "gray")

SRGB_TO_P3 = ((0.8224621, 0.1775380, 0.0), (0.0331941, 0.9668058, 0.0), (0.0170827, 0.0723974, 0.9105199))

NAMED = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000", "lime": "#00ff00", "green": "#008000",
    "blue": "#0000ff", "yellow": "#ffff00", "cyan": "#00ffff", "aqua": "#00ffff", "magenta": "#ff00ff",
    "fuchsia": "#ff00ff", "gray": "#808080", "grey": "#808080", "silver": "#c0c0c0", "maroon": "#800000",
    "olive": "#808000", "navy": "#000080", "teal": "#008080", "purple": "#800080", "orange": "#ffa500",
    "pink": "#ffc0cb", "brown": "#a52a2a", "gold": "#ffd700", "indigo": "#4b0082", "violet": "#ee82ee",
    "coral": "#ff7f50", "salmon": "#fa8072", "crimson": "#dc143c", "tomato": "#ff6347", "turquoise": "#40e0d0",
    "rebeccapurple": "#663399", "transparent": "#00000000",
}


class ColorError(ValueError):
    """raised when a color string cannot be parsed."""


@dataclass(frozen=True)
class Color:
    """a color in oklch. l 0..1, c 0..~0.4, h in degrees."""
    l: float
    c: float
    h: float
    alpha: float = 1.0
    source_hsl: tuple = None

    def with_(self, l=None, c=None, h=None, alpha=None):
        return Color(self.l if l is None else l, self.c if c is None else c,
                     (self.h if h is None else h) % 360, self.alpha if alpha is None else alpha)


# ---------- space conversions ----------

def srgb_to_linear(v):
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def linear_to_srgb(v):
    return 12.92 * v if v <= 0.0031308 else 1.055 * (v ** (1 / 2.4)) - 0.055


def cbrt(v):
    return math.copysign(abs(v) ** (1 / 3), v)


def linear_to_oklab(rgb):
    r, g, b = rgb
    l_ = cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b)
    m_ = cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b)
    s_ = cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)
    return (0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_,
            1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_,
            0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_)


def oklab_to_linear(lab):
    lightness, a, b = lab
    l_ = (lightness + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m_ = (lightness - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s_ = (lightness - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return (4.0767416621 * l_ - 3.3077115913 * m_ + 0.2309699292 * s_,
            -1.2684380046 * l_ + 2.6097574011 * m_ - 0.3413193965 * s_,
            -0.0041960863 * l_ - 0.7034186147 * m_ + 1.7076147010 * s_)


def to_oklab(color):
    rad = math.radians(color.h)
    return (color.l, color.c * math.cos(rad), color.c * math.sin(rad))


def from_oklab(lab, alpha=1.0):
    lightness, a, b = lab
    chroma = math.hypot(a, b)
    hue = math.degrees(math.atan2(b, a)) % 360 if chroma > EPS else 0.0
    return Color(lightness, chroma, hue, alpha)


def to_linear(color):
    """linear srgb, not clamped, so out-of-gamut colors show as values outside 0..1."""
    return oklab_to_linear(to_oklab(color))


def from_srgb(r, g, b, alpha=1.0):
    return from_oklab(linear_to_oklab(tuple(srgb_to_linear(v) for v in (r, g, b))), alpha)


def from_hsl(h, s, l, alpha=1.0):
    """h in degrees, s and l in 0..1."""
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360, l, s)
    base = from_srgb(r, g, b, alpha)
    # remember the exact hsl so it prints back unchanged instead of via 8 bit rounding
    return Color(base.l, base.c, base.h, alpha, (h % 360, s * 100, l * 100))


# ---------- gamut ----------

def fits(linear, slack=GAMUT_SLACK):
    return all(-slack <= v <= 1 + slack for v in linear)


def in_srgb(color):
    return fits(to_linear(color))


def in_p3(color):
    r, g, b = to_linear(color)
    return fits(tuple(m[0] * r + m[1] * g + m[2] * b for m in SRGB_TO_P3))


def max_chroma(lightness, hue):
    """largest chroma that stays inside srgb at this lightness and hue."""
    lo, hi = 0.0, MAX_CHROMA
    for _ in range(SEARCH_STEPS):
        mid = (lo + hi) / 2
        if in_srgb(Color(lightness, mid, hue)):
            lo = mid
        else:
            hi = mid
    return lo


def max_chroma_p3(lightness, hue):
    """largest chroma that stays inside display-p3 at this lightness and hue."""
    lo, hi = 0.0, MAX_CHROMA
    for _ in range(SEARCH_STEPS):
        mid = (lo + hi) / 2
        if in_p3(Color(lightness, mid, hue)):
            lo = mid
        else:
            hi = mid
    return lo


def linear_luminance(color):
    """relative luminance (cie y) from unclamped linear srgb, so it also holds for colors outside srgb."""
    return sum(k * v for k, v in zip(WCAG_COEFFS, to_linear(color)))


def lightness_for_luminance(target, chroma, hue):
    """the oklch lightness at which this chroma and hue has the target luminance."""
    lo, hi = 0.0, 1.0
    for _ in range(SEARCH_STEPS):
        mid = (lo + hi) / 2
        if linear_luminance(Color(mid, chroma, hue)) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def widen_p3(color):
    """the display-p3 version of a color that srgb holds back, or None when p3 would add nothing.

    only clearly colored tokens (using P3_WIDEN_FROM or more of the srgb chroma at their lightness
    and hue) are widened. they keep their hue, take the same share of the p3 chroma,
    and their lightness is solved again so the relative luminance stays the same: every wcag and apca
    result of the srgb color therefore holds for the p3 color too."""
    base = gamut_map(color)
    limit = max_chroma(base.l, base.h)
    if base.c < ACHROMATIC_CHROMA or limit < EPS or base.c / limit < P3_WIDEN_FROM:
        return None
    share, target = min(1.0, base.c / limit), linear_luminance(base)
    lightness, chroma = base.l, base.c
    for _ in range(P3_SOLVE_ROUNDS):
        chroma = share * max_chroma_p3(lightness, base.h)
        lightness = lightness_for_luminance(target, chroma, base.h)
    while chroma > base.c and not in_p3(Color(lightness, chroma, base.h)):
        chroma *= P3_BACKOFF
        lightness = lightness_for_luminance(target, chroma, base.h)
    wide = Color(lightness, chroma, base.h, color.alpha)
    # measured without gamut mapping: delta_e would first pull the p3 color back into srgb
    gain = math.dist(to_oklab(wide), to_oklab(base))
    return wide if gain >= P3_MIN_GAIN else None


def gamut_map(color):
    """reduce chroma at constant lightness and hue until the color fits srgb."""
    lightness = min(1.0, max(0.0, color.l))
    clamped = color.with_(l=lightness)
    if in_srgb(clamped):
        return clamped
    return clamped.with_(c=min(color.c, max_chroma(lightness, color.h)))


def to_srgb(color):
    """gamma srgb floats in 0..1, gamut mapped."""
    linear = to_linear(gamut_map(color))
    rgb = tuple(min(1.0, max(0.0, linear_to_srgb(min(1.0, max(0.0, v))))) for v in linear)
    if is_gray(color):
        # float noise can put r, g, b on different sides of a rounding boundary
        # (#777676 instead of #767676); a gray must come out as a pure gray
        mean = sum(rgb) / 3
        rgb = (mean, mean, mean)
    return rgb


def is_gray(color):
    """no usable hue: the hue angle of such a color is noise and must not be built on."""
    return color.c < ACHROMATIC_CHROMA


def to_rgb8(color):
    return tuple(int(round(v * 255)) for v in to_srgb(color))


def to_hsl(color):
    """hue degrees, saturation and lightness in percent."""
    if color.source_hsl:
        return color.source_hsl
    r, g, b = (v / 255 for v in to_rgb8(color))
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return (h * 360, s * 100, l * 100)


# ---------- formatting ----------

def num(value, digits):
    text = f"{value:.{digits}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def fmt_hex(color):
    r, g, b = to_rgb8(color)
    tail = f"{int(round(color.alpha * 255)):02x}" if color.alpha < 1 else ""
    return f"#{r:02x}{g:02x}{b:02x}{tail}"


def alpha_part(color):
    return f" / {num(color.alpha, 2)}" if color.alpha < 1 else ""


def fmt_rgb(color):
    r, g, b = to_rgb8(color)
    return f"rgb({r} {g} {b}{alpha_part(color)})"


def fmt_hsl(color):
    h, s, l = to_hsl(color)
    return f"hsl({num(h, 1)} {num(s, 1)}% {num(l, 1)}%{alpha_part(color)})"


def fmt_oklch(color):
    mapped = gamut_map(color)
    hue = 0.0 if mapped.c < ACHROMATIC_CHROMA else mapped.h
    return f"oklch({num(mapped.l * 100, 1)}% {num(mapped.c, 3)} {num(hue, 1)}{alpha_part(color)})"


def fmt_p3(color):
    r, g, b = to_linear(color)
    p3 = tuple(linear_to_srgb(min(1.0, max(0.0, m[0] * r + m[1] * g + m[2] * b))) for m in SRGB_TO_P3)
    return f"color(display-p3 {' '.join(num(v, 4) for v in p3)}{alpha_part(color)})"


FORMATTERS = {"hex": fmt_hex, "rgb": fmt_rgb, "hsl": fmt_hsl, "oklch": fmt_oklch}
NOTATIONS = tuple(FORMATTERS)


def fmt(color, notation="hex"):
    return FORMATTERS[notation](color)


# ---------- parsing ----------

FUNCTION_RE = re.compile(r"^\s*([a-z]+)\(\s*([^)]*)\)\s*$", re.I)
HEX_RE = re.compile(r"^#?([0-9a-f]{3,4}|[0-9a-f]{6}|[0-9a-f]{8})$", re.I)


def parse_hex(text):
    digits = HEX_RE.match(text.strip()).group(1)
    if len(digits) in (3, 4):
        digits = "".join(ch * 2 for ch in digits)
    values = [int(digits[i:i + 2], 16) / 255 for i in range(0, len(digits), 2)]
    return from_srgb(values[0], values[1], values[2], values[3] if len(values) == 4 else 1.0)


def component(token, percent_of):
    """read one function argument; percentages scale to percent_of."""
    token = token.strip().lower()
    if token == "none":
        return 0.0
    if token.endswith("%"):
        return float(token[:-1]) / 100 * percent_of
    return float(token.replace("deg", ""))


def split_args(body):
    main, _, alpha = body.partition("/")
    parts = [p for p in re.split(r"[\s,]+", main.strip()) if p]
    if len(parts) == 4 and not alpha:
        parts, alpha = parts[:3], parts[3]
    return parts, (component(alpha, 1.0) if alpha.strip() else 1.0)


def parse_function(name, body):
    parts, alpha = split_args(body)
    if len(parts) != 3:
        raise ColorError(f"{name}() needs three components")
    if name in ("rgb", "rgba"):
        return from_srgb(*(component(p, 255) / 255 for p in parts), alpha)
    if name in ("hsl", "hsla"):
        return from_hsl(component(parts[0], 360), component(parts[1], 1) if "%" in parts[1] else float(parts[1]) / 100,
                        component(parts[2], 1) if "%" in parts[2] else float(parts[2]) / 100, alpha)
    if name == "oklch":
        return Color(component(parts[0], 1.0), component(parts[1], MAX_CHROMA), component(parts[2], 360) % 360, alpha)
    if name == "oklab":
        return from_oklab((component(parts[0], 1.0), component(parts[1], MAX_CHROMA), component(parts[2], MAX_CHROMA)), alpha)
    raise ColorError(f"unsupported color function {name}()")


def parse(text):
    """parse hex, rgb(), hsl(), oklch(), oklab() or a basic color name."""
    text = text.strip()
    if text.lower() in NAMED:
        return parse_hex(NAMED[text.lower()])
    if HEX_RE.match(text):
        return parse_hex(text)
    match = FUNCTION_RE.match(text)
    if not match:
        raise ColorError(f"cannot read color {text!r}; use hex, rgb(), hsl(), oklch() or a basic name")
    try:
        return parse_function(match.group(1).lower(), match.group(2))
    except ValueError as exc:
        raise ColorError(f"cannot read color {text!r}: {exc}") from exc


# ---------- contrast ----------

def luminance(color):
    """wcag relative luminance of the color as displayed (8 bit srgb)."""
    return sum(k * srgb_to_linear(v / 255) for k, v in zip(WCAG_COEFFS, to_rgb8(color)))


def wcag_ratio(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def apca_luminance(color):
    y = sum(k * (v / 255) ** APCA_EXP for k, v in zip(APCA_COEFFS, to_rgb8(color)))
    return y + (APCA_BLACK_THRESHOLD - y) ** APCA_BLACK_CLAMP if y < APCA_BLACK_THRESHOLD else y


def apca(text, background):
    """apca lightness contrast lc. positive is dark text on light, negative is light on dark."""
    y_text, y_bg = apca_luminance(text), apca_luminance(background)
    if abs(y_bg - y_text) < APCA_MIN_DELTA:
        return 0.0
    if y_bg > y_text:
        raw = (y_bg ** APCA_NORM_BG - y_text ** APCA_NORM_TEXT) * APCA_SCALE
        return 0.0 if raw < APCA_LOW_CLIP else (raw - APCA_OFFSET) * 100
    raw = (y_bg ** APCA_REV_BG - y_text ** APCA_REV_TEXT) * APCA_SCALE
    return 0.0 if raw > -APCA_LOW_CLIP else (raw + APCA_OFFSET) * 100


def apca_level(lc):
    for threshold, label in APCA_LEVELS:
        if abs(lc) >= threshold:
            return label
    return "not readable"


def composite(color, background):
    """flatten a transparent color onto an opaque background, in srgb like browsers do."""
    if color.alpha >= 1:
        return color
    top, under = to_srgb(color), to_srgb(background)
    return from_srgb(*(t * color.alpha + u * (1 - color.alpha) for t, u in zip(top, under)))


def best_on(background, hue=None):
    """near-white or near-black, whichever contrasts more with the background."""
    tint_hue = background.h if hue is None else hue
    light, dark = Color(0.985, 0.005, tint_hue), Color(0.18, 0.015, tint_hue)
    return max((gamut_map(light), gamut_map(dark)), key=lambda c: wcag_ratio(c, background))


def solve_lightness(hue, chroma, against, ratio, direction):
    """lightness closest to the background that still reaches the wcag ratio.

    direction is 'darker' or 'lighter' relative to the background. returns None if unreachable.
    """
    def at(lightness):
        return gamut_map(Color(lightness, chroma, hue))

    far, near = (0.0, against.l) if direction == "darker" else (1.0, against.l)
    if wcag_ratio(at(far), against) < ratio:
        return None
    for _ in range(SEARCH_STEPS):
        mid = (far + near) / 2
        if wcag_ratio(at(mid), against) >= ratio:
            far = mid
        else:
            near = mid
    return at(far)


def solve_contrast(hue, chroma, against, ratio):
    """reach the ratio on the natural side first (dark text on light, light on dark)."""
    first = "darker" if against.l > 0.5 else "lighter"
    second = "lighter" if first == "darker" else "darker"
    return solve_lightness(hue, chroma, against, ratio, first) or solve_lightness(hue, chroma, against, ratio, second)


# ---------- cie lightness (tone) ----------

def tone_to_y(tone):
    """cie l* (0..100) to relative luminance."""
    return ((tone + 16) / 116) ** 3 if tone > 8 else tone / 903.3


def y_to_tone(y):
    return 116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y


def tone_of(color):
    return y_to_tone(luminance(color))


def at_tone(hue, chroma, tone):
    """color with the given hue and chroma whose cie l* equals tone."""
    if tone >= 100 or tone <= 0:
        return Color(1.0 if tone >= 100 else 0.0, 0.0, hue)
    target = tone_to_y(tone)
    lo, hi = 0.0, 1.0
    for _ in range(SEARCH_STEPS):
        mid = (lo + hi) / 2
        if luminance(gamut_map(Color(mid, chroma, hue))) < target:
            lo = mid
        else:
            hi = mid
    return gamut_map(Color((lo + hi) / 2, chroma, hue))


# ---------- generated look ----------

# the gradient generated and templated sites reach for by reflex: vivid stops that all sit
# between cyan/blue and pink, with at least one violet or purple stop (indigo to violet,
# blue to purple, purple to pink, cyan to purple). oklch hue degrees.
GENERATED_BAND = (195.0, 10.0)  # from cyan through blue, violet, purple, magenta to pink, wrapping past 360
GENERATED_VIOLET = (275.0, 320.0)
GENERATED_MIN_CHROMA = 0.08
GENERATED_MIN_TRAVEL = 12.0  # a one-hue ramp (navy to blue, 6 deg) is fine; indigo to violet shifts 16 deg
GENERATED_GRADIENT_NOTE = (
    "this is the purple-blue gradient (indigo, violet, purple, pink) that generated sites use by reflex; "
    "it signals 'made by a template' more than it says anything about the brand. use it only if the brand "
    "really is violet. otherwise build the gradient from the brand hue: one hue light to dark, a small hue "
    "shift (20 to 40 degrees), or the brand color fading into a tinted neutral (see references/gradients.md)")


def in_hue_range(hue, low, high):
    """true when hue lies on the arc from low to high, going up and wrapping past 360."""
    hue %= 360
    return low <= hue <= high if low <= high else hue >= low or hue <= high


def looks_generated_gradient(colors):
    """true for the stock purple-blue gradient: every stop vivid and inside the band, one of them violet."""
    if len(colors) < 2 or any(c.c < GENERATED_MIN_CHROMA for c in colors):
        return False
    travel = max(abs(hue_delta(a.h, b.h)) for a in colors for b in colors)
    return (travel >= GENERATED_MIN_TRAVEL
            and all(in_hue_range(c.h, *GENERATED_BAND) for c in colors)
            and any(in_hue_range(c.h, *GENERATED_VIOLET) for c in colors))


# ---------- difference and mixing ----------

def delta_e(a, b):
    """oklab distance. about 0.02 is a just noticeable difference."""
    la, lb = to_oklab(gamut_map(a)), to_oklab(gamut_map(b))
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(la, lb)))


def mix_oklab(a, b, t):
    la, lb = to_oklab(a), to_oklab(b)
    return from_oklab(tuple(x + (y - x) * t for x, y in zip(la, lb)), a.alpha + (b.alpha - a.alpha) * t)


def hue_delta(start, end, longer=False):
    delta = (end - start + 180) % 360 - 180
    if longer:
        delta = delta - 360 if delta > 0 else delta + 360
    return delta


def mix_oklch(a, b, t, longer=False):
    """polar mix that keeps chroma up; an achromatic end borrows the other end's hue."""
    ha = b.h if a.c < ACHROMATIC_CHROMA else a.h
    hb = a.h if b.c < ACHROMATIC_CHROMA else b.h
    return Color(a.l + (b.l - a.l) * t, a.c + (b.c - a.c) * t, (ha + hue_delta(ha, hb, longer) * t) % 360,
                 a.alpha + (b.alpha - a.alpha) * t)


def mix_srgb(a, b, t):
    ra, rb = to_srgb(a), to_srgb(b)
    return from_srgb(*(x + (y - x) * t for x, y in zip(ra, rb)), a.alpha + (b.alpha - a.alpha) * t)


MIXERS = {"oklab": mix_oklab, "oklch": mix_oklch, "srgb": mix_srgb}


# ---------- color vision deficiency ----------

def simulate(color, kind):
    """how the color looks with protan, deutan or tritan dichromacy, or in grayscale."""
    r, g, b = (srgb_to_linear(v / 255) for v in to_rgb8(color))
    if kind == "gray":
        y = luminance(color)
        return from_oklab(linear_to_oklab((y, y, y)), color.alpha)
    matrix = CVD_MATRICES[kind]
    linear = tuple(min(1.0, max(0.0, m[0] * r + m[1] * g + m[2] * b)) for m in matrix)
    return from_oklab(linear_to_oklab(linear), color.alpha)
