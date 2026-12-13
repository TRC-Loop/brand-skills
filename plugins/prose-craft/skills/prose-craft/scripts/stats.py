#!/usr/bin/env python3
"""measure the rhythm and habits of a text: sentence lengths, punctuation, pronouns, openers, repeated phrases.

usage:
  stats.py FILE_OR_FOLDER... [--lang auto|en|de|...] [--json]

numbers describe the text. the "reads as" lines compare them with ranges measured on human reference texts
(assets/baseline.json); they are hints about monotony, not a verdict on who wrote it. exit code 0, or 2 on bad input.
"""
import argparse
import json
import re
import statistics

import proselib as pl

MIN_WORDS_FOR_HINTS = 250
MIN_WORDS_FOR_FREQUENCY = 400
FREQUENCY_RATIO = 8.0
FREQUENCY_MIN_COUNT = 2
TRIGRAM_MIN = 3
WINDOW = 100
TOP = 5
SHORT, LONG = 5, 30

FIRST_PERSON = {"en": "i me my mine we us our ours", "de": "ich mich mir mein meine meinen meinem meiner wir uns unser unsere unseren unserem",
                "fr": "je j me moi mon ma mes nous notre nos", "es": "yo me mi mis nosotros nos nuestro nuestra nuestros nuestras",
                "it": "io mi mio mia miei mie noi ci nostro nostra nostri nostre", "pt": "eu me meu minha meus minhas n\u00f3s nos nosso nossa nossos nossas",
                "nl": "ik me mij mijn we wij ons onze"}
SECOND_PERSON = {"en": "you your yours", "de": "du dich dir dein deine deinen deinem deiner ihr euch euer eure sie ihnen ihre ihren ihrem",
                 "fr": "tu te toi ton ta tes vous votre vos", "es": "t\u00fa te ti tu tus usted ustedes vosotros su sus",
                 "it": "tu ti te tuo tua tuoi tue voi vi vostro vostra lei", "pt": "tu te ti teu tua voc\u00ea voc\u00eas seu sua seus suas",
                 "nl": "je jij jou jouw u uw jullie"}
CONTRACTION = re.compile(r"\b\w+n't\b|\b\w+'(?:re|ve|ll|d|m)\b|\b(?:it|that|there|what|let|he|she|here|who|how|where)'s\b", re.I)
MARKS = {"emDash": re.compile("\u2014"), "spacedEnDash": re.compile(r"(?<=\w) \u2013 (?=\w)"), "semicolon": re.compile(";"),
         "colon": re.compile(r":(?=\s)"), "parenthesis": re.compile(r"\("), "exclamation": re.compile("!"),
         "question": re.compile(r"\?"), "comma": re.compile(","), "ellipsis": re.compile(r"\.\.\.|\u2026")}


def percentile(values, share):
    ordered = sorted(values)
    return ordered[min(len(ordered) - 1, int(share * len(ordered)))] if ordered else 0


def spread(values):
    """mean, median, standard deviation and coefficient of variation."""
    if not values:
        return {"mean": 0, "median": 0, "stdev": 0, "cv": 0}
    mean = statistics.mean(values)
    stdev = statistics.pstdev(values) if len(values) > 1 else 0
    return {"mean": round(mean, 2), "median": statistics.median(values), "stdev": round(stdev, 2), "cv": round(stdev / mean, 3) if mean else 0}


