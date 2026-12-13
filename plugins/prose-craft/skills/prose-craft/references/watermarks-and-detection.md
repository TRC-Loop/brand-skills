# Watermarks, hidden characters and detection

What can mark a text as machine-made besides its style, what the scripts here do about it, and what they deliberately do not do.

## Contents

1. Three different things people call a watermark
2. Hidden and odd characters
3. Paste-through artifacts
4. Statistical watermarks
5. AI detectors
6. Human detection
7. Where this skill stands

## 1. Three different things people call a watermark

| Kind | What it is | Visible to a script? | Survives editing? |
|---|---|---|---|
| Odd characters | unusual spaces or invisible code points in the output | yes | no, any cleanup removes them |
| Paste-through artifacts | bits of the chat interface copied along: citation markers, tracking parameters, the assistant's framing sentences | yes | no |
| Statistical watermark | a bias in word choice added at generation time, detectable only with the provider's key | no | partly; weakens with rewriting |

Style, the subject of the rest of this skill, is a fourth thing and not a watermark at all.

## 2. Hidden and odd characters

**The narrow no-break space.** In April 2025 the education company Rumi reported that long answers from OpenAI's o3 and o4-mini contained the narrow no-break space (U+202F) in place of ordinary spaces, and sometimes the regular no-break space (U+00A0). It looks like a space and has a different code. The press called it a watermark. OpenAI described it as a quirk of large-scale reinforcement learning, not a deliberate mark. Later models were reported to do the same, to the point of breaking text layout in some apps. Whatever the cause, the character is trivial to remove, so it identifies only unedited pastes.

The same character is correct typography in French (before `;`, `:`, `!`, `?`, `»` and `%`, after `«`), as a thousands separator, and between a number and its unit. `hidden.py` leaves it alone in those positions in any language, so a French quote inside an English text keeps its spacing.

**What `hidden.py` looks for:**

| Finding | Characters | Why it matters |
|---|---|---|
| zero-width | U+200B, U+2060, U+FEFF inside text | break search, word counts and identifiers; a classic way to fingerprint text |
| narrow no-break space | U+202F between ordinary words | see above; breaks wrapping |
| no-break and typographic spaces | U+00A0, U+2002 to U+200A | fine in typeset text, wrong in code and config |
| soft hyphen | U+00AD | pasted from web pages and PDFs; breaks search |
| bidirectional controls | U+202A to U+202E, U+2066 to U+2069 | can make text display in a different order than stored ("trojan source"). In text with Hebrew or Arabic script, embeddings, isolates and marks are normal and only noted; overrides (U+202D, U+202E) are always errors |
| tag characters | U+E0000 to U+E007F | invisible; can carry hidden text, including instructions aimed at a model that later reads the file. The report decodes each run and shows the hidden text |
| form feeds | U+000C | page breaks in old GNU and plain-text documents; noted and kept |
| stray variation selectors | U+FE00 to U+FE0F not after an emoji | invisible; can carry hidden data |
| private-use characters | U+E000 to U+F8FF | show as boxes without the right font |
| mixed scripts | a Cyrillic or Greek letter inside a Latin word | looks identical, fails search, sometimes used to dodge filters |
| control characters, replacement character | | damage from a bad copy or encoding |

```bash
python3 scripts/hidden.py draft.md
python3 scripts/hidden.py draft.md --fix              # writes draft.clean.md
python3 scripts/hidden.py draft.md --fix -o out.md
python3 scripts/hidden.py docs/ --strict              # exit 1 on warnings, for CI
```

`--fix` replaces odd spaces with ordinary ones, removes zero-width characters, soft hyphens, bidirectional controls and tag characters, strips chatbot tracking parameters from links and deletes citation debris. It keeps joiners inside emoji and in scripts that need them, French spacing, and spaces next to digits. It never writes over the original unless you point `-o` at it. Mixed-script words and private-use characters are reported and left for a person to decide.

This is hygiene. These characters cause real bugs: a config key that does not match, a heading that will not wrap, a diff full of invisible changes.

## 3. Paste-through artifacts

Conclusive evidence that text passed through a chatbot interface, because no person types them:

