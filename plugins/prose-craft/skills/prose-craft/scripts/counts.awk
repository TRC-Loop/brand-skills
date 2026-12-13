# counts.awk: quick count of formatting and punctuation habits in a text file. no python needed.
# usage: awk -f counts.awk FILE
# whole-number counts only, so the result is the same under every locale. lines inside ``` fences are skipped.

/^[ \t]*(```|~~~)/ { fenced = !fenced; next }
fenced { next }
{
    lines++
    line = $0
    words += NF
    if (line ~ /^#+ /) headings++
    if (line ~ /^[ \t]*([-*+]|[0-9]+[.)]) /) bullets++
    if (line ~ /^[ \t]*([-*+]|[0-9]+[.)]) +\*\*[^*]+\*\* *[:-]/ || line ~ /^[ \t]*([-*+]|[0-9]+[.)]) +\*\*[^*]+[:.]\*\*/) bold_bullets++
    em_dashes += gsub(/—/, "&", line)
    spaced_en_dashes += gsub(/ – /, "&", line)
    bold += int(gsub(/\*\*/, "&", line) / 2)
    exclamations += gsub(/!/, "&", line)
    questions += gsub(/\?/, "&", line)
    semicolons += gsub(/;/, "&", line)
    colons += gsub(/: /, "&", line)
    parentheses += gsub(/\(/, "&", line)
    low = tolower(line)
    not_only += gsub(/not (just|only|merely|simply)|nicht nur|pas seulement|no solo|non solo|niet alleen/, "&", low)
    rather_than += gsub(/rather than|more than just|mehr als nur|plutôt que|más que un|più di un/, "&", low)
    if (line ~ /^#+ .*[^*_][*_][^*_ ][^*_]*[*_]/ && line !~ /^#+ +[*_][^*_]*[*_] *$/) accent_headings++
}
END {
    if (lines == 0) { print "counts.awk: no input lines" > "/dev/stderr"; exit 2 }
    printf "lines %d, words about %d\n", lines, words
    printf "headings %d, list items %d, of those with a bold label %d\n", headings, bullets, bold_bullets
    printf "headings with one accented word %d\n", accent_headings
    printf "bold phrases %d\n", bold
    printf "em dashes %d, spaced en dashes %d\n", em_dashes, spaced_en_dashes
    printf "exclamation marks %d, question marks %d, semicolons %d, colons %d, parentheses %d\n", exclamations, questions, semicolons, colons, parentheses
    printf "'not only' frames %d, 'rather than' frames %d\n", not_only, rather_than
}
