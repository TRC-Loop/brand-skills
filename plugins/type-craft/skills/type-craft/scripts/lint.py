#!/usr/bin/env python3
"""lint the typography of css and html: zoom blockers, readability, font loading, template habits.

usage: lint.py FILE_OR_FOLDER [...] [--strict] [--json]

reads .css, .scss, .less and the <style> blocks and viewport tag of .html, .svelte,
.vue and .astro files. folders are searched; node_modules, dist, build and dot
folders are skipped.

errors are real accessibility failures. warnings are likely problems. notes are
habits to look at, counted once per kind so a framework file does not bury you.
exit code 1 on errors (and on warnings with --strict).
"""
import argparse
import json
import os
import re
import sys

import typelib as tl

ERROR, WARN, INFO = "error", "warn", "info"
ORDER = {ERROR: 0, WARN: 1, INFO: 2}
STYLE_EXTENSIONS = (".css", ".scss", ".less")
MARKUP_EXTENSIONS = (".html", ".htm", ".svelte", ".vue", ".astro")
ROOT_PX = 16
MIN_TEXT_PX = 12
ZOOM_SAFE_RATIO = 2.5
MIN_BODY_LINE_HEIGHT = 1.3
MAX_MEASURE_CH = 80
THIN_WEIGHT = 300
THIN_MAX_PX = 18
EYEBROW_MAX_PX = 13
EYEBROW_RULES_WARN = 3
WEIGHT_WORDS = ("bold", "bolder", "lighter")
MANY_SIZES, MANY_FAMILIES, MANY_WEIGHTS = 12, 3, 4
MAX_PLACES = 4

GENERIC = {"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-serif", "ui-sans-serif",
           "ui-monospace", "ui-rounded", "emoji", "math", "fangsong", "inherit", "initial", "unset", "revert"}
ICON_FONT = re.compile(r"icon|awesome|glyph|symbol|material|feather|remix|dashicons|fontello|ionic|octicon|katex|mathjax", re.I)
BODY_SELECTOR = re.compile(r"(^|[\s,>+~])(html|body|p|li|article|main|:root|\.prose)\s*(?=$|,)")
ROOT_SELECTOR = re.compile(r"(^|,)\s*(html|:root)\s*(?=$|,)")
HEADLINE_ACCENT = re.compile(r"\bh[12]\b[^,{]*\b(em|i|span)\b")
HEADING_SELECTOR = re.compile(r"(^|[\s,>+~])h[1-3]\b")
VIEWPORT_UNITS = re.compile(r"\d(vw|vh|vi|vb|vmin|vmax|cqw|cqi|svw|lvw|dvw)\b")
FIXED_UNITS = re.compile(r"\d(rem|em|px|pt|%|ch|ex)\b")
LENGTH = re.compile(r"(-?\d*\.?\d+)(px|rem|pt)\b")
NUMBER = re.compile(r"^-?\d*\.?\d+$")
CDN_HOSTS = {
    "fonts.googleapis.com": (WARN, "google fonts cdn"), "fonts.gstatic.com": (WARN, "google fonts cdn"),
    "use.typekit.net": (WARN, "adobe fonts cdn"), "p.typekit.net": (WARN, "adobe fonts cdn"),
    "fonts.bunny.net": (INFO, "bunny fonts cdn"),
}
CDN_FAMILY = re.compile(r"[?&;]family=([^&\"'\s>]+)")  # css2: one family= per font; css v1: Inter|Roboto:400
INLINE_STYLE = re.compile(r"\sstyle\s*=\s*(?:\"([^\"]*)\"|'([^']*)')", re.I)
EMPHASIS_SELECTOR = re.compile(r"(^|[\s,>+~])(em|strong|i|b|mark|cite)(?![-\w])")
TRACKING_EM = re.compile(r"^(-?\d*\.?\d+)(em|rem|px)$")
BODY_TRACKING_MAX_EM = 0.01  # lowercase running text needs none; small text may take a hair
HEADING_LINE_MAX = 1.35
LARGE_HEADING_PX = 24
AVERAGE_CHAR_EM = 0.5  # generous width per character, so long-lines only fires when lines are clearly long
CDN_NOTE = ("each visitor's ip address goes to that company. a german court (lg münchen i, 3 O 17493/20, 2022) "
            "awarded damages for google fonts loaded this way without consent. self-host the files (fontface.py); "
            "this is not legal advice")
CATALOG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts.json")


