---
name: type-craft
description: Choose, size, space, load, check and design type. Use this whenever the user asks about typography, fonts or text styling, such as picking or pairing fonts, alternatives to Inter and other default fonts, a type scale or font sizes (modular scale, golden ratio, fluid clamp), line height, line length, letter-spacing, kerning (which letter pairs fall apart), ligatures, x-height, OpenType features and how to switch them on, small caps, figures, quotes and dashes, hyphenation, serif vs sans serif vs monospace vs semi-monospace, variable fonts, web font loading, @font-face, self-hosting, fallback fonts and layout shift, Google Fonts and GDPR, font licenses, text accessibility, or designing and building a custom font. Also use it when text looks off (cramped, too light, uneven, hard to read, generic or AI-looking, tiny all-caps labels everywhere) or when writing CSS or a design that sets any text, even if the user never says "typography". Not for the color contrast of text or for drawing SVG lettering by hand.
license: MIT
---

# Type craft

Typography is mostly measurable: sizes follow a ratio, line height follows size and line length, fallback fonts can be matched by arithmetic, and a font file says exactly what it can do. This skill measures first, then looks at the result. It also steers away from the handful of fonts and habits that make a page look generated.

Do not pick fonts from memory, and do not type sizes by feel. Run the scripts, read the font file, look at the specimen.

## Workflow

### 1. Ask once, up front

One round, then no more interruptions. Skip what the user already said. If nobody can answer, take the defaults and say which you took.

- **Job:** choose fonts, build a type scale, style existing text, load web fonts, review or fix typography, or design a font.
- **Context:** what the product is, who reads it, tone in two or three words, languages needed (German needs ä ö ü ß and „ “).
- **Fonts:** already decided, or open? If open: serif, sans, mono, or a mix. Any font files on hand?
- **Constraints:** self-hosted (default) or a CDN; licenses allowed (open source only, or paid too); variable fonts allowed.
- **Output:** CSS variables, Tailwind v4, SCSS, JSON or TypeScript.

### 2. Choose fonts on purpose

Read `references/choosing-fonts.md` and `references/classification.md`.

```bash
python3 scripts/fontpick.py --class sans --use ui --tone neutral technical --seed "project name"
python3 scripts/fontpick.py --instead "Inter"
python3 scripts/fontpick.py --pair "Hanken Grotesk"
python3 scripts/fontpick.py --overused
```

**Do not default to Inter, Instrument Sans, Instrument Serif, Space Grotesk, Geist, DM Sans, Poppins, Playfair Display or the rest of `fontpick.py --overused`.** They are good fonts that every generated page already uses, so they say nothing about this project. Use one only when the user names it or the project already ships it. Offer two or three candidates with a reason each, and let the user choose.

When you have the font file, read it before recommending settings:

```bash
python3 scripts/fontinfo.py Font.woff2     # x-height, widths, features, coverage, license, advice
python3 scripts/features.py Font.woff2     # every opentype feature with the css that switches it on
python3 scripts/specimen.py Font.woff2 -o specimen.png
```

Check the license before recommending a font for shipping. `references/licenses.md` explains them in plain words.

### 3. Size and space by calculation

Read `references/sizing.md` and `references/spacing-and-kerning.md`.

```bash
python3 scripts/scale.py --base 16 --ratio 1.25 --down 2 --up 6 --format css
python3 scripts/scale.py --fluid 360:1280 --max-base 18 --max-ratio perfect-fourth --format css
python3 scripts/typecalc.py ratio 16 --ratio golden
python3 scripts/typecalc.py measure --size 17 --chars 66 --font Font.woff2
python3 scripts/typecalc.py leading --size 17 --width 600
python3 scripts/typecalc.py match FontA.woff2 FontB.woff2 --size 16
python3 scripts/typecalc.py distance --meters 3
python3 scripts/kerncheck.py Font.woff2 --preview pairs.png
```

Core numbers: body text 16px or larger, in rem. Lines of 45 to 75 characters. Line height about 1.5 for body, 1.05 to 1.25 for large headings. One scale of 6 to 9 sizes, two or three weights.

### 4. Set the details

Read `references/microtypography.md` for features, ligatures, figures, quotes, dashes, hyphenation and wrapping. Switch on what the font offers and the content needs: tabular figures in tables, real small caps for acronyms, `case` for all-caps lines, the right quotes for the language.

### 5. Load the fonts

Read `references/web-fonts.md`. Self-host by default.

```bash
python3 scripts/fontface.py fonts/ --url /fonts/ --display swap
python3 scripts/fallback.py fonts/Font.woff2
```

**Whenever your answer contains a Google Fonts or Adobe Fonts CDN link, add this note:** loading fonts from that CDN sends every visitor's IP address to the provider. In Germany a court awarded damages for this without consent (LG München I, 20 January 2022, 3 O 17493/20), and it led to waves of warning letters. Self-hosting avoids the transfer. This is not legal advice.

