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


def to_json(palette, notation, prefix):
    modes = {}
    for mode, tokens in palette["modes"].items():
        modes[mode] = {prefixed(prefix, name): {
            "hex": cl.fmt_hex(c), "oklch": [round(cl.gamut_map(c).l, 4), round(cl.gamut_map(c).c, 4), round(c.h, 2)],
            **({"alpha": c.alpha} if c.alpha < 1 else {})} for name, c in tokens.items()}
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


def to_css(palette, notation, prefix, dark="attr", fallback=False):
    """custom properties. with fallback, hex comes first and oklch sits inside @supports,
    because a custom property accepts any value and so cannot fall back on its own."""
    if not (fallback and notation == "oklch"):
        return css_modes(palette, notation, prefix, dark)
    return css_modes(palette, "hex", prefix, dark) + "\n\n" + wrap(SUPPORTS_OKLCH, css_modes(palette, notation, prefix, dark, 1))


def to_tailwind(palette, notation, prefix, dark="attr", fallback=False):
    """tailwind v4. plain scales go straight into @theme; themed tokens map to css variables."""
    modes = palette["modes"]
    if list(modes) == [BASE]:
        lines = [f"{INDENT}--color-{prefixed(prefix, n)}: {cl.fmt(c, notation)};" for n, c in modes[BASE].items()]
        return "@theme {\n" + "\n".join(lines) + "\n}"
    names = next(iter(modes.values()))
    mapping = [f"{INDENT}--color-{prefixed(prefix, n)}: var(--{prefixed(prefix, n)});" for n in names]
    return to_css(palette, notation, prefix, dark, fallback) + "\n\n@theme inline {\n" + "\n".join(mapping) + "\n}"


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


def render(palette, fmt="table", notation="hex", prefix="", dark="attr", fallback=False):
    if fmt in TAKES_DARK:
        return RENDERERS[fmt](palette, notation, prefix, dark, fallback)
    return RENDERERS[fmt](palette, notation, prefix)


# ---------- shared cli pieces ----------

def add_output_args(parser):
    parser.add_argument("--format", choices=FORMATS, default="table", help="output format")
    parser.add_argument("--notation", choices=cl.NOTATIONS, default="hex", help="how color values are written")
    parser.add_argument("--prefix", default="", help="prefix for token names")
    parser.add_argument("--dark", choices=DARK_MODES, default="attr", help="how the dark block is selected in css")
    parser.add_argument("--fallback", action="store_true", help="css: hex first, oklch inside @supports")
    parser.add_argument("-o", "--output", help="write to this file instead of stdout")


def emit(palette, args):
    text = render(palette, args.format, args.notation, args.prefix, args.dark, args.fallback)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as handle:
            handle.write(text + "\n")
        print(f"wrote {args.output}", file=sys.stderr)
    else:
        print(text)


def fail(message):
    sys.exit(f"error: {message}")
