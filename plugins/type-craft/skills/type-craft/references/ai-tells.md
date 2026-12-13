# Typographic habits that make a page look generated

Generated and templated pages share a set of typographic habits. None is wrong by itself. Together, and applied by reflex, they are what people recognize in a second as "made by a template or a model". This file lists them, says why each happens, and gives the alternative.

Use it as a review list for your own output. If you catch yourself doing three of these on one page, stop and decide each on purpose.

## Contents

1. The habits
2. Why they happen
3. What to do instead
4. What the linter catches
5. A before and after

## 1. The habits

### Fonts

| Habit | Why it reads as generated | Instead |
|---|---|---|
| Inter for everything | it is the default of the most copied design systems, so it is the average of everything | choose by job and tone (`fontpick.py`), or a system stack |
| Swapping in Space Grotesk, Geist, DM Sans, Plus Jakarta Sans, Manrope or Instrument Sans to look "designed" | these are the second-place defaults | a font outside `fontpick.py --overused` |
| Instrument Serif or Playfair Display for the hero headline | the standard "elegant" pick | Young Serif, Gloock, Newsreader at display size, a real paid serif |
| One word of a sans headline set in italic serif | the single most recognizable signature of generated landing pages | emphasize with weight or color in the same family, or do not emphasize |
| JetBrains Mono or Geist Mono for labels and numbers on a non-technical page | monospace used as decoration for a "tech" feel | the body font with tabular figures; mono only for code and data |
| Only regular, medium and semibold | the three weights every template uses; hierarchy stays timid | a bigger jump (400 and 700), or use size and space |

### Labels and capitals

| Habit | Why | Instead |
|---|---|---|
| A tiny, letter-spaced, all-caps "eyebrow" above every heading (FEATURES, HOW IT WORKS, PRICING) | repeated on every section it carries no information and is the hardest text on the page to read | drop it; the heading already says what the section is. Keep the style for one real role, such as a category tag |
| All-caps section labels, table headers, buttons, badges, all at 10 to 12px | small capitals with wide tracking fall apart at that size | sentence case at 13 to 14px, medium weight |
| All-caps headings | word shapes vanish | sentence case; capitals only for very short titles, with tracking |
| A pill badge above the hero headline ("New", "Now in beta", "Introducing v2") | stock decoration | only when there is real news, and then as plain text |
| Title Case On Every Heading And Button | reads as marketing boilerplate | sentence case |

### Weight, size and spacing

| Habit | Why | Instead |
|---|---|---|
| Thin or light weights for subtitles and body (200, 300) | looks refined in a mockup, breaks up on real screens | regular for text; light only at display sizes |
| Small, gray, low-contrast secondary text everywhere (12 to 13px, mid-gray) | most of the page becomes hard to read | 14px or more, a muted color that still passes contrast |
| The same negative letter-spacing on every heading (`-0.025em`) | applied by formula, not by size | scale tracking with size; none under about 24px; use the font's optical size if it has one |
| Line height 1.5 on everything, headings included | headings fall apart into separate lines | 1.05 to 1.25 for large headings |
| A huge hero headline that wraps into four lines on a phone | fixed large size or a steep fluid range | a smaller ratio on small screens; `text-wrap: balance` |
| Too many sizes that differ by 1 or 2px | no scale | 6 to 9 sizes from one ratio (`scale.py`) |
| Centered everything, including paragraphs | centering is the default of a hero block | left-align text of more than two or three lines |

### Effects

| Habit | Why | Instead |
|---|---|---|
| Gradient-filled text on part of the headline | stock effect; adds no meaning; often fails contrast | one solid color |
| Highlighting a phrase in every headline with color | emphasis without a reason | highlight only when the sentence needs it |
| Hairline dividers and 1px borders between everything | thin gray lines as a substitute for spacing and hierarchy | space and alignment first; a rule only where two things must be separated |
| Glow, blur and shadow on text | decoration that hurts legibility | none |
| Emoji as bullets and section icons | filler | plain list markers or a consistent icon set |

### Text itself

| Habit | Instead |
|---|---|
| Straight quotes and double hyphens | real quotes and dashes for the language |
| Three periods | the ellipsis character |
| Numbers that jump in counters and tables | tabular figures |
| Faked small caps, faked bold, faked italic | the real cuts, or none |
| Headings that end mid-phrase with one word on the last line | `text-wrap: balance`, or rewrite |

