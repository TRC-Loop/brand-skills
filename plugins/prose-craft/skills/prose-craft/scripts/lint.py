#!/usr/bin/env python3
"""find stock phrases, overused vocabulary and formulaic structures in prose.

usage:
  lint.py FILE_OR_FOLDER... [--lang auto|en|de|fr|es|it|pt|nl] [--type TYPE] [--dash limit|none|any]
          [--strict] [--json] [--list-languages]
  lint.py - --type commit        read the text from standard input

types: generic, docs, marketing, blog, email, reply, commit, pr. the type changes which habits count.
this is a style check. it does not say who or what wrote a text.
exit code: 0 clean or notes only, 1 errors (with --strict also warnings), 2 bad input.
"""
import argparse
import json
import os
import re
import sys

import proselib as pl

ERROR, WARN, INFO = "ERROR", "WARN", "INFO"
ORDER = {ERROR: 0, WARN: 1, INFO: 2}
TYPES = ("generic", "docs", "marketing", "blog", "email", "reply", "commit", "pr")
MAX_PLACES = 5
SHORT_TEXT_WORDS = 150

# limits sit above what the human reference texts reach (see references/sources.md, calibration)
WATCH_DISTINCT = 3            # this many different watch words ...
WATCH_PER_1000 = 4.0          # ... at this rate make a cluster
CONTRAST_PER_1000 = 2.5
CONTRAST_MIN = 2
TRIAD_PER_1000 = 9.0
TRIAD_MIN = 5
WEAK_TAIL_PER_1000 = 3.0
WEAK_TAIL_MIN = 3
CONNECTIVE_SHARE = 0.1
CONNECTIVE_MIN = 4
INTENSIFIER_PER_1000 = 6.0
INTENSIFIER_MIN = 4
TRADEOFF_MIN = 2
DASH_PER_1000 = 4.0
DASH_MIN = 4
FRAGMENT_WORDS = 4
FRAGMENT_RUN = 3
ONE_LINE_SHARE = 0.4
ONE_LINE_MIN_PARAGRAPHS = 8
ONE_LINE_WORDS = 12
SAME_OPENER_RUN = 3
BOLD_BULLET_MIN = 3
BOLD_PER_100 = 2.0
BOLD_MIN = 5
EMOJI_MIN = 2
TITLE_CASE_SHARE = 0.6
MIX_MIN = 3
SUBJECT_SOFT, SUBJECT_HARD, BODY_WIDTH = 50, 72, 72

PHRASE_CODES = {
    "assistant": (ERROR, "chat-leftover", "assistant talk left in the text. delete it"),
    "service": (WARN, "service-phrase", "chatbot sign-off. in a document it is a leftover; cut it"),
    "significance": (WARN, "inflated-significance", "claims importance without showing it. say what happened, with a number, a name or a date, or cut"),
    "importance": (WARN, "importance-flag", "tells the reader that something matters. state the consequence instead"),
    "filler": (INFO, "filler", "a phrase that announces a remark. the sentence usually works without it"),
    "signpost": (WARN, "signpost", "announces the point. make the point"),
    "opener": (WARN, "stock-opener", "an opening that fits any topic. start with the specific thing"),
    "closer": (WARN, "stock-closer", "summary or sign-off formula. end on the last real point"),
    "copula": (WARN, "copula-dodge", "a dressed-up 'is' or 'has'. use the plain verb"),
    "vague": (WARN, "vague-source", "authority without a name. name the source or drop the claim"),
    "marketing": (WARN, "hype", "advertising formula. say what the thing does, for whom, with a figure if there is one"),
    "mannered": (WARN, "mannered-phrase", "stock figure of speech. say the plain thing it stands for"),
}
TAG_NAMES = {"gpt4": "GPT-4 era, 2023-24", "gpt4o": "GPT-4o era, 2024-25", "gpt5": "GPT-5 era", "gpt6": "GPT-6 era",
             "claude": "Claude", "gemini": "Gemini", "grok": "Grok", "fiction": "AI fiction", "hype": "hype",
             "corp": "corporate", "any": "all models"}

