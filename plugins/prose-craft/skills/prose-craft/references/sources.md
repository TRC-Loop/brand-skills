# Sources and calibration

Where the lists and numbers in this skill come from, how much weight each source can bear, and how the linter's thresholds were set. Retrieved December 2026. The field moves fast; check dates before quoting any of this as current.

## Contents

1. Field guides
2. Large counts
3. Studies
4. Watermarks and detection
5. Other languages
6. Community lists
7. Writing guidance
8. How the scripts were calibrated
9. Licenses of the data

## 1. Field guides

- **Wikipedia: Signs of AI writing** (WikiProject AI Cleanup), <https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing>, revision of 12 December 2026. The most thorough catalog, built from thousands of real cases, with dated examples. Source for the pattern taxonomy (significance, attribution, superficial analysis, copula avoidance, negative parallelism, rule of three), the vocabulary by era, the artifacts, the list of ineffective indicators, and the warning that fixing the signs without the underlying problem only makes detection harder. It is specific to encyclopedic writing and says so. Text under CC BY-SA 4.0.
- **Tropes** (ossama.is), <https://tropes.fyi>. A directory of about fifty named patterns across word choice, sentence structure, paragraph structure, tone, formatting and composition. Source for several names used here and for the composition-level patterns (announce-then-answer, tie-back, one-point dilution, fractal summaries).
- **The AI Tells Reference Sheet** (David S. Kemp, September 2026), <https://davidkemp.ai/blog/the-ai-tells-reference-sheet/>. Source for the judgment tests (density, precision, voice, cadence, literalness) and for the over-correction signs (punctuation scarcity).

## 2. Large counts

- **Graphite, "AI Tells"** (Druck, Paredes, Smith; September 2026, with an October follow-up on Opus 5.5), <https://graphite.io/research/ai-tells>. 10,000 human web articles from before ChatGPT against 10,000 articles from each of nine model versions on the same topics. A "tell" is a word, phrase or frame used at least twice as often as by the human authors. Source for the per-model frames and ratios, the em dash rates, word length, sentence variation, and the list of things people do more. Graphite is a marketing company and the corpus is web articles; the direction of the findings matches the academic work, the exact ratios are specific to that corpus.
- **Pangram, "9 signs of AI writing"**, <https://www.pangram.com/fr/signs-of-ai-writing> (French edition read). Rates per 10,000 words for nine signals (Markdown in plain text, stock phrases, em dashes, bullets, triads, the contrast frame, unusual Unicode, chatbot openers, emoji). Pangram sells a detector.
- **The Washington Post** analysis of 328,744 ChatGPT messages (November 2025), as reported by Decrypt. Source for the note on emoji, favorite words and the contrast pivot.

## 3. Studies

- **Reinhart et al., "Do LLMs write like humans? Variation in grammatical and rhetorical styles"**, PNAS 122(8), 2025, <https://arxiv.org/abs/2410.16107>. Parallel human and model continuations; Biber's feature set. Source for the grammar table (participle clauses, nominalizations, passives), the word ratios for GPT-4o and Llama, and the finding that instruction tuning drives the differences.
- **Kobak et al., "Delving into LLM-assisted writing in biomedical publications through excess vocabulary"**, Science Advances 11(27), 2025, <https://arxiv.org/abs/2406.07016>. 15 million PubMed abstracts. Source for the excess-word ratios and the 13.5% lower bound.
- **Juzek and Ward, "Why Does ChatGPT 'Delve' So Much?"**, ACL Findings 2025, <https://arxiv.org/abs/2412.11385>. On the origin of over-represented words; points to learning from human feedback.
- **Sun et al., "Idiosyncrasies in Large Language Models"**, ICML 2025, <https://arxiv.org/abs/2502.12150>. Source for the 97% five-way model classification and the persistence of style through rewriting.
- **Russell, Karpinska, Iyyer, "People who frequently use ChatGPT for writing tasks are accurate and robust detectors of AI-generated text"**, ACL 2025, <https://arxiv.org/abs/2501.15654>. Source for expert human detection (1 error in 300 by majority vote) and the clues experts use.
- **Liang et al., "GPT detectors are biased against non-native English writers"**, Patterns 2023, <https://arxiv.org/abs/2304.02819>. Source for the 61% false-positive rate on TOEFL essays.
- Further work cited by the Wikipedia guide and used here by reference only: Geng and Trotta on the decline of `is` and `are`; Yakura et al. on model vocabulary entering spoken language.

## 4. Watermarks and detection

- **Rumi Technologies** (April 2025), reported among others by t3n, <https://t3n.de/news/openai-zeichen-chatgpt-texte-1683993/>. Source for the narrow no-break space in o3 and o4-mini output. OpenAI's statement that it was a training quirk is reported second-hand.
- **OpenAI developer forum** thread on U+202F in GPT-5 output, <https://community.openai.com/t/gpt-5-non-reasoning-outputs-u-202f-narrow-no-break-space-instead-of-normal-spaces-breaks-text-rendering-on-macos-apps/1362321>. One user report.
- **Dathathri et al., "Scalable watermarking for identifying large language model outputs"** (SynthID Text), Nature 634, 2024; Google's documentation at <https://ai.google.dev/responsible/docs/safeguards/synthid>. Source for how statistical watermarking works and its stated limits.
- **"Robustness Assessment and Enhancement of Text Watermarking for Google's SynthID"**, preprint 2025, <https://arxiv.org/abs/2508.20228>. Source for the weakening under paraphrase and back-translation.