- **Citation debris:** `:contentReference[oaicite:1]{index=1}`, `[oaicite:2]`, `turn0search0`, source markers in lenticular brackets with a dagger, `[cite: 3, 12]`, a return arrow after footnotes.
- **Tracking parameters on links:** `utm_source=chatgpt.com`, `utm_source=openai`, `utm_source=copilot.com`, `referrer=grok.com`. They prove the link was found with that tool, not that the tool wrote the surrounding text.
- **Transcript framing:** `ChatGPT said:`, `Claude responded:`, a code fence labeled `markdown` wrapped around the whole text.
- **Assistant sentences:** `Certainly! Here is ...`, `Here's a revised version`, `Would you like me to ...`, `I hope this helps`, knowledge-cutoff disclaimers. `lint.py` reports these as `chat-leftover`.
- **Placeholders:** `[Your Name]`, `[insert source]`, `2025-XX-XX`, `https://example.com/source1`.
- **Markdown in places that do not render it:** asterisks in an email or a commit message.
- **Invented references:** dead links, DOIs that resolve to another paper, ISBNs with a bad checksum. Check every reference by hand; nothing here verifies them.

Remove all of these before delivering anything. They are also the first thing to grep for when reviewing someone else's text.

## 4. Statistical watermarks

A statistical watermark changes how the model picks words. A secret key marks some word choices as preferred at each position; the model leans toward them where it has a free choice. The text reads normally. Someone with the key can count how many choices fell on the preferred side and compute how unlikely that is by chance.

- **Google's SynthID Text** is the deployed example: published in Nature in October 2024, tested on about 20 million Gemini responses without a measurable drop in user ratings, and released as open source. It adjusts sampling only, needs no retraining, and detection does not need the model itself.
- **Strength depends on the text.** Long, open-ended text carries a strong signal. Short answers and text with one right wording (a formula, a quote, code) carry almost none.
- **It weakens with editing.** Paraphrasing, synonym replacement, mixing in other text and translating there and back all reduce detectability, according to both the original paper and later robustness studies. It does not vanish at a known point.
- **You cannot see it, measure it or remove it by rule** without the key. No list of words or characters corresponds to it.
- OpenAI has described a similar method and, as far as is public, has not deployed it for text. Check current sources before stating what any provider does today.

What follows for this skill: nothing here detects or strips a statistical watermark, and it does not try. Rewriting a text thoroughly for content, which is what this skill asks for anyway, changes most of its word choices as a side effect. That is not a guarantee of anything and should never be sold as one.

## 5. AI detectors

Classifiers that output a probability that a text is machine-written.

- **They err in both directions.** Wikipedia's editors, who use them daily, say not to rely on them alone: better than chance, with real error rates, and weaker on models they were not trained on and on lightly edited text.
- **They are unfair to non-native writers.** In a 2023 study, seven detectors classified 61% of TOEFL essays by non-native English writers as machine-generated on average; all seven agreed on 20% of them, and 98% were flagged by at least one. Essays by native-speaker eighth-graders were classified almost perfectly. Plain, predictable vocabulary is what the detectors punish.
- **They are easy to move.** The same study removed the bias by asking a chatbot to vary the vocabulary of the flagged essays.
- **A score is not evidence about a person.** Published books by human authors have been flagged.

So: never promise a user that a text will pass a detector, never tune a text against a detector score, and never treat a score as proof that someone used or did not use a model.

## 6. Human detection

- Untrained readers do about as well as a coin flip, and are confident anyway.
- People who use chatbots heavily are good at it: in one study five such readers, voting, misjudged 1 of 300 articles and beat nearly every automatic detector, also on paraphrased and "humanized" text. They named vocabulary, formulaic structure, optimistic endings, lack of originality and missing specifics.
- Human writing is drifting toward machine style. Characteristic words have been measured rising in conversational podcasts and academic talks since 2023.

The practical point for writers: readers who know the patterns notice them fast, and then discount everything else in the text. Removing surface words does not get past these readers. Specific content does.

## 7. Where this skill stands

- **Yes:** make text clear, specific and free of stock patterns; clean out invisible characters and paste leftovers that cause bugs and embarrassment; help a person write in their own voice.
- **No:** claims that a text is undetectable; tuning against detector scores; removing a tool attribution or disclosure note where rules require one; presenting generated text as unaided work in school, science, journalism or on Wikipedia.

If a user asks for text to be made "undetectable", say plainly what is possible: the writing can be made better and more theirs, the leftovers can be removed, and nobody can promise what a detector or a watermark check will say.