SENTENCE_DASHES = chr(0x2014) + chr(0x2013)   # em and en dash, spelled by code point so the source stays ascii
STRUCTURES = {
    "en": [r"\bnot (?:just|only|merely|simply)\b[^.?!\n]{1,90}?\bbut\b",
           r"\b(?:it|this|that|he|she)(?:'s| is| was) not\b[^.?!\n]{1,60}?[,;:\u2014\u2013-]+ ?(?:it|this|that|he|she)(?:'s| is| was)\b",
           r"\b(?:isn't|is not|aren't|wasn't)\b(?: just| only| about| merely)?[^.?!\n]{1,60}[.;] (?:it|this|that|they)(?:'s| is|'re| are| was)\b",
           r"\bmore than (?:just )?an? [^.?!,\n]{1,40}[,;:] ?(?:it|this)\b", r"\bless (?:like|of) an? [^.?!\n]{1,40}\bmore (?:like|of)\b",
           r"\brather than (?:simply|merely|just|relying)\b", r"\bnot (?:simply|merely)\b",
           r"\b(?:doesn't|does not|don't|do not|didn't|won't|will not|isn't|is not|aren't|are not|wasn't|weren't) "
           r"(?:just|only|merely|simply)\b[^.?!\n]{1,60}?[,;:" + SENTENCE_DASHES + r"-]+ ?(?:it|they|we|you|this|that|he|she)\b",
           r"\b(?:isn't|is not|wasn't) (?:just |merely |simply )?about\b"],
    "de": [r"\bnicht nur\b[^.?!\n]{1,90}?\bsondern\b", r"\bnicht (?:einfach|blo\u00df|lediglich) (?:nur )?\b[^.?!\n]{1,70}?\bsondern\b",
           r"\b(?:ist|sind|war) (?:nicht|kein\w*)\b[^.?!\n]{1,60}?[,;:\u2013\u2014-]+ ?(?:sondern|es ist|das ist|sie ist|er ist)\b",
           r"\b(?:weit )?mehr als (?:nur|blo\u00df) ", r"\bstatt (?:nur|einfach|blo\u00df) ", r"\bes geht nicht (?:nur |blo\u00df )?(?:um|darum)\b"],
    "fr": [r"\b(?:non|pas) seulement\b[^.?!\n]{1,90}?\bmais\b", r"\bn['e] ?est pas\b[^.?!\n]{1,60}?[,;:] ?(?:c'est|il s'agit|elle est|il est)\b",
           r"\bbien plus qu['e] ?", r"\bplut\u00f4t que de (?:simplement|seulement)\b", r"\bil ne s'agit pas (?:seulement |simplement )?de\b"],
    "es": [r"\bno (?:solo|s\u00f3lo|solamente|\u00fanicamente)\b[^.?!\n]{1,90}?\bsino\b", r"\bno es\b[^.?!\n]{1,60}?[,;:] ?(?:es|sino)\b",
           r"\bm\u00e1s que (?:un|una) (?:simple |mero |mera )?", r"\ben lugar de (?:simplemente|solo)\b", r"\bno se trata (?:solo |s\u00f3lo |simplemente )?de\b"],
    "it": [r"\bnon solo\b[^.?!\n]{1,90}?\bma\b", r"\bnon \u00e8\b[^.?!\n]{1,60}?[,;:] ?(?:\u00e8|ma)\b", r"\bpi\u00f9 di un(?:a|o)? semplice\b",
           r"\bpiuttosto che (?:semplicemente|limitarsi)\b", r"\bnon si tratta (?:solo |semplicemente )?di\b"],
    "pt": [r"\bn\u00e3o (?:s\u00f3|apenas|somente)\b[^.?!\n]{1,90}?\bmas\b", r"\bn\u00e3o \u00e9\b[^.?!\n]{1,60}?[,;:] ?(?:\u00e9|mas)\b",
           r"\bmais do que (?:um|uma) (?:simples|mero|mera)\b", r"\bem vez de (?:simplesmente|apenas)\b", r"\bn\u00e3o se trata (?:s\u00f3 |apenas )?de\b"],
    "nl": [r"\bniet alleen\b[^.?!\n]{1,90}?\bmaar\b", r"\bis (?:niet|geen)\b[^.?!\n]{1,60}?[,;:] ?(?:het is|maar)\b",
           r"\bmeer dan (?:alleen|slechts|zomaar) ", r"\bin plaats van (?:simpelweg|alleen)\b", r"\bhet gaat niet (?:alleen |slechts )?om\b"],
}
STRONG_TAIL = re.compile(r",\s+(?:thereby |thus |further |ultimately )?(?:highlighting|underscoring|emphasi[sz]ing|reflecting|showcasing|"
                         r"symboli[sz]ing|cementing|solidifying|underlining|reinforcing|demonstrating|illustrating|signal(?:l)?ing|"
                         r"exemplifying|fostering|cultivating|paving the way|setting the stage|marking a|contributing to)\b[^.?!\n]*[.?!]", re.I)
WEAK_TAIL = re.compile(r",\s+(?:ensuring|enabling|allowing|making (?:it|them)|providing|offering|creating|helping|giving|leading to|"
                       r"resulting in|driving|empowering|enhancing|streamlining)\b[^.?!\n]{8,}[.?!]", re.I)
HEDGE_STACK = {"en": r"\b(?:may|might|could) potentially\b|\bpotentially (?:may|might|could)\b|\b(?:may|might) (?:possibly|perhaps)\b|\bcould perhaps\b",
               "de": r"\bk\u00f6nnte[nt]? (?:m\u00f6glicherweise|eventuell|potenziell|unter umst\u00e4nden|vielleicht)\b",
               "fr": r"\bpourrai(?:t|ent) (?:potentiellement|\u00e9ventuellement|peut-\u00eatre)\b",
               "es": r"\bpodr\u00eda[n]? (?:potencialmente|posiblemente|quiz\u00e1s?)\b", "it": r"\bpotrebbe(?:ro)? (?:potenzialmente|forse|eventualmente)\b",
               "pt": r"\bpoderia[m]? (?:potencialmente|possivelmente|talvez)\b", "nl": r"\bzou(?:den)? (?:mogelijk|wellicht|potentieel)\b"}
