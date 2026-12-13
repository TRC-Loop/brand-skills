# Vocabulary and frames by model and era

Which words and constructions each model family overuses, as far as published counts and field guides show. Use it to recognize where a draft's habits come from, and to check your own output: you are one of these models.

Read this first:

- **The lists go stale.** Each model version drops known habits and grows new ones. In one study, 55 to 72% of the over-represented phrases were unique to one of two consecutive versions of the same model family.
- **Lists are evidence of habit, not of authorship.** People use all of these words, and increasingly so, because they read machine text all day.
- **A word being listed does not make its synonyms suspect.** The measurements are about specific words.
- **Do not treat a list as a blacklist to route around.** That is how the next list gets made.

Flagged words are in code style so the linter skips this file. Sources are in `sources.md`.

## Contents

1. ChatGPT and the GPT models, by era
2. Claude
3. Gemini
4. Grok, DeepSeek and others
5. Shared across models
6. Fiction
7. Grammar, not words
8. What people do that models do not
9. Using this with the linter

## 1. ChatGPT and the GPT models, by era

| Era | Over-represented |
|---|---|
| 2023 to mid-2024 (GPT-4) | `delve`, `tapestry`, `testament`, `intricate`, `interplay`, `pivotal`, `crucial`, `underscore`, `meticulous`, `landscape`, `garner`, `bolster`, `boasts`, `enduring`, `vibrant`, `valuable`, sentence-opening `Additionally` |
| mid-2024 to mid-2025 (GPT-4o) | `align with`, `bolstered`, `crucial`, `emphasizing`, `enhance`, `enduring`, `fostering`, `highlighting`, `pivotal`, `showcasing`, `underscore`, `vibrant` |
| mid-2025 to mid-2026 (GPT-5) | `emphasizing`, `enhance`, `highlighting`, `showcasing`; emphasis on a subject's media coverage and recognition |
| mid-2026 on (GPT-6) | corrective framing: `not simply`, `rather than relying`, `the X is not simply`; `distinction matters`, `matters because`; `another dimension`, `together these`; `without requiring`; hedging with `may` and `may provide`; `dependable`, `practical`, `meaningful` |

Measured points:

- In 15 million biomedical abstracts, `delves` appeared 28 times more often in 2024 than its pre-2023 trend predicted, `showcasing` and `underscores` about 10 times. The authors estimate at least 13.5% of 2024 abstracts were processed with a language model.
- `delve` peaked in 2023 and early 2024, declined in late 2024 and dropped sharply in 2025.
- In a comparison of model and human continuations of the same texts, GPT-4o used `camaraderie` 162 times, `tapestry` 155 times, `intricate` 119 times and `underscore` 107 times as often as the human authors. `tapestry` appeared in 23% of its outputs.
- GPT's marketing vocabulary (`unlock`, `elevate`, `amplify`, `streamline`, `leverage`, `tangible`) has been falling across versions.
- The newest GPT version in the 2026 count uses corrective frames more than a hundred times as often as people (`rather than relying` 187 times, `not simply` 157 times) and uses em dashes at about one eighth of the human rate.
- A separate list of single words for GPT-6 circulates (`quietly`, `steady`, `leverage`, `multifaceted`, `prioritize`, short sentences in a narrow length band). Wikipedia marks its source as unreliable; treat it as anecdote.

Other long-running ChatGPT habits: `dive into`, `deep dive`, `embark`, `Great question!`, `a testament to`, `stark contrast`, curly quotes, emoji bullets, bold-label lists, and `not just X, but Y`. A newspaper analysis of 328,744 ChatGPT messages singled out the emoji, a set of favorite words and that pivot.

## 2. Claude

From the 2026 counts (Opus 5 and 5.5 against human articles):

| Habit | Rate against human text |
|---|---|
| `this matters` | 116 times |
| `is more than a ... it` | 98 times |
| `why ... matters` | 92 times |
| `rather than merely` | 160 times (Opus 5) |
| `matters because` | 132 times (Opus 5) |
| `less like a ... and more like` | 105 times (Opus 5) |
| `looking ahead the` | 33 to 40 times |
| `rather than simply` | 32 to 43 times |
| `adds another layer` | 27 times |
| `what comes next` | 24 times |
| `dependable` | 23 times |
| `deliberate` | 26 times (Opus 5) |
| `just as important`, `not only about` | 13 times |
| `steady` | 6 to 11 times |

Other tendencies from the same work: concrete-sounding numbers and time spans that carry no data (`twenty minutes`, `a dozen`, `six months`, `two or three`), rising across versions; `without losing` and `without sacrificing`; hype adjectives (`groundbreaking`, `paramount`, `unprecedented`, `invaluable`, `profound`), falling across versions. Em dashes went from about human rate in Opus 5 to almost none in Opus 5.5, while the count of over-represented phrases fell only 4%. Claude's word distribution has been moving toward human text; its mannered phrasing score is still well above the human average.

Reported by users and collected in public lists (not measured the same way):

- `load-bearing` as a metaphor, in prose, code comments and commit messages. It drew a bug report against Claude Code in April 2026.
- Sincerity and precision markers: `genuinely`, `honestly`, `frankly`, `to be honest`, `the honest answer`, `straightforward`, `I want to be careful here`.
- `You're absolutely right.` at the start of a reply.
- Reflective verbs and placement metaphors: `sit with`, `lean into`, `unpack`, `surface`, `name` (for say), `where it actually lives`, `doing the work`, `doing the heavy lifting`, `earns its keep`, `carries weight`, `the shape of`, `holds`, `lands`.
- Verdict frames: `the whole game`, `the only thing that matters`, `what I keep coming back to`, `both can be true`.
- `quietly` and other hidden-drama adverbs.
- Closers that restate the thesis as a one-liner.

