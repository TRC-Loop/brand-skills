# Designing a custom font

How to design a typeface that works, and how to turn drawings into a font file with the scripts here. Type design is slow, precise work: a basic Latin text face is a few hundred glyphs and months of refinement. A display face, a logo alphabet or a small icon-like set is a realistic project. Say so honestly when the user asks.

## Contents

1. Before drawing
2. The metrics frame
3. Proportions and the first letters
4. Stems, contrast and weight
5. Optical corrections
6. Deriving the alphabet
7. Spacing
8. Kerning
9. Figures, punctuation, accents
10. Ligatures and features
11. Building the font file
12. Checking and testing
13. Weights, italics, variable fonts
14. Tools and release

## 1. Before drawing

Answer these first. They decide almost everything.

- **Job:** text at small sizes, headlines, a logo, an interface, a game? Text faces need sturdiness and open spacing; display faces can be tight and detailed.
- **Size range:** the smallest size it must work at.
- **Voice:** two or three words. Then a reference class: humanist, geometric, grotesque, old-style, slab, monospace.
- **Character set:** capitals only? Basic Latin (about 95 glyphs)? German and Western European (about 220)? Decide now, it sets the workload.
- **One idea.** A typeface has one distinctive idea (a stroke ending, a proportion, a curve tension) applied consistently. Several ideas make a ransom note.

Start on paper or with rough shapes for a handful of letters (n o H O a e g s), not with A to Z in order.

## 2. The metrics frame

Every glyph is drawn in the same vertical frame. Fix it before drawing.

| Value | Typical (1000 units per em) | Notes |
|---|---|---|
| Units per em | 1000 | 1000 is the convention for new fonts; 2048 for TrueType tradition |
| Ascender | 720 to 800 | top of b d h k l; usually above cap height |
| Cap height | 660 to 720 | top of H |
| x-height | 450 to 540 | top of x. The single most important decision |
| Baseline | 0 | |
| Descender | −180 to −240 | bottom of p q g y |
| Overshoot | 8 to 15 | rounds go this far past flat lines |

- x-height to cap height: about 0.66 to 0.75. Larger for interface and small-size fonts, smaller for elegant text faces.
- Ascender + descender (as positive numbers) should come to roughly 1.0 to 1.2 em. That sum is the font's natural line height.
- Leave room for accents above capitals (Ä, É): they extend past the ascender. Windows clips anything outside the win metrics; `buildfont.py` sets those from the tallest and lowest glyph.

In `font.json` for `buildfont.py`:

```json
{
  "family": "My Sans", "style": "Regular",
  "unitsPerEm": 1000, "ascender": 780, "descender": -220,
  "xHeight": 500, "capHeight": 700, "lineGap": 0, "weight": 400
}
```

## 3. Proportions and the first letters

Draw the control letters first. Everything else derives from them.

- **n** defines the lowercase: stem weight, arch shape, how the arch joins the stem, width, side bearings of straight sides.
- **o** defines round shapes: curve tension, stress angle, overshoot, side bearings of round sides.
- **H** and **O** do the same for capitals.
- Then **a e s g**: the most frequent and the most characterful. If these work, the font works.

Widths:

- Lowercase n is roughly 0.5 to 0.6 em wide including bearings; o is about the same or slightly wider.
- Capitals come in width groups. In classical (humanist) proportions: wide O Q C G D, medium H N T U A V, narrow E F L B P R S. In modern (grotesque) proportions the widths are more even.
- m is not two n: its arches are narrower. w is not two v.

Test the control letters as words immediately: "nonono", "HOHOHO", "noon", "hobo". Look at rhythm, not at single letters.

## 4. Stems, contrast and weight