JOINERS = r"(?:and|or|und|oder|sowie|et|ou|y|e|o|ed|en|of)"
ITEM = r"[^\W\d_][\w'-]*(?: [^\W\d_][\w'-]*)?"
TRIAD = re.compile(rf"(?<![\w,] )(?<![\w,-]){ITEM}, {ITEM},? {JOINERS} {ITEM}\b")
# "Why does this matter? Because ..." answers its own question at any length
BECAUSE_ANSWER = re.compile(r"^(?:because|weil|denn|parce que?|car|porque|perch" + chr(0xE9) + r"|omdat|want)\b", re.I)
BECAUSE_QUESTION_WORDS = 6
STACCATO = re.compile(r"(?:^|(?<=[.!?] )|(?<=\n))(?:[A-Z\u00c0-\u00de][\w'-]*[.!] ){2,}[A-Z\u00c0-\u00de][\w'-]*[.!](?=\s|$)")
NEGATION_RUN = re.compile(r"\b(No|Not|Kein\w*|Nicht|Pas de|Sin|Ni|Senza|Sem|Geen)\b [^.?!\n]{1,30}[.!] \1 [^.?!\n]{1,30}[.!]", re.I)
PLACEHOLDERS = re.compile(r"\[(?:your|insert|placeholder|add your|add a|add the)\s+\w[^\]\n]{0,40}\](?![\[(:])|"
                          r"\[(?:name|company|company name|date|url|link|todo|tbd|x{2,}|city|year|number|title|topic|email)\](?![\[(:])|"
                          r"\b(?:INSERT|PLACEHOLDER)_[A-Z_]+\b|\((?:add|insert) (?:your|a|the) [^)\n]{1,40} here\)|"
                          r"\b20\d\d-(?:XX|xx)-(?:XX|xx)\b|\blorem ipsum\b|\[(?:ihr|dein|ihre|deine) \w+[^\]\n]{0,30}\]", re.I)
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u26ff\u2700-\u27bf\u2b50\u2b06\u2b07\u23e9-\u23fa]|\\d\ufe0f?\u20e3")
BOLD_BULLET = re.compile(r"^[ \t]*(?:[-*+]|\d{1,3}[.)])[ \t]+(?:\*\*|__)[^*_\n]{1,60}(?:\*\*|__)[ \t]*[:\uff1a\u2013\u2014-]|"
                         r"^[ \t]*(?:[-*+]|\d{1,3}[.)])[ \t]+(?:\*\*|__)[^*_\n]{1,60}[:.](?:\*\*|__)", re.M)
BULLET = re.compile(r"^[ \t]*(?:[-*+]|\d{1,3}[.)])[ \t]+\S", re.M)
BOLD_SPAN = re.compile(r"(?:\*\*|__)(?=\S)[^*_\n]{1,80}(?<=\S)(?:\*\*|__)")
SENTENCE_DASH = re.compile(r"\u2014|(?<=\w) \u2013 (?=\w)| -- ")
COUNTED = re.compile(r"^(?:the )?(?:\d{1,2}|three|four|five|six|seven|ten|drei|vier|f\u00fcnf|sieben|zehn) "
                     r"(?:key |main |top |simple |easy |essential |wichtige |einfache |gute )?(?:things|ways|reasons|tips|steps|lessons|"
                     r"takeaways|mistakes|signs|dinge|gr\u00fcnde|tipps|schritte|fehler|wege|anzeichen)\b", re.I)
PAIRED_HEADING = re.compile(r"^(?:challenges and (?:future )?\w+|awards and recognition|legacy and \w+|impact and \w+|"
                            r"future (?:outlook|prospects|directions)|key takeaways|final thoughts|conclusion|in conclusion|"
                            r"fazit|schlussfolgerung|zusammenfassung und ausblick|herausforderungen und \w+|wrapping up|the bottom line)$", re.I)
ACCENT_HEADING_MD = re.compile(r"^[ \t]{0,3}#{1,2}[ \t]+(?=.*[^\W_].*(?<![*_\w])[*_](?![*_ ])|[*_](?![*_ ])[^*_\n]{1,30}[*_](?![*_]).*[^\W_*#])"
                               r".*?(?<![*_\w(])([*_])(?![*_ ])([^*_\n, ]{1,20}(?: [^*_\n, ]{1,20})?)\1(?![*_\w])", re.M)
ACCENT_HEADING_HTML = re.compile(r"<h[12]\b[^>]*>(?:(?!</h[12]>).)*?<(?:em|i|span[^>]*(?:italic|serif)[^>]*)\b[^>]*>([^<]{1,30})<", re.I | re.S)
FORMAL_DE = re.compile(r"(?<=[a-z\u00e4\u00f6\u00fc\u00df,;] )(?:Sie|Ihnen|Ihr(?:e[mnrs]?)?)\b")
INFORMAL_DE = re.compile(r"\b(?:du|dich|dir|dein(?:e[mnrs]?)?|euch|euer|eure[mnrs]?)\b")
COMMIT_NOT_IMPERATIVE = re.compile(r"^(?:\w+(?:\([^)]*\))?!?: )?(?:added|adds|adding|fixed|fixes|fixing|updated|updates|updating|changed|changes|"
                                   r"changing|removed|removes|removing|implemented|implements|implementing|refactored|refactors|refactoring|"
                                   r"improved|improves|improving|this (?:commit|change|pr|patch)|i |we )\b", re.I)
