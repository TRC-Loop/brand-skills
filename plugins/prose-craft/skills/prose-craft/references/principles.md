# Principles: why machine text reads as it does, and how to write the opposite

## Contents

1. Where the machine sound comes from
2. Content before style
3. Sentences
4. Words
5. Paragraphs and structure
6. Openings and endings
7. Formatting
8. Tone
9. Overcorrection
10. A short test

## 1. Where the machine sound comes from

Three mechanisms explain almost every pattern in `patterns.md`.

**Averaging.** A model continues text with what is likely. The likely description of a person is that they are respected and influential; the likely description of a tool is that it is powerful and flexible. Unusual facts are unlikely by definition, so they get replaced by general praise. Wikipedia's editors describe the result as a portrait that gets louder about how important its subject is while the face blurs. The subject becomes less specific and more exaggerated at once.

**Tuning for approval.** After pretraining, chat models are tuned on human ratings. Raters reward text that sounds helpful, balanced, complete and polite. So the output hedges, summarizes, reassures, offers more help, weighs both sides, and ends on an upbeat note. Researchers who compared base models with their instruction-tuned versions found that the tuning, not the training data, produces the largest stylistic differences from human writing.

**No stake in the subject.** A person writes because something happened to them or because they want something. That leaves traces: a preference, a complaint, a detail nobody would invent, an order of points that follows what mattered. A model has no reason to pick one point over another, so it gives three of equal weight and tells you all are important.

The patterns are symptoms. If you only remove them, a new set grows in their place: the labs trained the em dash out of their models and the models started defining everything by contrast instead. Work on the mechanisms.

## 2. Content before style

Before writing, answer in one or two plain sentences: what do I want the reader to know or do, and what do I know that supports it? If the answer is thin, no style will save the text. Get more facts or write less.

- **Prefer the specific.** `The import took 40 minutes for 2 GB` over `imports could be slow`. `Lena fixed it on Tuesday` over `the issue was addressed`.
- **Prefer the unusual fact.** The thing only this subject has is worth more than ten things every subject has.
- **Name sources.** A person, a document, a measurement. If there is none, say it is your judgment or leave it out.
- **Include what went wrong, what it costs and what is unknown.** Text in which everything works and nothing has a price reads as advertising or as generated.
- **Commit.** If you were asked which option is better, say which. Laying out both sides and stopping is not an answer.
- **Leave gaps visible.** `[missing: who approved this]` is better than a sentence that glides over the hole.

## 3. Sentences

- **Say what it is.** Positive statements, with the verb `is` or `has` when that is what you mean. `The gallery is the association's exhibition space`, not that it `serves as` one.
- **One job per sentence.** A fact, or a judgment, or a step. Not a fact with a judgment tacked on after a comma.
- **Subject, verb, object, mostly.** Put the actor first and the action in the verb. `The team decided`, not `a decision was reached`, unless the actor is unknown or irrelevant.
- **Verbs over nouns.** `We tested` beats `we conducted testing`. Models nominalize about twice as often as people do.
- **Length follows content.** A list of conditions needs a long sentence. A result needs a short one. If all your sentences are 15 to 20 words, you are filling a mold.
- **No drama by punctuation.** No one-word sentences in a row, no question you answer yourself, no colon before a reveal that is not one.
- **Contrast only against a real position.** `Not a bug but a design decision` is fine when someone filed it as a bug. As a reflex it invents a wrong opinion in order to correct it.
- **Lists as long as the content.** Two things, four things, one thing. Three is not special.

## 4. Words

- **The plain word.** `use`, `help`, `show`, `important`, `about`. Reach for a rarer word only when it is more exact.
- **Repeat the right word.** If it is a cache, call it the cache every time. Rotating through `the cache`, `the storage layer`, `this mechanism` makes the reader wonder whether these are three things.
- **Cut intensifiers and sincerity markers.** `very`, `really`, `truly`, `incredibly`, `honestly`, `genuinely`. If the sentence needs help, give it a fact.
- **Cut hedges you do not mean.** One `probably` where there is real doubt. Not `may potentially`.
- **No vocabulary of importance.** `crucial`, `pivotal`, `key`, `vital`, `essential`: say what depends on it.
- **No figures of speech as decoration.** A `tapestry`, a `landscape`, a `journey`, something `load-bearing`. Use a metaphor when it explains; drop it when it dresses.
- **Use words the reader uses.** Their name for the thing, their unit, their language's idiom.

