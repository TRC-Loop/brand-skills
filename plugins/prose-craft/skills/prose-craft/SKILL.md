---
name: prose-craft
description: Write and edit prose that reads like a person with something specific to say wrote it, and check text for the habits that make it read as machine-generated. Use this whenever you write or revise anything a person will read, such as documentation, READMEs, product and marketing copy, blog posts, essays, emails, replies, commit messages and PR descriptions, and whenever the user says a text sounds like AI, ChatGPT or Claude, is generic, fluffy or slop, or asks to humanize, de-slop, tighten, review or proofread it. Covers stock phrases and overused vocabulary by model and era, structures like "not X but Y", rule of three, one-word sentences, tacked-on -ing clauses, italic accent words in headings, formatting habits, hidden characters and chatbot leftovers, text watermarks and what detectors can and cannot do, matching a person's own voice from samples, and English, German, French, Spanish, Italian, Portuguese and Dutch. Not for fiction craft, translation or grammar teaching.
license: MIT
---

# Prose craft

Machine prose is recognizable because it is average. A language model picks the likely next phrase, so specific facts turn into general praise, every paragraph gets the same shape, and the same few hundred phrases turn up whatever the topic. Readers notice within a sentence and stop trusting the text.

Swapping the famous words does not fix this. Models that were trained to drop one habit picked up another, and a text with its `delve` replaced by `dig into` is the same empty text. The cure is content: a claim someone could disagree with, a number, a name, a date, an example, a cost. The pattern lists and scripts here find the places where that content is missing.

Two limits, stated once. This skill improves writing; it does not make a text "undetectable" and does not try to. And it is not for presenting generated text as a person's own work where that is against the rules (school work, Wikipedia, journals, anywhere that requires disclosure).

## Workflow

### 1. Ask once, up front

One round of questions, then work. Skip what the user already said.

- **What to do with the text:** write new, light edit (remove the patterns, keep structure and wording), full rewrite (restructure, cut, replace vague claims), or review only (report, change nothing). Ask every time; do not guess the depth.
- **Text type and reader:** docs or README, product or marketing copy, blog post or essay, email, reply, commit or PR message. Who reads it and what they should do afterwards.
- **Language**, and for German whether the reader is addressed as du or Sie.
- **Voice:** is there writing by the same person to match? If yes, build a profile (step 3).
- **Hard constraints:** length, terms that must stay, house style, dashes allowed or not.

### 2. Get the facts before the sentences

List what the text has to say as plain facts: what happened, how much, who, when, what it costs, what is still unknown. This list is the text; the rest is arrangement.

If a fact is missing, ask for it or leave a visible marker such as `[missing: load test numbers]`. Never fill the gap with a general statement or an invented figure, quote or source. A vague sentence that sounds fine is the exact failure this skill exists to prevent.

### 3. Match the writer, if there are samples

```bash
python3 scripts/voice.py build samples/ -o voice.json
python3 scripts/voice.py show voice.json
```

Read the card it prints and write to it: their sentence length, their punctuation, their words. See `references/voice.md`. Without samples, write plainly and do not fake a personality.

### 4. Write

Read `references/principles.md`, and the section of `references/text-types.md` for the kind of text. For commit and PR messages read `references/commits-and-prs.md`. For languages other than English read `references/languages.md`.

The short version:

- Open with the point. No scene-setting, no announcement of what the text will do.
- One claim per sentence, stated positively. Say what a thing is, not what it is not.
- Plain verbs: is, has, does, uses. Concrete nouns. The specific word once, repeated when needed, not a rotation of synonyms.
- Let sentence length follow content. Some sentences are four words. Some need thirty.
- Stop when the content stops. No summary of what was just said, no outlook, no offer of more help.
- Format only what has structure: steps get numbers, comparisons get a table, everything else is paragraphs.

### 5. Check

```bash
python3 scripts/hidden.py draft.md               # invisible characters, chatbot leftovers
python3 scripts/lint.py draft.md --type blog     # stock phrases, vocabulary, structures, formatting
python3 scripts/stats.py draft.md                # rhythm, punctuation, repeated phrases
python3 scripts/voice.py compare voice.json draft.md   # only when a profile exists
```

