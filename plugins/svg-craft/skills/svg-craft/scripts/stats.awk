#!/usr/bin/awk -f
# quick facts about an svg file. posix awk, no extensions.
# usage: awk -f stats.awk file.svg

# count non-overlapping matches of a regex in text
function count_matches(text, regex,    n) {
    n = 0
    while (match(text, regex)) { n++; text = substr(text, RSTART + RLENGTH) }
    return n
}

# record each distinct value of an attribute
function collect(text, attr, store,    regex, value) {
    regex = "[ \t\n]" attr "=\"[^\"]*\""
    while (match(text, regex)) {
        value = substr(text, RSTART + length(attr) + 3, RLENGTH - length(attr) - 4)
        store[value] = 1
        text = substr(text, RSTART + RLENGTH)
    }
}

function join_keys(store,    key, out) {
    out = ""
    for (key in store) out = out (out == "" ? "" : ", ") key
    return out == "" ? "none" : out
}

{ doc = doc $0 "\n"; bytes += length($0) + 1 }

END {
    rest = doc
    while (match(rest, /<[A-Za-z][A-Za-z0-9:]*/)) {
        tags[substr(rest, RSTART + 1, RLENGTH - 1)]++
        elements++
        rest = substr(rest, RSTART + RLENGTH)
    }
    rest = doc
    while (match(rest, /[.][0-9]+/)) {
        if (RLENGTH - 1 > decimals) decimals = RLENGTH - 1
        rest = substr(rest, RSTART + RLENGTH)
    }
    rest = doc
    while (match(rest, /[ \t\n]d="[^"]*"/)) {
        # keep the match position, count_matches calls match again
        at = RSTART; len = RLENGTH
        commands += count_matches(substr(rest, at + 4, len - 5), "[MmLlHhVvCcSsQqTtAaZz]")
        rest = substr(rest, at + len)
    }
    collect(doc, "fill", fills)
    collect(doc, "stroke", strokes)
    collect(doc, "stroke-width", widths)
    collect(doc, "viewBox", boxes)

    printf "bytes:          %d\n", bytes
    printf "viewBox:        %s\n", join_keys(boxes)
    printf "elements:       %d\n", elements
    for (tag in tags) printf "  %-13s %d\n", tag, tags[tag]
    printf "path commands:  %d\n", commands
    printf "max decimals:   %d\n", decimals
    printf "fills:          %s\n", join_keys(fills)
    printf "strokes:        %s\n", join_keys(strokes)
    printf "stroke widths:  %s\n", join_keys(widths)
    printf "comments:       %d\n", count_matches(doc, "<!--")
}
