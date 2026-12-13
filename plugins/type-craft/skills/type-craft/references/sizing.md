# Sizing: how to calculate type

## Contents

1. Units
2. The body size
3. Modular scales
4. The golden ratio
5. Fluid sizes
6. Line height
7. Line length
8. Matching two fonts
9. Size from viewing distance
10. Spacing around text
11. Putting it together

## 1. Units

| Unit | Relative to | Use for |
|---|---|---|
| `rem` | the root font size, which is the user's browser setting (16px unless changed) | font sizes, spacing tied to text |
| `em` | the font size of the element itself | letter-spacing, padding that should scale with the text, sizes inside a component |
| `px` | a CSS pixel | borders, fine details. As a font size it ignores the user's default size setting |
| `%` | the parent's font size | `html { font-size: 100% }` |
| `ch` | width of the digit 0 in the current font | rough column widths |
| `ex` | x-height of the current font | rare; aligning with lowercase |
| `pt` | 1/72 inch; 1pt = 1.333px | print only |
| `vw`, `vi`, `cqi` | viewport or container width | only as part of a `clamp()` with rem, never alone |
| unitless | a multiple of the element's font size | `line-height` |

```bash
python3 scripts/typecalc.py convert 18px      # 18px = 1.125rem = 13.5pt
```

Set font sizes in rem so the user's browser setting and zoom both work. Never set `html { font-size: 16px }` or the `62.5%` trick in px terms: it throws the user's setting away.

## 2. The body size

Everything derives from body text, so set it first.

- **16px (1rem) is the floor for body text on screens.** 17 to 20px is common for reading-focused pages. Dense interfaces can use 14px for secondary text, not for the main content.
- Adjust for x-height: a font with a small x-height needs to be set larger to look the same (section 8).
- Phones are held closer, so the same px size looks larger; desktop text can go up 1 to 2px. Fluid sizing handles this (section 5).
- Captions and labels: 12 to 14px. Under 12px only for legal lines.

## 3. Modular scales

A modular scale multiplies the base size by a fixed ratio for each step:

```
size(n) = base × ratio^n
```

With base 16 and ratio 1.25: 16, 20, 25, 31.25, 39.06, 48.83 going up, and 12.8, 10.24 going down. Sizes that share a ratio look related, the same way musical intervals sound related. The ratio names come from music.

| Ratio | Name | Steps from 16px | Character | Use |
|---|---|---|---|---|
| 1.067 | minor second | 17, 18, 19, 21 | barely moves | rarely useful |
| 1.125 | major second | 18, 20, 23, 26 | calm, dense | apps, dashboards, phones |
| 1.2 | minor third | 19, 23, 28, 33 | balanced | interfaces, documentation |
| 1.25 | major third | 20, 25, 31, 39 | clear hierarchy | general websites, blogs |
| 1.333 | perfect fourth | 21, 28, 38, 51 | strong | marketing, editorial |
| 1.414 | augmented fourth | 23, 32, 45, 64 | dramatic | landing pages with few levels |
| 1.5 | perfect fifth | 24, 36, 54, 81 | very dramatic | posters, heroes |
| 1.618 | golden ratio | 26, 42, 68, 110 | extreme | three or four levels at most |

```bash
python3 scripts/scale.py --base 16 --ratio major-third --down 2 --up 6
python3 scripts/typecalc.py ratio 16 --ratio golden
```

Practical rules:

