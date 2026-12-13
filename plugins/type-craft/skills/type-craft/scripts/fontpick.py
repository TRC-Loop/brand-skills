#!/usr/bin/env python3
"""suggest fonts from a curated open-source catalog, without the usual defaults.

usage:
  fontpick.py --class sans --use ui [--tone neutral technical] [--n 3] [--seed "project name"]
  fontpick.py --instead "Inter"          alternatives for a font everyone already uses
  fontpick.py --pair "Hanken Grotesk"    companions: a contrasting text or heading face and a monospace
  fontpick.py --overused                 the fonts to avoid by default, and why
  fontpick.py --list                     the whole catalog

picks are shuffled, so two projects do not get the same answer. --seed makes the
shuffle repeatable for one project. the catalog holds no overused fonts.
"""
import argparse
import hashlib
import json
import os
import random
import sys

import typelib as tl

CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts.json")
CLASSES = ("sans", "serif", "slab", "mono", "semi-mono", "display")
USES = ("ui", "body", "long-read", "display", "code", "data")
OPPOSITE = {"sans": ("serif", "slab"), "serif": ("sans",), "slab": ("sans",), "display": ("sans", "serif"),
            "mono": ("sans",), "semi-mono": ("sans",)}
SOURCES = {"google": "google fonts (download and self-host)", "github": "the project's github releases",
           "fontshare": "fontshare"}
TONE_WEIGHT = 2
PAIR_COUNT = 2


def load():
    try:
        with open(CATALOG, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        tl.fail(f"cannot read the font catalog at {CATALOG}: {exc}")


def find(fonts, name):
    return next((f for f in fonts if f["name"].lower() == name.lower()), None)


def shuffled(items, seed):
    """stable order for a given seed, a fresh one each run without it."""
    rng = random.Random(int(hashlib.sha256(seed.encode("utf-8")).hexdigest(), 16)) if seed else random.Random()
    items = list(items)
    rng.shuffle(items)
    return items


def describe(font):
    return (f"{font['name']}  [{font['class']}, {font['style']}]\n    {font['note']}\n    tone: {', '.join(font['tones'])}; "
            f"good for: {', '.join(font['uses'])}; license {font['license']}; from {SOURCES.get(font['source'], font['source'])}")


def score(font, tones):
    return TONE_WEIGHT * len({tone.lower() for tone in tones} & set(font["tones"]))


def pick(catalog, args):
    fonts = [f for f in catalog["fonts"]
             if (not args.font_class or f["class"] == args.font_class) and (not args.use or args.use in f["uses"])]
    if not fonts:
        tl.fail("nothing in the catalog matches; loosen --class or --use")
    ranked = sorted(shuffled(fonts, args.seed), key=lambda f: -score(f, args.tone or []))
    return ranked[:args.n]


def is_overused(catalog, name):
    return name.strip().lower() in (o.lower() for o in catalog["overused"])


def instead(catalog, name):
    wanted = name.strip().lower()
    matches = [f for f in catalog["fonts"] if wanted in (o.lower() for o in f["instead_of"])]
    return matches, is_overused(catalog, name)


def pair(catalog, name, seed):
    """a contrasting companion and a monospace that share a tone with the font."""
    fonts = catalog["fonts"]
    base = find(fonts, name)
    if base is None:
        hint = f"; it is on the overused list, see --instead \"{name}\"" if is_overused(catalog, name) else ""
        tl.fail(f"\"{name}\" is not in the catalog{hint}. pass a catalog font (see --list), or pick by --class and --tone")
    partners = [f for f in fonts if f["class"] in OPPOSITE[base["class"]] and "body" in f["uses"] + base["uses"]]
    partners = sorted(shuffled(partners, seed), key=lambda f: -score(f, base["tones"]))[:PAIR_COUNT]
    monos = sorted(shuffled([f for f in fonts if f["class"] == "mono"], seed), key=lambda f: -score(f, base["tones"]))[:1]
    return base, partners, monos


def print_fonts(fonts):
    print("\n\n".join(describe(f) for f in fonts))


def check_arguments(args, catalog):
    if args.n < 1:
        tl.fail("--n must be 1 or more")
    for value, option in ((args.instead, "--instead"), (args.pair, "--pair")):
        if value is not None and not value.strip():
            tl.fail(f"{option} needs a font name")
    known = sorted({tone for font in catalog["fonts"] for tone in font["tones"]})
    unknown = [tone for tone in args.tone or [] if tone.lower() not in known]
    if unknown:
        print(f"note: no font is tagged {', '.join(unknown)}; ignored. tones in the catalog: {', '.join(known)}",
              file=sys.stderr)


def main():
    parser = argparse.ArgumentParser(description="suggest fonts that are not the usual defaults")
    parser.add_argument("--class", dest="font_class", choices=CLASSES)
    parser.add_argument("--use", choices=USES)
    parser.add_argument("--tone", nargs="+", help="words like neutral, technical, warm, friendly, elegant, editorial, bold, playful, classic, modern, quirky, corporate, literary, retro")
    parser.add_argument("--n", type=int, default=3)
    parser.add_argument("--seed", help="any text, for example the project name; same seed, same picks")
    parser.add_argument("--instead", metavar="FONT", help="alternatives to this font")
    parser.add_argument("--pair", metavar="FONT", help="companions for this catalog font")
    parser.add_argument("--overused", action="store_true", help="list the fonts to avoid by default")
    parser.add_argument("--list", action="store_true", help="print the whole catalog")
    args = parser.parse_args()
    catalog = load()
    check_arguments(args, catalog)
    args.instead = args.instead.strip() if args.instead else args.instead
    args.pair = args.pair.strip() if args.pair else args.pair
    if args.overused:
        print("fonts that generated and templated sites pick by reflex. each is a good font; the problem is that "
              "it no longer says anything about the project. use one only when the user asks for it or the project "
              "already uses it:\n")
        print(", ".join(catalog["overused"]))
    elif args.list:
        print_fonts(catalog["fonts"])
    elif args.instead is not None:
        matches, listed = instead(catalog, args.instead)
        if not matches:
            print(f"no listed alternatives for \"{args.instead}\"" + ("" if listed else "; it is not on the overused list")
                  + ". pick by --class, --use and --tone.")
            return
        print(f"in place of {args.instead}:\n")
        print_fonts(shuffled(matches, args.seed)[:max(args.n, 3)])
    elif args.pair is not None:
        base, partners, monos = pair(catalog, args.pair, args.seed)
        print(f"companions for {base['name']} ({base['class']}, {', '.join(base['tones'])}):\n")
        print_fonts(partners + monos)
        print("\npair by contrast in structure (sans with serif) and agreement in tone and proportions. "
              "compare x-heights with fontinfo.py before committing.")
    else:
        print_fonts(pick(catalog, args))
    if not args.overused:
        print("\ncheck each license before shipping, and self-host the files (fontface.py).")


if __name__ == "__main__":
    main()
