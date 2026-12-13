#!/usr/bin/env python3
"""learn a person's writing habits from samples, and compare a draft against them.

usage:
  voice.py build SAMPLE_FILE_OR_FOLDER... -o voice.json [--lang auto|en|de|...]
  voice.py show voice.json
  voice.py compare voice.json DRAFT_FILE

the profile holds numbers and short word lists, never the sample texts. exit code 0, or 2 on bad input.
"""
import argparse
import json
import re
import sys

import proselib as pl
import stats

MIN_SAMPLE_WORDS = 300
GOOD_SAMPLE_WORDS = 1500
FAVOURITE_MIN = 3
FAVOURITES = 30
TOLERANCE = 0.3          # a draft may differ this much from the profile before it is mentioned
RATE_FLOOR = 0.8         # per 1,000 words; below this a habit counts as absent
EDGE_WORDS = 6
SPELLING = {"uk": r"\b\w+(?:ise[ds]?|isation|our|ogue|ntre)\b", "us": r"\b\w+(?:ize[ds]?|ization|or|og|nter)\b"}
UK_WORDS = re.compile(r"\b(?:colour|favour|behaviour|centre|organis\w+|realis\w+|licence|analyse|catalogue|grey|whilst)\b", re.I)
US_WORDS = re.compile(r"\b(?:color|favor|behavior|center|organiz\w+|realiz\w+|analyze|catalog|gray)\b", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27bf]")
JOINER_START = re.compile(r"^(?:and|but|so|or|yet|und|aber|doch|oder|also|et|mais|donc|y|pero|e|ma|maar|dus|en)\b", re.I)


def edge_lines(raw):
    """a short first and last line, as greeting and sign-off candidates."""
    lines = [line.strip() for line in raw.strip().split("\n") if line.strip()]
    plain = lambda line: 1 <= len(pl.words(line)) <= EDGE_WORDS and line[0].isalpha() and "://" not in line and "`" not in line
    first = lines[0] if lines and plain(lines[0]) else None
    last = lines[-1] if len(lines) > 1 and plain(lines[-1]) else None
    return first, last


def habits(raw, prose, sentences):
    total = max(len(pl.words(prose)), 1)
    per_1000 = lambda count: round(count * 1000.0 / total, 2)
    starts = [s for s in sentences if s and not s.startswith("xx")]
    dashes = {"em dash, closed": len(re.findall(r"\w\u2014\w", prose)), "em dash, spaced": len(re.findall(r" \u2014 ", prose)),
              "en dash, spaced": len(re.findall(r"\w \u2013 \w", prose)), "double hyphen": len(re.findall(r" -- ", prose)),
              "hyphen, spaced": len(re.findall(r"\w - \w", prose))}
    quotes = {"straight": len(re.findall(r'"', prose)), "curly": len(re.findall("[\u201c\u201d]", prose)),
              "low-high": len(re.findall("\u201e", prose)), "guillemets": len(re.findall("[\u00ab\u00bb]", prose))}
    serial = len(re.findall(r"\w+, \w+, (?:and|or) \w+", prose))
    no_serial = len(re.findall(r"\w+, \w+ (?:and|or) \w+", prose))
    return {
        "dashStyle": max(dashes, key=dashes.get) if any(dashes.values()) else "none",
        "quoteStyle": max(quotes, key=quotes.get) if any(quotes.values()) else "none",
        "serialComma": "yes" if serial > no_serial else "no" if no_serial > serial else "mixed or unknown",
        "spelling": "british" if len(UK_WORDS.findall(prose)) > len(US_WORDS.findall(prose)) else
                    "american" if US_WORDS.search(prose) else "unknown",
        "lowercaseStarts": round(sum(1 for s in starts if s[0].islower()) / max(len(starts), 1), 3),
        "joinerStarts": round(sum(1 for s in starts if JOINER_START.match(s)) / max(len(starts), 1), 3),
        "emojiPer1000": per_1000(len(EMOJI.findall(raw))),
        "digitsForSmallNumbers": len(re.findall(r"(?<![\d.,])[2-9](?![\d.,%])", prose)) >
                                 len(re.findall(r"\b(?:two|three|four|five|six|seven|eight|nine|zwei|drei|vier|f\u00fcnf|sechs|sieben|acht|neun)\b", prose, re.I)),
    }


