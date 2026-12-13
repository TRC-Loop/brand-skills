#!/usr/bin/awk -f
# count the font declarations in css files: sizes, families, weights, line heights, tracking.
# usage: awk -f sizes.awk file.css [more files]
# a quick look with no dependencies. it only counts text, it does no arithmetic on
# decimals, so the result is the same in every locale. lint.py does the real checks.

# record one "property: value" declaration
function record(property, value) {
    gsub(/^[ \t]+|[ \t]+$/, "", value)
    sub(/[ \t]*![ \t]*important$/, "", value)
    if (value == "") return
    count[property SUBSEP tolower(value)]++
    total[property]++
}

{
    line = $0
    while (match(line, /(font-size|font-family|font-weight|line-height|letter-spacing)[ \t]*:[^;{}]*/)) {
        found = substr(line, RSTART, RLENGTH)
        line = substr(line, RSTART + RLENGTH)
        colon = index(found, ":")
        property = substr(found, 1, colon - 1)
        gsub(/[ \t]+$/, "", property)
        record(property, substr(found, colon + 1))
    }
}

END {
    split("font-size font-family font-weight line-height letter-spacing", order, " ")
    for (i = 1; i <= 5; i++) {
        property = order[i]
        distinct = 0
        for (key in count) {
            split(key, parts, SUBSEP)
            if (parts[1] == property) distinct++
        }
        printf "%s: %d distinct, %d uses\n", property, distinct, total[property]
        for (key in count) {
            split(key, parts, SUBSEP)
            if (parts[1] == property) printf "  %5d  %s\n", count[key], parts[2]
        }
    }
}
