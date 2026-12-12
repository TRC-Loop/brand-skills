#!/usr/bin/awk -f
# round decimals inside svg geometry attributes. posix awk, no extensions.
# usage: LC_ALL=C awk -v p=2 -f round.awk in.svg > out.svg
# LC_ALL=C matters: in a decimal-comma locale awk misreads and misprints numbers.
# only touches the attributes listed in ATTRS, so ids, colors and text stay as they are.
# limits: path data with arc flags glued to a number ("01.5") is left untouched when
# detected, and "11.5" cannot be detected at all. for minified path data use
# optimize.py, which parses the path properly.

BEGIN {
    # awk follows LC_NUMERIC: under a comma locale (de_DE and others) "28.4" reads
    # as 28 and prints as "28,00", which corrupts the geometry. refuse to run.
    probe = "1.5"
    if (probe + 0 != 3 / 2 || sprintf("%.1f", 3 / 2) != "1.5") {
        print "round.awk: the numeric locale uses a decimal comma; run with LC_ALL=C awk ..." > "/dev/stderr"
        bad_locale = 1
        exit 2
    }
    if (p == "") p = 2
    ATTRS = "d points viewBox transform x y x1 y1 x2 y2 cx cy r rx ry width height stroke-width font-size offset opacity"
    count = split(ATTRS, names, " ")
    for (i = 1; i <= count; i++) wanted[names[i]] = 1
    NUM = "[0-9]*[.][0-9]+"
}

# drop trailing zeros and a bare minus zero
function tidy(text) {
    if (text ~ /[.]/) { sub(/0+$/, "", text); sub(/[.]$/, "", text) }
    if (text == "-0" || text == "") text = "0"
    return text
}

# round every decimal number in one attribute value
function round_value(value,    out, num, before) {
    out = ""
    while (match(value, NUM)) {
        num = substr(value, RSTART, RLENGTH)
        before = substr(value, 1, RSTART - 1)
        value = substr(value, RSTART + RLENGTH)
        out = out before
        # numbers glued together, as in ".5.5": keep them apart after rounding
        if (before == "" && out ~ /[0-9]$/) out = out " "
        out = out tidy(sprintf("%." p "f", num))
    }
    return out value
}

# name of the attribute that ends right before position pos
function attr_name(text, pos,    i, ch) {
    for (i = pos; i > 0; i--) {
        ch = substr(text, i, 1)
        if (ch !~ /[A-Za-z0-9:_-]/) break
    }
    return substr(text, i + 1, pos - i)
}

{ doc = doc $0 "\n" }

END {
    if (bad_locale) exit 2
    out = ""
    while (match(doc, /="[^"]*"/)) {
        # keep the match position, round_value calls match again
        at = RSTART; len = RLENGTH
        name = attr_name(doc, at - 1)
        value = substr(doc, at + 2, len - 3)
        # arc flags glued to a number ("01.5") cannot be split safely here
        glued = (name == "d" && value ~ /[ ,]0[0-9]/)
        if ((name in wanted) && !glued) value = round_value(value)
        out = out substr(doc, 1, at - 1) "=\"" value "\""
        doc = substr(doc, at + len)
    }
    printf "%s%s", out, doc
}
