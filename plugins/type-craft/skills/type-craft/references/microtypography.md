# Microtypography: features, ligatures, figures, punctuation, wrapping

The details inside the line. Most are switched on with one line of CSS, if the font has them.

## Contents

1. OpenType features: what they are
2. Switching features on
3. Ligatures
4. Figures
5. Capitals and small caps
6. Stylistic sets and character variants
7. Variable font axes
8. Quotes, dashes and other punctuation
9. Spaces
10. Hyphenation
11. Line breaking and wrapping
12. Emphasis
13. Alignment
14. Recipes

## 1. OpenType features: what they are

A font can contain alternate glyphs and rules for when to use them. Each rule set is a feature with a four-letter tag: `liga` for ligatures, `tnum` for tabular figures, `smcp` for small caps, `ss01` for the first stylistic set. Some are on by default; most wait to be switched on.

**Always read what the font has before writing CSS for it:**

```bash
python3 scripts/features.py Font.woff2          # every feature, its meaning, the css
python3 scripts/features.py Font.woff2 --css    # utility classes for the optional ones
```

The script also prints the names the designer gave to stylistic sets ("ss01: Open digits"), which are stored in the font. A feature the font does not have does nothing; the browser does not fake it, except small caps, which it fakes badly.

## 2. Switching features on

Use the high-level properties first. They combine with each other and inherit sensibly.

| Want | CSS | Feature |
|---|---|---|
| Tabular figures | `font-variant-numeric: tabular-nums` | tnum |
| Proportional figures | `font-variant-numeric: proportional-nums` | pnum |
| Lining figures | `font-variant-numeric: lining-nums` | lnum |
| Oldstyle figures | `font-variant-numeric: oldstyle-nums` | onum |
| Slashed zero | `font-variant-numeric: slashed-zero` | zero |
| Fractions | `font-variant-numeric: diagonal-fractions` | frac |
| Ordinals | `font-variant-numeric: ordinal` | ordn |
| Small caps | `font-variant-caps: small-caps` | smcp |
| Small caps for capitals too | `font-variant-caps: all-small-caps` | smcp + c2sc |
| Discretionary ligatures | `font-variant-ligatures: discretionary-ligatures` | dlig |
| No ligatures | `font-variant-ligatures: none` | |
| Superscript, subscript glyphs | `font-variant-position: super` / `sub` | sups, subs |
| Kerning | `font-kerning: normal` | kern |
| Optical size | `font-optical-sizing: auto` (default) | opsz axis |

Several values go in one declaration: `font-variant-numeric: tabular-nums lining-nums slashed-zero;`

Use `font-feature-settings` only for features without a property: stylistic sets, character variants, `case`, `cpsp`, `salt`.

```css
font-feature-settings: "ss01", "cv05", "case";
font-feature-settings: "ss01" 1, "liga" 0;   /* 1 on, 0 off */
```

**The trap:** `font-feature-settings` is not additive. A second declaration on a child replaces the whole list, so `.a { font-feature-settings: "ss01" }` and `.b { font-feature-settings: "tnum" }` on the same element leaves only one. Two ways around it:

```css
/* 1. keep font-feature-settings for the rare tags and use font-variant-* for the rest */

/* 2. compose through variables */
* { font-feature-settings: "ss01" var(--ss01, 0), "case" var(--case, 0); }
.alt-digits { --ss01: 1; }
.caps { --case: 1; }
```

`features.py --css` generates the second pattern. A named alternative exists (`@font-feature-values` with `font-variant-alternates: styleset(name)`); check support before relying on it.

Default features (kerning, standard ligatures, contextual alternates, mark positioning, localized forms) are already on. Do not list them. Localized forms (`locl`) need a correct `lang` attribute to work.

## 3. Ligatures

A ligature replaces several letters with one glyph.

| Kind | Tag | Examples | Default | Use |
|---|---|---|---|---|
| Standard | liga | fi fl ff ffi ffl | on | fixes the collision of f's hook with the next letter. Leave on for text |
| Contextual | calt, clig | shape changes by neighbors; arrows from `->` in some fonts | on | leave on unless it surprises |
| Discretionary | dlig | ct st Th, decorative joins | off | headings in a classical style, sparingly |
| Historical | hlig | long s forms | off | historical settings only |
| Coding ligatures | liga or calt in code fonts | `=>` `!=` `>=` `www` | on in that font | a matter of taste; many people find them confusing. Offer a way to turn them off |

When to turn ligatures off:

- **Letter-spaced text.** A joined fi in the middle of spaced-out letters breaks the rhythm. Browsers disable ligatures automatically when `letter-spacing` is not zero.
- **Code**, unless the reader asked for coding ligatures: `font-variant-ligatures: none`.
- **Across word parts in German.** A ligature should not bridge two parts of a compound: Auflage (auf + lage) and Kaufleute should not join f and l. Browsers do not know this. A zero-width non-joiner (`&zwnj;`) between the letters prevents it. Only matters in careful typesetting of headings.
- **Text people must copy exactly** when the font draws something surprising.