- **Small screens want small ratios.** A 1.333 scale that looks good on a desktop makes headings that wrap into four lines on a phone. Use a smaller ratio at the small end and a larger one at the large end (section 5).
- **You need 6 to 9 sizes in total.** Two below body (small, caption), body, and three to five above.
- **Skip steps for emphasis.** A heading two steps above its text is clearer than one step.
- **Round sensibly.** `--snap 1` rounds to whole px. Check that steps did not collapse into the same size; the script warns.
- **Double-stranded scales:** to get in-between sizes without a tiny ratio, use two bases with one ratio (16 and 18 with 1.5 gives 16, 18, 24, 27, 36, 40.5).
- **The classic print scale** is not modular: 6, 7, 8, 9, 10, 11, 12, 14, 16, 18, 21, 24, 36, 48, 60, 72. It grows in small steps at text sizes and big steps at display sizes, which is often what you want. A hand-tuned scale like 12, 14, 16, 18, 20, 24, 30, 36, 48, 60, 72 is fine; the point of a scale is a fixed, small set, not the formula.

## 4. The golden ratio

The golden ratio is φ = (1 + √5) / 2 ≈ 1.618. Two quantities are in this ratio when the larger relates to the smaller as the sum relates to the larger. It is used in typography in three ways.

**As a scale ratio.** 16 × 1.618 = 25.9, × 1.618 = 41.9, × 1.618 = 67.8. The jumps are so large that only three or four levels are usable, and there is no room for sub-headings. To get in-between sizes, people use its square root, 1.272, which gives 16, 20.4, 25.9, 32.9, 41.9: every second step lands on a golden step.

**For line height and width (golden ratio typography).** One published heuristic ties font size f, line height h and line width w together:

```
ideal line width   w = (f × φ)²
ideal line height  h = f × φ                    when the width is ideal
adjusted           h = f × (φ − (1 / 2φ) × (1 − w / (f × φ)²))
```

For 16px text the ideal width is (16 × 1.618)² ≈ 670px with a line height of 1.618 × 16 ≈ 26px. Narrower columns get less line height, wider columns get more.

```bash
python3 scripts/typecalc.py leading --size 17 --width 600
```

The script prints this next to the plain rule of thumb so you can compare.

**For proportions:** page margins, column splits (61.8% and 38.2%), the relation of heading to body.

Be honest about it: there is no evidence that 1.618 reads better than 1.5 or 1.25. It is one pleasant ratio among several. For most screens its line heights (about 1.6) are a bit loose and its scale is too steep. Use it when the user asks for it or the design is sparse and dramatic; otherwise 1.2 to 1.333 serves better.

## 5. Fluid sizes

Fluid type grows smoothly between a small and a large viewport instead of jumping at breakpoints. The formula is a straight line clamped at both ends:

```
slope     = (max size − min size) / (max viewport − min viewport)
intercept = min size − slope × min viewport
font-size: clamp(min size, intercept + slope × 100vw, max size)
```

Example: 16px at 360px wide, 18px at 1280px wide. Slope = 2 / 920 = 0.002174. Intercept = 16 − 0.002174 × 360 = 15.22px = 0.9511rem.

```css
font-size: clamp(1rem, 0.9511rem + 0.2174vw, 1.125rem);
```

```bash
python3 scripts/scale.py --fluid 360:1280 --max-base 18 --max-ratio perfect-fourth --format css
```

That command also changes the ratio from 1.25 to 1.333 across the range, so headings grow faster than body text: small ratio on phones, large on desktops.

Rules that keep it accessible:

- **The bounds are in rem and the middle is rem + vw.** Viewport units alone do not respond to zoom or to the user's font size setting.
- **Keep the maximum within 2.5 times the minimum.** Otherwise zooming cannot reach 200% at some viewport widths, which fails WCAG 1.4.4. `scale.py` and `lint.py` both warn.
- **Body text needs little or no fluidity** (16 to 18px). Headings carry most of the change.
- Container query units (`cqi`) work the same way, relative to a component's width.

## 6. Line height

Line height (leading) is set unitless so it scales with the element's own size.

| Text | Line height |
|---|---|
| Body, 45 to 75 characters per line | 1.4 to 1.6 |
| Long lines, small text, large x-height, dark background | toward 1.6 to 1.7 |
| Short lines, narrow columns, captions | 1.3 to 1.45 |
| Headings 24 to 40px | 1.2 to 1.3 |
| Display 48px and up | 1.0 to 1.15 |
| Interface labels, buttons, single lines | 1 to 1.3 |
| All-caps lines | less than mixed case, there are no descenders |