## 2. Why they happen

- **Averages.** A model or a template reproduces the most common choice. The most common font is the default font; the most common label style is the tiny tracked caps of dashboard kits.
- **Decoration standing in for content.** An eyebrow label, a badge, a gradient word and an italic accent all try to make a headline look designed without the headline saying anything specific.
- **Mockup conditions.** Light weights, small gray text and hairlines look elegant at 200% on a designer's display and fail on an ordinary laptop in daylight.
- **One rule applied everywhere.** The same tracking, line height and weight steps for every element, because nobody decided per element.

## 3. What to do instead

1. **Decide the type system on purpose** and write the decision down in one or two sentences: which fonts, why, which sizes and weights. If you cannot say why, it is a default.
2. **Let the content carry hierarchy.** A specific headline in a well-chosen size needs no label above it and no highlighted word inside it.
3. **Use fewer devices, each with a clear job.** One heading style per level, one label style, one emphasis style.
4. **Use the font's own tools.** Optical sizes, real small caps, tabular figures, stylistic sets (`features.py`). These are what make type look made by someone who knows the font.
5. **Design for the worst screen,** not the best: regular weights, 14px minimum for anything that must be read, contrast that passes.
6. **Make one strong choice** and keep the rest quiet: an unusual but readable heading face, or an unusually large size contrast, or a strict left-aligned grid. Not all three.
7. **Check with `lint.py`** and read its notes as a list of questions, not errors.

When the user explicitly asks for one of these devices (an eyebrow, a gradient headline, Inter), do it well: readable size, enough contrast, used once.

## 4. What the linter catches

`lint.py` reports these as warnings or notes:

| Code | Meaning |
|---|---|
| `eyebrow-labels` | three or more rules style small, letter-spaced, all-caps text |
| `hairline-text` | weight 300 or lighter at 18px or below |
| `tiny-text` | absolute sizes under 12px |
| `default-font` | a family from the overused list comes first in a stack |
| `italic-accent-word` | a headline child switched to an italic of another family |
| `gradient-text` | `background-clip: text` |
| `caps-without-tracking` | uppercase with no letter-spacing |
| `all-caps-headings` | h1 to h3 set in capitals |
| `many-sizes`, `many-weights`, `many-families` | no visible system |
| `tight-body-tracking` | negative letter-spacing on running text |

It cannot see repetition in the markup (the same label above every section), title case, or meaningless highlights. Read the page for those.

## 5. A before and after

Before, the generated default:

```css
body { font-family: Inter, sans-serif; }
.eyebrow { font: 600 11px/1 "JetBrains Mono", monospace; letter-spacing: 0.14em; text-transform: uppercase; color: #8b8b8b; }
h1 { font-size: 72px; font-weight: 600; letter-spacing: -0.025em; line-height: 1.5; text-align: center; }
h1 em { font-family: "Instrument Serif", serif; font-style: italic; background: linear-gradient(90deg, #a78bfa, #60a5fa); -webkit-background-clip: text; color: transparent; }
.sub { font-size: 14px; font-weight: 300; color: #9a9a9a; text-align: center; }
```

After, the same page decided on purpose:

```css
body {
  font-family: "Schibsted Grotesk", "Schibsted Grotesk Fallback", system-ui, sans-serif;
  font-size: 1.0625rem;
  line-height: 1.55;
}
h1 {
  font-size: clamp(2.25rem, 1.6rem + 2.8vw, 4rem);
  font-weight: 700;
  line-height: 1.08;
  letter-spacing: -0.02em;
  text-wrap: balance;
  max-width: 18ch;
}
.lede {
  font-size: 1.25rem;
  line-height: 1.45;
  max-width: 34rem;
  color: var(--text-muted);   /* passes 4.5:1 */
}
.price { font-variant-numeric: tabular-nums lining-nums; }
```

No eyebrow, no accent word, no gradient, no monospace, no light weight. One family in two weights, a real scale, a fallback that does not shift, a headline that breaks evenly. The difference a reader notices is that the text is easy to read and looks intended.