If you are Claude, these are your defaults. Check your draft for them before anything else: importance flags, contrast frames, `honest` words, placement metaphors, and tidy numbers you did not measure.

## 3. Gemini

From the 2026 count: `is not just a ... it is` (153 times the human rate), `ultimately this` (78), `furthermore the` (43), `absolutely essential` (32), `instead it is` (29), `profound` (25), `immense` (22), `remarkably` (19), `incredibly` (18), `is not just` (18), `additionally the` (9). Intensifiers overall at 13 times the human rate. Precision words rising (`exactly`, `precisely`, `specifically`). Contractions falling sharply across versions. Em dashes near zero.

Also reported: `serves as` for `is` (shared with GPT), leaked citation markers such as `[cite: 3, 12]`.

## 4. Grok, DeepSeek and others

- **Grok:** scientific-sounding words (`causal`, `empirical`, `correlate`), `underscore` still in heavy use in 2026, `Y rather than X` constructions, very long answers.
- **DeepSeek:** in fiction and role play, stage beats and sensory stock phrases (`A beat.`, `the scent of ozone`, `breath hitches`); curly quotes.
- **Llama (instruction-tuned):** `unease`, `palpable`, `pang`, `reminder`, `prioritize`, `grapple`.

A classifier trained on outputs of ChatGPT, Claude, Grok, Gemini and DeepSeek told them apart with 97% accuracy, mostly from word choice, and the differences survived rewriting and translation by another model. The models have recognizable idiolects.

## 5. Shared across models

- Importance vocabulary: `crucial`, `pivotal`, `vital`, `key`, `essential`, `significant`.
- Corporate verbs: `leverage`, `utilize`, `harness`, `streamline`, `empower`, `foster`, `enhance`, `facilitate`, `optimize`.
- Abstract place nouns: `landscape`, `realm`, `ecosystem`, `tapestry`, `journey`, `space`.
- Praise for complexity: `nuanced`, `multifaceted`, `intricate`, `rich`.
- Hype: `seamless`, `robust`, `comprehensive`, `cutting-edge`, `game-changing`, `transformative`.
- Filler transitions: `Moreover`, `Furthermore`, `Additionally`, `Notably`, `Importantly`.
- Evaluative adjectives in place of evidence: `dependable`, `practical`, `meaningful`, `deliberate`, `measured`, `steady`.

## 6. Fiction

Not this skill's subject, but useful to recognize: the same few character names (Elara, Kael, Voss, Thorne), `whispering` woods and winds, `a tapestry of`, `the air was thick with`, `a shiver ran down`, eyes that `sparkle` or `glint`, `barely above a whisper`, `something shifted`, the `scent of ozone`, hearts that `hammer`, and endings on quiet resolve. Words measured far above human rates in generated fiction: `camaraderie`, `palpable`, `solace`, `fleeting`, `amidst`, `unravel`, `cacophony`.

## 7. Grammar, not words

Measured for GPT-4o against human authors on the same prompts:

| Feature | Rate against human text |
|---|---|
| Present participle clauses (`..., highlighting the need`) | 5.3 times |
| `that` clauses as subject | 2.6 times |
| Nominalizations (`implementation` for `implement`) | 2.1 times |
| Phrasal coordination (`X and Y` pairs) | 1.9 times |
| Agentless passive | about half |

Instruction-tuned Llama models showed the same direction (participle clauses 2 to 5 times, nominalizations 1.5 to 2 times). Base models without chat tuning stayed close to human rates. The style comes from the tuning.

Other grammatical observations: fewer `is` and `are`; fewer plain superlatives (`the first`, `the only`); fewer qualifiers such as `very`, `perhaps`, `tends to` in encyclopedic text; more nouns relative to verbs.

## 8. What people do that models do not

From the comparison with 10,000 pre-2022 human articles, people used far more:

- Personal and conversational phrases: `we all know`, `you can't`, `did you know`, `pretty`, `sort of`, `he said`, `years ago`, `my favorite`, `last year`.
- Contractions and second person.
- Parenthetical asides.
- Exclamation marks: more than a hundred times as often as each current model.
- Shorter words (4.9 letters on average against 5.2 to 5.7).
- More varied sentence lengths.

Readers who use chatbots a lot are good at spotting generated articles; five of them together misjudged 1 of 300. They went by vocabulary first, then formulaic sentence and document structure (the vaguely optimistic ending in particular), then lack of originality, formality that does not fit, and missing concrete detail.

This is a description, not a recipe. Adding `pretty` and an exclamation mark to an empty text gives an empty text with `pretty` in it. The reason people write that way is that they are talking to someone about something that happened.

## 9. Using this with the linter

`lint.py` prints, for each watch word it finds, the model and era it is associated with, for example `delve x2 (GPT-4 era, 2023-24)` or `load-bearing x1 (Claude)`. That tells you where a draft's habits come from. It does not identify the author.

`stats.py` compares the frequency of watch words in a longer text with their frequency in human text collected up to 2021 and reports words used at eight times that rate or more.

The lists live in `assets/patterns/<language>.json`. To add a word, add it under `watch` with a tag; a trailing `*` matches any ending.
