#!/usr/bin/env python3
"""make a dark mode for an existing light palette.

usage:
  darkmode.py tokens.css [--dark attr|class|media] [-o dark.css]       custom properties from :root or @theme
  darkmode.py palette.json [--format css|json|tailwind|...]            json written by these scripts, or {name: color}
  darkmode.py background=#ffffff text=#0f172a primary=#4f46e5 ...      colors on the command line
  options: --background NAME (the page background token, when its name does not say so)

how each token is mapped:
  surfaces (light fills: backgrounds, cards, subtle tints) become dark layers. the page background goes
  to the dark background of theme.py; every other surface ends up lighter than it, by twice its light-mode
  distance, so whatever stood out from the page still stands out, and higher layers are lighter.
  everything else (text, borders, accents, status colors) keeps its hue and gets the same wcag contrast
  against the dark background that it had against the light one, on the light side. hierarchy carries
  over: muted text stays muted, a passing pair keeps passing. accents lose a little chroma, as dark mode
  needs. on-x and x-foreground tokens are matched against their own fill x instead of the background.

css input is written back as css in each token's own notation (hex, rgb, hsl, oklch, or bare shadcn
"222.2 84% 4.9%" triplets), so the block can be pasted in as it is. var() values are left out: they
resolve to the dark tokens on their own.
"""
import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import exporters as ex  # noqa: E402

DARK_BACKGROUND = 0.165      # the dark background lightness of theme.py
SURFACE_MIN_L = 0.85         # light-mode tokens at least this light are surfaces, not ink
SURFACE_STRETCH = 2.0        # dark layers sit this many times their light distance above the background
SURFACE_MIN_STEP = 0.03      # a surface that differed at all stays at least this far from the background
SURFACE_MAX_L = 0.34         # the highest dark layer; above it a surface starts to read as a light patch
SURFACE_CHROMA_SHARE = 0.6   # tinted surfaces keep this share of their light-mode tint
SURFACE_MAX_CHROMA = 0.06
INK_MAX_L = 0.93             # lightest text, as in theme.py; pure white glares on dark
ACCENT_SHARE = 0.5           # tokens using this share of the srgb chroma or more count as accents
ACCENT_CHROMA = 0.9          # accents keep this share of their chroma in dark mode
ACCENT_MIN_CHROMA = 0.05     # near-black navy uses most of its tiny srgb room but is still text, not an accent
FILL_RANGE = (0.62, 0.80)    # dark-mode lightness of colored fills, as theme.py's dark primary
STATE_PATTERN = re.compile(r"^(.+)-(?:hover|active|pressed|selected)$")
BACKGROUND_NAMES = ("background", "bg", "page", "canvas", "body", "base", "surface-0", "color-background")
PAIR_PATTERNS = (re.compile(r"^on-(.+)$"), re.compile(r"^(.+)-(?:foreground|fg)$"))

CUSTOM_PROPERTY = re.compile(r"--([\w-]+)\s*:\s*([^;{}]+?)\s*(?:;|$)")
BARE_HSL = re.compile(r"^(-?\d*\.?\d+)(?:deg)?\s+(\d*\.?\d+)%\s+(\d*\.?\d+)%(?:\s*/\s*(\d*\.?\d+%?))?$")
DARK_CONTEXT = re.compile(r"dark", re.I)
LIGHT_SELECTOR = re.compile(r":root|\bhtml\b|@theme|\.light\b|\[data-theme=[\"']?light", re.I)


# ---------- reading ----------

def notation_of(value):
    text = value.strip().lower()
    if text.startswith("#"):
        return "hex"
    if BARE_HSL.match(text):
        return "hsl-bare"
    for name in ("rgb", "hsl", "oklch"):
        if text.startswith(name):
            return name
    return "hex"


def parse_value(value):
    """a color from a css value, or None for var(), calc() and other non-colors."""
    bare = BARE_HSL.match(value.strip())
    if bare:
        h, s, l, a = bare.groups()
        alpha = (float(a[:-1]) / 100 if a.endswith("%") else float(a)) if a else 1.0
        return cl.from_hsl(float(h), float(s) / 100, float(l) / 100, alpha)
    try:
        return cl.parse(value)
    except cl.ColorError:
        return None


