#!/usr/bin/env python3
"""find invisible characters and chatbot leftovers in text files, and optionally write a cleaned copy.

usage:
  hidden.py FILE_OR_FOLDER... [--lang fr] [--json] [--strict]
  hidden.py FILE --fix [-o OUT]      writes NAME.clean.EXT next to the file unless -o is given

invisible characters are looked for everywhere, code included. chatbot leftovers are looked for outside code spans. exit code: 0 clean or notes only,
1 errors (with --strict also warnings), 2 bad input.

this is text hygiene. it removes characters that break search, diffs, line wrapping and code. it cannot
see or remove a statistical watermark, and it is not a way to hide how a text was made.
"""
import argparse
import json
import os
import re
import sys
import unicodedata

import proselib as pl

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"
ORDER = {ERROR: 0, WARN: 1, INFO: 2}
MAX_PLACES = 5
ALL_EXTENSIONS = pl.TEXT_EXTENSIONS + (".json", ".yaml", ".yml", ".toml", ".py", ".js", ".ts", ".svelte", ".go", ".kt", ".css", ".csv")
FRENCH_BEFORE = ";:!?\u00bb%"

# code point -> (level, code, name, replacement in --fix or None to leave it)
CHARACTERS = {
    0x200B: (WARN, "zero-width", "zero-width space", ""),
    0x200C: (INFO, "zero-width-joiner", "zero-width non-joiner", None),
    0x200D: (INFO, "zero-width-joiner", "zero-width joiner", None),
    0x2060: (WARN, "zero-width", "word joiner", ""),
    0xFEFF: (WARN, "zero-width", "byte order mark inside the text", ""),
    0x00AD: (WARN, "soft-hyphen", "soft hyphen", ""),
    0x00A0: (INFO, "no-break-space", "no-break space", " "),
    0x202F: (WARN, "narrow-no-break-space", "narrow no-break space", " "),
    0x2007: (INFO, "odd-space", "figure space", " "),
    0x2008: (INFO, "odd-space", "punctuation space", " "),
    0x2009: (INFO, "odd-space", "thin space", " "),
    0x200A: (INFO, "odd-space", "hair space", " "),
    0x2002: (INFO, "odd-space", "en space", " "),
    0x2003: (INFO, "odd-space", "em space", " "),
    0x2004: (INFO, "odd-space", "three-per-em space", " "),
    0x2005: (INFO, "odd-space", "four-per-em space", " "),
    0x2006: (INFO, "odd-space", "six-per-em space", " "),
    0x205F: (INFO, "odd-space", "medium mathematical space", " "),
    0x3000: (INFO, "odd-space", "ideographic space", None),
    0x2028: (WARN, "line-separator", "line separator", "\n"),
    0x2029: (WARN, "line-separator", "paragraph separator", "\n\n"),
}
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A)) | {0x200E, 0x200F, 0x061C}
BIDI_OVERRIDES = {0x202D, 0x202E}
# hebrew, arabic, syriac, thaana, nko and their presentation forms; built from code points so the source stays ascii
RTL_LETTER = re.compile("[%s-%s%s-%s%s-%s]" % (chr(0x0590), chr(0x08FF), chr(0xFB1D), chr(0xFDFF), chr(0xFE70), chr(0xFEFC)))
TAG_FIRST, TAG_LAST = 0xE0000, 0xE007F
TAG_RUN = re.compile("[%s-%s]+" % (chr(TAG_FIRST), chr(TAG_LAST)))
NOTES = {
    "zero-width": "invisible characters with no width. they break search, word counts and identifiers",
    "zero-width-joiner": "joiner characters. needed inside emoji and some scripts (persian, indic); a leftover anywhere else",
    "soft-hyphen": "invisible optional hyphens, usually pasted in from a web page or pdf",
    "no-break-space": "no-break spaces. right before units and in names; a paste leftover when they sit between ordinary words",
    "narrow-no-break-space": "narrow no-break spaces between ordinary words. some chatbot models emit them in long answers; "
                             "they break wrapping and look like squeezed text in some apps. french punctuation and number "
                             "grouping use them on purpose",
    "odd-space": "typographic spaces. fine in typeset text, a surprise in source files and plain text",
    "line-separator": "unicode line or paragraph separators instead of newlines. many tools ignore them",
    "bidi-control": "bidirectional control characters. they can make text display in a different order than it is stored "
                    "(the 'trojan source' trick). remove unless the text mixes right-to-left script on purpose",
    "bidi-in-rtl-text": "bidirectional embeddings, isolates or marks in text with right-to-left script. usually there on purpose "
                        "to set latin words inside hebrew or arabic; kept by --fix",
    "page-break": "form feeds: page breaks, a convention in old gnu and plain-text documents. kept by --fix",
    "tag-characters": "unicode tag characters, invisible and able to carry hidden text or instructions. remove",
    "control-character": "control characters other than tab and newline",
    "variation-selector": "variation selectors that do not follow an emoji or symbol; invisible and able to carry hidden data",
    "private-use": "private-use characters. they show as boxes for anyone without the same font (often an icon font or a pdf paste)",
    "mixed-script": "latin words that contain look-alike letters from another alphabet (cyrillic or greek). they read the same and "
                    "do not match in search; sometimes a trick to dodge filters",
    "tracking-parameter": "links carry a chatbot's tracking parameter. it shows where the link was found; strip it",
    "citation-debris": "internal citation markup from a chatbot, pasted along with the text",
    "chat-transcript": "the chatbot's own framing pasted with the text",
    "placeholder-link": "placeholder links that were never replaced",
    "markdown-in-plain-text": "markdown markers in a file that is not markdown; they will show up literally",
    "replacement-character": "the unicode replacement character: text was damaged by a wrong encoding somewhere",
    "mixed-quotes": "straight and typographic quotes mixed in one text. pick one style",
}
LEFTOVERS = [
    (ERROR, "citation-debris", re.compile(r":?contentReference\[oaicite:\d+\](?:\{index=\d+\})?|\[oaicite:\d+\]|\bturn\d+(?:search|view|news|image)\d+\b|"
                                          r"\u3010[^\u3011\n]{0,80}\u3011|\[cite(?:_start|_end)?(?::\s*[\d, ]+)?\]|\ue200[^\ue201\n]*\ue201|"
                                          r"\u21a9(?:\ufe0e|\d)*")),
    (WARN, "tracking-parameter", re.compile(r"[?&](?:utm_source=(?:chatgpt\.com|openai|copilot\.com|perplexity|claude\.ai|gemini)|referrer=grok\.com)\b[^\s)\]>\"']*")),
    (ERROR, "chat-transcript", re.compile(r"^(?:ChatGPT said:|You said:|Claude responded:|Gemini said:|Copilot said:)\s*$|^```(?:markdown|md|wikitext)\s*$", re.M | re.I)),
    (WARN, "placeholder-link", re.compile(r"https?://(?:www\.)?example\.(?:com|org)/(?:source|article|news|link|page|path|your)[\w/-]*|"
                                          r"\]\((?:URL|url|link|#|https?://)\)|\bINSERT_[A-Z_]*URL[A-Z_]*\b")),
]
TRACKING = re.compile(r"(?:utm_source=(?:chatgpt\.com|openai|copilot\.com|perplexity|claude\.ai|gemini)|referrer=grok\.com)(?![\w.-])")
LINK = re.compile(r"https?://[^\s<>)\]\"']+")
MARKDOWN_MARKS = re.compile(r"^#{1,6} \S|\*\*[^*\n]{2,60}\*\*|^\s*[-*] \*\*", re.M)
LATIN_WORD_WITH_OTHER = re.compile(r"\b(?=[\w]*[a-zA-Z])(?=[\w]*[\u0370-\u03ff\u0400-\u04ff])[a-zA-Z\u0370-\u03ff\u0400-\u04ff]{3,}\b")
PLAIN_EXTENSIONS = (".txt", ".html", ".htm", ".rst", ".adoc", ".json", ".yaml", ".yml", ".csv")


