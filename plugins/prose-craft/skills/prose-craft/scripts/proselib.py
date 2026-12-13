"""shared helpers for the prose-craft scripts: reading files, stripping markup, sentences, words, language data.

standard library only. numbers are always printed with a decimal point, whatever the locale.
"""
import json
import os
import re
import signal
import sys

EXIT_FINDINGS = 1
EXIT_BAD_INPUT = 2
SKIP_DIRS = {"node_modules", "dist", "build", "vendor", "out", "target", "__pycache__"}
TEXT_EXTENSIONS = (".md", ".markdown", ".mdx", ".txt", ".rst", ".adoc", ".html", ".htm")
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
MIN_LANGUAGE_HITS = 6
DETECTION_SAMPLE_WORDS = 3000
PLACEHOLDER = "\x00"

WORD = re.compile(r"[^\W\d_]+(?:['\u2019-][^\W\d_]+)*")
FENCE = re.compile(r"^[ \t]*(```|~~~)")
FRONT_MATTER = re.compile(r"\A---\r?\n.*?\r?\n---[ \t]*\r?\n", re.S)
HTML_COMMENT = re.compile(r"<!--.*?-->", re.S)
SWITCH = re.compile(r"<!--\s*prose-lint:\s*(off|on)\s*-->")
INLINE_CODE = re.compile(r"`[^`\n]+`")
IMAGE = re.compile(r"!\[[^\]\n]*\]\([^)\n]*\)")
LINK_TARGET = re.compile(r"(?<=\])\([^)\n]*\)")
URL = re.compile(r"(?:https?://|www\.)[^\s<>)\]]+")
HTML_TAG = re.compile(r"</?[a-zA-Z][^<>\n]*>")
HEADING = re.compile(r"^[ \t]{0,3}(#{1,6})[ \t]+(.*?)[ \t#]*$")
LIST_MARKER = re.compile(r"^([ \t]*)(?:[-*+]|\d{1,3}[.)])[ \t]+(?:\[[ xX]\][ \t]+)?")
QUOTE_MARKER = re.compile(r"^[ \t]*(?:>[ \t]?)+")
TABLE_ROW = re.compile(r"^[ \t]*\|.*\|[ \t]*$")
RULE_LINE = re.compile(r"^[ \t]*(?:[-*_][ \t]*){3,}$")
EMPHASIS = re.compile(r"(\*\*|__|(?<![\w*])\*(?=\S)|(?<=\S)\*(?![\w*])|(?<!\w)_(?=\S)|(?<=\S)_(?!\w))")
SENTENCE_CLOSED = re.compile("[.!?%s:;][\"'%s)\\]]*[ \t]*$" % (chr(0x2026), chr(0x201D) + chr(0x2019) + chr(0xBB)))
SENTENCE_END = re.compile(r"[.!?\u2026]+[\"'\u201d\u201c\u2019\u00bb)\]]*(?=\s+[\"'\u201c\u201e\u00ab(\[\u00bf\u00a1]*[A-Z\u00c0-\u00de0-9]|\s*$)")
ABBREVIATIONS = ("e.g.", "i.e.", "etc.", "vs.", "cf.", "approx.", "Mr.", "Mrs.", "Ms.", "Dr.", "Prof.", "No.", "Fig.",
                 "z. B.", "z.B.", "d. h.", "d.h.", "u. a.", "u.a.", "bzw.", "ca.", "usw.", "Nr.", "ggf.", "inkl.", "evtl.",
                 "p. ex.", "c.-\u00e0-d.", "p. ej.", "Sr.", "Sra.", "ecc.", "bijv.", "o.a.", "St.", "Inc.", "Ltd.", "Co.")

if hasattr(signal, "SIGPIPE"):
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(EXIT_BAD_INPUT)


def fmt(value, digits=1):
    """format a number with a decimal point, never a locale comma, and no trailing zeros."""
    text = f"{value:.{digits}f}"
    return text.rstrip("0").rstrip(".") if "." in text else text