COMMIT_VAGUE = re.compile(r"\b(?:various|several|some|minor|misc(?:ellaneous)?|general|small) (?:improvements|changes|fixes|updates|tweaks|"
                          r"enhancements|refinements)\b|\bimprove(?:d|s)? (?:code )?(?:quality|clarity|readability|maintainability)\b(?! of| in| by)|"
                          r"\bfor better (?:readability|maintainability|performance|clarity|ux|user experience)\b|\bas requested\b|"
                          r"\bupdate(?:d|s)? (?:code|files|stuff)\b|\b(?:various|several|multiple) (?:files|things|places|areas|components)\b", re.I)
UNMEASURED = re.compile(r"\b(?:improved?|improves|better|enhanced?|enhances|increased?|boosts?|optimi[sz]ed) (?:overall )?(?:performance|scalability|"
                        r"user experience|ux|maintainability|readability|reliability|code quality|developer experience|stability|efficiency)\b"
                        r"(?! (?:by|from|of|on|in|for|when|under|to) )", re.I)
COMMIT_TRAILER = re.compile(r"^[A-Za-z-]+: \S|^\(cherry picked from", re.M)


class Report:
    def __init__(self):
        self.items = {}

    def add(self, level, code, note, line, text="", limit=70):
        entry = self.items.setdefault(code, {"level": level, "note": note, "places": []})
        entry["places"].append((line, pl.excerpt(text, limit)))

    def counts(self):
        return {level: sum(1 for e in self.items.values() if e["level"] == level) for level in ORDER}


class Text:
    """one file, prepared for checking."""

    def __init__(self, path, raw, kind, lang, lang_sure):
        self.path, self.kind, self.lang, self.lang_sure = path, kind, lang, lang_sure
        if kind == "commit":
            raw = "\n".join("" if line.startswith("#") else line for line in raw.replace("\r\n", "\n").split("\n"))
        self.raw = raw
        self.structure = pl.structure_text(raw)
        self.prose = pl.normalize(pl.prose_text(self.structure))
        self.sentences = pl.sentences(self.prose)
        self.word_count = len(pl.words(self.prose))
        self.data = pl.load_language(lang)

    def per_1000(self, count):
        return count * 1000.0 / max(self.word_count, 1)

    def line(self, offset):
        return pl.line_of(self.prose, offset)


def guess_type(path):
    name = os.path.basename(path).lower()
    if name in ("commit_editmsg", "merge_msg") or name.endswith(".commit"):
        return "commit"
    if name.startswith(("readme", "changelog", "contributing")) or "/docs/" in path.replace("\\", "/"):
        return "docs"
    return "generic"


def check_phrases(text, report):
    for group, (level, code, note) in PHRASE_CODES.items():
        if group == "service" and text.kind in ("email", "reply"):
            continue
        if group == "assistant" and text.kind in ("email", "reply"):
            level, note = WARN, "sounds like a chatbot answering. fine if you mean it; cut if it is a reflex"
        regex = pl.phrase_regex(text.data.get(group, []))
        for match in regex.finditer(text.prose) if regex else ():
            report.add(level, code, note, text.line(match.start()), match.group(0))
    heading_groups = [g for g in ("importance", "signpost", "opener", "closer", "marketing") if text.data.get(g)]
    for line, heading in pl.headings(text.structure):
        for group in heading_groups:
            match = pl.phrase_regex(text.data[group]).search(pl.normalize(heading))
            if match:
                level, code, note = PHRASE_CODES[group]
                report.add(level, code, note, line, heading)
    for match in PLACEHOLDERS.finditer(text.structure):
        report.add(ERROR, "placeholder", "unfilled placeholder. fill it in or remove it", pl.line_of(text.structure, match.start()), match.group(0))


def describe_watch(hits, tags):
    parts = []
    for word, count in sorted(hits.items(), key=lambda item: (-item[1], item[0])):
        names = ", ".join(TAG_NAMES.get(tag, tag) for tag in tags.get(word, "").split())
        parts.append(f"{word} x{count}" + (f" ({names})" if names else ""))
    return "; ".join(parts)