class Findings:
    def __init__(self):
        self.items = {}

    def add(self, level, code, line, detail):
        entry = self.items.setdefault(code, {"level": level, "count": 0, "places": []})
        entry["count"] += 1
        entry["level"] = min(entry["level"], level, key=ORDER.get)
        if len(entry["places"]) < MAX_PLACES:
            entry["places"].append((line, detail))

    def counts(self):
        return {level: sum(1 for e in self.items.values() if e["level"] == level) for level in ORDER}


def context(text, index, width=18):
    shown = text[max(0, index - width):index] + "\u2423" + text[index + 1:index + 1 + width]
    return " ".join(shown.replace("\n", " ").split())


def french_spacing(text, index):
    return text[index + 1:index + 2] in FRENCH_BEFORE or text[index - 1:index] == "\u00ab"


def between_digits(text, index):
    return text[index - 1:index].isdigit() and text[index + 1:index + 2].isdigit()


def is_emoji_part(char):
    return unicodedata.category(char) in ("So", "Sk", "Sm") or 0x1F000 <= ord(char) <= 0x1FAFF or char in "\u200d\ufe0f#*0123456789"


def classify(text, index, lang):
    """(level, code, name) for one character, or None when it is ordinary."""
    char = text[index]
    point = ord(char)
    if point in CHARACTERS:
        level, code, name, _ = CHARACTERS[point]
        if point == 0xFEFF and index == 0:
            return None
        # french spacing is kept in any language: a french quote in an english text keeps its typography, and the
        # chatbot quirk puts these spaces between words, never before ; : ! ? or a percent sign
        if point in (0x202F, 0x00A0, 0x2009) and (between_digits(text, index) or french_spacing(text, index)):
            return None
        if point == 0x00A0 and (text[index - 1:index].isdigit() or text[index + 1:index + 2].isdigit() or text[index + 1:index + 2] in "\u00bb\u2013\u2014"):
            return None
        if point in (0x200C, 0x200D) and index and (is_emoji_part(text[index - 1]) or ord(text[index - 1]) > 0x0590):
            return None
        return level, code, name
    if point in BIDI:
        # right-to-left text uses embeddings, isolates and marks to set latin words inside it; only the
        # overrides (the 'trojan source' trick) reorder text against its letters
        if point not in BIDI_OVERRIDES and RTL_LETTER.search(text):
            return INFO, "bidi-in-rtl-text", unicodedata.name(char, "bidi control")
        return ERROR, "bidi-control", unicodedata.name(char, "bidi control")
    if point == 0x0C:
        return INFO, "page-break", "form feed"
    if 0xE0000 <= point <= 0xE007F:
        return ERROR, "tag-characters", f"tag character U+{point:05X}"
    if 0xFE00 <= point <= 0xFE0F or 0xE0100 <= point <= 0xE01EF:
        return None if index and is_emoji_part(text[index - 1]) else (WARN, "variation-selector", f"variation selector U+{point:04X}")
    if 0xE000 <= point <= 0xF8FF and not 0xE200 <= point <= 0xE201:
        return WARN, "private-use", f"private-use character U+{point:04X}"
    if point == 0xFFFD:
        return WARN, "replacement-character", "replacement character"
    if point < 0x20 and char not in "\t\n\r" or 0x7F <= point < 0xA0:
        return WARN, "control-character", f"control character U+{point:04X}"
    return None