## 5. Other languages

- German: t3n, "KI-Texte erkennen" (two articles, 2025 and 2026), <https://t3n.de/news/ki-texte-erkennen-5-merkmale-chatgpt-1745388/>; the second reports the Graphite study in German.
- French: Journal du Net and Blog du Modérateur on ChatGPT's favorite expressions, <https://www.blogdumoderateur.com/chatgpt-mots-utilises-chatbot/>.
- Spanish: Genbeta, "Estas palabras y frases ...", <https://www.genbeta.com/inteligencia-artificial/estas-palabras-frases-tus-textos-dejan-claro-has-usado-chatgpt>, and its list of eleven signals.
- Italian: Punto Informatico, <https://www.punto-informatico.it/5-indizi-capire-testo-scritto-ai/>, and similar guides.
- Portuguese and Dutch: no dedicated source was used. The lists are translations.

These are journalism and trade guides, mostly without counts. The non-English lists rest on them plus translation of the English lists, which is why their confidence is marked lower.

## 6. Community lists

- **Claudisms**, <https://claudisms.ai/claudisms.md>, and **promptplay's list by model**, <https://promptplay.io/guides/ai-slop-words-list-by-model>. User-collected phrases per model. Source for the unmeasured Claude habits (`load-bearing`, the `honest` family, placement metaphors). Useful and unverified; several entries are general model habits, not Claude's alone.
- Existing skills in the same area, read for comparison: `blader/humanizer` and its forks, which turn the Wikipedia guide into a rewrite checklist.

## 7. Writing guidance

The positive advice in `principles.md` is old and not specific to models: Orwell's "Politics and the English Language" (the concrete over the abstract, the short word, cut what can be cut), Strunk and White, Gowers' "Plain Words", the plain-language guidelines of the US and EU administrations, Wolf Schneider for German, and the documentation style guides of Google and Microsoft. Nothing in it is new; generated text made its absence easier to see.

## 8. How the scripts were calibrated

**Human reference texts.** The Pro Git book (second edition) in English, German, French, Spanish, Italian, Brazilian Portuguese and Dutch, 13 chapters each, about 95,000 words per language; and 136 posts from the Rust blog dated 2014 to 2021, about 150,000 words. All written before chat models were in use. All technical prose, which is a limit: no marketing copy, no essays, no mail.

**Linter.** Every check was run on these texts. Phrases that human authors used routinely were removed or moved to the `filler` notes (for example the "important to note" family, "in other words", "let's take a look", "in recent years"); single watch words that are ordinary in technical writing were removed (`ecosystem`, `ensure`, and in other languages the everyday words for "allow", "challenge", "essential"). Structural checks were tightened until they stopped firing on name lists, code fragments and FAQ sections. After calibration the English reference texts produce 0.32 warnings per 1,000 words, nearly all of them real clichés written by people (`without further ado`, `tip of the iceberg`, `hassle-free`), and four `placeholder` errors where the authors used bracketed placeholders on purpose. The other languages: German 0.12, Spanish 0.11, Portuguese 0.12, Dutch 0.08, French 0.03, Italian 0.02 per 1,000 words. The low French and Italian figures mostly mean that their lists are shorter after pruning.

`hidden.py` on the same 227 files reported invisible characters in 14: stray byte order marks, one zero-width space, one form feed, and a deliberate Greek-in-Latin test string. All real, none a false alarm.

Thresholds for density checks (vocabulary clusters, contrast frames, triads, intensifiers, connective openers) sit above the highest rates seen in the reference texts.

**Rhythm ranges** in `assets/baseline.json` are the 3rd percentile of sentence-length variation and of neighbor-to-neighbor jump per language, and the 97th percentile of mean word length plus a margin. With 13 documents per language outside English these are rough.

**Word-frequency baseline.** Per-million frequencies of the inflected forms of the watch words, from the `wordfreq` project, whose data ends in 2021. `stats.py` reports a word when its rate in a text of 400 words or more is at least eight times that baseline.

**Detection side.** The checks were run on deliberately generic drafts in English and German and on the examples quoted in the Wikipedia guide. They were not validated on a large corpus of current model output, and no precision or recall figure is claimed.

## 9. Licenses of the data

- `assets/baseline.json`, frequency part: derived from wordfreq by Robyn Speer; the underlying data is CC BY-SA 4.0. Keep this note with the file.
- The pattern catalog draws on the Wikipedia guide (CC BY-SA 4.0) for its taxonomy and word lists; the descriptions here are rewritten.
- Everything else in the skill is under the skill's own license.