def check_vocabulary(text, report):
    watch = text.data.get("watch", {})
    regex = pl.phrase_regex(list(watch))
    if not regex:
        return
    lookup = {key.rstrip("*").lower(): key for key in watch}
    counts, forms, lines, tags = {}, {}, {}, {}
    for match in regex.finditer(text.prose):
        found = match.group(0).lower()
        key = next((lookup[stem] for stem in sorted(lookup, key=len, reverse=True) if found.startswith(stem)), found)
        counts[key] = counts.get(key, 0) + 1
        forms.setdefault(key, {}).setdefault(found, 0)
        forms[key][found] += 1
        lines.setdefault(key, text.line(match.start()))
    if not counts:
        return
    # report the word as written ("delves"), not the pattern stem ("delv*"), grouped by stem
    shown = {key: max(forms[key], key=lambda form: (forms[key][form], -len(form))) for key in counts}
    hits = {shown[key]: count for key, count in counts.items()}
    tags = {shown[key]: watch[key] for key in counts}
    total, strict = sum(hits.values()), text.kind in ("commit", "pr", "marketing")
    short = text.word_count < SHORT_TEXT_WORDS
    cluster = len(hits) >= WATCH_DISTINCT and (short or text.per_1000(total) >= WATCH_PER_1000)
    first = min(lines.values())
    if cluster or (strict and short and len(hits) >= 2):
        report.add(WARN, "ai-vocabulary", f"{len(hits)} overused words, {total} uses ({pl.fmt(text.per_1000(total))} per 1,000 words). "
                   "do not swap in synonyms; say the specific thing each one covers up, or cut it", first, describe_watch(hits, tags), 600)
    elif len(hits) >= WATCH_DISTINCT:
        report.add(INFO, "watch-words", "words that models overuse, spread thinly here. look at each once", first, describe_watch(hits, tags), 600)


def check_contrast(text, report):
    found = []
    for pattern in STRUCTURES.get(text.lang, []):
        found.extend((m.start(), m.group(0)) for m in re.finditer(pattern, text.prose, re.I))
    regex = pl.phrase_regex(text.data.get("contrast", []))
    found.extend((m.start(), m.group(0)) for m in regex.finditer(text.prose)) if regex else None
    seen, unique = set(), []
    for offset, snippet in sorted(found):
        line = text.line(offset)
        if line not in seen:
            seen.add(line)
            unique.append((line, snippet))
    if not unique:
        return
    heavy = len(unique) >= CONTRAST_MIN and (text.word_count < SHORT_TEXT_WORDS or text.per_1000(len(unique)) >= CONTRAST_PER_1000)
    level = WARN if heavy else INFO
    note = ("defines things by what they are not ('not X, but Y', 'rather than simply', 'more than just'). "
            f"{len(unique)} times here. state the positive claim directly; keep a contrast only where someone really believes X")
    for line, snippet in unique:
        report.add(level, "not-x-but-y", note, line, snippet)


def check_tails(text, report):
    if text.lang != "en":
        return
    for match in STRONG_TAIL.finditer(text.prose):
        report.add(WARN, "ing-tail", "a comment about significance tacked on with an -ing phrase. cut it, or state the effect as its "
                   "own sentence with evidence", text.line(match.start()), match.group(0))
    weak = list(WEAK_TAIL.finditer(text.prose))
    if len(weak) >= WEAK_TAIL_MIN and text.per_1000(len(weak)) >= WEAK_TAIL_PER_1000:
        for match in weak:
            report.add(WARN, "ing-tail-habit", f"{len(weak)} sentences end in ', ensuring/enabling/making it ...'. vary the construction: "
                       "start a new sentence, or use 'so' or 'which'", text.line(match.start()), match.group(0))


def check_rhythm(text, report):
    for match in STACCATO.finditer(text.prose):
        report.add(WARN, "staccato", "single words set as sentences for drama. write the sentence", text.line(match.start()), match.group(0))
    for match in NEGATION_RUN.finditer(text.prose):
        report.add(WARN, "negation-run", "'No X. No Y. Just Z.' is an advertising rhythm. say what the thing does", text.line(match.start()), match.group(0))
    listed = pl.list_lines(text.structure)
    sents = [(line, s) for line, s in text.sentences if line not in listed and s[-1:] in ".!?\u2026\"'\u201d)"]
    lengths = [len(pl.words(s, keep_code=True)) for _, s in sents]
    index = 0
    while index < len(sents):
        run = index
        while run < len(sents) and lengths[run] <= FRAGMENT_WORDS and (run == index or sents[run][0] - sents[run - 1][0] <= 1):
            run += 1
        if run - index >= FRAGMENT_RUN:
            report.add(WARN, "punchy-fragments", f"{run - index} very short sentences in a row. one short sentence lands; a row of them is a tic",
                       sents[index][0], " ".join(s for _, s in sents[index:run]))
        index = max(run, index + 1)
    for position in range(len(sents) - 1):
        question, answer = sents[position][1], sents[position + 1][1]
        because = BECAUSE_ANSWER.match(answer)
        short_pair = lengths[position] <= 3 and lengths[position + 1] <= 6
        if question.endswith("?") and not answer.endswith("?") and (short_pair or because and lengths[position] <= BECAUSE_QUESTION_WORDS):
            report.add(WARN, "question-then-answer", "asks a short question only to answer it ('The result? ...'). state the answer",
                       sents[position][0], question + " " + answer)
    check_openers(text, report, sents)
    check_paragraphs(text, report)


