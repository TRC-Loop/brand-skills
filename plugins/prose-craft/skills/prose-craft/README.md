# prose-craft

A Claude skill for writing and editing prose that does not read as machine-generated: documentation, READMEs, product and marketing copy, blog posts, emails, replies, commit messages and PR descriptions. The skill teaches the model to write from specific facts, and ships scripts that find stock phrases, overused vocabulary, formulaic structures, hidden characters and chatbot leftovers.

This is a writing aid. It does not make text "undetectable", does not remove statistical watermarks, and is not meant for passing off generated text where disclosure is required.

## What it covers

- Why generated text sounds the way it does, and how to write the opposite.
- A catalog of patterns with the fix for each: inflated significance, tacked-on `-ing` comments, `not X but Y` and its relatives, rule of three, one-word sentences, question-then-answer, signposting, stock openers and closers, italic accent words in headings, bold-label bullets, and more.
- Which words and frames ChatGPT, Claude, Gemini and others overuse, by era, with measured rates where they exist.
- Hidden characters, paste-through artifacts, statistical watermarks and what detectors can and cannot do.
- Matching a person's own voice from writing samples.
- Guidance per text type, and a separate reference for commit and PR messages.
- English and German in depth; French, Spanish and Italian at medium depth; Portuguese and Dutch as translated lists.

## Install

Copy the `prose-craft` folder into your skills directory, or add it to a plugin as `skills/prose-craft/`.

## Requirements

Python 3.8 or newer, standard library only. `counts.awk` runs in any POSIX awk. No network access.

## Scripts

Run from the skill folder, or give the full path to the script.

```bash
# stock phrases, vocabulary clusters, structures, formatting
python3 scripts/lint.py draft.md
python3 scripts/lint.py docs/ --type docs
python3 scripts/lint.py post.md --type blog --dash none
python3 scripts/lint.py mail.txt --type email --lang de
python3 scripts/lint.py .git/COMMIT_EDITMSG
git log -1 --format=%B | python3 scripts/lint.py - --type commit
python3 scripts/lint.py draft.md --json
python3 scripts/lint.py draft.md --strict
python3 scripts/lint.py --list-languages

# invisible characters and chatbot leftovers
python3 scripts/hidden.py draft.md
python3 scripts/hidden.py draft.md --fix
python3 scripts/hidden.py draft.md --fix -o cleaned.md
python3 scripts/hidden.py docs/ --strict

# rhythm and habits
python3 scripts/stats.py draft.md
python3 scripts/stats.py draft.md --json

# voice profile
python3 scripts/voice.py build samples/ -o voice.json
python3 scripts/voice.py show voice.json
python3 scripts/voice.py compare voice.json draft.md

# quick counts without python
awk -f scripts/counts.awk draft.md
```

`lint.py` types: `generic`, `docs`, `marketing`, `blog`, `email`, `reply`, `commit`, `pr`. The type is guessed from the file name when left out (`COMMIT_EDITMSG` is a commit; `README*`, `CHANGELOG*` and files under `docs/` are docs).

`lint.py --dash`: `limit` (default, a note when dashes are frequent), `none` (every sentence dash is a warning), `any` (not checked).

Folders are walked for `.md`, `.markdown`, `.mdx`, `.txt`, `.rst`, `.adoc`, `.html` and `.htm` files; `hidden.py` also reads common source and config files. `node_modules`, `dist`, `build`, `vendor`, `out`, `target` and dot folders are skipped.

`hidden.py --fix` writes `NAME.clean.EXT` next to the file unless `-o` is given. It does not change the original.

Code blocks, inline code, URLs and HTML comments are not linted. To exclude a passage, wrap it in `<!-- prose-lint: off -->` and `<!-- prose-lint: on -->`.

Exit codes: `lint.py` and `hidden.py` exit 1 when they find errors (with `--strict`, also on warnings), 0 otherwise. `stats.py` and `voice.py` exit 0. Every script exits 2 on bad input with a one-line message.

## Limits

- The scripts are style checks. They cannot tell who or what wrote a text, and they flag human clichés too.
- A clean report does not mean a good text. The scripts cannot see whether a text says anything.
- The phrase lists age. Models change their habits with every version; see `references/vocabulary-by-model.md` for dates.
- Thresholds were calibrated on technical prose (a book and a blog). Fiction, poetry and transcripts will produce noise.
- Portuguese and Dutch lists are translations with light testing. Other languages are not covered.
- Nothing here verifies facts, links or references.
- `voice.py` needs at least 300 words of samples and is dependable from about 1,500.

## Model note

Editing with this skill works with any current model. Full rewrites and voice matching are better with a stronger model (Opus at medium effort or higher, or Fable 5.2); smaller models tend to replace one pattern with another.

## Sources and licenses

The research behind the lists is in `references/sources.md`. The word-frequency baseline in `assets/baseline.json` is derived from the wordfreq project (data under CC BY-SA 4.0). The pattern taxonomy draws on Wikipedia's "Signs of AI writing" (CC BY-SA 4.0). The skill itself: MIT.
