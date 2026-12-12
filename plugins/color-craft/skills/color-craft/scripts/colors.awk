#!/usr/bin/awk -f
# list every color literal in the given files with its number of uses. posix awk.
# usage: awk -f colors.awk file.css [more files] | sort -k2 -nr
# a fast first look with no dependencies; audit.py does the deeper analysis.

BEGIN {
    HEX = "#[0-9a-fA-F][0-9a-fA-F][0-9a-fA-F]+"
    FUNC = "(rgba?|hsla?|oklch|oklab)[(][^()]*[)]"
}

# true when a hex match has a valid digit count and is not part of a longer word
function valid_hex(text, rest,    digits) {
    digits = length(text) - 1
    if (digits != 3 && digits != 4 && digits != 6 && digits != 8) return 0
    return rest !~ /^[0-9A-Za-z_-]/
}

function record(text) {
    count[tolower(text)]++
    total++
}

{
    line = $0
    while (match(line, HEX)) {
        found = substr(line, RSTART, RLENGTH)
        before = RSTART > 1 ? substr(line, RSTART - 1, 1) : ""
        line = substr(line, RSTART + RLENGTH)
        # a hash right after a word, slash or dot is a url fragment or an id, not a color
        if (before !~ /[0-9A-Za-z_&\/.]/ && valid_hex(found, line)) record(found)
    }
    line = $0
    while (match(line, FUNC)) {
        record(substr(line, RSTART, RLENGTH))
        line = substr(line, RSTART + RLENGTH)
    }
}

END {
    for (color in count) {
        distinct++
        printf "%-34s %d\n", color, count[color]
    }
    printf "# %d distinct, %d uses\n", distinct, total
}
