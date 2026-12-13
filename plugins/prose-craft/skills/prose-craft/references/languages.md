# Other languages

The mechanisms are the same in every language: averaged content, approval-tuned tone, no stake. The structures carry over almost one to one. The words differ, and each language has tells of its own, most of them English habits carried into a language where they do not belong.

`lint.py` detects the language and loads `assets/patterns/<code>.json`. Coverage differs:

| Language | Code | Pattern list | Basis |
|---|---|---|---|
| English | en | high | field guides, large counts, studies |
| German | de | high | German press and trade reports, checked on human German text |
| French | fr | medium | French press reports and translated patterns |
| Spanish | es | medium | Spanish press reports and translated patterns |
| Italian | it | medium | Italian press reports and translated patterns |
| Portuguese | pt | low | translated, lightly checked |
| Dutch | nl | low | translated, lightly checked |

"Low" means the list is a translation of the English and neighboring lists, tested for false alarms on one human book and not validated against generated text. Treat its findings as hints. For any other language the structural rules in `patterns.md` still apply; run the linter with the closest listed language only for the formatting checks, or not at all.

Flagged phrases are in code style so the linter skips this file.

## Contents

1. What carries over everywhere
2. Translationese
3. German
4. French
5. Spanish
6. Italian
7. Portuguese
8. Dutch
9. Writing in a language you were not asked in

## 1. What carries over everywhere

- **The contrast frame.** German `nicht nur ..., sondern auch`, French `non seulement ... mais aussi`, Spanish `no solo ... sino también`, Italian `non solo ... ma anche`, Portuguese `não só ... mas também`, Dutch `niet alleen ... maar ook`. And the `it is not X, it is Y` form in each.
- **The role phrase.** `spielt eine entscheidende Rolle`, `joue un rôle crucial`, `desempeña un papel fundamental`, `svolge un ruolo cruciale`, `desempenha um papel fundamental`, `speelt een cruciale rol`.
- **The opener about our times.** `In der heutigen schnelllebigen Welt`, `Dans un monde en constante évolution`, `En el mundo actual`, `Nel mondo di oggi`, `No mundo atual`, `In de wereld van vandaag`.
- **The note about importance.** `Es ist wichtig zu beachten`, `Il est important de noter`, `Es importante destacar`, `È importante notare`, `É importante notar`, `Het is belangrijk om op te merken`. Human writers use these too; the linter reports them as filler notes, not warnings.
- **The summary formula.** `Zusammenfassend lässt sich sagen`, `En conclusion`, `En conclusión`, `In conclusione`, `Em conclusão`, `Concluderend`.
- **The dive.** `Tauchen wir ein`, `Plongeons dans`, `Sumerjámonos`, `Immergiamoci`, `Vamos mergulhar`, `Laten we erin duiken`.
- **Fragments, question-then-answer, triads, bold-label bullets, emoji headings, italic accent words.** Identical.

## 2. Translationese

Models think in patterns learned mostly from English. In other languages that shows as:

- **Title Case In Headings.** Standard in none of the six other languages. German capitalizes nouns only; the Romance languages and Dutch capitalize the first word and proper names.
- **English punctuation.** The closed em dash, English quotation marks, the serial comma before `und`, `et`, `y`.
- **Calques.** Idioms translated word for word: German `am Ende des Tages`, `das macht Sinn`, `nicht wirklich`, `Lass uns eintauchen`; French `à la fin de la journée`, `faire sens`; Spanish `al final del día`, `tiene sentido` used for every agreement.
- **English word order and rhythm.** Short subject-verb-object sentences in German where a native writer would use a subordinate clause; too few particles (`ja`, `doch`, `eben`, `halt`) in informal German.
- **Dates and numbers.** `in 2024` in German (correct: `2024` or `im Jahr 2024`), a decimal point where the language uses a comma, a comma as thousands separator.
- **English terms left untranslated** where the language has an everyday word, or over-translated where everyone uses the English one. Use what practitioners in that language say.

## 3. German

**Address.** Decide du or Sie before writing and keep it. Models switch within one text; the linter reports it as `du-sie-mix`. Technical documentation and developer tools mostly use du or an impersonal form; business correspondence uses Sie unless the user says otherwise. Capitalized `Du` is letter style; lowercase is the norm on the web.

**Typography.**

- Quotation marks: `„so“` with low opening and high closing mark, or `»so«`. Not English `“so”`.
- The sentence dash is the en dash with spaces: `so – oder so`. The em dash is not used; the linter notes it as `english-dash`.
- No title case. Headings follow sentence capitalization.
- Decimal comma, period or thin space for thousands: `1.234,5`.
- Non-breaking space in `z. B.`, `d. h.`, before units and `%`.
- Compound nouns are written together or with a hyphen, never as two words: `Cache-Strategie` or `Cachestrategie`, not `Cache Strategie`.

**Typical phrases.** Beyond section 1: `ein integraler Bestandteil`, `von entscheidender Bedeutung`, `auf das nächste Level heben`, `maßgeschneiderte Lösungen`, `nahtlos`, `ganzheitlich`, `wegweisend`, `bahnbrechend`, `facettenreich`, `vielfältige Möglichkeiten`, `Egal, ob Sie ... oder ...`, `Hier kommt X ins Spiel`, `Das Ergebnis?`, `Ich hoffe, das hilft`, `Gerne! Hier ist ...`, `Gute Frage!`, `Du hast absolut recht`.