Not ligatures, but often confused: ß is a letter, not a ligature to be split. & comes from "et". Æ and œ are letters in some languages.

`fontinfo.py` lists which ligatures a font contains. A sans serif often has none because its f does not collide.

## 4. Figures

Two independent choices:

| | Lining | Oldstyle |
|---|---|---|
| Height | all cap height: 0123456789 | vary like lowercase, with ascenders and descenders |
| Use | tables, interfaces, headings, with capitals | inside running text in serif typography, so numbers do not shout |

| | Tabular | Proportional |
|---|---|---|
| Width | every figure the same | each as wide as it needs; 1 is narrow |
| Use | tables, prices in a column, timers, counters, anything that updates in place | text and headings |

- **Always tabular in tables and for numbers that change** (clocks, counters, progress): otherwise digits jump as they change. `font-variant-numeric: tabular-nums`.
- Right-align numeric columns, or align on the decimal separator.
- Which is the default varies by font. `fontinfo.py` says whether the default figures are tabular; `features.py` shows whether `tnum`, `pnum`, `lnum`, `onum` exist.
- `slashed-zero` for codes and IDs where 0 and O could be confused.
- Real fractions (`frac`) turn 1/2 into a proper fraction. Apply to the fraction only, or it turns every slash-separated number into one.
- For math, × is the multiplication sign, − (U+2212) the minus sign. A hyphen is neither.

## 5. Capitals and small caps

- **All capitals** are harder to read in quantity: word shapes become rectangles. Keep them to a few words. Always add tracking (see `spacing-and-kerning.md`).
- `case` (case-sensitive forms) raises hyphens, dashes, brackets, colons and @ so they center on capitals instead of on lowercase. Switch it on for all-caps lines: `font-feature-settings: "case"`.
- `cpsp` adds the designer's tracking for capitals.
- **Small caps** are capitals drawn at about x-height with matching weight. Use for acronyms in text (NASA, GDPR), so they do not shout, and for subtle labels.
- **Never fake them.** If the font has no `smcp`, `font-variant-caps: small-caps` makes the browser shrink capitals, which are then too thin and too light. Add `font-synthesis: none` (or `font-synthesis-small-caps: none`) so missing styles fail visibly instead of being faked. Same for bold and italic: load the real cuts.
- Use real capitals in the markup only when the text is a real acronym. For styling, write normal text and use `text-transform`, so screen readers and copy-paste get sensible text. Screen readers may spell out text that is capitalized in the source.
- German: uppercase ß is ẞ (U+1E9E). `text-transform: uppercase` turns ß into SS unless the language and font support ẞ. Check names.

## 6. Stylistic sets and character variants

- **Stylistic sets** `ss01` to `ss20` switch groups of alternates: a single-story a, open digits, a slashed zero, round or square dots.
- **Character variants** `cv01` to `cv99` switch single characters.
- They are specific to each font. `ss01` in one font has nothing to do with `ss01` in another. Never copy feature settings between fonts.
- The font stores a name for each (when the designer added one). `features.py` prints them.
- Good uses: disambiguation sets for I, l, 1, 0, O in interfaces that show codes; a single-story a for a friendlier tone; tabular or open digits.
- `salt` (stylistic alternates) and `swsh` (swashes) switch everything at once; prefer the specific set.

## 7. Variable font axes

| Axis | Tag | CSS | Note |
|---|---|---|---|
| Weight | wght | `font-weight: 550` | any value in the font's range |
| Width | wdth | `font-stretch: 85%` | condensed to extended |
| Italic | ital | `font-style: italic` | |
| Slant | slnt | `font-style: oblique 10deg` | |
| Optical size | opsz | `font-optical-sizing: auto` | on by default; adjusts detail and spacing to the font size |
| Custom | uppercase tags such as GRAD, SOFT, MONO | `font-variation-settings: "GRAD" 50` | font-specific |

- Use the standard properties for the standard axes. `font-variation-settings` has the same override problem as `font-feature-settings` and does not inherit per axis.
- The `@font-face` rule must declare the range: `font-weight: 100 900;`.
- **Grade** (GRAD) changes stroke weight without changing width, so text does not reflow: useful to lighten text slightly in dark mode or thicken it on hover.
- In-between weights are a tool: 450 for body on a dark background, 550 where 500 is too light and 600 too heavy.
- `features.py` lists the axes of a font with their ranges.

## 8. Quotes, dashes and other punctuation

Use the real characters. Straight quotes and double hyphens are typewriter leftovers.

| Character | Use |
|---|---|
| “ ” and ‘ ’ | English quotes, outer and inner |
| „ “ and ‚ ‘ | German quotes: low opening, high closing („so“ and ‚so‘). The closing mark is the English opening mark |
| » « | German alternative, pointing inward; in Swiss German and French pointing outward « so » |
| ’ (U+2019) | apostrophe: it’s, Anna’s. Never a straight ' or an accent ´ |
| – en dash | ranges (10–12, Mon–Fri) without spaces; in German also the dash in a sentence, with spaces: so – oder so |
| — em dash | sentence dash in English, usually without spaces |
| - hyphen | compound words and line breaks only |
| − minus | math |
| … | one ellipsis character, not three periods |
| × | dimensions and multiplication: 3 × 4 |
| ′ ″ | feet, inches, minutes, seconds; not quotes |
| ° | degrees, not a superscript o |