- **Stem width** sets the weight. For a regular text weight, vertical stems are about 0.08 to 0.10 em (80 to 100 units of 1000) in lowercase.
- **Capitals need heavier stems** than lowercase, about 5 to 12% more, because they are larger and would look light.
- **Horizontals are thinner than verticals,** even in a "monoline" sans: about 85 to 92% of the stem. Equal strokes look heavier horizontally.
- **Round strokes are thicker than straight ones** at their widest point, about 5 to 8% more, because a curve only reaches full width at one spot.
- **Diagonals:** in V, the thick diagonal is slightly thinner than a vertical stem; where strokes meet (the vertex of V, the joins of M, N, W), cut ink traps or thin the strokes so the join does not clog.
- **Joins thin out:** where the arch of n meets the stem, and the bowl of b meets its stem, the stroke narrows. A join at full weight makes a dark blob.
- **Contrast** (thick to thin ratio) defines the style: about 1.1 to 1.3 for low-contrast sans, 2 to 4 for text serifs, 8 and up for didones.

Consistency matters more than the exact values. Measure, do not guess: every straight lowercase stem the same width, every capital stem the same.

## 5. Optical corrections

Geometry lies. The eye sees things differently from the ruler, so type corrects for it.

| Correction | Rule |
|---|---|
| Overshoot | round and pointed shapes extend 1 to 3% past flat ones at top and bottom (o above x, O above H, the apex of A, the vertex of V below the baseline). Without it they look too small |
| Horizontal stroke weight | thinner than verticals (section 4) |
| Crossbars | the bar of H, E, B, e sits slightly above the mathematical middle, or the letter looks top-heavy |
| Top and bottom | the top halves of B, S, 8, 3, X are slightly smaller than the bottom halves. Flip your S upside down to check |
| Circles | a perfect circle looks squashed; type o is slightly taller than wide or squarish in its curves |
| Verticals in round letters | the thickest part of o sits slightly below center in old-style, at center in modern |
| Pointed apex | A, V, W, M points are cut flat or extended past the line; a mathematically sharp point looks short |
| Dots | the dot of i is larger than the stem width, about 1.1 to 1.3 times, and sits high enough to stay clear |
| Punctuation | periods and commas are heavier than the stem so they survive small sizes |

`fontcheck.py` measures overshoot and flags round letters that do not reach past the flat height.

## 6. Deriving the alphabet

Build letters from the control letters, in groups that share parts.

| From | Derive |
|---|---|
| n | h m u r, then i l (stems), j, the stem side of b d p q k |
| o | c e, the bowls of b d p q, then a g (if single-story) |
| n and o together | a (two-story), s (hardest: draw, flip, compare), f t |
| v | w y, x k z |
| H | I E F L T, then U, the stems of B D P R K N M |
| O | C G Q, the bowls of D B P R, S |
| V | A W, X Y, M N, Z |

Rules while deriving:

- Reuse measurements, not shapes. Copy stem widths and curve tension; redraw the letter so it looks right.
- Related letters must feel related: b d p q are not rotations of one shape in most designs (the joins differ), but they should look like family.
- Keep checking words, not letters: "hamburgefonstiv", "Handgloves", "adhesion", "nicotine" contain most shape combinations.

## 7. Spacing

Spacing is half the design. A well-drawn font with bad spacing reads worse than a plain font with good spacing.

Each glyph has a left and a right side bearing. Set them so the white between letters matches the white inside them.

Method:

1. **Start with n and o.** Set the bearings of n so that "nnnn" has an even rhythm: the gap between two n looks like the same amount of white as the counter inside n. The left bearing of n (straight stem) is usually a bit larger than the right (arch side).
2. **Set o** in "nnonn" and "noonoon" until o sits evenly. Round sides need less bearing than straight sides: roughly half to three quarters.
3. **Capitals with H and O** the same way: "HHHH", "HHOHH", "HOOH".
4. **Copy by shape.** Every straight side gets the n (or H) straight bearing, every round side the o (or O) round bearing, then adjust:

| Side shape | Bearing relative to a straight stem |
|---|---|
| Straight stem (n left, l, H) | 100% |
| Arch side (n right, h, m) | slightly less, about 90% |
| Round (o, c left, e, b right) | 50 to 75% |
| Diagonal (v, w, y, A, V) | very small, near 0 to 25% |
| Open side (c right, r right, T, L right, f right) | small, judged by eye |

