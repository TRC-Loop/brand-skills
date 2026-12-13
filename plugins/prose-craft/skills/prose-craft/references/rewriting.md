# Reviewing and rewriting existing text

Three depths. Ask which one the user wants before touching the text; they are different jobs with different risks.

| Depth | You change | You keep | Use when |
|---|---|---|---|
| Review only | nothing | everything | the user wants to learn or decide; the text is someone else's |
| Light edit | sentences that carry a pattern | structure, order, claims, wording where possible | the text is basically sound; the author's voice matters |
| Full rewrite | structure, length, wording | the facts and the intent | the text is padded or built on a template |

Flagged phrases are in code style so the linter skips this file.

## Contents

1. Before any of them
2. Review only
3. Light edit
4. Full rewrite
5. Rules for all three
6. Worked example, light edit
7. Worked example, full rewrite
8. Worked example, German

## 1. Before any of them

```bash
python3 scripts/hidden.py text.md
python3 scripts/lint.py text.md --type blog
python3 scripts/stats.py text.md
```

Read the whole text once before reading the reports. Note in a line each: what is it trying to say, to whom, and which facts does it contain. That list of facts is what survives every depth.

If the fact list is nearly empty, say so before editing. A text with nothing in it cannot be edited into something. The user has to supply content, or the honest result is two sentences.

## 2. Review only

Deliver findings, not a new text.

1. **Errors first:** chat leftovers, placeholders, hidden characters, broken or invented references.
2. **Then by weight:** the patterns that cost the most trust (inflated significance, contrast frames, empty openings and endings), then vocabulary clusters, then rhythm, then formatting.
3. **For each kind:** what it is, where (line numbers, up to three places), why it reads badly, and one rewritten example from their own text.
4. **What is missing:** the facts a reader would want that the text does not give.
5. **What is good:** specific sentences that work, so they are not edited away later.

Do not give a score or a verdict on whether a machine wrote it. If asked directly, say what the leftovers show (if there are any) and that style alone proves nothing.

## 3. Light edit

Go finding by finding.

1. Fix errors.
2. For each warning, decide: cut, or restate plainly. Change the smallest unit that removes the problem, usually one sentence.
3. Keep the author's words elsewhere, also where you would have chosen differently.
4. Where a sentence makes a claim that needs a fact you do not have, do not make the fact up and do not silently delete the claim. Mark it: `[which customers?]`.
5. Leave structure, headings and order alone unless a heading is itself a finding.
6. Re-run the checks. Compare word counts: a light edit of padded text usually ends 10 to 30% shorter.

Report: the changes by kind, the markers you left, the warnings you kept and why.

## 4. Full rewrite

1. Extract the facts and the intent (section 1).
2. Ask for what is missing, or carry markers.
3. Decide the form from the content: how long does this need to be, does it need sections at all, what comes first.
4. Write new, from the fact list, following `principles.md`. Do not edit the old sentences into shape; their rhythm will survive.
5. Match the voice profile if there is one.
6. Check, fix, check.
7. Compare with the original: is every fact still there? Did any claim get stronger than the source supports?

Report: what you cut and why, the length before and after, the markers.

## 5. Rules for all three

- **Meaning is not yours to change.** Do not strengthen, weaken or add claims. If a claim looks false, say so separately.
- **No new facts.** Nothing goes in that the user did not supply or that you did not verify.
- **Quotes stay as they are.** Do not edit quoted speech or quoted text.
- **Technical terms, names, numbers, code and commands stay exact.**
- **Do not flatten a human author.** Their odd phrase, their long sentence, their joke stay unless the user asks for a house style. Check their own samples before calling something a pattern.
- **Substitution is not a fix** (see `SKILL.md` step 6).
- **Show your work when asked:** a short list of changes beats a claim that the text is "improved".

## 6. Worked example, light edit

Original:

<!-- prose-lint: off -->
> Our new sync engine plays a crucial role in keeping your data safe. It's not just faster, it's smarter, leveraging a robust conflict-resolution algorithm to seamlessly merge changes. Additionally, it reduces bandwidth usage, ensuring a smooth experience even on slow connections.
<!-- prose-lint: on -->

Findings: inflated significance, contrast frame, vocabulary cluster (`crucial`, `leveraging`, `robust`, `seamlessly`), connective opener, `-ing` tail. Facts present: there is a new sync engine; it is faster; it merges conflicting changes; it uses less bandwidth. Facts missing: how much faster, how conflicts are resolved, how much less bandwidth.

Light edit:

> The new sync engine is faster [by how much?] and merges conflicting changes automatically [how: last write wins, or per field?]. It also uses less bandwidth [figure?], which helps on slow connections.

With the facts supplied:

> The new sync engine is about three times faster on large folders. When two devices change the same note, it merges the changes per paragraph instead of keeping only the newer version. It sends only the changed parts of a file, which cut our test transfers from 12 MB to 1.5 MB.

The second version is longer than the first edit and better, because it has something in it.

## 7. Worked example, full rewrite

Original (a README introduction):

<!-- prose-lint: off -->
> # 🚀 FastCache: Supercharge Your Application
>
> In today's fast-paced digital landscape, performance is more important than ever. FastCache is a powerful, flexible, and easy-to-use caching library that takes your application to the next level.
>
> ## ✨ Key Features
>
> - **Blazing Fast:** Optimized for maximum performance.
> - **Highly Flexible:** Seamlessly integrates with any stack.
> - **Robust:** Built with reliability in mind.
>
> Whether you're building a small side project or a large-scale enterprise system, FastCache has you covered!
<!-- prose-lint: on -->

Facts present: the name; it is a caching library. Everything else is claim. Ask: what does it cache, in which language, with which backends, how fast measured how, what does it not do.

Rewrite, with the answers:

> # FastCache
>
> An in-process cache for Go with optional Redis as a second level. Entries expire by time or when you delete a tag they carry.
>
> ```go
> c := fastcache.New(fastcache.Options{MaxEntries: 10000})
> c.Set("user:42", u, fastcache.TTL(time.Minute), fastcache.Tags("users"))
> ```
>
> On a 2023 laptop a read takes about 80 ns and a write about 200 ns (benchmarks in `bench/`).
>
> It does not persist to disk and does not replicate between processes without Redis.

No emoji, no feature list, half the length, and a reader knows whether to keep reading.

## 8. Worked example, German

Original:

<!-- prose-lint: off -->
> In der heutigen digitalen Welt spielt Datensicherheit eine entscheidende Rolle. Unsere Lösung ist nicht nur sicher, sondern auch benutzerfreundlich. Egal, ob Sie ein kleines Unternehmen oder ein Konzern sind – wir bieten maßgeschneiderte Lösungen, die Ihre Daten nahtlos schützen. Das Ergebnis? Mehr Sicherheit. Weniger Sorgen.
<!-- prose-lint: on -->

Facts present: almost none. A product protects data.

Rewrite, with facts supplied:

> Wir verschlüsseln Ihre Backups auf Ihrem Rechner, bevor sie ihn verlassen; den Schlüssel haben nur Sie. Die Einrichtung dauert etwa zehn Minuten und braucht keine Admin-Rechte. Die Server stehen in Frankfurt. Für Teams bis zehn Personen kostet das 9 € im Monat.

Sie throughout, no contrast frame, no question-and-answer, four facts in four sentences.