### 6. Check and look

```bash
python3 scripts/lint.py src/            # folder or files: zoom blockers, readability, loading, template habits
awk -f scripts/sizes.awk src/app.css    # quick count of sizes, families, weights
```

Fix every error. For each warning, fix it or be able to say why it stays. Notes are habits to look at; several of them together are what makes a page look generated (`references/ai-tells.md`).

Then render and look: `specimen.py` for a font, a screenshot or preview for a page. Numbers cannot tell you whether the text is pleasant to read.

### 7. Deliver

Give the tokens or CSS in the format asked for, then in a few lines: which fonts and why, what was measured, what the linter found, the license of each font, and anything you could not check (for example no PNG renderer, or no font file to read).

## Designing a custom font

Read `references/font-design.md` first. The loop:

```bash
python3 scripts/buildfont.py glyphs/ -o out/MyFont.ttf          # one svg per glyph, plus font.json
python3 scripts/fontcheck.py out/MyFont.ttf                     # heights, overshoot, bearings, metrics, coverage
python3 scripts/kerncheck.py out/MyFont.ttf --suggest -o kern.json --preview pairs.png
python3 scripts/buildfont.py glyphs/ -o out/MyFont.ttf --kerning kern.json
python3 scripts/specimen.py out/MyFont.ttf -o specimen.png
```

Draw the control letters first (n, o, H, O), get their spacing right, then derive the rest. Kerning comes last and never repairs bad spacing.

## Rules that hold everywhere

- **Never block zoom,** never size text in viewport units alone, never set the root size in px.
- **Do not rely on tiny text.** Under 12px is for legal lines at most.
- **No hairline weights at text sizes.** Light and thin weights are for large display type.
- **Tiny, letter-spaced, all-caps labels are a spice.** One role at most, not above every heading.
- **Capitals need tracking, lowercase does not.** Never letter-space lowercase body text.
- **Tighten large headings slightly, loosen small text slightly.** Nothing in between needs tracking.
- **Emphasis is one thing at a time:** italic or bold, not both, never underline (that means link).
- **Fake nothing.** No synthesized bold, italic or small caps; load the real cut or do without.
- **Every font-family ends in a generic fallback.**
- **State what you measured and what you assumed.**

## Scripts

All in `scripts/`. Python 3.8+. The CSS scripts (`scale.py`, `lint.py`, `typecalc.py` without `--font`, `fontpick.py`, `sizes.awk`) need nothing else. The font scripts need `fontTools` (`pip install fonttools`), plus `brotli` to read or write WOFF2. PNG output needs `rsvg-convert` or `cairosvg`; without them the scripts write SVG and say so.

| Script | Does |
|---|---|
| `fontpick.py` | suggests fonts from a curated catalog, minus the overused defaults |
| `fontinfo.py` | reads a font: proportions, metrics, features, coverage, license, advice |
| `features.py` | lists OpenType features and axes with the CSS that enables each |
| `specimen.py` | draws a specimen sheet from the font's real outlines |
| `scale.py` | builds a fixed or fluid type scale with line heights and tracking |
| `typecalc.py` | size arithmetic: units, ratios, measure, leading, x-height matching, viewing distance |
| `kerncheck.py` | shows which pairs fall apart without kerning; suggests values; draws pairs |
| `fontface.py` | writes `@font-face` rules for self-hosted files |
| `fallback.py` | computes `size-adjust` and metric overrides for a fallback font |
| `lint.py` | lints CSS and HTML typography |
| `sizes.awk` | counts font declarations, dependency-free |
| `buildfont.py` | builds a TTF and WOFF2 from SVG glyphs, with kerning and ligatures |
| `fontcheck.py` | quality checks for a font being designed or shipped |

## References

- `references/fundamentals.md`: anatomy and what each part does for reading
- `references/classification.md`: serif, sans serif, monospace, semi-monospace, display; when to use which
- `references/choosing-fonts.md`: how to pick and pair, the overused list, evaluating a font
- `references/sizing.md`: how to calculate sizes, scales, golden ratio, fluid type, line height, measure
- `references/spacing-and-kerning.md`: kerning, tracking, word and line spacing
- `references/microtypography.md`: OpenType features, ligatures, figures, punctuation, hyphenation, wrapping
- `references/web-fonts.md`: formats, self-hosting, GDPR, loading, subsetting, variable fonts, fallbacks
- `references/licenses.md`: font licenses explained simply
- `references/accessibility.md`: zoom, text spacing, sizes, readers with low vision or dyslexia
- `references/ai-tells.md`: typographic habits that make a page look generated, and what to do instead
- `references/font-design.md`: designing and building your own typeface
- `references/pitfalls.md`: symptom, cause, fix