5. **Test every letter** between controls: "nnann nnbnn nncnn" and "ooaoo oobo ooco", capitals between H and O.
6. **Space the font tighter for display, looser for text.** A text face needs more room than looks right at large size.
7. **The word space** is about 0.2 to 0.3 em, close to the width of i or the counter of n.

Symmetric letters (o, O, H, x, v, 0, 8) have equal left and right bearings in an upright font. `fontcheck.py` lists the ones that do not.

## 8. Kerning

Kern last, after spacing is as good as it can get. If you need more than a few hundred pairs for basic Latin, the spacing is wrong.

```bash
python3 scripts/kerncheck.py out/MyFont.ttf --suggest -o kern.json --preview pairs.png
python3 scripts/buildfont.py glyphs/ -o out/MyFont.ttf --kerning kern.json
```

- The script measures every classic problem pair against the font's own rhythm and proposes values. They are a first pass: render, look, adjust. Put final values into `font.json` under `"kerning"`.
- Kern only what needs it. Typical for a sans: about −40 to −90 units (of 1000) for AV, AT, To, Ty; −20 to −50 for rounder pairs; −60 to −110 for T. V. Y. and similar.
- Never kern so tight that letters touch, unless that is the style.
- Kern pairs with punctuation and quotes; they are noticed most.
- See `spacing-and-kerning.md` for the full list of pairs and why they fail.

In professional tools, kerning is done with classes (all letters with a left side like o behave the same). `buildfont.py` takes plain pairs, which is enough for small sets.

## 9. Figures, punctuation, accents

- **Figures:** design 0 to 9 as a set. Default lining figures at about cap height or slightly below. For interfaces make them tabular: all ten the same advance width, with 1 given a foot or wide bearings. 0 must differ from O (narrower, or slashed).
- **Punctuation:** period and comma from the i-dot. Colon and semicolon stack them at x-height. Quotes are raised commas. Hyphen sits at half x-height, en dash about 0.5 em wide, em dash about 0.8 to 1 em.
- **Accents:** draw each mark once (acute, grave, circumflex, dieresis, tilde, ring, caron, cedilla) and compose the accented letters. Marks over capitals are flatter than over lowercase. German needs ä ö ü Ä Ö Ü ß and ideally ẞ.
- **ß** is a letter of its own: an ascender stem flowing into a round right side like s or 3. Do not build it as a B.
- **@ & € § %** take longer than expected. Leave them for last, but do not leave them out if the font is for real text.
- **Space, non-breaking space, .notdef** must exist. `buildfont.py` adds a space and a .notdef box if they are missing.

## 10. Ligatures and features

- **fi, fl, ff** are needed only when the hook of f collides with the next letter. If your f is narrow enough, skip them. If you draw them, the result must look like the letters, joined.
- A ligature for `buildfont.py` is a file named by its sequence: `u0066_u0069.svg` replaces f followed by i through the `liga` feature.
- Anything beyond pair kerning and ligatures (small caps, stylistic sets, tabular figure features, contextual alternates) needs feature code written in a font editor.

## 11. Building the font file

`buildfont.py` turns a folder of SVG drawings into a TTF and WOFF2.

**One SVG per glyph**, named by Unicode code point in hex:

```
glyphs/
├── font.json
├── u0041-A.svg          capital A (anything after the dash is ignored)
├── u0061-a.svg          lowercase a
├── u00E4.svg            ä
├── u002E-period.svg
└── u0066_u0069-fi.svg   ligature for f + i
```

Names use code points because file systems on macOS and Windows cannot tell `a.svg` from `A.svg`.

**The drawing frame:** every file has `viewBox="0 0 WIDTH HEIGHT"`.

- HEIGHT is ascender minus descender (1000 with the example metrics: 780 + 220). The same in every file.
- The baseline is at y = ascender (780 from the top). Cap height is at y = ascender − capHeight (80). x-height at y = ascender − xHeight (280). The descender line is the bottom edge.
- WIDTH is the advance width of that glyph. The empty space left and right of the shape is its side bearings. To change spacing, change the viewBox width or move the shape.
- Any other viewBox height is scaled to fit, so you can draw at 100 units tall if you prefer.

