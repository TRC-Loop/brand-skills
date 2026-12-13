# Fundamentals: the anatomy of type

Know these parts and you can explain why one font reads well at 14px and another does not.

## Contents

1. The em and how size is defined
2. Vertical measures
3. Parts of letters
4. Properties that decide readability
5. Words for groups of fonts
6. Reading the numbers from a font file

## 1. The em and how size is defined

A font is drawn on a square grid called the em. Its size in font units is the units per em (UPM), usually 1000 or 2048. When you set `font-size: 16px`, the em square becomes 16px tall. Nothing in the font has to be 16px: capitals are typically 0.65 to 0.75 em, lowercase 0.42 to 0.55 em.

So **font size is the size of the box, not of the letters.** Two fonts at the same size can look 20 to 30% different. What you see as "size" is mostly the x-height.

## 2. Vertical measures

| Term | What it is | Typical share of the em |
|---|---|---|
| Baseline | the line letters stand on | 0 |
| x-height | height of lowercase letters without ascenders (x, n, o) | 0.42 to 0.55 |
| Cap height | height of flat capitals (H, E) | 0.65 to 0.75 |
| Ascender | part of b, d, f, h, k, l above the x-height; often taller than capitals | 0.70 to 0.80 |
| Descender | part of g, j, p, q, y below the baseline | 0.18 to 0.25 |
| Overshoot | how far round and pointed letters (o, O, A, V) reach past flat ones so they look equal | 1 to 3% of the height |
| Line gap | extra space the font asks for between lines | 0 to 0.2 |

**x-height is the most important number.**

- Large x-height (0.50 and up): looks bigger, stays clear when small, good for interfaces and small text. Needs a bit more line height because lines look denser. Capitals stand out less.
- Small x-height (0.46 and below): elegant, bookish, more air between lines. Must be set larger to read comfortably on screens.

`fontinfo.py` prints the x-height ratio. `typecalc.py match` computes the size at which two fonts look equally big.

## 3. Parts of letters

| Term | Meaning |
|---|---|
| Stem | main vertical stroke (l, the sides of H) |
| Bowl | closed round stroke (b, d, o, p) |
| Counter | the space inside a letter, closed (o, e) or open (c, n) |
| Aperture | the opening of an open counter (c, e, a, s). Wide apertures keep letters apart at small sizes |
| Shoulder | the curve of n, m, h |
| Crossbar | horizontal stroke (A, H, e, t) |
| Arm, leg | strokes of K, k, E, L |
| Terminal | the end of a stroke without a serif (the top of a, c, f, r) |
| Serif | small stroke at the end of a main stroke |
| Bracket | the curve joining serif to stem |
| Spine | the main curve of S |
| Ear, link, loop | parts of the two-story g |
| Tittle | the dot of i and j |
| Apex, vertex | the point of A, the point of V |
| Side bearing | empty space built into the glyph left and right of the drawing |
| Advance width | the drawing plus both side bearings: how far the next letter moves |

## 4. Properties that decide readability

| Property | What to look for | Effect |
|---|---|---|
| x-height | ratio to the em and to cap height | apparent size, small-size clarity |
| Aperture | how open c, e, a, s are | open shapes stay distinct when small or blurred; closed shapes (Helvetica-like) merge |
| Stroke contrast | difference between thick and thin strokes | high contrast is elegant large and fragile small; low contrast is sturdy |
| Stress | the angle of the thin parts of o | diagonal stress feels written and warm; vertical feels constructed |
| Width | average character width | narrow fonts fit more per line but tire sooner; wide fonts need wider columns |
| Weight | stem thickness | regular for text is about 400; light text weights vanish on screens |
| Spacing | side bearings and rhythm | tight fonts look modern large and cramped small |
| Letter distinction | I, l, 1 and O, 0 and rn vs m | matters for code, data, names, passwords, signage |
| Two-story a and g | a with a roof, g with two bowls | more distinct, easier for running text; single-story looks friendly and geometric |
| Counters | size of inner spaces | large counters survive low resolution and bold weights |

Legibility is how easily single letters are told apart. Readability is how comfortably long text reads. A geometric sans can be legible on a sign and tiring in a paragraph.

## 5. Words for groups of fonts

- **Typeface:** the design (Garamond). **Font:** one file or style of it (Garamond Italic). In everyday use the words are swapped freely.
- **Family:** all styles of one typeface. **Superfamily:** matching sans, serif and mono under one name (IBM Plex, Source, Noto, Roboto, Fira).
- **Weight:** 100 thin, 200 extra light, 300 light, 400 regular, 500 medium, 600 semibold, 700 bold, 800 extra bold, 900 black.
- **Width:** condensed, normal, extended.
- **Italic** is a separate design with its own letterforms (a, e, f change). **Oblique** is a slanted roman. A browser that lacks the italic file slants the roman itself, which looks wrong: load the real italic.
- **Optical size:** versions drawn for a size range. Text cuts are wider, sturdier and looser; display cuts are finer and tighter. Variable fonts with an `opsz` axis switch automatically.
- **Variable font:** one file holding a range of weights, widths or other axes.

## 6. Reading the numbers from a font file

```bash
python3 scripts/fontinfo.py Font.woff2
```

| Line in the report | Use it for |
|---|---|
| x-height ratio, x to cap | choosing size; comparing two fonts |
| average width | column width for a target line length |
| line metrics, `line-height: normal` | what the browser does if you set no line height; fallback overrides |
| figures | whether numbers line up in tables without `tnum` |
| kerning | whether the font has any |
| opentype features | what you can switch on (see `features.py`) |
| language coverage | whether it can set the languages you need |
| embedding flag, license | whether you may ship it |

The advice at the end of the report turns the numbers into a starting line height and column width.