def load_overused():
    """families that generated sites pick by reflex; the list lives in the font catalog."""
    try:
        with open(CATALOG, encoding="utf-8") as handle:
            return {name.lower() for name in json.load(handle)["overused"]}
    except (OSError, ValueError, KeyError):
        return set()


OVERUSED = load_overused()


class Findings:
    def __init__(self):
        self.items = {}

    def add(self, level, code, message, place):
        entry = self.items.setdefault(code, {"level": level, "message": message, "places": []})
        if place not in entry["places"]:
            entry["places"].append(place)

    def sorted(self):
        return sorted(self.items.items(), key=lambda kv: (ORDER[kv[1]["level"]], kv[0]))

    def count(self, level):
        return sum(1 for v in self.items.values() if v["level"] == level)


def strip_comments(text):
    """blank out comments but keep line breaks, so line numbers stay right."""
    return re.sub(r"/\*.*?\*/", lambda m: re.sub(r"[^\n]", " ", m.group()), text, flags=re.S)


def blocks(css):
    """yield (selector, declaration text, line) for every innermost { } block."""
    stack = []
    start = 0
    for index, char in enumerate(css):
        if char == "{":
            stack.append((css[start:index].strip(), index))
            start = index + 1
        elif char == "}" and stack:
            selector, opened = stack.pop()
            body = css[opened + 1:index]
            if "{" not in body:
                yield selector.split(";")[-1].strip(), body, css.count("\n", 0, opened) + 1
            start = index + 1
        elif char == ";" and not stack:
            start = index + 1


def declarations(body):
    out = {}
    for part in body.split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            out[key.strip().lower()] = value.strip()
    return out


def to_px(value):
    """absolute size in px for px, rem and pt values; None for relative ones."""
    match = LENGTH.search(value or "")
    if not match:
        return None
    number, unit = float(match.group(1)), match.group(2)
    return number * {"px": 1, "rem": ROOT_PX, "pt": 4 / 3}[unit]


def font_shorthand(value):
    """size, line height, weight and family out of a font shorthand, when it has them."""
    match = re.search(r"^(.*?)(\S+?)(?:/(\S+))?\s+([^/]+)$", value)
    if not match or not re.match(r"^[\d.]|^(clamp|calc|var|min|max)\(", match.group(2)):
        return {}
    out = {"font-size": match.group(2), "font-family": match.group(4)}
    if match.group(3):
        out["line-height"] = match.group(3)
    for word in match.group(1).split():
        if re.match(r"^\d{1,4}$", word) or word in WEIGHT_WORDS:
            out["font-weight"] = word
    return out


def families(value):
    return [f.strip().strip("\"'") for f in value.split(",") if f.strip()]


def split_args(text):
    """split function arguments on top-level commas."""
    parts, depth, current = [], 0, ""
    for char in text:
        depth += char == "("
        depth -= char == ")"
        if char == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += char
    return parts + [current.strip()]


def check_size(value, selector, place, found):
    lowered = value.lower()
    has_viewport, has_fixed = VIEWPORT_UNITS.search(lowered), FIXED_UNITS.search(lowered)
    if has_viewport and not has_fixed:
        found.add(ERROR, "viewport-only-size", "font-size set only in viewport units does not grow when the user zooms "
                  "(wcag 1.4.4). use clamp() with rem bounds and a rem + vw middle", place)
    clamp = re.search(r"clamp\((.*)\)", lowered)
    if clamp:
        args = split_args(clamp.group(1))
        if len(args) == 3:
            low, high = to_px(args[0]), to_px(args[2])
            if VIEWPORT_UNITS.search(args[1]) and not FIXED_UNITS.search(args[1]):
                found.add(WARN, "clamp-viewport-middle", "clamp() whose middle value is only viewport units ignores zoom "
                          "between its bounds; write it as rem + vw, for example 0.9rem + 0.5vw", place)
            if low and high and high > ZOOM_SAFE_RATIO * low:
                found.add(WARN, "clamp-range", f"fluid size grows more than {ZOOM_SAFE_RATIO}x from smallest to largest; "
                          "zoom may not reach 200% (wcag 1.4.4)", place)
        return
    size = to_px(lowered)
    if size is not None and 0 < size < MIN_TEXT_PX and not has_viewport:
        found.add(WARN, "tiny-text", f"text under {MIN_TEXT_PX}px is hard to read for many people; reserve it for "
                  "legal lines at most", place)
    if ROOT_SELECTOR.search(selector) and re.search(r"\dpx\b", lowered):
        found.add(WARN, "root-size-in-px", "font-size in px on html or :root overrides the size the user set in the "
                  "browser; use 100% or leave it out", place)


