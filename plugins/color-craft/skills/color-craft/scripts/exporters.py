"""palette model, loading and export formats shared by all scripts.

a palette is {"meta": {...}, "modes": {mode_name: {token_name: Color}}}.
single-mode palettes use the mode name "base".
"""
import json
import re
import sys

import colorlib as cl

BASE = "base"
LIGHT, DARK = "light", "dark"
FORMATS = ("table", "json", "css", "tailwind", "dtcg", "scss", "ts", "kotlin", "go")
DARK_SELECTORS = {"attr": '[data-theme="dark"]', "class": ".dark"}
DARK_MODES = ("attr", "class", "media")
SUPPORTS_OKLCH = "@supports (color: oklch(0 0 0))"
P3_MEDIA = "@media (color-gamut: p3)"
P3_FORMATS = ("css", "tailwind", "json")
INDENT = "  "


def new_palette(modes, **meta):
    return {"meta": meta, "modes": modes}


# ---------- loading ----------

def color_from_json(value):
    if isinstance(value, str):
        return cl.parse(value)
    if "oklch" in value:
        l, c, h = value["oklch"]
        return cl.Color(l, c, h, value.get("alpha", 1.0))
    return cl.parse(value["hex"])


def load_palette(path):
    """read palette json written by these scripts, or a flat {name: color} object."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if "modes" not in data:
        data = {"meta": {}, "modes": {BASE: data}}
    modes = {mode: {name: color_from_json(v) for name, v in tokens.items()} for mode, tokens in data["modes"].items()}
    return {"meta": data.get("meta", {}), "modes": modes}


def palette_from_args(items):
    """colors given on the command line, optionally as name=color."""
    tokens = {}
    for index, item in enumerate(items, 1):
        name, sep, value = item.partition("=")
        tokens[name if sep else f"color-{index}"] = cl.parse(value if sep else item)
    return new_palette({BASE: tokens})


def read_input(items):
    """a single .json path, or a list of colors."""
    if len(items) == 1 and items[0].endswith(".json"):
        return load_palette(items[0])
    return palette_from_args(items)


# ---------- naming ----------

def words(name):
    return [w for w in re.split(r"[^A-Za-z0-9]+", name) if w]


def pascal(name):
    return "".join(w[:1].upper() + w[1:] for w in words(name))


def camel(name):
    text = pascal(name)
    return text[:1].lower() + text[1:]


def prefixed(prefix, name):
    return f"{prefix}-{name}" if prefix else name


# ---------- formats ----------

def to_table(palette, notation, prefix):
    lines = []
    for mode, tokens in palette["modes"].items():
        if mode != BASE:
            lines.append(f"[{mode}]")
        width = max((len(prefixed(prefix, n)) for n in tokens), default=0)
        for name, color in tokens.items():
            lines.append(f"{prefixed(prefix, name):<{width}}  {cl.fmt_hex(color):<9}  {cl.fmt_oklch(color)}")
    return "\n".join(lines)


def json_color(color, p3):
    mapped = cl.gamut_map(color)
    entry = {"hex": cl.fmt_hex(color), "oklch": [round(mapped.l, 4), round(mapped.c, 4), round(color.h, 2)]}
    if color.alpha < 1:
        entry["alpha"] = color.alpha
    wide = cl.widen_p3(color) if p3 else None
    if wide:
        entry["p3"] = cl.fmt_p3(wide)
    return entry


def to_json(palette, notation, prefix, p3=False):
    modes = {mode: {prefixed(prefix, name): json_color(c, p3) for name, c in tokens.items()}
             for mode, tokens in palette["modes"].items()}
    return json.dumps({"meta": palette["meta"], "modes": modes}, indent=2)


def css_block(selector, tokens, notation, prefix, depth=0):
    pad = INDENT * depth
    body = "\n".join(f"{pad}{INDENT}--{prefixed(prefix, name)}: {cl.fmt(color, notation)};" for name, color in tokens.items())
    return f"{pad}{selector} {{\n{body}\n{pad}}}"


def wrap(at_rule, block_text):
    return f"{at_rule} {{\n{block_text}\n}}"


def css_modes(palette, notation, prefix, dark, depth=0):
    """one block per mode: :root for base and light, the dark selector or media query for dark."""
    blocks = []
    for mode, tokens in palette["modes"].items():
        if mode != DARK:
            blocks.append(css_block(":root", tokens, notation, prefix, depth))
        elif dark == "media":
            inner = css_block(":root", tokens, notation, prefix, depth + 1)
            blocks.append(f"{INDENT * depth}@media (prefers-color-scheme: dark) {{\n{inner}\n{INDENT * depth}}}")
        else:
            blocks.append(css_block(DARK_SELECTORS[dark], tokens, notation, prefix, depth))
    return "\n\n".join(blocks)


def p3_tokens(palette, notation):
    """{mode: {name: css value}} for the tokens that gain from display-p3. empty modes are dropped.

    the light block of the p3 query comes after the srgb dark block and has the same specificity,
    so a token widened in light mode would override its srgb dark value. the dark block of the p3
    query therefore repeats every such token, in its normal notation when it is not widened itself."""
    modes = palette["modes"]
    out = {mode: {n: cl.fmt_p3(w) for n, c in tokens.items() if (w := cl.widen_p3(c))} for mode, tokens in modes.items()}
    if DARK in modes:
        shadowed = {n for mode, tokens in out.items() if mode != DARK for n in tokens}
        repeated = {n: cl.fmt(c, notation) for n, c in modes[DARK].items() if n in shadowed and n not in out[DARK]}
        out[DARK] = {n: out[DARK].get(n) or repeated[n] for n in modes[DARK] if n in out[DARK] or n in repeated}
    return {mode: tokens for mode, tokens in out.items() if tokens}


def p3_css(palette, notation, prefix, dark, var_prefix=""):
    """an @media (color-gamut: p3) block for the tokens that gain from it, or "" when none do."""
    def block(selector, tokens, depth):
        pad = INDENT * depth
        body = "\n".join(f"{pad}{INDENT}--{var_prefix}{prefixed(prefix, n)}: {v};" for n, v in tokens.items())
        return f"{pad}{selector} {{\n{body}\n{pad}}}"

    blocks = []
    for mode, tokens in p3_tokens(palette, notation).items():
        if mode != DARK:
            blocks.append(block(":root", tokens, 1))
        elif dark == "media":
            blocks.append(f"{INDENT}@media (prefers-color-scheme: dark) {{\n{block(':root', tokens, 2)}\n{INDENT}}}")
        else:
            blocks.append(block(DARK_SELECTORS[dark], tokens, 1))
    return P3_MEDIA + " {\n" + "\n\n".join(blocks) + "\n}" if blocks else ""


def with_p3(text, palette, notation, prefix, dark, p3, var_prefix=""):
    extra = p3_css(palette, notation, prefix, dark, var_prefix) if p3 else ""
    return text + "\n\n" + extra if extra else text


def to_css(palette, notation, prefix, dark="attr", fallback=False, p3=False):
    """custom properties. with fallback, hex comes first and oklch sits inside @supports,
    because a custom property accepts any value and so cannot fall back on its own.
    with p3, vivid tokens get a display-p3 value inside @media (color-gamut: p3), last so it wins."""
    if not (fallback and notation == "oklch"):
        return with_p3(css_modes(palette, notation, prefix, dark), palette, notation, prefix, dark, p3)
    text = css_modes(palette, "hex", prefix, dark) + "\n\n" + wrap(SUPPORTS_OKLCH, css_modes(palette, notation, prefix, dark, 1))
    return with_p3(text, palette, notation, prefix, dark, p3)


def to_tailwind(palette, notation, prefix, dark="attr", fallback=False, p3=False):
    """tailwind v4. plain scales go straight into @theme; themed tokens map to css variables.
    @theme cannot hold a media query, so p3 values of a plain scale override its --color-* variables."""
    modes = palette["modes"]
    if list(modes) == [BASE]:
        lines = [f"{INDENT}--color-{prefixed(prefix, n)}: {cl.fmt(c, notation)};" for n, c in modes[BASE].items()]
        return with_p3("@theme {\n" + "\n".join(lines) + "\n}", palette, notation, prefix, dark, p3, "color-")
    names = next(iter(modes.values()))
    mapping = [f"{INDENT}--color-{prefixed(prefix, n)}: var(--{prefixed(prefix, n)});" for n in names]
    return to_css(palette, notation, prefix, dark, fallback, p3) + "\n\n@theme inline {\n" + "\n".join(mapping) + "\n}"


def dtcg_value(color, notation):
    mapped = cl.gamut_map(color)
    if notation == "oklch":
        value = {"colorSpace": "oklch", "components": [round(mapped.l, 4), round(mapped.c, 4), round(mapped.h, 2)]}
    else:
        value = {"colorSpace": "srgb", "components": [round(v, 4) for v in cl.to_srgb(color)]}
    if color.alpha < 1:
        value["alpha"] = color.alpha
    value["hex"] = cl.fmt_hex(color.with_(alpha=1.0))
    return {"$type": "color", "$value": value}


def to_dtcg(palette, notation, prefix):
    """design tokens format module 2025.10 color tokens, one group per mode."""
    groups = {}
    for mode, tokens in palette["modes"].items():
        group = {prefixed(prefix, name): dtcg_value(color, notation) for name, color in tokens.items()}
        if mode == BASE:
            groups.update(group)
        else:
            groups[mode] = group
    return json.dumps({"color": groups}, indent=2)


def mode_suffix(mode):
    return "" if mode in (BASE, LIGHT) else f"-{mode}"


def to_scss(palette, notation, prefix):
    lines = []
    for mode, tokens in palette["modes"].items():
        lines += [f"${prefixed(prefix, name)}{mode_suffix(mode)}: {cl.fmt(c, notation)};" for name, c in tokens.items()]
    return "\n".join(lines)


def to_ts(palette, notation, prefix):
    modes = {mode: {camel(prefixed(prefix, n)): cl.fmt(c, notation) for n, c in tokens.items()}
             for mode, tokens in palette["modes"].items()}
    body = modes[BASE] if list(modes) == [BASE] else modes
    return f"export const colors = {json.dumps(body, indent=2)} as const;"


def argb(color):
    r, g, b = cl.to_rgb8(color)
    return f"0x{int(round(color.alpha * 255)):02X}{r:02X}{g:02X}{b:02X}"


def to_kotlin(palette, notation, prefix):
    blocks = ["import androidx.compose.ui.graphics.Color"]
    for mode, tokens in palette["modes"].items():
        lines = [f"    val {pascal(prefixed(prefix, n))} = Color({argb(c)})" for n, c in tokens.items()]
        blocks.append(f"object {pascal(mode)}Colors {{\n" + "\n".join(lines) + "\n}")
    return "\n\n".join(blocks)


def to_go(palette, notation, prefix):
    blocks = ["package colors"]
    for mode, tokens in palette["modes"].items():
        head = "" if mode == BASE else pascal(mode)
        lines = [f"\t{head}{pascal(prefixed(prefix, n))} = \"{cl.fmt_hex(c)}\"" for n, c in tokens.items()]
        blocks.append("const (\n" + "\n".join(lines) + "\n)")
    return "\n\n".join(blocks)


RENDERERS = {"table": to_table, "json": to_json, "css": to_css, "tailwind": to_tailwind, "dtcg": to_dtcg,
             "scss": to_scss, "ts": to_ts, "kotlin": to_kotlin, "go": to_go}
TAKES_DARK = ("css", "tailwind")


def render(palette, fmt="table", notation="hex", prefix="", dark="attr", fallback=False, p3=False):
    if fmt in TAKES_DARK:
        return RENDERERS[fmt](palette, notation, prefix, dark, fallback, p3)
    if fmt == "json":
        return to_json(palette, notation, prefix, p3)
    return RENDERERS[fmt](palette, notation, prefix)


def p3_note(palette, fmt):
    """one line on what --p3 did, so nobody assumes vivid output that was not written."""
    if fmt not in P3_FORMATS:
        return f"--p3 is written only for {', '.join(P3_FORMATS)}; {fmt} got srgb values only"
    count = sum(1 for tokens in palette["modes"].values() for c in tokens.values() if cl.widen_p3(c))
    if not count:
        return "--p3: no token is vivid enough to gain from display-p3, so nothing was added"
    return (f"--p3: {count} vivid token(s) got a display-p3 value for wide-gamut screens; srgb stays the fallback. "
            "each keeps its hue and luminance, so every wcag and apca result of the srgb value holds for it too")


# ---------- shared cli pieces ----------

def add_output_args(parser):
    parser.add_argument("--format", choices=FORMATS, default="table", help="output format")
    parser.add_argument("--notation", choices=cl.NOTATIONS, default="hex", help="how color values are written")
    parser.add_argument("--prefix", default="", help="prefix for token names")
    parser.add_argument("--dark", choices=DARK_MODES, default="attr", help="how the dark block is selected in css")
    parser.add_argument("--fallback", action="store_true", help="css: hex first, oklch inside @supports")
    parser.add_argument("--p3", action="store_true",
                        help="css, tailwind, json: add display-p3 values for vivid tokens on wide-gamut screens")
    parser.add_argument("-o", "--output", help="write to this file instead of stdout")


def emit(palette, args):
    if args.p3:
        print(f"# {p3_note(palette, args.format)}", file=sys.stderr)
    text = render(palette, args.format, args.notation, args.prefix, args.dark, args.fallback, args.p3)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
        print(f"wrote {args.output}", file=sys.stderr)
    else:
        print(text)


def fail(message):
    sys.exit(f"error: {message}")