def walk(paths, extensions=TEXT_EXTENSIONS):
    """expand files and folders into a sorted file list, skipping dependency, build and dot folders."""
    found = []
    for path in paths:
        if path == "-":
            found.append(path)
        elif os.path.isdir(path):
            for root, dirs, files in os.walk(path):
                dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and not d.startswith("."))
                found.extend(os.path.join(root, f) for f in sorted(files) if f.lower().endswith(extensions))
        elif os.path.isfile(path):
            found.append(path)
        else:
            fail(f"no such file or folder: {path}")
    if not found:
        fail("no text files found (" + ", ".join(extensions) + ")")
    return found


def read_text(path):
    try:
        if path == "-":
            data = sys.stdin.buffer.read()
        else:
            with open(path, "rb") as handle:
                data = handle.read()
    except OSError as exc:
        fail(f"cannot read {path}: {exc.strerror}")
    if b"\x00" in data[:4096]:
        fail(f"{path} looks like a binary file, not text")
    return data.decode("utf-8", errors="replace")


def write_text(path, text):
    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="") as handle:
            handle.write(text)
    except OSError as exc:
        fail(f"cannot write {path}: {exc.strerror}")


def blank(match):
    """replace a match with spaces, keeping line breaks so line numbers stay right."""
    return re.sub(r"[^\n]", " ", match.group(0))


def strip_switched_off(text):
    """blank regions between <!-- prose-lint: off --> and <!-- prose-lint: on -->."""
    out, position, off_from = [], 0, None
    for match in SWITCH.finditer(text):
        if match.group(1) == "off" and off_from is None:
            out.append(text[position:match.start()])
            off_from = match.start()
        elif match.group(1) == "on" and off_from is not None:
            out.append(re.sub(r"[^\n]", " ", text[off_from:match.end()]))
            position, off_from = match.end(), None
    if off_from is not None:
        out.append(re.sub(r"[^\n]", " ", text[off_from:]))
    else:
        out.append(text[position:])
    return "".join(out)


def blank_code_blocks(text):
    lines, inside, marker = text.split("\n"), False, ""
    for index, line in enumerate(lines):
        fence = FENCE.match(line)
        if fence and (not inside or fence.group(1) == marker):
            inside, marker = not inside, fence.group(1)
            lines[index] = " " * len(line)
        elif inside:
            lines[index] = " " * len(line)
    return "\n".join(lines)


def structure_text(raw):
    """the text with code, comments, urls and html blanked. markdown markers stay, for formatting checks."""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    text = FRONT_MATTER.sub(blank, text, count=1)
    text = strip_switched_off(text)
    text = blank_code_blocks(text)
    text = HTML_COMMENT.sub(blank, text)
    text = IMAGE.sub(blank, text)
    text = INLINE_CODE.sub(lambda m: " " + "x" * (len(m.group(0)) - 2) + " ", text)   # one stand-in word per code span
    for pattern in (LINK_TARGET, URL, HTML_TAG):
        text = pattern.sub(blank, text)
    return text


def prose_text(structure):
    """running text only: headings, tables and rules blanked, list and quote markers and emphasis removed."""
    lines = []
    for line in structure.split("\n"):
        if HEADING.match(line) or TABLE_ROW.match(line) or RULE_LINE.match(line):
            lines.append("")
            continue
        line = QUOTE_MARKER.sub(lambda m: " " * len(m.group(0)), line)
        line = LIST_MARKER.sub(lambda m: " " * len(m.group(0)), line)
        lines.append(EMPHASIS.sub(lambda m: " " * len(m.group(0)), line).replace("[", " ").replace("]", " "))
    return "\n".join(lines)


def headings(structure):
    return [(number, match.group(2).strip()) for number, line in enumerate(structure.split("\n"), 1)
            for match in [HEADING.match(line)] if match and match.group(2).strip()]


def list_lines(structure):
    """line numbers that belong to list items or tables, where short fragments are normal."""
    return {number for number, line in enumerate(structure.split("\n"), 1) if LIST_MARKER.match(line) or TABLE_ROW.match(line)}


def words(text, keep_code=False):
    """word tokens. the stand-ins for inline code count only when keep_code is set (for sentence lengths)."""
    found = WORD.findall(text)
    return found if keep_code else [word for word in found if len(word) < 3 or word.strip("x")]


def line_of(text, offset):
    return text.count("\n", 0, offset) + 1