def css_blocks(text):
    """(context, body) for every innermost block; context holds every enclosing prelude."""
    out, stack, start = [], [], 0
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    for index, char in enumerate(text):
        if char == "{":
            stack.append((text[start:index].strip().split(";")[-1].strip(), index + 1))
            start = index + 1
        elif char == "}" and stack:
            prelude, body_start = stack.pop()
            body = text[body_start:index]
            if "{" not in body:
                out.append((" ".join([p for p, _ in stack] + [prelude]), body))
            start = index + 1
    return out


def read_css(path):
    """light tokens of a css file: custom properties in :root, html, @theme or .light, outside any dark context."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read()
    tokens, notations, skipped, dark_block = {}, {}, [], False
    for context, body in css_blocks(text):
        if DARK_CONTEXT.search(context):
            dark_block = dark_block or bool(CUSTOM_PROPERTY.search(body))
            continue
        if not LIGHT_SELECTOR.search(context):
            continue
        for name, value in CUSTOM_PROPERTY.findall(body):
            color = parse_value(value)
            if color is None:
                skipped.append(name)
                continue
            tokens[name], notations[name] = color, notation_of(value)
    return tokens, notations, skipped, dark_block


def read_tokens(items):
    if len(items) == 1 and items[0].endswith(".css"):
        return read_css(items[0])
    palette = ex.read_input(items)
    modes = palette["modes"]
    tokens = modes.get(ex.LIGHT) or modes.get(ex.BASE) or next(iter(modes.values()))
    return dict(tokens), {}, [], ex.DARK in modes


# ---------- mapping ----------

def chroma_share(color):
    limit = cl.max_chroma(color.l, color.h)
    return color.c / limit if limit > cl.EPS else 0.0


def find_background(tokens, named):
    if named:
        if named not in tokens:
            ex.fail(f"no token named {named}; tokens are: {', '.join(tokens)}")
        return named
    for wanted in BACKGROUND_NAMES:
        for name in tokens:
            if name == wanted or name.endswith("-" + wanted):
                return name
    surfaces = [n for n, c in tokens.items() if c.l >= SURFACE_MIN_L and c.alpha == 1]
    if not surfaces:
        ex.fail("no light surface found; this palette may already be dark. name the background with --background")
    return max(surfaces, key=lambda n: tokens[n].l)


def pair_base(name, tokens):
    for pattern in PAIR_PATTERNS:
        match = pattern.match(name)
        if match and match.group(1) in tokens:
            return match.group(1)
    return None


def dark_surface(color, light_bg, dark_bg):
    distance = abs(color.l - light_bg.l)
    step = 0.0 if distance < 0.005 else max(SURFACE_MIN_STEP, distance * SURFACE_STRETCH)
    lightness = min(SURFACE_MAX_L, dark_bg.l + step)
    if color.c < cl.ACHROMATIC_CHROMA:
        # pure white has no hue; in a tinted theme its dark layer takes the background's tint, not plain gray
        return cl.gamut_map(cl.Color(lightness, dark_bg.c, dark_bg.h, color.alpha))
    chroma = min(SURFACE_MAX_CHROMA, chroma_share(color) * SURFACE_CHROMA_SHARE * cl.max_chroma(lightness, color.h))
    return cl.gamut_map(cl.Color(lightness, chroma, color.h, color.alpha))


def level(ratio):
    """the highest wcag 2 level a ratio passes: 7, 4.5, 3 or 0."""
    return next((step for step in (cl.WCAG_AAA, cl.WCAG_TEXT, cl.WCAG_UI) if ratio >= step), 0)


def lost_level(light, light_ref, dark, dark_ref):
    before = cl.wcag_ratio(light.with_(alpha=1.0), light_ref)
    after = cl.wcag_ratio(dark.with_(alpha=1.0), dark_ref)
    return level(after) < level(before)


def colored_at(color, share, lightness):
    return cl.gamut_map(cl.Color(lightness, share * cl.max_chroma(lightness, color.h), color.h, color.alpha))


def contrast_match(color, light_ref, dark_ref, lighter_first=True):
    """the color at the lightness that gives the same wcag ratio against dark_ref as it had against light_ref.
    returns (color, reached)."""
    target = cl.wcag_ratio(color.with_(alpha=1.0), light_ref)
    share = chroma_share(color) * (ACCENT_CHROMA if chroma_share(color) >= ACCENT_SHARE else 1.0)

    def search(low, high, toward_high):
        far = high if toward_high else low
        if cl.wcag_ratio(colored_at(color, share, far), dark_ref) < target:
            return None
        near = dark_ref.l
        for _ in range(cl.SEARCH_STEPS):
            mid = (far + near) / 2
            if cl.wcag_ratio(colored_at(color, share, mid), dark_ref) >= target:
                far = mid
            else:
                near = mid
        return colored_at(color, share, far)

    up = lambda: search(dark_ref.l, INK_MAX_L, True)  # noqa: E731
    down = lambda: search(0.0, dark_ref.l, False)  # noqa: E731
    for attempt in ((up, down) if lighter_first else (down, up)):
        found = attempt()
        if found:
            return found, True
    capped = colored_at(color, share, INK_MAX_L if lighter_first else 0.0)
    return capped, False


def flip_overlay(color):
    """a translucent neutral (rgba(0,0,0,.1) borders, scrims) flips black to white with the same alpha."""
    return cl.Color(1.0 - color.l, color.c, color.h, color.alpha)


def is_fill(name, color, tokens, light_bg, bases):
    """a solid colored area that carries its own text, as opposed to ink read against the page:
    it has an on-x / x-foreground partner, or it is too faint against the page to be read as text."""
    if color.alpha < 1 or chroma_share(color) < ACCENT_SHARE or color.c < ACCENT_MIN_CHROMA:
        return False
    if name in bases:
        return True  # a yellow button is light enough to look like a surface, but its text partner says fill
    return color.l < SURFACE_MIN_L and cl.wcag_ratio(color, light_bg) < cl.WCAG_UI


def dark_fill(color):
    """theme.py's dark-mode rule for colored fills: lightness held in FILL_RANGE, a little less chroma."""
    lightness = min(FILL_RANGE[1], max(FILL_RANGE[0], color.l))
    return colored_at(color, chroma_share(color) * ACCENT_CHROMA, lightness)