def check_openers(text, report, sents):
    first_words = [(pl.words(s) or [""])[0].lower() for _, s in sents]
    index = 0
    while index < len(sents):
        run = index
        while run < len(sents) and first_words[run] == first_words[index] and sents[run][0] != sents[index][0] or run == index:
            run += 1
        if run - index >= SAME_OPENER_RUN and first_words[index] not in ("", "the", "a", "der", "die", "das", "le", "la", "el", "il", "de", "het", "o"):
            report.add(INFO, "same-opener", f"{run - index} sentences in a row begin with '{first_words[index]}'. fine as a deliberate figure, "
                       "a tic otherwise", sents[index][0], sents[index][1])
        index = run
    connectives = pl.phrase_regex(text.data.get("connectives", []))
    if not connectives or not sents:
        return
    starts = [(line, s) for line, s in sents if connectives.match(s)]
    if len(starts) >= CONNECTIVE_MIN and len(starts) / len(sents) >= CONNECTIVE_SHARE:
        for line, sentence in starts:
            report.add(WARN, "connective-openers", f"{len(starts)} of {len(sents)} sentences open with a connective (Additionally, Moreover, ...). "
                       "if the order of the sentences carries the logic, the connective can go", line, sentence)


def check_paragraphs(text, report):
    blocks = pl.paragraphs(text.prose)
    if len(blocks) < ONE_LINE_MIN_PARAGRAPHS or text.kind in ("commit", "docs", "email", "reply"):
        return
    short = [(line, block) for line, block in blocks if len(pl.words(block)) <= ONE_LINE_WORDS and "\n" not in block.strip()
             and block.strip()[-1:] in ".!?"]
    if len(short) / len(blocks) >= ONE_LINE_SHARE:
        report.add(INFO, "one-line-paragraphs", f"{len(short)} of {len(blocks)} paragraphs are a single short line. it reads like a social "
                   "media post; join the ones that belong together", short[0][0], short[0][1])


def check_density(text, report):
    regex = pl.phrase_regex(text.data.get("intensifiers", []))
    hits = list(regex.finditer(text.prose)) if regex else []
    if len(hits) >= INTENSIFIER_MIN and text.per_1000(len(hits)) >= INTENSIFIER_PER_1000:
        words = sorted({m.group(0).lower() for m in hits})
        report.add(WARN, "intensifiers", f"{len(hits)} intensifiers or sincerity markers ({pl.fmt(text.per_1000(len(hits)))} per 1,000 words). "
                   "they weaken the word they lean on; cut most", text.line(hits[0].start()), ", ".join(words))
    hedge = HEDGE_STACK.get(text.lang)
    for match in re.finditer(hedge, text.prose, re.I) if hedge else ():
        report.add(WARN, "hedge-stack", "two hedges on one claim. keep one, or say what the doubt is", text.line(match.start()), match.group(0))
    triads = list(TRIAD.finditer(text.prose))
    if len(triads) >= TRIAD_MIN and text.per_1000(len(triads)) >= TRIAD_PER_1000:
        report.add(WARN, "rule-of-three", f"{len(triads)} lists of exactly three ({pl.fmt(text.per_1000(len(triads)))} per 1,000 words). "
                   "list what there is: two things, or four, or the one that counts", text.line(triads[0].start()),
                   " | ".join(m.group(0) for m in triads[:3]))
    regex = pl.phrase_regex(text.data.get("tradeoff", []))
    hits = list(regex.finditer(text.prose)) if regex else []
    if len(hits) >= TRADEOFF_MIN:
        report.add(INFO, "no-tradeoff", f"'without sacrificing/compromising' {len(hits)} times. real choices cost something; say what",
                   text.line(hits[0].start()), hits[0].group(0))


def check_dashes(text, report, policy):
    if policy == "any" or text.kind == "commit":
        return
    found = list(SENTENCE_DASH.finditer(text.prose))
    if text.lang == "de":
        english = [m for m in re.finditer("\u2014", text.prose)]
        if english:
            report.add(INFO, "english-dash", "em dash in german text. german sets the gedankenstrich as an en dash with spaces ( \u2013 )",
                       text.line(english[0].start()), text.prose[max(0, english[0].start() - 25):english[0].start() + 25])
    if not found:
        return
    rate = text.per_1000(len(found))
    if policy == "none":
        for match in found:
            report.add(WARN, "dash", "sentence dash. use a comma, colon, parentheses or two sentences", text.line(match.start()),
                       text.prose[max(0, match.start() - 30):match.start() + 30])
    elif len(found) >= DASH_MIN and rate >= DASH_PER_1000:
        report.add(INFO, "dash-rate", f"{len(found)} sentence dashes ({pl.fmt(rate)} per 1,000 words). many readers now take frequent dashes "
                   "for machine text, fairly or not. keep the ones that earn it", text.line(found[0].start()),
                   text.prose[max(0, found[0].start() - 30):found[0].start() + 30])


def is_title_case(heading):
    tokens = [w for w in pl.words(heading)]
    if len(tokens) < 3:
        return False
    long_words = [w for w in tokens[1:] if len(w) > 3]
    return len(long_words) >= 2 and all(w[0].isupper() for w in long_words) and not heading.isupper()


