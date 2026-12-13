# Pattern catalog

Every pattern here is common in human writing too. One instance means nothing. What marks a text is several patterns together, or one pattern repeated. Each entry gives the tell, why models do it, and the fix. The code in brackets is what `lint.py` reports.

Flagged examples are in code style so the linter does not flag this file.

## Contents

1. Content
2. Sentence structures
3. Words
4. Rhythm
5. Openings, transitions, endings
6. Formatting
7. Chat leftovers and artifacts
8. What is not a sign

## 1. Content

### Inflated significance [inflated-significance]

A plain fact gets a statement about its importance, legacy or place in a wider trend: `stands as a testament to`, `plays a crucial role`, `marks a turning point`, `reflects broader trends`, `in the evolving landscape of`. It happens for the dullest subjects, a village's population figure included.

Why: important-sounding language is the statistical neighbor of any encyclopedic or promotional topic.

Fix: delete the claim and look at what is left. If the fact is important, add the evidence (what changed because of it, with a figure or a name). If you cannot, the claim was not true enough to keep.

### Significance tacked on with -ing [ing-tail]

A fact, a comma, then a present participle that comments on it: `..., highlighting the value of proximity`, `..., underscoring its importance`, `..., reflecting the community's commitment`. One study measured this construction at two to five times the human rate, the largest grammatical difference it found.

Fix: end the sentence at the comma. If the comment says something real, give it its own sentence with a subject who thinks so: `The council cited this in its 2019 budget.`

A milder habit [ing-tail-habit]: many sentences ending in `, ensuring ...`, `, enabling ...`, `, making it ...`. Each is fine; the repetition is the tell. Start a new sentence or use `so`.

### Vague attribution [vague-source]

`Experts say`, `studies show`, `critics argue`, `is widely regarded as`, `observers note`. Often one source is presented as many.

Fix: name the expert, cite the study, or own the statement as your judgment.

### Importance flags [importance-flag]

The text tells the reader that something matters: `this matters`, `matters because`, `why X matters`, `it's crucial to understand`. In a 2026 count across 90,000 generated articles, `this matters` was the single most over-represented phrase for one current model, at more than a hundred times the human rate.

Fix: state the consequence. Not `caching matters because performance is important` but `without the cache the page takes 4 seconds`.

Softer versions [filler]: `it's worth noting`, `it's important to note`, `notably`, `interestingly`. People write these all the time. They are still filler; the sentence nearly always works without them.

### Challenges and outlook formula [stock-closer, template-heading]

A closing section that lists challenges and then dismisses them: `Despite these challenges, X continues to thrive`, followed by `the future looks bright`. Often under the heading `Challenges and Future Prospects`.

Fix: if there are real problems, describe them where they belong, with their status. Cut the consolation.

### No tradeoffs [no-tradeoff]

`without sacrificing`, `without compromising`: everything is gained and nothing is paid.

Fix: say what the choice costs. If it costs nothing, say why that is believable.

### Synonym cycling

One thing called by a different name each time to avoid repetition. Caused by repetition penalties in older models; less common now.

Fix: pick the name and repeat it.

## 2. Sentence structures

### Not X, but Y [not-x-but-y]

The family of corrective frames:

- `It's not just a tool, it's a platform.`
- `This isn't about speed. It's about trust.`
- `Not only does it cache pages, but it also ...`
- `It is more than just a metric, it is a promise.`
- `Rather than simply storing data, it ...`
- `Less like a database and more like a notebook.`
- `Not a bug. Not a feature. A decision.`

The text corrects a view nobody stated, to make an ordinary point sound like a discovery. The tropes.fyi directory calls it the single most commonly identified tell. It also adapts: as one form became notorious, models moved to the next (`rather than`, `not simply`, `is more than a`). A 2026 count found some of these frames at over a hundred times the human rate in current models.

Fix: state Y. `It caches pages and API responses.` Keep a contrast only where the reader really holds view X, and then say who holds it.

Do not repair one form with another. `Not just X but Y` rewritten as `Y rather than X` is the same move.

### Question then answer [question-then-answer]

`The result? Faster pages.` `The catch? It costs more.` `Why? Because ...`

Fix: `Pages load faster.` `It costs more.`

### One-word sentences and fragment chains [staccato, punchy-fragments, negation-run]

`Every. Single. Time.` `Faster pages. Happier users. Better business.` `No fluff. No filler. Just results.`

Periods used as drum beats. It imitates advertising copy and reads as shouting.

Fix: write the sentence. `Every request is cached.` One short sentence after long ones has force; a row of them has none.

### Rule of three [rule-of-three]

Adjectives, nouns or clauses in threes, again and again: `fast, reliable, and scalable`; `for developers, designers, and teams`. Used to make a thin analysis look complete.

Fix: list what there is. If you can only defend two, write two. If the third was `and more`, delete it.

### Copula avoidance [copula-dodge]

`serves as`, `stands as`, `functions as`, `boasts`, `features` in place of `is` and `has`. Measured as a drop of more than ten percent in `is` and `are` in academic text after 2023.

Fix: `is`, `has`.

### Hedge stacks [hedge-stack]

`may potentially`, `could possibly`, `might perhaps`.

Fix: one hedge, and say what the doubt is.

### Signposting [signpost]

Announcing instead of saying: `Let's dive in`, `Here's the thing`, `Here's what you need to know`, `Let's break it down`, `Think of it as`, `Imagine a world where`, `You might be wondering`.

Fix: delete the announcement. The next sentence is usually the real start.

### Same opener [same-opener]

Three or more sentences in a row starting with the same word. As a deliberate figure it can work once. As a default it is a list pretending to be a paragraph.

## 3. Words

### Clusters of overused vocabulary [ai-vocabulary, watch-words]