def decode_tags(run):
    """unicode tag characters mirror ascii (U+E0041 is a hidden 'A'): show what a run of them says."""
    return "".join(chr(ord(c) - TAG_FIRST) if TAG_FIRST + 0x20 <= ord(c) <= TAG_LAST - 1 else "" for c in run)


def scan(path, text, lang):
    found = Findings()
    for match in TAG_RUN.finditer(text):      # one finding per run, with the text it hides
        hidden, size = decode_tags(match.group(0)), len(match.group(0))
        found.add(ERROR, "tag-characters", pl.line_of(text, match.start()),
                  f"{size} invisible tag characters spelling: {hidden!r}" if hidden.strip() else f"{size} invisible tag characters")
    line = 1
    for index, char in enumerate(text):
        if char == "\n":
            line += 1
        elif (ord(char) > 0x7E or ord(char) < 0x20) and not TAG_FIRST <= ord(char) <= TAG_LAST:
            hit = classify(text, index, lang)
            if hit:
                found.add(hit[0], hit[1], line, f"{hit[2]} (U+{ord(char):04X}) in: {context(text, index)}")
    quoted = pl.INLINE_CODE.sub(pl.blank, pl.blank_code_blocks(pl.strip_switched_off(text)))   # examples in code style are not leftovers
    for level, code, regex in LEFTOVERS:
        for match in regex.finditer(quoted):
            found.add(level, code, pl.line_of(quoted, match.start()), pl.excerpt(match.group(0), 60))
    for match in LATIN_WORD_WITH_OTHER.finditer(text):
        odd = [f"{c} U+{ord(c):04X}" for c in match.group(0) if ord(c) > 0x036F]
        found.add(WARN, "mixed-script", pl.line_of(text, match.start()), f"{match.group(0)}: {', '.join(odd)}")
    if path.lower().endswith(PLAIN_EXTENSIONS):
        marks = list(MARKDOWN_MARKS.finditer(text))
        if len(marks) >= 2:
            for match in marks:
                found.add(WARN, "markdown-in-plain-text", pl.line_of(text, match.start()), pl.excerpt(match.group(0), 40))
    if not path.lower().endswith(pl.TEXT_EXTENSIONS):
        return found
    prose = pl.prose_text(pl.structure_text(text))
    straight, curly = len(re.findall(r"(?<!\w)\"(?=\w)|(?<=\w)\"(?!\w)", prose)), len(re.findall("[\u201c\u201d\u201e]", prose))
    if straight >= 2 and curly >= 2:
        found.add(INFO, "mixed-quotes", pl.line_of(prose, re.search("[\u201c\u201d\u201e]", prose).start()), f"{straight} straight, {curly} typographic")
    return found