Why it varies: the eye needs a clear channel to find the next line. Longer lines need a wider channel. Large type already has big absolute gaps, so the multiplier shrinks. `scale.py` applies this: about 1.5 at body size, falling by 0.2 for each doubling of size, between 1.1 and 1.6.

Font-specific: a font with a tall x-height or long ascenders fills more of its line and needs more. `fontinfo.py` suggests a starting value. `line-height: normal` uses the font's own metrics (often 1.15 to 1.3), which is too tight for body text and differs between fonts.

WCAG 1.4.12 requires that nothing breaks when the user sets line height to 1.5. Starting near 1.5 means you already comply.

## 7. Line length

The measure is the number of characters per line, spaces included.

- **45 to 75 characters** for a single column of body text; 66 is the classic target.
- **Up to about 90** for text people scan, such as documentation with code.
- **30 to 50** for narrow columns, captions, mobile.
- Too long: the eye loses the next line. Too short: the rhythm breaks and hyphenation gets ugly.

Width in px = characters × average character width × font size. The average character width is 0.4 to 0.55 em depending on the font.

```bash
python3 scripts/typecalc.py measure --size 17 --chars 66 --font Font.woff2
```

In CSS, `max-width: 65ch` is a rough shortcut. `ch` is the width of the digit 0, which is wider than the average letter, so 65ch holds about 75 to 85 characters of text. For a true 66-character line use the rem value the script prints, or about 55 to 58ch.

## 8. Matching two fonts

Two fonts at the same size look different because their x-heights differ. To make font B look as large as font A:

```
size B = size A × (x-height ratio A / x-height ratio B)
```

```bash
python3 scripts/typecalc.py match Sans.woff2 Serif.woff2 --size 16
```

Inter (x-height 0.546) next to Crimson Text (0.42): the serif must be 20.8px to match the sans at 16px.

`font-size-adjust: 0.5` asks the browser to scale every font so its x-height is 0.5 of the font size. It keeps fallback fonts and mixed fonts visually equal. Check support for the targets you need.

## 9. Size from viewing distance

Legibility depends on the angle the letters cover in the eye, not on px. Display ergonomics work with character heights of about 16 minutes of arc as a minimum and 20 to 22 as comfortable.

```
cap height = distance × tan(angle)
font size  = cap height / cap-height ratio of the font
```

```bash
python3 scripts/typecalc.py distance --meters 3
```

At 3 m: capitals of at least 14 mm, comfortably 19 mm, which is a font size of about 20 to 27 mm (57 to 78 pt). At laptop distance (0.6 m) the same rule gives 15 to 21 CSS px, which is where the 16px floor comes from. Use this for slides, signage, kiosks, TV interfaces and wall displays.

## 10. Spacing around text

- Space between paragraphs: about 0.5 to 1 line (0.75em to 1.5em). Use either space between paragraphs or a first-line indent of about 1em, not both.
- Headings sit closer to the text below than to the text above: space above about 1.5 to 2 times the space below.
- Derive spacing from the body line height (a "baseline unit") so the page has one rhythm: with 16px text at 1.5, the unit is 24px, and gaps are 12, 24, 36, 48.
- A strict baseline grid across columns is rarely worth the effort on the web. Consistent multiples are.

## 11. Putting it together

1. Body size and font: 16 to 18px. Read the x-height.
2. Line length: `typecalc.py measure` gives the column width.
3. Line height: `typecalc.py leading`, or the font's suggestion from `fontinfo.py`.
4. Scale: `scale.py` with a ratio that fits the density, fluid if the layout spans phone to desktop.
5. Headings: tighter line height, slight negative tracking when large.
6. Spacing: multiples of the body line height.
7. `lint.py`, then look at it.