def check_family(value, place, found, stats):
    value = re.sub(r"!\s*important", "", value, flags=re.I).strip()
    names = families(value)
    if not names or "(" in value:
        return
    first = names[0].lower()
    if first not in GENERIC:
        stats["families"].add(first)
    if ICON_FONT.search(value):
        return
    if names[-1].lower() not in GENERIC:
        found.add(WARN, "no-generic-fallback", "font-family without a generic fallback at the end (sans-serif, serif, "
                  "monospace); if the font fails to load the browser falls back to its default serif", place)
    if first in OVERUSED:
        found.add(INFO, "default-font", "this family is one of the fonts generated sites pick by reflex. fine if it "
                  "was chosen on purpose; for alternatives run fontpick.py --instead NAME", f"{place} ({names[0]})")


def check_rule(selector, decl, place, found, stats):
    """checks on one ordinary rule."""
    decl = {**font_shorthand(decl.get("font", "")), **decl}
    size, spacing = decl.get("font-size", ""), decl.get("letter-spacing", "")
    upper = decl.get("text-transform", "").startswith("uppercase")
    if size:
        stats["sizes"].add(size.lower().replace(" ", ""))
        check_size(size, selector, place, found)
    if "font-family" in decl:
        check_family(decl["font-family"], place, found, stats)
    if decl.get("font-weight"):
        stats["weights"].add(decl["font-weight"].lower())
    line = decl.get("line-height", "")
    if NUMBER.match(line) and float(line) < MIN_BODY_LINE_HEIGHT and BODY_SELECTOR.search(selector):
        found.add(WARN, "tight-body-lines", f"line-height under {MIN_BODY_LINE_HEIGHT} on running text; body text reads "
                  "best around 1.4 to 1.6", place)
    if decl.get("text-align", "").startswith("justify") and not decl.get("hyphens", "").startswith("auto"):
        found.add(INFO, "justify-without-hyphens", "justified text with no hyphens: auto in the same rule; without "
                  "hyphenation it opens rivers of white. add hyphens (and a lang attribute) or align left", place)
    if any(decl[k].startswith("none") for k in decl if k.endswith("text-size-adjust")):
        found.add(ERROR, "text-size-adjust-none", "text-size-adjust: none stops text from resizing on phones; use 100%", place)
    width = re.match(r"^(\d*\.?\d+)ch$", decl.get("max-width", ""))
    if width and float(width.group(1)) > MAX_MEASURE_CH and BODY_SELECTOR.search(selector):
        found.add(WARN, "long-lines", f"text column wider than {MAX_MEASURE_CH}ch; lines of 45 to 75 characters are "
                  "easier to follow", place)
    weight = decl.get("font-weight", "")
    px = to_px(size)
    if weight.isdigit() and int(weight) <= THIN_WEIGHT and px and px <= THIN_MAX_PX:
        found.add(WARN, "hairline-text", f"weight {weight} at {tl.fmt(px)}px: thin strokes at text sizes break up on "
                  "ordinary screens. keep light weights for large display type", place)
    if re.match(r"^-", spacing) and BODY_SELECTOR.search(selector):
        found.add(WARN, "tight-body-tracking", "negative letter-spacing on running text hurts legibility; "
                  "tighten only large headings", place)
    check_rules_of_thumb(selector, decl, upper, spacing, px, place, found)
    check_habits(selector, decl, upper, spacing, px, place, found, stats)


def tracking_em(spacing, px):
    """letter-spacing in em, or None when it cannot be told (keywords, variables)."""
    match = TRACKING_EM.match(spacing.strip())
    if not match:
        return None
    amount, unit = float(match.group(1)), match.group(2)
    return amount / (px or ROOT_PX) if unit == "px" else amount


