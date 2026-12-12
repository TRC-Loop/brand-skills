#!/usr/bin/env python3
"""clean up and shrink an svg without changing how it renders.

usage: optimize.py in.svg [-o out.svg] [--mode readable|min|both] [--precision 2]
without -o: readable writes <name>.opt.svg, min writes <name>.min.svg, both writes both.
the source file is never overwritten. with -o and mode both, -o is the base name:
-o out.svg writes out.svg (readable) and out.min.svg.
"""
import argparse
import os
import re
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathdata import PathError, tokenize  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
XML_NS = "http://www.w3.org/XML/1998/namespace"
PREFIXES = {SVG_NS: "", XLINK_NS: "xlink:", XML_NS: "xml:"}
READABLE, MIN, BOTH = "readable", "min", "both"
INDENT = "  "
DEFAULT_PRECISION = 2

DROP_ELEMENTS = {"metadata"}
DROP_ROOT_ATTRS = {"version", "baseProfile", "enable-background"}
KEEP_WHITESPACE = {"text", "tspan", "textPath", "title", "desc", "style", "script"}
NUMERIC_ATTRS = {
    "x", "y", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "width", "height",
    "points", "viewBox", "transform", "gradientTransform", "patternTransform",
    "stroke-width", "stroke-dasharray", "stroke-dashoffset", "stroke-miterlimit",
    "opacity", "fill-opacity", "stroke-opacity", "stop-opacity", "offset",
    "font-size", "dx", "dy", "fx", "fy", "letter-spacing",
}
# value an attribute has when nobody sets it, and whether children inherit it
DEFAULTS = {
    "opacity": ("1", False), "fill-opacity": ("1", True), "stroke-opacity": ("1", True),
    "stroke-dasharray": ("none", True), "stroke-dashoffset": ("0", True),
    "fill-rule": ("nonzero", True), "stroke-miterlimit": ("4", True),
    "stroke-linecap": ("butt", True), "stroke-linejoin": ("miter", True),
}
NUMBER = re.compile(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?")


def split_tag(tag):
    if tag.startswith("{"):
        ns, name = tag[1:].split("}", 1)
        return ns, name
    return SVG_NS, tag


def format_number(value, precision, compact):
    text = f"{value:.{precision}f}"
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    if text in ("-0", ""):
        text = "0"
    if compact and text.startswith("0."):
        text = text[1:]
    if compact and text.startswith("-0."):
        text = "-" + text[2:]
    return text


def round_numbers(value, precision, compact):
    return NUMBER.sub(lambda m: format_number(float(m.group()), precision, compact), value)


def join_numbers(numbers, compact, glued_after=()):
    """join with spaces. when compact, drop the space where the parser can still split:
    before a minus sign, before ".5" after a number that already has a point, and after
    an arc flag (flags are always one digit, so "a10 10 0 1120 0" is valid)."""
    out, last = "", ""
    for slot, text in enumerate(numbers):
        need_space = bool(out) and not (compact and (
            text.startswith("-")
            or (text.startswith(".") and "." in last)
            or slot - 1 in glued_after))
        out += (" " if need_space else "") + text
        last = text
    return out


def rewrite_path(d, precision, compact):
    try:
        tokens = tokenize(d)
    except PathError:
        return d
    parts, previous = [], None
    for cmd, args in tokens:
        numbers = []
        for slot, value in enumerate(args):
            is_flag = cmd in "Aa" and slot in (3, 4)
            numbers.append(str(int(value)) if is_flag else format_number(value, precision, compact))
        body = join_numbers(numbers, compact, (3, 4) if cmd in "Aa" else ())
        repeat = compact and cmd == previous and cmd not in "MmZz"
        if repeat:
            parts.append(("" if body.startswith("-") else " ") + body)
        else:
            parts.append(("" if compact or not parts else " ") + cmd + body)
        previous = cmd
    return "".join(parts)


def is_foreign(key_or_tag):
    return split_tag(key_or_tag)[0] not in PREFIXES


def set_by_ancestor(name, ancestors):
    return any(name in a.attrib for a in ancestors)


def clean_attributes(el, ancestors, precision, compact, is_root):
    for key in list(el.attrib):
        value = el.attrib[key]
        if is_foreign(key) or (is_root and key in DROP_ROOT_ATTRS):
            del el.attrib[key]
            continue
        default = DEFAULTS.get(key)
        if default and value.strip() == default[0] and not (default[1] and set_by_ancestor(key, ancestors)):
            del el.attrib[key]
        elif key == "d":
            el.attrib[key] = rewrite_path(value, precision, compact)
        elif key in NUMERIC_ATTRS:
            el.attrib[key] = round_numbers(value, precision, compact)


def is_empty_container(el):
    name = split_tag(el.tag)[1]
    return name in ("g", "defs") and len(el) == 0 and not (el.text or "").strip() and "id" not in el.attrib


def unwrap_plain_groups(parent):
    """replace <g> elements that carry no attributes with their children."""
    children = []
    for child in list(parent):
        if split_tag(child.tag)[1] == "g" and not child.attrib:
            children.extend(list(child))
        else:
            children.append(child)
    parent[:] = children


def clean_tree(el, ancestors, precision, compact):
    clean_attributes(el, ancestors, precision, compact, is_root=not ancestors)
    for child in list(el):
        if not isinstance(child.tag, str) or is_foreign(child.tag) or split_tag(child.tag)[1] in DROP_ELEMENTS:
            el.remove(child)
            continue
        clean_tree(child, ancestors + [el], precision, compact)
        if is_empty_container(child):
            el.remove(child)
    unwrap_plain_groups(el)


def escape(text, quote=False):
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    return text.replace('"', "&quot;") if quote else text


def attribute_text(el, uses_xlink, is_root):
    parts = []
    if is_root:
        parts.append(f'xmlns="{SVG_NS}"')
        if uses_xlink:
            parts.append(f'xmlns:xlink="{XLINK_NS}"')
    for key, value in el.attrib.items():
        ns, name = split_tag(key) if key.startswith("{") else ("", key)
        parts.append(f'{PREFIXES.get(ns, "")}{name}="{escape(value, quote=True)}"')
    return (" " + " ".join(parts)) if parts else ""


def serialize(el, pretty, uses_xlink, depth=0, inline=False):
    """write an element; inline means the parent keeps whitespace as written."""
    name = split_tag(el.tag)[1]
    raw = inline or name in KEEP_WHITESPACE
    pad = INDENT * depth if pretty and not inline else ""
    newline = "\n" if pretty and not inline else ""
    open_tag = f"{pad}<{name}{attribute_text(el, uses_xlink, depth == 0)}"
    text = el.text or ""
    if not raw:
        text = text.strip()
    if name == "style" and not pretty:
        text = re.sub(r"\s+", " ", text).strip()
    if len(el) == 0 and not text:
        return f"{open_tag}/>{newline}"
    out = f"{open_tag}>{escape(text)}"
    if len(el) and not raw:
        out += newline
    for child in el:
        out += serialize(child, pretty, uses_xlink, depth + 1, raw)
        out += escape(child.tail or "") if raw else ""
    closing_pad = pad if len(el) and not raw else ""
    return f"{out}{closing_pad}</{name}>{newline}"


def optimize(source, precision, compact):
    root = ET.fromstring(source.encode("utf-8"))
    clean_tree(root, [], precision, compact)
    uses_xlink = any(k.startswith("{" + XLINK_NS + "}") for el in root.iter() for k in el.attrib)
    return serialize(root, not compact, uses_xlink).strip() + "\n"


def output_paths(source, output, mode):
    base = os.path.splitext(output or source)[0]
    if base.endswith(".min"):
        base = base[:-4]
    readable = output if output and mode == READABLE else base + (".svg" if output else ".opt.svg")
    minified = output if output and mode == MIN else base + ".min.svg"
    return {READABLE: [(readable, False)], MIN: [(minified, True)],
            BOTH: [(readable, False), (minified, True)]}[mode]


def main():
    parser = argparse.ArgumentParser(description="optimize an svg")
    parser.add_argument("file")
    parser.add_argument("-o", "--output", help="output path (base name when --mode both)")
    parser.add_argument("--mode", choices=(READABLE, MIN, BOTH), default=READABLE)
    parser.add_argument("--precision", type=int, default=DEFAULT_PRECISION, help="decimals to keep")
    args = parser.parse_args()
    with open(args.file, encoding="utf-8") as handle:
        source = handle.read()
    before = len(source.encode("utf-8"))
    for path, compact in output_paths(args.file, args.output, args.mode):
        result = optimize(source, args.precision, compact)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(result)
        after = len(result.encode("utf-8"))
        print(f"{path}: {before} -> {after} bytes ({100 * (after - before) / max(before, 1):+.0f}%)")


if __name__ == "__main__":
    main()