In HTML, mark quotations with `<q>` and set `quotes` per language, or type the characters directly. Set `lang` on the page and on passages in another language: it drives quotes, hyphenation, localized glyphs and screen reader pronunciation.

```css
:lang(de) { quotes: "„" "“" "‚" "‘"; }
:lang(en) { quotes: "“" "”" "‘" "’"; }
```

`hanging-punctuation: first` pulls an opening quote into the margin so the text edge stays straight. Support is limited; a negative `text-indent` on the quote does the same by hand.

## 9. Spaces

| Space | Entity | Use |
|---|---|---|
| Non-breaking space | `&nbsp;` | keep together: 10 kg, § 5, Dr. Meier, 12 Uhr |
| Narrow non-breaking space | `&#8239;` | German abbreviations and units: z. B., d. h., 10 %, 5 €; thousands: 10 000 |
| Thin space | `&thinsp;` | around dashes or between nested quotes |
| Zero-width space | `&#8203;` or `<wbr>` | allow a break in a long URL or compound |
| Soft hyphen | `&shy;` | allow a hyphenated break at this point only |

One space after a period, never two.

## 10. Hyphenation

```css
html { hyphens: auto; }              /* needs lang on <html> */
h1, h2, h3, button, nav { hyphens: manual; }   /* do not hyphenate headings and ui */
p { hyphenate-limit-chars: 6 3 3; }  /* word length, before, after; check support */
```

- Needs a correct `lang`. Without it, no hyphenation or the wrong dictionary.
- **German needs it.** Long compounds (Donaudampfschifffahrt) overflow narrow columns on phones. Add `overflow-wrap: break-word` as a last resort for unbreakable strings.
- English body text in a column wider than about 60 characters usually reads better without hyphenation.
- Never more than two hyphenated lines in a row, in careful work.
- Put `&shy;` into known long words in headings to control where they break.

## 11. Line breaking and wrapping

```css
h1, h2, h3, blockquote, figcaption { text-wrap: balance; }  /* even line lengths for short blocks */
p, li { text-wrap: pretty; }                                /* avoids a single word on the last line */
```

- `balance` is widely supported and limited to a few lines per block. Use it on headings.
- `pretty` improves paragraphs; browsers that do not support it simply ignore it. It costs layout time on very long texts.
- Both need a width limit to do anything.
- A single short word alone on the last line (a runt) looks unfinished: `pretty`, or a non-breaking space between the last two words.
- Break headings by sense, not by width: keep an article with its noun, a number with its unit.
- `overflow-wrap: anywhere` for user content and URLs so nothing bursts the layout.
- `white-space: nowrap` on things that must stay whole: phone numbers, short dates, a name with its title.

## 12. Emphasis

- **Italic** for light emphasis, titles of works, foreign words. **Bold** for strong emphasis and for words readers should find when scanning.
- One device at a time. Bold italic underlined capitals means nothing stands out.
- No underline for emphasis on the web: underline means link.
- Bold needs a clear step: 400 with 700, or 400 with 600 in fonts with a heavy semibold. 400 with 500 is too weak for emphasis in running text.
- Do not set whole paragraphs in italic or bold.
- Color is a weak emphasis and fails for many readers on its own.
- Letter-spacing as emphasis (Sperrsatz) is a German tradition from blackletter; in modern text use italic.

## 13. Alignment

- **Left-aligned, ragged right** is the default for the web. Even word spaces, predictable line starts.
- **Justified** only with hyphenation, a column of at least 50 characters, and a look at the result.
- **Centered** for one to three short lines: titles, invitations. Never paragraphs; each line starts somewhere else.
- **Right-aligned** for numbers in tables and short labels left of a form field.
- Align text to text: baselines of a label and its value, the left edge of a heading and its paragraph. Icons center on the x-height or cap height of their label, not on the line box.

## 14. Recipes

```css
/* prices and tables */
.num { font-variant-numeric: tabular-nums lining-nums; text-align: right; }

/* acronyms in running text */
abbr { font-variant-caps: all-small-caps; letter-spacing: 0.04em; font-synthesis: none; }

/* an all-caps label, done properly */
.label { text-transform: uppercase; letter-spacing: 0.08em; font-feature-settings: "case"; font-size: 0.8125rem; }

/* codes and ids */
.code { font-variant-numeric: slashed-zero tabular-nums; font-variant-ligatures: none; }

/* body text in a serif with oldstyle figures */
.prose { font-variant-numeric: oldstyle-nums proportional-nums; hyphens: auto; text-wrap: pretty; }

/* headings */
h1, h2 { text-wrap: balance; font-kerning: normal; hyphens: manual; }
```