def check_rules_of_thumb(selector, decl, upper, spacing, px, place, found):
    """the skill's own "rules that hold everywhere" that a stylesheet can show."""
    small_caps = "small-caps" in decl.get("font-variant", "") + decl.get("font-variant-caps", "")
    amount = tracking_em(spacing, px)
    if (BODY_SELECTOR.search(selector) and not upper and not small_caps
            and amount is not None and amount > BODY_TRACKING_MAX_EM):
        found.add(WARN, "tracked-body-text", "letter-spacing on lowercase running text pulls words apart into letters; "
                  "capitals and small caps need tracking, lowercase does not", place)
    line = decl.get("line-height", "")
    if (HEADING_SELECTOR.search(selector) and NUMBER.match(line) and float(line) > HEADING_LINE_MAX
            and (px is None or px >= LARGE_HEADING_PX)):
        found.add(WARN, "loose-heading-lines", f"line-height {line} on a heading; large type needs about 1.05 to 1.25, "
                  "or a two-line heading falls apart into two headings", place)
    if EMPHASIS_SELECTOR.search(selector):
        if "underline" in decl.get("text-decoration", "") + decl.get("text-decoration-line", ""):
            found.add(WARN, "underline-emphasis", "underline used for emphasis; on screen an underline means a link. "
                      "use italic or bold", place)
        weight = decl.get("font-weight", "")
        bold = weight in ("bold", "bolder") or (weight.isdigit() and int(weight) >= 600)
        if bold and decl.get("font-style", "").startswith("italic"):
            found.add(INFO, "double-emphasis", "bold and italic at once for emphasis; one is enough", place)
    width = re.match(r"^(\d*\.?\d+)(px|rem)$", decl.get("max-width", ""))
    if width and BODY_SELECTOR.search(selector):
        width_px = float(width.group(1)) * (ROOT_PX if width.group(2) == "rem" else 1)
        chars = width_px / ((px or ROOT_PX) * AVERAGE_CHAR_EM)
        if chars > MAX_MEASURE_CH:
            found.add(WARN, "long-lines", f"text column of {width.group(1)}{width.group(2)} holds about {chars:.0f} "
                      "characters per line; 45 to 75 are easier to follow. use max-width in ch, about 65ch", place)


def check_habits(selector, decl, upper, spacing, px, place, found, stats):
    """template habits. counted, reported once per kind."""
    amount = re.match(r"^-?\d*\.?\d+", spacing)
    tracked = bool(amount) and float(amount.group()) > 0
    if upper and tracked and px and px <= EYEBROW_MAX_PX:
        stats["eyebrows"].append(place)
    if upper and not spacing:
        found.add(INFO, "caps-without-tracking", "uppercase text with no letter-spacing; capitals are spaced to follow "
                  "lowercase and look cramped in a row. add about 0.05 to 0.1em", place)
    if upper and HEADING_SELECTOR.search(selector):
        found.add(INFO, "all-caps-headings", "headings set in all capitals; word shapes disappear, so keep it to very "
                  "short headings and add tracking", place)
    if any(decl.get(k, "").startswith("text") for k in ("background-clip", "-webkit-background-clip")):
        found.add(INFO, "gradient-text", "text filled with a background (gradient text); a stock effect of generated "
                  "pages, and it needs a solid color fallback", place)
    if HEADLINE_ACCENT.search(selector) and decl.get("font-style", "").startswith("italic") and "font-family" in decl:
        found.add(INFO, "italic-accent-word", "one headline word switched to an italic of another family; a signature "
                  "of generated landing pages. emphasize with weight or color of the same family, or not at all", place)


def check_font_face(decl, place, found):
    src = decl.get("src", "")
    if "url(" in src and "font-display" not in decl:
        found.add(WARN, "no-font-display", "@font-face without font-display; text can stay invisible while the font "
                  "loads. add font-display: swap (or optional)", place)
    if "url(" in src and "woff2" not in src.lower():
        found.add(INFO, "no-woff2", "@font-face without a woff2 source; woff2 is the smallest format and supported "
                  "everywhere current", place)


def check_hosts(text, path, found):
    for line_number, line in enumerate(text.splitlines(), 1):
        for host, (level, label) in CDN_HOSTS.items():
            if host in line:
                note = CDN_NOTE if level == WARN else "a third-party request, though this host states it does not log visitors; self-hosting removes it"
                found.add(level, "font-cdn-" + label.split()[0], f"fonts loaded from the {label}: {note}", f"{path}:{line_number}")
        # a family loaded by url (google or bunny css2?family=Inter:wght@400) never shows up in a font-family rule
        # of the same file, so check the url itself for the reflex defaults
        if not any(host in line for host in CDN_HOSTS):
            continue
        names = [part.split(":")[0] for value in CDN_FAMILY.findall(line) for part in value.split("|")]
        for name in (n.replace("+", " ").replace("%20", " ").strip() for n in names):
            if name.lower() in OVERUSED:
                found.add(INFO, "default-font", "this family is one of the fonts generated sites pick by reflex. fine if it "
                          "was chosen on purpose; for alternatives run fontpick.py --instead NAME",
                          f"{path}:{line_number} ({name})")