**Style.** German generated text tends to be more formal and more nominal than the same model's English: `die Durchführung einer Überprüfung` for `prüfen`. Use verbs. Avoid the inflated officialese (`im Rahmen von`, `hinsichtlich`, `mittels`, `erfolgt`) unless the genre requires it. German readers also notice missing bluntness: a German technical text says what is wrong directly.

**Gendered forms.** Follow the user or the publication (`Nutzer:innen`, `Nutzerinnen und Nutzer`, generic masculine). Do not switch within a text and do not introduce a form the user's samples do not use.

## 4. French

- **Spacing.** A narrow non-breaking space before `;`, `!`, `?`, a non-breaking space before `:` and inside guillemets: `« ainsi »`. Generated French often omits these or uses English quotes. `hidden.py --lang fr` does not report those spaces.
- **Capitals.** Sentence case in titles. Accents on capitals: `État`, `À`.
- **Phrases.** `Plongeons dans`, `Il est important de noter`, `En conclusion`, `joue un rôle crucial`, `Dans un monde où`, `à l'ère du numérique`, `un véritable`, `incontournable`, `révolutionner`, `passer au niveau supérieur`, `que vous soyez ... ou ...`, `N'hésitez pas à`, `Bien sûr ! Voici`.
- **Register.** Decide tu or vous. Avoid the overuse of `permettre de` and of logical connectors at the start of every sentence (`De plus`, `En outre`, `Par ailleurs`, `Ainsi`), which French trade press singles out as the mark of chatbot text.
- **Anglicisms.** `impacter`, `adresser un problème`, `faire sens`, `définitivement` for `certainly`.

## 5. Spanish

- **Punctuation.** Opening `¿` and `¡`. Quotation marks `«así»` in careful prose. The dash for asides is the raya, set against the words it encloses.
- **Capitals.** Sentence case in titles; title case is a recognized giveaway in Spanish. Months, days and languages in lowercase.
- **Phrases.** `Es importante destacar`, `Cabe destacar`, `En conclusión`, `En resumen`, `desempeña un papel fundamental`, `En el mundo actual`, `en la era digital`, `sumergirse en`, `llevar al siguiente nivel`, `ya seas ... o ...`, `No dudes en`, `¡Claro! Aquí tienes`. Press lists also name single words: `fundamental`, `crucial`, `robusto`, `vibrante`, `innovador`, `transformador`, `sinérgico`, `potenciar`, `fomentar`.
- **Structure.** The `por un lado ... por otro` balance that never reaches a conclusion.
- **Variety.** Decide tú, usted or vos, and Spain or Latin America (`ordenador` or `computadora`, `vosotros` or `ustedes`). Models mix them.

## 6. Italian

- **Phrases.** `È importante notare`, `Vale la pena sottolineare`, `In conclusione`, `In sintesi`, `In definitiva`, `svolge un ruolo cruciale`, `Nel mondo di oggi`, `nell'era digitale`, `Immergiamoci`, `Diamo un'occhiata più da vicino`, `Un altro fattore importante`, `non solo ..., ma anche`, `Questo non è A, è B`, `Ecco perché X è così importante`, `Non esitare a`.
- **Capitals.** Sentence case in titles.
- **Style.** Italian school style discourages repeating a word, so synonym rotation is a weaker signal here than in English. The inserted aside between commas in every sentence (`La sicurezza, tema sempre più centrale, richiede ...`) is the more telling habit.
- **Register.** Decide tu or Lei.

## 7. Portuguese

- **Variety first.** European or Brazilian: spelling (`facto` or `fato`), pronouns (`tu`, `você`), gerund or infinitive (`estou a fazer` or `estou fazendo`). Models default to Brazilian and mix.
- **Phrases.** `É importante notar`, `Vale ressaltar`, `Em conclusão`, `Em resumo`, `desempenha um papel fundamental`, `No mundo atual`, `na era digital`, `Vamos mergulhar`, `levar ao próximo nível`, `não só ..., mas também`, `Não hesite em`.
- The pattern list is a translation and lightly tested. Read findings critically.

## 8. Dutch

- **Address.** je or u; keep one.
- **Compounds** are written as one word (`cachestrategie`); splitting them is the "English disease".
- **Phrases.** `Het is belangrijk om op te merken`, `speelt een cruciale rol`, `In de wereld van vandaag`, `Laten we erin duiken`, `naar een hoger niveau tillen`, `niet alleen ..., maar ook`, `naadloos`, `Aarzel niet om`, `Ik hoop dat dit helpt`.
- **Tone.** Dutch business and technical writing is direct and informal by default. The elaborate politeness of generated text stands out more than in English.
- The pattern list is a translation and lightly tested. Read findings critically.

## 9. Writing in a language you were not asked in

- Answer in the language of the request unless told otherwise.
- Do not translate a draft from English in your head. Collect the facts, then write in the target language from the start.
- Quote code, commands, product names and UI labels as they appear, in whatever language that is.
- If you are not sure a phrase is idiomatic, use a plainer one. A simple correct sentence beats an elegant calque.