def paragraphs(prose):
    """(first line number, text) for every block of running text."""
    blocks, start, current = [], None, []
    for number, line in enumerate(prose.split("\n"), 1):
        if line.strip():
            if start is None:
                start = number
            current.append(line)
        elif current:
            blocks.append((start, "\n".join(current)))
            start, current = None, []
    if current:
        blocks.append((start, "\n".join(current)))
    return blocks


def protect_abbreviations(text):
    for short in ABBREVIATIONS:
        text = text.replace(short, short.replace(".", PLACEHOLDER))
    return re.sub(r"(?<=\d)\.(?=\d)", PLACEHOLDER, text)


def rejoin_wrapped(lines):
    """indented blocks are split into lines so table-like rows stay apart, but a line that continues
    a sentence (the previous one did not end it, and this one starts in lowercase) belongs to it:
    hanging indents in plain-text docs and emails would otherwise turn into one-word sentences."""
    pieces = []
    for line in lines:
        stripped = line.strip()
        if pieces and stripped[:1].islower() and not SENTENCE_CLOSED.search(pieces[-1]):
            pieces[-1] += "\n" + line
        else:
            pieces.append(line)
    return pieces


def sentences(prose):
    """(line number, sentence) pairs. list items and paragraphs never run together."""
    found = []
    for start, block in paragraphs(prose):
        pieces = [block] if not re.search(r"\n[ \t]{2,}\S", "\n" + block) else rejoin_wrapped(block.split("\n"))
        offset_line = start
        for piece in pieces:
            protected = protect_abbreviations(piece)
            position = 0
            for match in SENTENCE_END.finditer(protected):
                add_sentence(found, piece, protected, position, match.end(), offset_line)
                position = match.end()
            add_sentence(found, piece, protected, position, len(protected), offset_line)
            offset_line += piece.count("\n") + 1
    return found


def add_sentence(found, piece, protected, begin, end, first_line):
    chunk = protected[begin:end]
    text = " ".join(chunk.replace(PLACEHOLDER, ".").split())
    if words(text, keep_code=True):
        lead = len(chunk) - len(chunk.lstrip())
        found.append((first_line + piece.count("\n", 0, begin + lead), text))


def available_languages():
    folder = os.path.join(DATA_DIR, "patterns")
    return sorted(name[:-5] for name in os.listdir(folder) if name.endswith(".json"))


def load_json(*parts):
    path = os.path.join(DATA_DIR, *parts)
    try:
        with open(path, encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        fail(f"cannot read the skill's data file {path}: {exc}")


def load_language(code):
    if code not in available_languages():
        fail(f"no pattern data for language '{code}'; available: {', '.join(available_languages())}")
    return load_json("patterns", code + ".json")


def detect_language(text):
    """(code, sure) from stopword counts. falls back to english when the text gives too little to go on."""
    sample = [w.lower() for w in words(text)[:DETECTION_SAMPLE_WORDS]]
    best, best_hits = "en", 0
    for code in available_languages():
        stop = set(load_language(code).get("stopwords", []))
        hits = sum(1 for word in sample if word in stop)
        if hits > best_hits:
            best, best_hits = code, hits
    return best, best_hits >= MIN_LANGUAGE_HITS


def phrase_regex(phrases):
    """one regex for a list of literal phrases. * is any word ending, _ stands for one to three words."""
    parts = []
    for phrase in sorted(set(phrases), key=len, reverse=True):
        normal = phrase.lower().replace("\u2019", "'").strip()
        if not normal:
            continue
        body = r"(?:[ \t]+|[ \t]*\n[ \t]*)".join(
            r"(?:[\w'-]+(?:[ \t]+|[ \t]*\n[ \t]*)){0,2}[\w'-]+" if token == "_"
            else re.escape(token).replace(r"\*", r"[\w-]*") for token in normal.split())
        parts.append(body + (r"(?![\w-])" if re.search(r"[\w*]$", normal) else ""))
    return re.compile(r"(?<![\w-])(?:" + "|".join(parts) + ")", re.I) if parts else None


def normalize(text):
    return text.replace("\u2019", "'").replace("\u2018", "'")


def excerpt(text, limit=70):
    text = " ".join(text.split())
    return text if len(text) <= limit else text[:limit - 1].rstrip() + "\u2026"