`vocabulary-by-model.md` has the lists. Do not memorize them as banned words. Each one is fine where it is the exact word (`robust` for a statistic, `landscape` for land). What marks a text is several of them close together, doing no work.

## 5. Paragraphs and structure

- **One point per paragraph**, made in the first sentence, supported in the rest.
- **Order by what the reader needs first:** conclusion, then reasons, then detail. Not the order in which you found things out.
- **Different paragraphs, different shapes.** Statement, evidence, upbeat wrap-up, three times in a row, is a template.
- **Do not close each paragraph with a moral.** The last sentence should be the last piece of content.
- **Structure that mirrors the content.** A text about one thing does not need five sections. A comparison of four options along three criteria wants a table.
- **Transitions by order.** If sentence two follows from sentence one, the reader sees it. `Additionally`, `Moreover`, `Furthermore` at the start of every other sentence is glue over missing logic.

## 6. Openings and endings

**Open with the content.** The first sentence should be something the reader did not know. Delete any first sentence that would fit a thousand other texts: the times we live in, how fast things change, how important the topic is, what this text will cover.

**End when you are done.** The last sentence is the last point. Do not summarize a text short enough to remember, do not predict a bright future, do not list challenges only to wave them away, do not offer further help in a document.

A useful mechanical habit: after drafting, delete the first and the last paragraph and see whether anything is lost.

## 7. Formatting

Formatting is a claim about structure. Use it when the claim is true.

- **Headings** when a reader will navigate. Sentence case, plain wording, one style throughout. A heading is a label, not a slogan, and never has one word in italics for effect.
- **Numbered lists** for steps in order. **Bullets** for parallel items a reader will scan. A paragraph of reasoning chopped into bullets loses the reasoning.
- **Bold label plus colon on every bullet** is the default chatbot layout. In reference docs it can be a legitimate definition list. In an article, an email or a reply, write sentences.
- **Bold** for the one warning or term a skimmer must catch. Not for emphasis sprinkled through prose.
- **Tables** for comparisons across the same attributes.
- **Emoji, arrows, check marks** as bullets or in headings: decoration. Leave them out unless the medium is a chat where the person uses them too.
- **Dashes.** A sentence dash is a normal mark. Used in every paragraph it became the best-known tell, and many readers now distrust it on sight; the newest models avoid it almost completely. Use commas, colons and parentheses for most jobs, a dash where it is the right tool, and none if the user says none.

## 8. Tone

- **Write to one reader** who is intelligent and busy. Not to an audience, not to a search engine.
- **Level, not enthusiastic.** State the good news plainly. Exclamation marks and praise for the reader's question are noise.
- **Do not explain what the reader knows.** Match their level; define a term only if they need it.
- **First person where there is a person.** `I tested this on 14.2` is information. `We` should mean people who exist.
- **Opinions are allowed** when they are yours or the user's and marked as such. A text with no view on anything is a brochure.
- **Humor and informality** only where they come naturally to the writer. Bolted-on jokes read worse than none.

## 9. Overcorrection

Avoiding the patterns mechanically produces a different recognizable text.

- **Punctuation starvation.** Only commas and periods, because dashes, semicolons and colons felt risky. Flat and odd.
- **Short-sentence monotony.** Every sentence under twelve words to avoid sounding ornate.
- **Synonym substitution.** The flagged word replaced by its neighbor; the neighbor is next year's flagged word.
- **Fake humanity.** Planted typos, forced slang, invented anecdotes, a casual `honestly` or `look`. Dishonest, and readers smell it.
- **Stripped voice.** A human writer's own habits removed because they resemble a pattern. If the user's samples show they love parentheses or start sentences with `And`, keep that.
- **Losing content.** Cutting a sentence that held a fact because it also held a flagged word. Keep the fact; rewrite the sentence.

## 10. A short test

Read the finished text and ask:

1. Could the first sentence open a different text? Then it is not an opening.
2. Is there a number, name, date or example in every paragraph that has room for one?
3. Does any sentence tell me something is important instead of showing me why?
4. Could I delete the last paragraph without loss?
5. Would the person whose name is on it say it this way out loud?