def build(paths, lang_option):
    files = pl.walk(paths)
    raws = [pl.read_text(path) for path in files]
    joined = "\n\n".join(raws)
    structure = pl.structure_text(joined)
    prose = pl.normalize(pl.prose_text(structure))
    lang, sure = pl.detect_language(prose) if lang_option == "auto" else (lang_option, True)
    data = pl.load_language(lang)
    measured = stats.measure(joined, lang)
    if measured["words"] < MIN_SAMPLE_WORDS:
        pl.fail(f"the samples hold {measured['words']} words; a profile needs at least {MIN_SAMPLE_WORDS}, and "
                f"{GOOD_SAMPLE_WORDS} or more to be dependable. add more of the person's own writing")
    tokens = [w.lower() for w in pl.words(prose)]
    stop = set(data.get("stopwords", []))
    counts = {}
    for token in tokens:
        if len(token) >= 4 and token not in stop:
            counts[token] = counts.get(token, 0) + 1
    favourites = [word for word, count in sorted(counts.items(), key=lambda item: (-item[1], item[0])) if count >= FAVOURITE_MIN][:FAVOURITES]
    watch = pl.phrase_regex(list(data.get("watch", {})))
    own_watch = sorted({m.group(0).lower() for m in watch.finditer(prose)}) if watch else []
    edges = [edge_lines(raw) for raw in raws]
    listed = pl.list_lines(structure)
    sentences = [s for line, s in pl.sentences(prose) if line not in listed]
    return {
        "profile": "prose-craft voice", "version": 1, "language": lang, "languageSure": sure, "samples": len(files),
        "words": measured["words"], "reliable": measured["words"] >= GOOD_SAMPLE_WORDS,
        "sentenceLength": measured["sentenceLength"], "paragraphWords": measured["paragraphWords"], "wordLength": measured["wordLength"],
        "per1000": measured["per1000"], "headingsPer1000": round(measured["headings"] * 1000.0 / measured["words"], 2),
        "listItemsPer1000": round(measured["listItems"] * 1000.0 / measured["words"], 2),
        "openers": measured["openers"], "habits": habits(joined, prose, sentences),
        "favouriteWords": favourites, "watchWordsTheyUse": own_watch,
        "greetings": sorted({first for first, _ in edges if first})[:5], "signOffs": sorted({last for _, last in edges if last})[:5],
    }


def load_profile(path):
    try:
        profile = json.loads(pl.read_text(path))
    except ValueError as exc:
        pl.fail(f"{path} is not a voice profile: {exc}")
    if not isinstance(profile, dict) or profile.get("profile") != "prose-craft voice":
        pl.fail(f"{path} is not a voice profile written by voice.py build")
    return profile


def card(profile):
    """the profile as instructions a writer can follow."""
    s, p, h = profile["sentenceLength"], profile["per1000"], profile["habits"]
    used = lambda name: p.get(name) and p[name] >= RATE_FLOOR
    lines = [f"voice profile: {profile['language']}, {profile['samples']} sample(s), {profile['words']} words"
             + ("" if profile["reliable"] else f" (thin: under {GOOD_SAMPLE_WORDS} words, treat as a sketch)"),
             f"- sentences: about {pl.fmt(s['mean'])} words on average, most between {s['p10']} and {s['p90']}; "
             f"{round(s['shortShare'] * 100)}% very short, {round(s['longShare'] * 100)}% very long",
             f"- paragraphs: about {pl.fmt(profile['paragraphWords']['mean'])} words",
             f"- addresses the reader: {'often' if p['secondPerson'] >= 8 else 'sometimes' if used('secondPerson') else 'rarely'}; "
             f"says I or we: {'often' if p['firstPerson'] >= 8 else 'sometimes' if used('firstPerson') else 'rarely'}"]
    if p.get("contraction") is not None:
        lines.append(f"- contractions: {'yes, freely' if p['contraction'] >= 8 else 'some' if used('contraction') else 'almost never'}")
    marks = [name for name in ("semicolon", "parenthesis", "colon", "exclamation", "ellipsis", "question") if used(name)]
    lines.append(f"- punctuation in use: {', '.join(marks) or 'commas and periods only'}; dash style: {h['dashStyle']}; quotes: {h['quoteStyle']}")
    lines.append(f"- serial comma: {h['serialComma']}; spelling: {h['spelling']}; small numbers as {'digits' if h['digitsForSmallNumbers'] else 'words'}")
    if h["joinerStarts"] >= 0.04:
        lines.append(f"- starts sentences with and, but or so ({round(h['joinerStarts'] * 100)}% of sentences)")
    if h["lowercaseStarts"] >= 0.5:
        lines.append("- often starts sentences in lowercase")
    if h["emojiPer1000"] >= RATE_FLOOR:
        lines.append(f"- uses emoji (about {pl.fmt(h['emojiPer1000'])} per 1,000 words)")
    structure = "uses headings and lists" if profile["headingsPer1000"] >= 2 or profile["listItemsPer1000"] >= 8 else "mostly plain paragraphs"
    lines.append(f"- layout: {structure}")
    if profile["favouriteWords"]:
        lines.append(f"- words they reach for: {', '.join(profile['favouriteWords'][:20])}")
    if profile["watchWordsTheyUse"]:
        lines.append(f"- on the model watch list but their own: {', '.join(profile['watchWordsTheyUse'])}. keep these when they fit")
    if profile["greetings"] or profile["signOffs"]:
        lines.append(f"- opens with: {' / '.join(profile['greetings']) or 'no greeting'}; closes with: {' / '.join(profile['signOffs']) or 'no sign-off'}")
    return "\n".join(lines)