def check_viewport(text, path, found):
    for match in re.finditer(r"<meta[^>]+name=[\"']viewport[\"'][^>]*>", text, re.I):
        tag = match.group().lower().replace(" ", "")
        scale = re.search(r"maximum-scale=([\d.]+)", tag)
        if "user-scalable=no" in tag or "user-scalable=0" in tag or (scale and float(scale.group(1)) < 2):
            line = text.count("\n", 0, match.start()) + 1
            found.add(ERROR, "zoom-blocked", "the viewport tag blocks pinch zoom (user-scalable=no or maximum-scale "
                      "under 2); people who need larger text cannot get it (wcag 1.4.4)", f"{path}:{line}")


def style_sources(path, text):
    """(css text, line offset) pairs for a file."""
    if path.lower().endswith(STYLE_EXTENSIONS):
        return [(text, 0)]
    sources = [(m.group(1), text.count("\n", 0, m.start(1)))
               for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S | re.I)]
    # inline style="" attributes: <p style="font-size:10px"> is as tiny as any rule in a stylesheet
    for match in INLINE_STYLE.finditer(text):
        body = match.group(1) if match.group(1) is not None else match.group(2)
        sources.append((f"[style] {{{body}}}", text.count("\n", 0, match.start())))
    return sources


def summarize(stats, found):
    if len(stats["eyebrows"]) >= EYEBROW_RULES_WARN:
        for place in stats["eyebrows"]:
            found.add(WARN, "eyebrow-labels", f"{len(stats['eyebrows'])} rules style small, letter-spaced, all-caps labels. "
                      "tiny tracked caps over every heading are among the most recognizable template looks, and they are "
                      "hard to read. keep the style for one role, or use sentence case at a readable size", place)
    if len(stats["sizes"]) > MANY_SIZES:
        found.add(INFO, "many-sizes", f"{len(stats['sizes'])} different font sizes; a type scale usually has 6 to 9 "
                  "(scale.py builds one)", "all files")
    if len(stats["families"]) > MANY_FAMILIES:
        found.add(INFO, "many-families", f"{len(stats['families'])} font families ({', '.join(sorted(stats['families']))}); "
                  "two, plus a monospace for code, is usually enough", "all files")
    weights = {w for w in stats["weights"] if w.isdigit() or w in ("bold", "normal")}
    if len(weights) > MANY_WEIGHTS:
        found.add(INFO, "many-weights", f"{len(weights)} font weights in use; each static weight is another download, "
                  "and hierarchy needs two or three", "all files")


def lint(paths):
    found = Findings()
    stats = {"sizes": set(), "families": set(), "weights": set(), "eyebrows": []}
    files = list(tl.walk(paths, STYLE_EXTENSIONS + MARKUP_EXTENSIONS))
    for path in files:
        with open(path, encoding="utf-8", errors="replace") as handle:
            text = handle.read()
        check_hosts(text, path, found)
        check_viewport(text, path, found)
        for css, offset in style_sources(path, text):
            for selector, body, line in blocks(strip_comments(css)):
                place = f"{path}:{line + offset}"
                decl = declarations(body)
                if selector.lower().startswith("@font-face"):
                    check_font_face(decl, place, found)
                elif not selector.startswith("@") or selector.lower().startswith(("@media", "@supports", "@layer", "@container")):
                    check_rule(selector, decl, place, found, stats)
    summarize(stats, found)
    return found, len(files)


def report(found, file_count):
    for code, item in found.sorted():
        places = item["places"]
        shown = ", ".join(places[:MAX_PLACES]) + (f" and {len(places) - MAX_PLACES} more" if len(places) > MAX_PLACES else "")
        print(f"{item['level'].upper():5} {code}: {item['message']}\n      at {shown}")
    print(f"\n{file_count} file(s): {found.count(ERROR)} error(s), {found.count(WARN)} warning(s), {found.count(INFO)} note(s)")


def main():
    parser = argparse.ArgumentParser(description="lint typography in css and html")
    parser.add_argument("paths", nargs="+", help="files or folders")
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    found, file_count = lint(args.paths)
    if not file_count:
        tl.fail("no css or html files found")
    if args.json:
        print(json.dumps([{"code": c, **v} for c, v in found.sorted()], indent=2, ensure_ascii=False))
    else:
        report(found, file_count)
    failing = found.count(ERROR) + (found.count(WARN) if args.strict else 0)
    sys.exit(1 if failing else 0)


if __name__ == "__main__":
    main()