def variety(tokens):
    """moving-average type-token ratio over 100-word windows: share of different words."""
    if len(tokens) < WINDOW:
        return round(len(set(tokens)) / max(len(tokens), 1), 3)
    ratios = [len(set(tokens[i:i + WINDOW])) / WINDOW for i in range(0, len(tokens) - WINDOW + 1, WINDOW // 2)]
    return round(statistics.mean(ratios), 3)


def repeated_trigrams(tokens, stop):
    counts = {}
    for index in range(len(tokens) - 2):
        gram = tuple(tokens[index:index + 3])
        if sum(1 for word in gram if word not in stop) >= 2:
            counts[gram] = counts.get(gram, 0) + 1
    found = sorted(((count, " ".join(gram)) for gram, count in counts.items() if count >= TRIGRAM_MIN), reverse=True)
    return [{"phrase": phrase, "count": count} for count, phrase in found[:TOP * 2]]


def overused(tokens, lang):
    """watch words used far more often than in pre-2022 human text of that language."""
    baseline = pl.load_json("baseline.json").get("frequency", {}).get(lang, {})
    if len(tokens) < MIN_WORDS_FOR_FREQUENCY or not baseline:
        return []
    counts = {}
    for token in tokens:
        if token in baseline:
            counts[token] = counts.get(token, 0) + 1
    out = []
    for word, count in counts.items():
        expected = baseline[word] * len(tokens) / 1e6
        if count >= FREQUENCY_MIN_COUNT and expected > 0 and count / expected >= FREQUENCY_RATIO:
            out.append({"word": word, "count": count, "timesExpected": round(count / expected)})
    return sorted(out, key=lambda item: -item["timesExpected"])[:TOP * 3]


def measure(raw, lang):
    structure = pl.structure_text(raw)
    prose = pl.normalize(pl.prose_text(structure))
    listed = pl.list_lines(structure)
    sents = [s for line, s in pl.sentences(prose) if line not in listed]
    lengths = [len(pl.words(s, keep_code=True)) for s in sents]
    tokens = [w.lower() for w in pl.words(prose)]
    total = max(len(tokens), 1)
    blocks = pl.paragraphs(prose)
    stop = set(pl.load_language(lang).get("stopwords", []))
    openers = {}
    for sentence in sents:
        first = (pl.words(sentence) or [""])[0].lower()
        openers[first] = openers.get(first, 0) + 1
    jumps = [abs(a - b) for a, b in zip(lengths, lengths[1:])]
    first, second = set(FIRST_PERSON.get(lang, "").split()), set(SECOND_PERSON.get(lang, "").split())
    per_1000 = lambda count: round(count * 1000.0 / total, 2)
    return {
        "language": lang, "words": len(tokens), "sentences": len(sents), "paragraphs": len(blocks),
        "sentenceLength": dict(spread(lengths), p10=percentile(lengths, 0.1), p90=percentile(lengths, 0.9),
                               shortShare=round(sum(1 for n in lengths if n <= SHORT) / max(len(lengths), 1), 3),
                               longShare=round(sum(1 for n in lengths if n >= LONG) / max(len(lengths), 1), 3),
                               neighbourJump=round(statistics.mean(jumps) / statistics.mean(lengths), 3) if jumps and sum(lengths) else 0),
        "paragraphWords": spread([len(pl.words(block)) for _, block in blocks]),
        "wordLength": round(sum(len(t) for t in tokens) / total, 2),
        "variety": variety(tokens),
        "per1000": dict({name: per_1000(len(regex.findall(prose))) for name, regex in MARKS.items()},
                        contraction=per_1000(len(CONTRACTION.findall(prose))) if lang == "en" else None,
                        firstPerson=per_1000(sum(1 for t in tokens if t in first)),
                        secondPerson=per_1000(sum(1 for t in tokens if t in second))),
        "headings": len(pl.headings(structure)),
        "listItems": sum(1 for line in structure.split("\n") if pl.LIST_MARKER.match(line)),
        "openers": [{"word": word, "share": round(count / max(len(sents), 1), 3)} for word, count in
                    sorted(openers.items(), key=lambda item: -item[1])[:TOP] if word],
        "repeated": repeated_trigrams(tokens, stop),
        "overused": overused(tokens, lang),
    }


def hints(m):
    """plain-language notes where the text falls outside the range of the human reference texts."""
    if m["words"] < MIN_WORDS_FOR_HINTS:
        return [f"under {MIN_WORDS_FOR_HINTS} words: too short for rhythm hints"]
    ranges = pl.load_json("baseline.json").get("ranges", {})
    limits = dict(ranges.get("default", {}), **ranges.get(m["language"], {}))
    s, out = m["sentenceLength"], []
    if limits.get("cvLow") and s["cv"] < limits["cvLow"]:
        out.append(f"even sentence lengths (variation {pl.fmt(s['cv'], 2)}; the human reference texts rarely go under "
                   f"{pl.fmt(limits['cvLow'], 2)}). mix short and long sentences where the content allows")
    if limits.get("jumpLow") and s["neighbourJump"] < limits["jumpLow"]:
        out.append(f"neighbouring sentences are close in length (jump {pl.fmt(s['neighbourJump'], 2)}, reference floor "
                   f"{pl.fmt(limits['jumpLow'], 2)}): a steady drone")
    if limits.get("wordLengthHigh") and m["wordLength"] > limits["wordLengthHigh"]:
        out.append(f"long words on average ({pl.fmt(m['wordLength'], 2)} letters; reference ceiling {pl.fmt(limits['wordLengthHigh'], 2)}). "
                   "look for abstract nouns that could be verbs")
    if s["longShare"] == 0 and s["shortShare"] == 0 and m["sentences"] >= 15:
        out.append("no sentence under 6 words and none over 29: everything is medium length")
    top = m["openers"][0] if m["openers"] else None
    if top and top["share"] >= 0.2 and m["sentences"] >= 15:
        out.append(f"{round(top['share'] * 100)}% of sentences start with '{top['word']}'")
    punctuation = m["per1000"]
    if m["sentences"] >= 30 and not any(punctuation[k] for k in ("semicolon", "parenthesis", "colon", "emDash", "spacedEnDash")):
        out.append("only commas and periods. no colon, parenthesis, semicolon or dash anywhere reads as over-corrected")
    for item in m["overused"][:TOP]:
        out.append(f"'{item['word']}' x{item['count']}: about {item['timesExpected']} times its pre-2022 rate")
    for item in m["repeated"][:3]:
        out.append(f"'{item['phrase']}' appears {item['count']} times")
    return out or ["nothing outside the reference ranges"]


def print_report(path, m):
    s, p = m["sentenceLength"], m["per1000"]
    print(f"{path}: {m['words']} words, {m['sentences']} sentences, {m['paragraphs']} paragraphs, {m['language']}")
    print(f"  sentence length   mean {pl.fmt(s['mean'])}, median {pl.fmt(s['median'])}, 10th to 90th percentile {s['p10']} to {s['p90']}, "
          f"variation {pl.fmt(s['cv'], 2)}, neighbour jump {pl.fmt(s['neighbourJump'], 2)}")
    print(f"                    {round(s['shortShare'] * 100)}% short (up to {SHORT} words), {round(s['longShare'] * 100)}% long ({LONG} or more)")
    print(f"  paragraphs        mean {pl.fmt(m['paragraphWords']['mean'])} words, variation {pl.fmt(m['paragraphWords']['cv'], 2)}; "
          f"{m['headings']} headings, {m['listItems']} list items")
    print(f"  words             {pl.fmt(m['wordLength'], 2)} letters on average, variety {pl.fmt(m['variety'], 2)}")
    marks = ", ".join(f"{name} {pl.fmt(p[name])}" for name in ("comma", "colon", "semicolon", "parenthesis", "emDash", "spacedEnDash",
                                                               "exclamation", "question", "ellipsis"))
    print(f"  per 1,000 words   {marks}")
    voice = f"first person {pl.fmt(p['firstPerson'])}, second person {pl.fmt(p['secondPerson'])}"
    print(f"                    {voice}" + (f", contractions {pl.fmt(p['contraction'])}" if p["contraction"] is not None else ""))
    print("  sentence openers  " + ", ".join(f"{o['word']} {round(o['share'] * 100)}%" for o in m["openers"]))
    print("  reads as")
    for line in hints(m):
        print(f"    - {line}")


def main():
    parser = argparse.ArgumentParser(description="measure rhythm and habits of a text")
    parser.add_argument("paths", nargs="+", help="files or folders; - reads standard input")
    parser.add_argument("--lang", default="auto")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if args.lang != "auto" and args.lang not in pl.available_languages():
        pl.fail(f"unknown language '{args.lang}'; available: auto, {', '.join(pl.available_languages())}")
    results = []
    for path in pl.walk(args.paths):
        raw = pl.read_text(path)
        lang = pl.detect_language(pl.prose_text(pl.structure_text(raw)))[0] if args.lang == "auto" else args.lang
        results.append((path, measure(raw, lang)))
    if args.json:
        print(json.dumps([dict(m, file=path, hints=hints(m)) for path, m in results], indent=2, ensure_ascii=False))
    else:
        for path, m in results:
            print_report(path, m)


if __name__ == "__main__":
    main()