def check_formatting(text, report):
    heads = pl.headings(text.structure)
    if text.lang != "de" and len(heads) >= 2:
        titled = [(line, h) for line, h in heads if is_title_case(h)]
        if len(titled) / len(heads) >= TITLE_CASE_SHARE and len(titled) >= 3:
            note = "headings in title case. " + ("sentence case is the norm in this language; title case is an english habit"
                                                  if text.lang != "en" else "fine if that is the house style; sentence case reads less like a template")
            report.add(INFO, "title-case-headings", note, titled[0][0], titled[0][1])
    for line, heading in heads:
        if PAIRED_HEADING.match(heading.strip()):
            report.add(INFO, "template-heading", "a heading every generated outline has. name what the section actually says", line, heading)
        if COUNTED.match(heading.strip()) and text.kind in ("blog", "marketing", "generic"):
            report.add(INFO, "counted-heading", "announces a count before the content. fine for a real checklist, clickbait otherwise", line, heading)
    accent_note = ("one word of the heading set in italics (often a serif italic in a sans heading). a signature of generated "
                   "landing pages; set the whole heading in one style")
    for match in ACCENT_HEADING_MD.finditer(text.structure):
        report.add(WARN, "italic-accent-heading", accent_note, pl.line_of(text.structure, match.start()), match.group(0))
    for match in ACCENT_HEADING_HTML.finditer(text.raw):
        report.add(WARN, "italic-accent-heading", accent_note, pl.line_of(text.raw, match.start()), " ".join(match.group(0).split()))
    bullets = len(BULLET.findall(text.structure))
    labelled = list(BOLD_BULLET.finditer(text.structure))
    if len(labelled) >= BOLD_BULLET_MIN and len(labelled) / max(bullets, 1) >= 0.5:
        level = WARN if text.kind in ("blog", "email", "reply", "marketing") else INFO
        report.add(level, "bold-bullets", f"{len(labelled)} of {bullets} list items start with a bold label and a colon. in docs that can be a "
                   "definition list; in an article or message it is the chatbot's default layout. write sentences, or use a table",
                   pl.line_of(text.structure, labelled[0].start()), labelled[0].group(0))
    decorated = [(n, line) for n, line in enumerate(text.structure.split("\n"), 1)
                 if EMOJI.search(line) and (pl.HEADING.match(line) or pl.LIST_MARKER.match(line))]
    if len(decorated) >= EMOJI_MIN:
        report.add(WARN, "emoji-decor", f"emoji on {len(decorated)} headings or list items. decoration, not information; remove", decorated[0][0], decorated[0][1])
    prose_only = "\n".join("" if pl.LIST_MARKER.match(line) or pl.HEADING.match(line) or pl.TABLE_ROW.match(line) else line
                           for line in text.structure.split("\n"))
    bold = list(BOLD_SPAN.finditer(prose_only))
    if len(bold) >= BOLD_MIN and len(bold) * 100.0 / max(text.word_count, 1) >= BOLD_PER_100:
        report.add(INFO, "bold-heavy", f"{len(bold)} bold phrases in running text. when everything is stressed nothing is; keep bold for "
                   "the one warning a skimmer must not miss", pl.line_of(prose_only, bold[0].start()), bold[0].group(0))
    if text.lang == "de":
        formal, informal = FORMAL_DE.findall(text.prose), INFORMAL_DE.findall(text.prose)
        needed = 1 if text.word_count < SHORT_TEXT_WORDS else MIX_MIN
        if len(formal) >= needed and len(informal) >= needed:
            first = FORMAL_DE.search(text.prose)
            report.add(WARN, "du-sie-mix", f"the text addresses the reader as du ({len(informal)}x) and as Sie ({len(formal)}x). pick one",
                       text.line(first.start()), text.prose[max(0, first.start() - 30):first.start() + 20])


def check_commit(text, report):
    lines = text.raw.split("\n")
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        pl.fail(f"{text.path}: empty commit message")
    subject = lines[0].rstrip()
    if len(subject) > SUBJECT_HARD:
        report.add(WARN, "subject-length", f"subject is {len(subject)} characters; git tools cut at {SUBJECT_HARD}. aim for {SUBJECT_SOFT}", 1, subject)
    elif len(subject) > SUBJECT_SOFT:
        report.add(INFO, "subject-length", f"subject is {len(subject)} characters; {SUBJECT_SOFT} keeps one-line logs readable", 1, subject)
    if subject.endswith("."):
        report.add(WARN, "subject-period", "no period at the end of the subject line", 1, subject)
    if COMMIT_NOT_IMPERATIVE.match(subject):
        report.add(WARN, "subject-mood", "write the subject as an instruction: 'Fix crash on empty input', not 'Fixed', 'Fixes' or 'This commit'", 1, subject)
    if len(lines) > 1 and lines[1].strip():
        report.add(WARN, "no-blank-line", "leave the second line empty; git treats the first paragraph as the subject", 2, lines[1])
    if EMOJI.search(subject):
        report.add(INFO, "subject-emoji", "emoji in the subject. keep only if the project's convention asks for it", 1, subject)
    for number, line in enumerate(lines[2:], 3):
        if len(line) > BODY_WIDTH and " " in line.strip() and not pl.URL.search(line) and not COMMIT_TRAILER.match(line):
            report.add(INFO, "body-width", f"body line longer than {BODY_WIDTH} characters; wrap it", number, line)
            break
    check_change_claims(lines, report)
    for number, line in enumerate(lines, 1):
        if re.search(r"generated (?:with|by)|co-authored-by:.*(?:claude|copilot|chatgpt|cursor|gemini)", line, re.I):
            report.add(INFO, "tool-trailer", "tool attribution line. keep or drop according to the project's rules; do not remove it to hide "
                       "how the change was made where disclosure is required", number, line)