def dark_state(color, base_light, base_dark, text_flipped):
    """a hover or active state keeps its distance from its fill; when the fill's text switched between
    light and dark, the state moves the other way, so it still moves away from the text."""
    offset = color.l - base_light.l
    lightness = min(1.0, max(0.0, base_dark.l + (-offset if text_flipped else offset)))
    return colored_at(color, chroma_share(color) * ACCENT_CHROMA, lightness)


def state_base(name, fills):
    match = STATE_PATTERN.match(name)
    return match.group(1) if match and match.group(1) in fills else None


def to_dark(tokens, background):
    light_bg = tokens[background]
    dark_bg = cl.gamut_map(cl.Color(DARK_BACKGROUND, min(light_bg.c, SURFACE_MAX_CHROMA), light_bg.h))
    bases = {pair_base(n, tokens) for n in tokens} - {None}
    fills = {n for n, c in tokens.items() if n != background and is_fill(n, c, tokens, light_bg, bases)}
    states = {n for n in tokens if n not in bases and state_base(n, fills)}
    fills -= states
    dark, report, unreached, later = {}, [], [], []

    def record(name, role, light_ref, dark_ref):
        report.append((name, role, tokens[name], dark[name], light_ref, dark_ref))

    for name, color in tokens.items():
        if name == background:
            dark[name] = dark_bg
            record(name, "background", light_bg, dark_bg)
        elif name in fills:
            dark[name] = dark_fill(color)
            record(name, "fill", light_bg, dark_bg)
        elif name in states or pair_base(name, tokens):
            later.append(name)
        elif color.alpha < 1 and chroma_share(color) < ACCENT_SHARE:
            dark[name] = flip_overlay(color)
            record(name, "overlay", light_bg, dark_bg)
        elif color.l >= SURFACE_MIN_L:
            dark[name] = dark_surface(color, light_bg, dark_bg)
            record(name, "surface", light_bg, dark_bg)
        else:
            dark[name], _ = contrast_match(color, light_bg, dark_bg)
            accent = chroma_share(color) >= ACCENT_SHARE and color.c >= ACCENT_MIN_CHROMA
            if lost_level(color, light_bg, dark[name], dark_bg):
                unreached.append(name)
            record(name, "accent" if accent else "ink", light_bg, dark_bg)

    def text_of(fill):
        return next((n for n in tokens if pair_base(n, tokens) == fill), None)

    def text_flipped(fill):
        partner = text_of(fill)
        if not partner:
            return False
        light_text_light = tokens[partner].l > tokens[fill].l
        return light_text_light != (dark[fill].l < 0.5)

    for name in [n for n in later if n not in states and pair_base(n, tokens) not in states]:
        base = pair_base(name, tokens)
        if base not in dark:
            continue
        dark[name], _ = contrast_match(tokens[name], tokens[base], dark[base], lighter_first=dark[base].l < 0.5)
        if lost_level(tokens[name], tokens[base], dark[name], dark[base]):
            unreached.append(name)
        record(name, f"on {base}", tokens[base], dark[base])
    for name in [n for n in later if n in states]:
        base = state_base(name, fills)
        dark[name] = dark_state(tokens[name], tokens[base], dark[base], text_flipped(base))
        record(name, f"state of {base}", light_bg, dark_bg)
    for name in [n for n in later if n not in dark]:
        base = pair_base(name, tokens)
        dark[name], _ = contrast_match(tokens[name], tokens[base], dark[base], lighter_first=dark[base].l < 0.5)
        record(name, f"on {base}", tokens[base], dark[base])
    order = {name: index for index, name in enumerate(tokens)}
    report.sort(key=lambda row: order[row[0]])
    return {n: dark[n] for n in tokens}, report, unreached


