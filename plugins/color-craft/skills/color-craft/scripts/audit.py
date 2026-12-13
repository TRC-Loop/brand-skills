#!/usr/bin/env python3
"""audit the colors used in source files: how many, how close, how clean.

usage: audit.py FILE [FILE ...] [--merge 0.02] [--top 40]

finds hex, rgb(), hsl() and oklch() literals, counts uses, groups near-duplicates
and flags habits that make palettes messy. reads css, scss, html, svg, js, ts,
json, kotlin, go: anything that is text.
"""
import argparse
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import colorlib as cl  # noqa: E402
import tells  # noqa: E402

COLOR_RE = re.compile(r"(?<![\w&/.])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b|\b(?:rgba?|hsla?|oklch|oklab)\([^()]*\)")
VARIABLE_HINT = re.compile(r"(--[\w-]+\s*:|\$[\w-]+\s*:|\bconst\b|\bval\b|=\s*[\"']?$)")
DEFAULT_MERGE = 0.02
DEFAULT_TOP = 40
GRAY_CHROMA = 0.02
MANY_GRAYS = 9
MANY_HUES = 6
HUE_BUCKET = 30
RAW_SHARE_WARN = 0.5
NOTATION_NAMES = (("#", "hex"), ("rgb", "rgb"), ("hsl", "hsl"), ("okl", "oklch/oklab"))
SOURCE_EXTENSIONS = {".css", ".scss", ".sass", ".less", ".styl", ".html", ".htm", ".svg", ".vue", ".svelte",
                     ".astro", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".json", ".kt", ".swift",
                     ".dart", ".go", ".py", ".rb", ".php", ".xml"}
MAX_PLACES = 4
SKIP_DIRS = {"node_modules", "dist", "build", "out", "vendor", "coverage", "__pycache__", "target"}


def notation_of(literal):
    return next(name for prefix, name in NOTATION_NAMES if literal.lower().startswith(prefix))


def expand(paths):
    """files as given, plus every source file under any directory given. shell globs
    like src/**/*.css only recurse in zsh or with bash globstar, so accept folders."""
    for path in paths:
        if not os.path.isdir(path):
            yield path
            continue
        for folder, dirs, names in os.walk(path):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
            for name in sorted(names):
                if os.path.splitext(name)[1].lower() in SOURCE_EXTENSIONS:
                    yield os.path.join(folder, name)


def show_places(places):
    return ", ".join(places[:MAX_PLACES]) + (f" and {len(places) - MAX_PLACES} more" if len(places) > MAX_PLACES else "")


def scan(paths):
    """count color literals, note whether each use defines a variable, and look for generated-look habits."""
    uses, raw, notations, habits = Counter(), 0, Counter(), tells.Tells()
    for path in expand(paths):
        with open(path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        habits.read(path, text)
        for line in text.splitlines():
            for match in COLOR_RE.finditer(line):
                literal = match.group()
                try:
                    color = cl.parse(literal)
                except cl.ColorError:
                    continue
                uses[cl.fmt_hex(color)] += 1
                notations[notation_of(literal)] += 1
                raw += 0 if VARIABLE_HINT.search(line[:match.start()]) else 1
    return uses, raw, notations, habits


def cluster(uses, threshold):
    """greedy groups of colors closer than the threshold, most used first."""
    groups = []
    for hex_value, count in uses.most_common():
        color = cl.parse(hex_value)
        home = next((g for g in groups if g[0][1].alpha == color.alpha and cl.delta_e(g[0][1], color) < threshold), None)
        if home:
            home.append((hex_value, color, count))
        else:
            groups.append([(hex_value, color, count)])
    return groups


def findings(uses, raw, notations, groups):
    colors = {h: cl.parse(h) for h in uses}
    opaque = {h: c for h, c in colors.items() if c.alpha >= 1}
    grays = [h for h, c in opaque.items() if c.c < GRAY_CHROMA]
    hues = {int(c.h // HUE_BUCKET) for c in opaque.values() if c.c >= GRAY_CHROMA * 2}
    total = sum(uses.values())
    notes = []
    duplicates = [g for g in groups if len(g) > 1]
    if duplicates:
        notes.append(f"{len(duplicates)} groups of near-identical colors; merge each group into one token")
    if len(grays) > MANY_GRAYS:
        notes.append(f"{len(grays)} different grays; a neutral scale needs about 9 to 12 steps in total")
    if len(hues) > MANY_HUES:
        notes.append(f"colors spread over {len(hues)} hue families; most interfaces need a brand hue, neutrals and status colors")
    for pure, label in (("#000000", "pure black"), ("#ffffff", "pure white")):
        if uses.get(pure):
            notes.append(f"{label} used {uses[pure]} times; fine for small details, harsh as a large surface or body text pair")
    if total and raw / total > RAW_SHARE_WARN:
        notes.append(f"{raw} of {total} color uses are raw literals, not variables; reference tokens instead")
    if len(notations) > 1:
        notes.append("mixed notations (" + ", ".join(f"{n}: {c}" for n, c in notations.most_common()) + "); pick one")
    return notes


def print_groups(groups, top):
    print(f"{'color':<10} {'uses':>5}  oklch")
    for group in groups[:top]:
        head = group[0]
        print(f"{head[0]:<10} {sum(g[2] for g in group):>5}  {cl.fmt_oklch(head[1])}")
        for hex_value, color, count in group[1:]:
            print(f"  ~ {hex_value:<8} {count:>3}  differs by {cl.delta_e(head[1], color):.3f}")
    if len(groups) > top:
        print(f"... {len(groups) - top} more")


def main():
    parser = argparse.ArgumentParser(description="audit colors used in files")
    parser.add_argument("files", nargs="+")
    parser.add_argument("--merge", type=float, default=DEFAULT_MERGE, help="oklab distance below which colors count as duplicates")
    parser.add_argument("--top", type=int, default=DEFAULT_TOP, help="how many groups to list")
    args = parser.parse_args()
    try:
        uses, raw, notations, habits = scan(args.files)
    except OSError as exc:
        sys.exit(f"error: {exc}")
    generated = habits.findings(show_places)
    if uses:
        groups = cluster(uses, args.merge)
        print(f"{len(uses)} distinct colors, {sum(uses.values())} uses, {len(groups)} after merging near-duplicates\n")
        print_groups(groups, args.top)
        notes = findings(uses, raw, notations, groups)
        print("\n" + "\n".join(f"- {n}" for n in notes) if notes else "\nno structural problems found")
    else:
        print("no color literals found")
    if generated:
        print("\ngenerated look (see references/ai-tells.md; each is fine when chosen on purpose):")
        print("\n".join(f"- {n}" for n in generated))


if __name__ == "__main__":
    main()