`lint.py` takes `--type` (one of `generic`, `docs`, `marketing`, `blog`, `email`, `reply`, `commit`, `pr`), `--lang` (detected when left out) and `--dash` (`limit`, `none` or `any`). Use `--dash none` when the user wants no sentence dashes at all. Folders are walked. `awk -f scripts/counts.awk draft.md` gives a quick count without Python.

### 6. Fix causes, not words

For every finding ask what the sentence was trying to say.

- If it says something, say that thing plainly and specifically.
- If it says nothing, delete it. Most findings end here.
- Never fix a finding by substitution. Replacing a flagged word with its synonym, or `not X but Y` with `rather than X, Y`, moves the pattern and keeps the emptiness. `references/patterns.md` gives the real fix for each pattern.
- Do not overcorrect. A text with no colon, no parenthesis and no sentence over fifteen words is its own tell. So is forced slang, a planted typo, or an anecdote that never happened.

Run the checks again. Errors must be gone. Each remaining warning needs a reason you could say out loud. Then read the text once from the reader's side: would you finish it?

### 7. Deliver

Give the text. Then, briefly: what you changed and why, anything marked as missing or unverified, and any warning you left in on purpose. For a review-only job, give the findings grouped by importance with line numbers and one suggested rewrite per kind of problem, not a rewritten text.

## Rules that hold everywhere

- **Specific beats general.** Every paragraph should hold something that could only be said about this subject.
- **Never invent** facts, numbers, quotes, sources, anecdotes or experience to make a text sound human.
- **No contrast with a position nobody holds.** `not just X, but Y`, `more than just`, `rather than simply`: state Y.
- **No one-word or two-word sentence chains** for drama, and no question asked only to answer it.
- **No comment on significance** tacked onto a fact. If it matters, the reader sees it from the fact.
- **No announcing, no recapping.** Cut `let's dive in`, `here's the thing`, `in conclusion`, `I hope this helps`.
- **Headings say what the section says,** in one style. No accent word in italics, no title case unless the house style demands it, no emoji.
- **Bold is for the one thing a skimmer must not miss.** Lists are for list-shaped content.
- **Keep the writer's own voice** when there is one, including their quirks and the watch-list words they really use.
- **Say what you could not check.**

## Scripts

All in `scripts/`. Python 3.8 or newer, standard library only; `counts.awk` runs in any awk.

| Script | Does |
|---|---|
| `lint.py` | flags stock phrases, overused vocabulary (with the model and era each word is associated with), formulaic structures and formatting habits, by line |
| `hidden.py` | finds invisible characters, look-alike letters, tracking parameters, citation debris and transcript leftovers; `--fix` writes a cleaned copy |
| `stats.py` | sentence-length spread, punctuation rates, openers, repeated phrases, words used far above their pre-2022 rate |
| `voice.py` | builds a voice profile from a person's writing and compares a draft against it |
| `counts.awk` | quick counts of dashes, bold, bullets, headings and contrast frames |

The scripts are style checks. They cannot tell who or what wrote a text, and they flag human clichés too. A clean result means the known patterns are absent, not that the text is good.

## References

- `references/principles.md`: why machine text reads as it does, and how to write the opposite
- `references/patterns.md`: the catalog of patterns with examples and the fix for each
- `references/vocabulary-by-model.md`: which words and frames ChatGPT, Claude, Gemini and others overuse, by era, with measured rates
- `references/text-types.md`: docs and READMEs, product and marketing copy, blog posts and essays, emails, replies
- `references/commits-and-prs.md`: structure for commit messages and PR descriptions
- `references/languages.md`: German in depth, notes for French, Spanish, Italian, Portuguese, Dutch
- `references/voice.md`: matching a person's writing from samples
- `references/rewriting.md`: review, light edit and full rewrite, step by step, with worked examples
- `references/watermarks-and-detection.md`: hidden characters, statistical watermarks, detectors and their limits
- `references/sources.md`: the research behind the lists, and how the thresholds were calibrated