**Shapes must be filled outlines.** A font stores filled contours, not strokes. If you drew with strokes, convert them first (Inkscape: Path > Stroke to Path; Illustrator: Object > Path > Outline Stroke; Figma: Outline Stroke). The script warns and skips stroked shapes. Holes (the counter of o) work with either fill rule; the script fixes contour direction.

```bash
python3 scripts/buildfont.py glyphs/ -o out/MySans-Regular.ttf
```

The script writes the TTF, and a WOFF2 next to it when the `brotli` package is installed. It reports skipped files and kerning pairs it could not apply. The `svg-craft` skill, if available, helps with drawing clean outlines.

Limits: TrueType outlines only, no hinting, pair kerning and ligatures only, no accents composed from parts, one master. For a real release, move the outlines into a font editor.

## 12. Checking and testing

```bash
python3 scripts/fontcheck.py out/MySans-Regular.ttf
python3 scripts/fontinfo.py out/MySans-Regular.ttf
python3 scripts/specimen.py out/MySans-Regular.ttf -o specimen.png --text "Hamburgefonstiv"
python3 scripts/kerncheck.py out/MySans-Regular.ttf --preview pairs.png
```

`fontcheck.py` reports: missing basic glyphs, empty glyphs, letters off the baseline, uneven heights, missing or excessive overshoot, lopsided bearings on symmetric letters, round letters spaced wider than straight ones, word space out of range, figures that will not align, line metrics that differ between platforms, clipping on Windows, no kerning.

Then test by eye, which no script replaces:

- **At the target size,** on an ordinary screen, not zoomed in.
- **In text:** a paragraph in the language it is for. Squint: the block should be an even gray with no dark spots (too tight, too heavy) and no light spots (too loose, too thin).
- **Proof strings:** "nnnonnn", "HHHOHHH", each letter between n and o, each capital between H and O; "hamburgefonstiv"; pangrams; all caps; figures in a table.
- **Upside down and mirrored** to see shapes instead of letters.
- **Next to a font you trust** of the same class, same x-height.
- **Small and large.** Details that look good at 200px vanish at 14px, and the reverse.
- **Dark mode:** white on black looks bolder and tighter.

## 13. Weights, italics, variable fonts

- **Bold is not a thicker outline.** Stems grow, counters must stay open, so the letter gets wider, joins get thinner relative to stems, and spacing gets tighter. x-height often rises slightly.
- **Italic is a separate design:** slanted 8 to 14 degrees, narrower, with cursive forms (a, e, f, g change). A mechanically slanted roman (oblique) needs correction of the curves at least.
- **Variable fonts** interpolate between masters (for example light and bold). Masters must have the same number of points in the same order on every glyph. That is editor work.
- Draw the regular first and finish it. Then the extremes.

## 14. Tools and release

| Tool | License | Good for |
|---|---|---|
| Glyphs (macOS) | paid | the standard for professional work |
| FontLab | paid | cross-platform professional editor |
| FontForge | open source | free, complete, dated interface |
| Fontra | open source | browser-based, variable fonts |
| Birdfont | free for OFL fonts | simple editor |
| fontTools, fontmake | open source | building and inspecting from the command line; what these scripts use |
| Inkscape, Figma, Illustrator | | drawing outlines to feed `buildfont.py` |

Before release:

- Name table complete: family, style, version, designer, license.
- License chosen (see `licenses.md`); the OFL for open source.
- Vertical metrics agree across hhea, typo and win (`fontcheck.py`).
- Hinting: unhinted TrueType fonts look fine on macOS, phones and high-resolution Windows screens, and slightly soft on old low-resolution Windows. `ttfautohint` adds automatic hinting.
- WOFF2 for the web; `fontface.py` and `fallback.py` for the CSS.
- A specimen (`specimen.py`) and a test page with real text.