Words that models use far more than people did before 2022: `delve`, `tapestry`, `testament`, `crucial`, `pivotal`, `robust`, `seamless`, `leverage`, `landscape`, `foster`, `underscore`, `showcase` and a few hundred more. The lists differ by model and change with every version; see `vocabulary-by-model.md`.

The linter reports a cluster (three or more different ones at a noticeable rate), not single words, because each is an ordinary word.

Fix: for each, ask what it stands for. `A robust solution` is what? One that survived a failed disk, or one that handles 10,000 requests a second? Say that. If nothing stands behind the word, delete the phrase.

### Hype and advertising formulas [hype]

`take X to the next level`, `unlock the power of`, `seamless experience`, `game-changer`, `whether you're a beginner or a pro`, `look no further`.

Fix: what does it do, for whom, how much better, compared with what.

### Mannered figures [mannered-phrase]

Stock metaphors and catchphrases: `a tapestry of`, `navigate the complexities`, `a double-edged sword`, `doing the heavy lifting`, `sit with that`, `lean into`, `both can be true`, `where the complexity actually lives`.

Fix: the literal statement.

### Intensifiers and sincerity markers [intensifiers]

`truly`, `really`, `incredibly`, `absolutely`, `deeply`, and the sincerity set `honestly`, `genuinely`, `frankly`. One or two are speech. A high rate is padding.

Fix: cut. If the sentence is now too weak, it needed a fact.

## 4. Rhythm

Measured by `stats.py`.

- **Even sentence length.** Most sentences within a few words of each other. Human reference texts in all seven languages had a sentence-length variation above 0.43; much lower is a drone.
- **Uniform paragraphs.** Each three or four sentences, each ending on a wrap-up.
- **Medium everything.** No sentence under six words and none over thirty.
- **Longer words.** Generated articles averaged 5.2 to 5.7 letters per word against 4.9 for human ones in one large comparison: more abstract nouns, fewer small words.
- **One-line paragraphs** [one-line-paragraphs] in the style of social media posts, each sentence on its own line.

Fix by content, not by formula. Do not alternate short and long on a schedule. Put the conditions in one sentence and the result in the next and the lengths will differ on their own.

## 5. Openings, transitions, endings

- **Stock openers** [stock-opener]: `In today's fast-paced world`, `In the ever-evolving landscape of`, `Have you ever wondered`. Start with the subject.
- **Connective openers** [connective-openers]: `Additionally,` `Moreover,` `Furthermore,` on many sentences. Drop them; reorder if the logic then fails.
- **Stock closers** [stock-closer]: `In conclusion`, `In summary`, `Ultimately`, `Looking ahead`, `The possibilities are endless`. End on the last point.
- **Service sign-offs** [service-phrase]: `I hope this helps`, `Feel free to reach out`, `Let me know if you have any questions`. Normal in an email or a reply. In a document, a leftover.

## 6. Formatting

- **Italic accent word in a heading** [italic-accent-heading]: a plain heading with one word in italics, often a serif italic inside a sans heading: `Build *faster* websites`. A signature of generated landing pages. Set the whole heading in one style. If one word carries the point, the wording should show it.
- **Title case headings** [title-case-headings]: `Understanding The Impact Of Caching`. Legitimate house style in some English publications; wrong in German, French, Spanish, Italian, Portuguese and Dutch, where it is an import.
- **Template headings** [template-heading]: `Conclusion`, `Key Takeaways`, `Final Thoughts`, `Challenges and Future Prospects`, `Why X Matters`.
- **Counted headings** [counted-heading]: `5 Reasons Why`, `Three Things to Know`.
- **Bold-label bullets** [bold-bullets]: every list item starts with a bold term and a colon.
- **Bold scattered through prose** [bold-heavy].
- **Emoji on headings and bullets** [emoji-decor]. Check marks, rockets, numbered keycaps.
- **Dash rate** [dash-rate, dash]: many sentence dashes. See `principles.md` section 7.
- **Markdown where it will not render**: asterisks and pound signs in an email, a text field, a commit message. `hidden.py` reports this for plain-text files.
- **Headings on short texts.** A 200-word answer does not need three sections.

## 7. Chat leftovers and artifacts

These are the only findings that settle anything about origin, and only that a chatbot's output was pasted somewhere.

- **Assistant talk** [chat-leftover]: `Certainly! Here is`, `Here's a revised version`, `Would you like me to`, `You're absolutely right`, `As an AI language model`, `as of my last knowledge update`.
- **Placeholders** [placeholder]: `[Your Name]`, `[insert link]`, `2025-XX-XX`, `INSERT_URL_HERE`.
- **Citation debris** (`hidden.py`): `:contentReference[oaicite:0]`, `turn0search0`, bracketed source markers with a dagger.
- **Tracking parameters** (`hidden.py`): `utm_source=chatgpt.com`, `utm_source=openai`, `utm_source=copilot.com`, `referrer=grok.com` on links.
- **Invented references**: citations that do not resolve, DOIs that lead to a different paper, books without page numbers. No script here checks this. Open every link and look up every reference before delivering.

## 8. What is not a sign

Do not "fix" these, and do not accuse anyone on their basis.

- **Correct grammar and spelling.** Careful writers and editors exist.
- **Formal or academic vocabulary** in general. Only specific words are over-represented.
- **A single transition word, a single dash, a single list of three.**
- **Mixed registers**, casual and technical together. Typical of people.
- **Non-native phrasing.** Detectors and readers flag fluent second-language writers at high rates; a formulaic sentence can be a learned phrase.
- **Curly quotes.** Word processors and phones produce them.
- **Anything written before November 2022.**
- **A person's lifelong habits.** Some people have always loved dashes, triads or the word `crucial`. If their old writing shows it, it is theirs.
