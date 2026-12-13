# Choosing and pairing fonts

## Contents

1. The process
2. Fonts to avoid by default
3. Using the catalog
4. Judging a candidate
5. Pairing
6. How many fonts
7. Recommending to a user

## 1. The process

1. **Job first.** What will the font set: an interface, long text, headlines, code, data? Each has different needs (see `classification.md`, section 7).
2. **Tone in two or three words.** Neutral and technical. Warm and literary. Bold and playful. This narrows the class and style.
3. **Requirements.** Languages (German: ä ö ü ß ẞ and „ “), weights needed, italics, tabular figures, variable or static, license, file size.
4. **Shortlist two or three,** from different styles when the brief allows.
5. **Test with real content** at real sizes: a headline, a paragraph, a table, a button, a long German compound word. Use `specimen.py --text`.
6. **Decide by the hardest case,** usually small text or a dense table, not by the hero headline.

## 2. Fonts to avoid by default

Generated and templated pages reach for the same few fonts because those are the most common in the code they were built from. Each is a good font. The problem is sameness: the choice no longer says anything about the project, and readers have learned to recognize the look.

```bash
python3 scripts/fontpick.py --overused
```

The list: Inter, Instrument Sans, Instrument Serif, Space Grotesk, Geist, DM Sans, Plus Jakarta Sans, Manrope, Outfit, Poppins, Montserrat, Roboto, Open Sans, Lato, Raleway, Nunito, Figtree, Rubik, Satoshi, General Sans, Clash Display, Cabinet Grotesk, Oswald, Bebas Neue, Playfair Display, Fraunces, Merriweather, JetBrains Mono.

Rules:

- **Never pick one of these on your own initiative.**
- **Use one when the user asks for it, or the project already ships it.** Then use it well: more than the regular, medium and semibold weights, its optical sizes and features if it has them.
- **Do not replace the default with the second most common default.** Swapping Inter for Space Grotesk or Geist changes nothing. The combination of a neo-grotesque body with one italic serif word in the headline is its own cliché.
- **Popularity moves.** When a font from the catalog starts appearing everywhere, treat it the same way.
- A system font stack is an honest alternative for interfaces: it is not a statement, and it is free of every cost.

## 3. Using the catalog

`assets/fonts.json` holds about 90 open-source fonts, each tagged with class, style, tone, uses and the overused fonts it can stand in for.

```bash
python3 scripts/fontpick.py --class sans --use ui --tone neutral technical --seed "acme dashboard"
python3 scripts/fontpick.py --class serif --use long-read --tone warm literary
python3 scripts/fontpick.py --class mono --use code
python3 scripts/fontpick.py --class semi-mono
python3 scripts/fontpick.py --instead "Space Grotesk"
python3 scripts/fontpick.py --pair "Source Serif 4"
python3 scripts/fontpick.py --list
```

- Picks are shuffled so different projects get different answers. `--seed` (any text, such as the project name) makes the answer repeatable for that project.
- Tones: neutral, technical, warm, friendly, elegant, editorial, bold, playful, classic, modern, quirky, corporate, literary, retro.
- The catalog is a starting point, not the limit. Paid typefaces are often the better answer for a brand; independent foundries sell distinctive work that no template uses. Say so when the budget allows.
- Availability and licenses change. Verify before shipping.

A few reliable directions, by intent:

| Intent | Try |
|---|---|
| Neutral product ui that is not Inter | Hanken Grotesk, Host Grotesk, Public Sans, Wix Madefor Text |
| Technical, engineered | IBM Plex Sans, Fira Sans, Mona Sans, Geologica |
| Friendly, approachable | Albert Sans, Radio Canada, Gabarito, Onest |
| Editorial sans | Schibsted Grotesk, Libre Franklin, Archivo |
| Maximum legibility | Atkinson Hyperlegible Next, Inclusive Sans, Source Sans 3 |
| Body serif for the web | Source Serif 4, Literata, Newsreader, Crimson Pro |
| Display serif that is not Playfair or Instrument Serif | Young Serif, Gloock, Bodoni Moda, Cormorant (large only) |
| Expressive headline sans | Familjen Grotesk, Syne, Bricolage Grotesque, Unbounded |
| Code that is not JetBrains Mono | Commit Mono, IBM Plex Mono, Martian Mono, Monaspace |
| Typewriter feel for prose | iA Writer Quattro, Recursive, Courier Prime |

## 4. Judging a candidate

Read the file, do not trust the specimen page.

```bash
python3 scripts/fontinfo.py Candidate.woff2
python3 scripts/fontcheck.py Candidate.woff2
python3 scripts/kerncheck.py Candidate.woff2 --preview pairs.png
python3 scripts/specimen.py Candidate.woff2 -o specimen.png --text "Your real headline"
```

| Check | Good sign | Warning sign |
|---|---|---|
| Coverage | every language you need is complete | missing ß, „ “, accents; the browser will mix in another font |
| Weights | regular, a real italic, and at least one bold; or a variable axis | regular only; fake bold and italic will be synthesized |
| x-height | fits the job: large for ui, moderate for reading | very small for interface text |
| Figures | tabular figures available (default or `tnum`) | proportional only, for a data product |
| Kerning | present, classic pairs covered | none: AV, To, Ty will gape |
| Distinct letters | I l 1 and O 0 differ, if users read codes or names | identical I and l in a font for a login form |
| Spacing | even gray texture in the paragraph | dark clumps or holes |
| Quality | `fontcheck.py` clean | uneven heights, no overshoot, mismatched metrics |
| File | variable, or small static files, WOFF2 | 500 kB per weight |
| License | allows your use (see `licenses.md`) | personal use only, or unknown |

## 5. Pairing

Pair for contrast in structure and agreement in spirit. Two fonts that are nearly alike look like a mistake.

- **Safest:** one family in several weights and sizes. No pairing needed.
- **Next safest:** a superfamily (matching sans, serif, mono from one design): IBM Plex, Source, Fira, Roboto, Red Hat, Alegreya with Alegreya Sans.
- **Classic:** serif for text with a sans for headings and ui, or the reverse.
- **Match proportions.** Similar x-height and width so they sit together on a line. `typecalc.py match A B` gives the size ratio that equalizes them.
- **Match the era or the skeleton:** humanist sans with old-style serif, geometric sans with didone or geometric slab, grotesque with transitional serif.
- **Contrast clearly** in class, weight or size. Avoid two neo-grotesques, two geometric sans, or two text serifs together.
- **One character font at most.** If the heading font is loud, the body font is quiet.
- **The monospace** should share width feel and weight with the body font so inline code does not jump. Size it about 90 to 95% of the body size if it looks large.

## 6. How many fonts

- One family is enough for most products. Two is normal. Three is the limit: heading, body, code.
- Two or three weights: regular, one bold, maybe a medium or semibold for interface labels. Each extra static weight is another download.
- A variable font removes the download cost of weights, not the design cost: hierarchy still needs only a few clearly different steps.

## 7. Recommending to a user

- Give two or three options, each with one line on why it fits their job and tone, and its license.
- Name the trade-off of each (small x-height, no italic, large file, popular).
- If the user asks for an overused font, use it without comment unless they ask for something distinctive. If they ask why their page looks generic, the font is one of the first places to look.
- Never promise how a font looks from memory. Render a specimen if the file is available, or say that you have not seen it rendered.
- Mention self-hosting and the license with every recommendation.