def clean(text, lang):
    """the text with removable characters replaced and tracking parameters and citation debris stripped."""
    quoted = pl.INLINE_CODE.sub(pl.blank, pl.blank_code_blocks(pl.strip_switched_off(text)))
    kept, position = [], 0
    for match in LEFTOVERS[0][2].finditer(quoted):      # same offsets as the text; code spans are blanked there, so they survive
        before = text[position:match.start()]
        if text[match.end():match.end() + 1] in ("", "\n") or text[match.end()] in ".,;:!?)":
            before = before.rstrip(" \t")               # no space left before the period the marker stood in front of
        kept.append(before)
        position = match.end()
    text = "".join(kept) + text[position:]
    out = []
    for index, char in enumerate(text):
        hit = classify(text, index, lang) if (ord(char) > 0x7E or ord(char) < 0x20) and char != "\n" else None
        if not hit:
            out.append(char)
        elif ord(char) in CHARACTERS:
            replacement = CHARACTERS[ord(char)][3]
            out.append(char if replacement is None else replacement)
        elif hit[1] not in ("bidi-control", "tag-characters", "variation-selector", "control-character"):
            out.append(char)
    return LINK.sub(strip_tracking, "".join(out))


def strip_tracking(match):
    url = match.group(0)
    if not TRACKING.search(url):
        return url
    base, _, rest = url.partition("?")
    query, mark, fragment = rest.partition("#")
    kept = [part for part in query.split("&") if part and not TRACKING.match(part)]
    return base + ("?" + "&".join(kept) if kept else "") + mark + fragment


def default_output(path):
    stem, extension = os.path.splitext(path)
    return f"{stem}.clean{extension}"


def print_report(path, found):
    counts = found.counts()
    print(f"{path}: {counts[ERROR]} error(s), {counts[WARN]} warning(s), {counts[INFO]} note(s)")
    for code, entry in sorted(found.items.items(), key=lambda item: (ORDER[item[1]["level"]], item[0])):
        print(f"  {entry['level']:<5} {code} x{entry['count']}: {NOTES[code]}")
        for line, detail in entry["places"]:
            print(f"        line {line}: {detail}")
        if entry["count"] > len(entry["places"]):
            print(f"        and {entry['count'] - len(entry['places'])} more")


def main():
    parser = argparse.ArgumentParser(description="find invisible characters and chatbot leftovers")
    parser.add_argument("paths", nargs="+", help="files or folders; - reads standard input")
    parser.add_argument("--lang", default="auto", help="language code; french keeps its narrow no-break spaces before ; : ! ?")
    parser.add_argument("--fix", action="store_true", help="write a cleaned copy (one file at a time)")
    parser.add_argument("-o", "--output", help="where --fix writes; default NAME.clean.EXT next to the file")
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    files = pl.walk(args.paths, ALL_EXTENSIONS)
    if args.fix and (len(files) != 1 or files[0] == "-" and not args.output):
        pl.fail("--fix takes exactly one file (with standard input, also give -o)")
    results = []
    for path in files:
        text = pl.read_text(path)
        lang = pl.detect_language(text)[0] if args.lang == "auto" else args.lang
        results.append((path, text, lang, scan(path, text, lang)))
    if args.json:
        print(json.dumps([{"file": path, "findings": [{"code": code, "level": e["level"].lower(), "count": e["count"], "note": NOTES[code],
                                                        "places": [{"line": line, "detail": detail} for line, detail in e["places"]]}
                                                       for code, e in sorted(found.items.items())]}
                          for path, _, _, found in results], indent=2, ensure_ascii=False))
    elif not args.fix:
        # in a folder, clean files are only counted; a line per clean file would bury the findings
        shown = [r for r in results if r[3].items] if len(results) > 1 else results
        for path, _, _, found in shown:
            print_report(path, found)
        if len(results) > 1:
            print(f"{len(results)} file(s) checked, {len(shown)} with findings")
    if args.fix:
        # report what the cleaned copy still holds: the removed findings are done, the rest needs a person
        path, text, lang, found = results[0]
        cleaned = clean(text, lang)
        target = args.output or default_output(path)
        pl.write_text(target, cleaned)
        remaining = scan(target, cleaned, lang)
        left = remaining.counts()
        fixed = sorted(set(found.items) - set(remaining.items))
        print(f"wrote {target}: {len(text) - len(cleaned)} character(s) removed or replaced"
              + (f" ({', '.join(fixed)})" if fixed else ""), file=sys.stderr)
        if not args.json and remaining.items:
            print(f"left for a person to decide ({left[ERROR]} error(s), {left[WARN]} warning(s), {left[INFO]} note(s)):")
            print_report(target, remaining)
        results = [(target, cleaned, lang, remaining)]
    errors = sum(found.counts()[ERROR] for *_, found in results)
    warnings = sum(found.counts()[WARN] for *_, found in results)
    sys.exit(pl.EXIT_FINDINGS if errors or (args.strict and warnings) else 0)


if __name__ == "__main__":
    main()