# ---------- writing ----------

def fmt_value(color, notation):
    if notation == "hsl-bare":
        h, s, l = cl.to_hsl(color)
        tail = f" / {cl.num(color.alpha, 2)}" if color.alpha < 1 else ""
        return f"{cl.num(h, 1)} {cl.num(s, 1)}% {cl.num(l, 1)}%{tail}"
    return cl.fmt(color, notation)


def css_out(dark, notations, selector_mode, prefix):
    body = "\n".join(f"{ex.INDENT}--{ex.prefixed(prefix, n)}: {fmt_value(c, notations.get(n, 'hex'))};"
                     for n, c in dark.items())
    if selector_mode == "media":
        inner = "\n".join(ex.INDENT + line for line in f":root {{\n{body}\n}}".splitlines())
        return f"@media (prefers-color-scheme: dark) {{\n{inner}\n}}"
    return f"{ex.DARK_SELECTORS[selector_mode]} {{\n{body}\n}}"


def print_report(report, background):
    print(f"# page background: {background}. ratios are wcag 2, light then dark, against the same reference",
          file=sys.stderr)
    width = max(len(row[0]) for row in report)
    for name, role, light, dark, light_ref, dark_ref in report:
        ratio = ""
        if role not in ("background", "surface", "overlay"):
            ratio = f"{cl.wcag_ratio(light.with_(alpha=1.0), light_ref):5.2f} -> {cl.wcag_ratio(dark.with_(alpha=1.0), dark_ref):5.2f}"
        print(f"#   {name:<{width}}  {role:<14} {cl.fmt_hex(light)} -> {cl.fmt_hex(dark)}  {ratio}", file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="make a dark mode for an existing light palette")
    parser.add_argument("inputs", nargs="+", help="a .css or .json file, or name=color pairs")
    parser.add_argument("--background", help="name of the page background token")
    ex.add_output_args(parser)
    parser.set_defaults(format=None)
    args = parser.parse_args()
    try:
        tokens, notations, skipped, dark_block = read_tokens(args.inputs)
    except (OSError, ValueError, cl.ColorError) as exc:
        ex.fail(str(exc))
    if not tokens:
        ex.fail("no color tokens found; css needs custom properties in :root, html, @theme or .light")
    background = find_background(tokens, args.background)
    dark, report, unreached = to_dark(tokens, background)
    print_report(report, background)
    if skipped:
        print(f"# left out {len(skipped)} token(s) that are not plain colors (var(), calc()): "
              f"{', '.join(skipped[:6])}{' ...' if len(skipped) > 6 else ''}. they resolve to the dark tokens",
              file=sys.stderr)
    if unreached:
        print(f"# {', '.join(unreached)}: dark mode cannot reach the wcag level these passed in light mode "
              "(text is capped below pure white to avoid glare). check them with contrast.py --fix", file=sys.stderr)
    if dark_block:
        print("# the file already has a dark block; this output is meant to replace it", file=sys.stderr)
    print("# look at the result with preview.py before shipping: contrast carries over, taste does not", file=sys.stderr)
    if args.format is None and notations:
        text = css_out(dark, notations, args.dark, args.prefix)
        if args.output:
            with open(args.output, "w", encoding="utf-8") as handle:
                handle.write(text + "\n")
            print(f"wrote {args.output}", file=sys.stderr)
        else:
            print(text)
        return
    args.format = args.format or "table"
    ex.emit(ex.new_palette({ex.LIGHT: tokens, ex.DARK: dark}, source="darkmode"), args)


if __name__ == "__main__":
    main()