def check_change_claims(lines, report):
    """claims in commit and pr text that name no change or no measurement."""
    for number, line in enumerate(lines, 1):
        for match in COMMIT_VAGUE.finditer(line):
            report.add(WARN, "vague-change", "says a change happened but not which. name the thing changed and the reason", number, match.group(0))
        for match in UNMEASURED.finditer(line):
            report.add(WARN, "unmeasured-benefit", "a benefit with no figure. give the measurement, or say what changed and let the reader judge",
                       number, match.group(0))


def lint(path, args):
    raw = pl.read_text(path)
    kind = args.type or guess_type(path)
    if args.lang == "auto":
        lang, sure = pl.detect_language(pl.prose_text(pl.structure_text(raw)))
    else:
        lang, sure = args.lang, True
    text, report = Text(path, raw, kind, lang, sure), Report()
    if kind == "commit":
        check_commit(text, report)
    elif kind == "pr":
        check_change_claims(text.structure.split("\n"), report)
    check_phrases(text, report)
    check_vocabulary(text, report)
    check_contrast(text, report)
    check_tails(text, report)
    check_rhythm(text, report)
    check_density(text, report)
    check_dashes(text, report, args.dash)
    if kind != "commit":
        check_formatting(text, report)
    return text, report


def print_report(text, report):
    note = "" if text.lang_sure else " (language unclear, assumed; set --lang)"
    confidence = text.data.get("confidence", "")
    print(f"{text.path}: {text.word_count} words, {text.data.get('name', text.lang)}{note}, type {text.kind}"
          + (f", pattern list for this language: {confidence}" if confidence and confidence != "high" else ""))
    for code, entry in sorted(report.items.items(), key=lambda item: (ORDER[item[1]["level"]], item[0])):
        print(f"  {entry['level']:<5} {code}: {entry['note']}")
        for line, snippet in entry["places"][:MAX_PLACES]:
            print(f"        line {line}: {snippet}")
        if len(entry["places"]) > MAX_PLACES:
            print(f"        and {len(entry['places']) - MAX_PLACES} more")
    counts = report.counts()
    print(f"  {counts[ERROR]} error(s), {counts[WARN]} warning(s), {counts[INFO]} note(s)")


def as_json(text, report):
    return {"file": text.path, "words": text.word_count, "language": text.lang, "languageSure": text.lang_sure, "type": text.kind,
            "findings": [{"code": code, "level": e["level"].lower(), "note": e["note"],
                          "places": [{"line": line, "text": snippet} for line, snippet in e["places"]]}
                         for code, e in sorted(report.items.items(), key=lambda item: (ORDER[item[1]["level"]], item[0]))]}


def main():
    parser = argparse.ArgumentParser(description="style check for stock phrases, overused vocabulary and formulaic structures")
    parser.add_argument("paths", nargs="*", help="files or folders; - reads standard input")
    parser.add_argument("--lang", default="auto", help="auto (default) or a language code; see --list-languages")
    parser.add_argument("--type", choices=TYPES, help="what kind of text this is; guessed from the file name when left out")
    parser.add_argument("--dash", choices=("limit", "none", "any"), default="limit",
                        help="sentence dashes: limit (default, warn on heavy use), none (flag each one), any (do not check)")
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--list-languages", action="store_true")
    args = parser.parse_args()
    if args.list_languages:
        for code in pl.available_languages():
            data = pl.load_language(code)
            print(f"{code}  {data.get('name', code):<12} pattern list: {data.get('confidence', '?')}. {data.get('note', '')}")
        return
    if not args.paths:
        parser.error("give at least one file or folder, or - for standard input")
    if args.lang != "auto" and args.lang not in pl.available_languages():
        pl.fail(f"unknown language '{args.lang}'; available: auto, {', '.join(pl.available_languages())}")
    results = [lint(path, args) for path in pl.walk(args.paths)]
    if args.json:
        print(json.dumps([as_json(text, report) for text, report in results], indent=2, ensure_ascii=False))
    else:
        for text, report in results:
            print_report(text, report)
        if len(results) > 1:
            total = {level: sum(report.counts()[level] for _, report in results) for level in ORDER}
            print(f"{len(results)} file(s): {total[ERROR]} error(s), {total[WARN]} warning(s), {total[INFO]} note(s)")
        print("style check only: it cannot tell who or what wrote a text, and a clean result does not make a text good.", file=sys.stderr)
    errors = sum(report.counts()[ERROR] for _, report in results)
    warnings = sum(report.counts()[WARN] for _, report in results)
    sys.exit(pl.EXIT_FINDINGS if errors or (args.strict and warnings) else 0)


if __name__ == "__main__":
    main()