def differs(mine, theirs):
    if max(mine, theirs) < RATE_FLOOR:
        return False
    return abs(mine - theirs) / max(theirs, RATE_FLOOR) > TOLERANCE and abs(mine - theirs) >= RATE_FLOOR


def compare(profile, path):
    raw = pl.read_text(path)
    draft = stats.measure(raw, profile["language"])
    if not draft["words"]:
        pl.fail(f"{path} has no running text to compare")
    notes = []
    s, t = draft["sentenceLength"], profile["sentenceLength"]
    if differs(s["mean"], t["mean"]):
        notes.append(f"sentences average {pl.fmt(s['mean'])} words; theirs average {pl.fmt(t['mean'])}")
    if draft["sentences"] >= 10 and abs(s["cv"] - t["cv"]) > 0.15:
        notes.append(f"sentence lengths vary {'less' if s['cv'] < t['cv'] else 'more'} than theirs ({pl.fmt(s['cv'], 2)} against {pl.fmt(t['cv'], 2)})")
    if differs(draft["paragraphWords"]["mean"], profile["paragraphWords"]["mean"]):
        notes.append(f"paragraphs average {pl.fmt(draft['paragraphWords']['mean'])} words; theirs {pl.fmt(profile['paragraphWords']['mean'])}")
    labels = {"firstPerson": "I or we", "secondPerson": "you", "contraction": "contractions", "exclamation": "exclamation marks",
              "semicolon": "semicolons", "parenthesis": "parentheses", "colon": "colons", "emDash": "em dashes",
              "spacedEnDash": "spaced en dashes", "question": "questions", "ellipsis": "ellipses"}
    for key, label in labels.items():
        mine, theirs = draft["per1000"].get(key), profile["per1000"].get(key)
        if mine is not None and theirs is not None and differs(mine, theirs):
            notes.append(f"{label}: {pl.fmt(mine)} per 1,000 words here, {pl.fmt(theirs)} in their writing")
    prose = pl.normalize(pl.prose_text(pl.structure_text(raw)))
    watch = pl.phrase_regex(list(pl.load_language(profile["language"]).get("watch", {})))
    foreign = sorted({m.group(0).lower() for m in watch.finditer(prose)} - set(profile["watchWordsTheyUse"])) if watch else []
    if foreign:
        notes.append(f"watch-list words they never use in the samples: {', '.join(foreign)}")
    if draft["words"] and profile["headingsPer1000"] < 1 and draft["headings"] * 1000.0 / draft["words"] >= 3:
        notes.append("the draft uses headings; their writing does not")
    if draft["words"] and profile["listItemsPer1000"] < 2 and draft["listItems"] * 1000.0 / draft["words"] >= 10:
        notes.append("the draft uses lists; their writing is paragraphs")
    return draft, notes


def main():
    parser = argparse.ArgumentParser(description="voice profile from writing samples")
    commands = parser.add_subparsers(dest="command", required=True)
    make = commands.add_parser("build", help="measure samples and write a profile")
    make.add_argument("samples", nargs="+", help="files or folders with the person's own writing")
    make.add_argument("-o", "--output", required=True, help="profile file to write, for example voice.json")
    make.add_argument("--lang", default="auto")
    show = commands.add_parser("show", help="print a profile as writing instructions")
    show.add_argument("profile")
    check = commands.add_parser("compare", help="compare a draft with a profile")
    check.add_argument("profile")
    check.add_argument("draft")
    args = parser.parse_args()
    if args.command == "build":
        if args.lang != "auto" and args.lang not in pl.available_languages():
            pl.fail(f"unknown language '{args.lang}'; available: auto, {', '.join(pl.available_languages())}")
        profile = build(args.samples, args.lang)
        pl.write_text(args.output, json.dumps(profile, indent=2, ensure_ascii=False) + "\n")
        print(card(profile))
        print(f"wrote {args.output}", file=sys.stderr)
    elif args.command == "show":
        print(card(load_profile(args.profile)))
    else:
        profile = load_profile(args.profile)
        draft, notes = compare(profile, args.draft)
        print(f"{args.draft}: {draft['words']} words against a profile of {profile['words']} words")
        if draft["words"] < 100:
            print("  the draft is under 100 words; differences in rates mean little at this length")
        for note in notes or ["nothing stands out against the profile"]:
            print(f"  - {note}")


if __name__ == "__main__":
    main()
