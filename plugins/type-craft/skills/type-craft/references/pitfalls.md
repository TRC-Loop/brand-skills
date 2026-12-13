# Pitfalls: symptom, cause, fix

Look up what you see, find why, fix it.

## Contents

1. Text looks wrong
2. Fonts do not load or look different
3. Layout jumps and overflows
4. Features and special characters
5. A font you are building
6. Limits of the scripts

## 1. Text looks wrong

| Symptom | Likely cause | Fix |
|---|---|---|
| Body text feels cramped | line height under 1.4, or lines over 80 characters | line height 1.5; `max-width` from `typecalc.py measure` |
| Body text feels scattered, lines drift apart | line height over 1.7, or a narrow column with loose leading | 1.4 to 1.5; tighter for short lines |
| Headings fall apart into separate lines | body line height inherited by headings | 1.05 to 1.25 for large headings |
| Large headings look loosely spaced | font spaced for text sizes | −0.01 to −0.03em tracking, or the font's display cut or optical size |
| Text looks thin and gray | light weight, low contrast color, or font smoothing overrides | regular weight; remove `-webkit-font-smoothing: antialiased` on light backgrounds if it thins too much; darker color |
| Text looks heavier on dark backgrounds | light text on dark blooms | one weight step lighter or a lower grade; +0.01em tracking |
| All-caps label is hard to read | too small, too tightly or too widely spaced | 13px or more, 0.05 to 0.1em tracking, `case` feature |
| Bold looks smeared, italic looks pushed over | browser synthesized them | load the real files; `font-synthesis: none` to detect |
| Small caps look thin | faked by scaling capitals | use a font with `smcp`, or drop small caps |
| Two fonts at the same size look different in size | different x-heights | `typecalc.py match`; `font-size-adjust` |
| Sans and serif mixed in a line sit unevenly | different x-height and weight | match x-height; pick weights that give equal color |
| A gap inside a word (Te, AV, r.) | font has no kerning, or kerning was stripped or disabled | `kerncheck.py`; keep `kern` when subsetting; `font-kerning: normal` |
| Letters touch or overlap | too much negative tracking | reduce; check the tightest pairs at the largest size |
| Justified text has rivers and big gaps | no hyphenation, narrow column | `hyphens: auto` with `lang`, or left-align |
| A single word alone on the last line | default wrapping | `text-wrap: pretty` or `balance`; a non-breaking space |
| Numbers jiggle when they update | proportional figures | `font-variant-numeric: tabular-nums` |
| Numbers stick up in running text | lining figures in a serif text face | `oldstyle-nums`, if the font has them |
| Everything looks the same | sizes too close, weights too close | fewer sizes with a larger ratio; 400 against 700 |
| The page looks generic | default fonts and template habits | `references/ai-tells.md`; `fontpick.py` |

## 2. Fonts do not load or look different

| Symptom | Likely cause | Fix |
|---|---|---|
| Fallback font shows, web font never does | wrong URL, wrong `font-family` spelling, MIME or CORS error | check the network panel; same origin; names must match exactly |
| Font loads twice | `preload` without `crossorigin` | add `crossorigin` |
| Only one weight works | each file needs its own `@font-face` with its real weight; or a variable font declared without a range | `fontface.py` writes the right values |
| Variable font ignores `font-weight` | `@font-face` lacks `font-weight: 100 900` | declare the range |
| Text invisible for seconds | `font-display` missing or `block` | `swap`, `fallback` or `optional` |
| Text jumps when the font arrives | fallback has different metrics | `fallback.py` |
| Font looks different on Windows and macOS | different rasterizers; mismatched vertical metrics; no hinting | `fontcheck.py` for the metrics; accept the rendering difference |
| Text sits too high or low in buttons | the font's ascent and descent are uneven | `fontinfo.py` shows it; fix with padding, or `text-box-trim` where supported; for your own font, fix the metrics |
| Different line height per browser | `line-height: normal` | set a unitless number |
| Some characters in a different font | missing from the font or cut by the subset | `fontinfo.py` lists coverage; widen the subset |
| ä ö ü ß render in the fallback | Latin subset too small | include U+00A0-00FF |
| A local font with the same name wins | `local()` in `src`, or the user has a different version installed | drop `local()`; use a unique family name |
| Font looks fine locally, not live | file blocked, path case-sensitive, or served from another origin without CORS | check server path, case and headers |
| Warning letter or privacy complaint about fonts | fonts loaded from Google or another third party | self-host; see `web-fonts.md` |

## 3. Layout jumps and overflows

| Symptom | Likely cause | Fix |
|---|---|---|
| Text is cut off at 200% zoom | fixed heights, `overflow: hidden` | `min-height`, padding, let it grow |
| Text does not grow when zooming | viewport units alone | `clamp()` with rem bounds |
| Text does not follow the browser's font size setting | px sizes or px on the root | rem; no px on `html` |
| iPhone zooms in when tapping an input | input font size under 16px | 16px or more |
| Text grows when the phone is rotated | automatic text inflation | `text-size-adjust: 100%` (never `none`) |
| Long German words or URLs break the layout | nothing allows a break | `hyphens: auto` with `lang="de"`, `overflow-wrap: anywhere`, `&shy;` |
| Hero headline wraps into four lines on a phone | fixed large size or steep ratio | fluid scale with a smaller ratio at the small end |
| Fluid text too small on phones, huge on wide screens | no clamp bounds | `scale.py --fluid` |
| Centered tracked text looks off-center | trailing letter-spacing | padding-left equal to the tracking |
| Underlines cut through descenders or sit too close | default underline position | `text-underline-offset: 0.15em`, `text-decoration-thickness: from-font` |

## 4. Features and special characters

| Symptom | Likely cause | Fix |
|---|---|---|
| `font-feature-settings` does nothing | the font lacks the feature, or the subset removed it | `features.py`; keep `--layout-features='*'` |
| One feature switches off when another is added | `font-feature-settings` replaces, never adds | `font-variant-*` properties, or the variable pattern from `features.py --css` |
| Ligatures vanish | `letter-spacing` is not zero (browsers disable them), or `font-variant-ligatures: none` | expected with tracking |
| fi joined across a German compound | standard ligature | `&zwnj;` between the letters |
| Code shows arrows instead of `->` | coding ligatures | `font-variant-ligatures: none` |
| Every a/b turns into a fraction | `frac` applied to a whole paragraph | apply to the fraction only |
| Straight quotes, wrong quote style | typed quotes, wrong or missing `lang` | real characters; `quotes` per language |
| ß becomes SS in uppercase | `text-transform: uppercase` | acceptable in German; use ẞ by hand where names matter |
| Wrong letter shapes for a language | missing `lang` | set `lang`; `locl` then works |
| Stylistic set copied from another font does something else | sets are per font | read the names with `features.py` |
| Screen reader spells out a word | capitals typed in the source | normal case in markup plus `text-transform` |

## 5. A font you are building

| Symptom | Likely cause | Fix |
|---|---|---|
| Glyph is a solid blob, counter filled | hole and outer shape drawn as separate overlapping shapes | combine into one path; `buildfont.py` fixes direction only for contours of one glyph that nest |
| Glyph missing after the build | drawn with strokes, or the file name is not `uXXXX.svg` | outline the strokes; rename; read the script's warnings |
| Glyph upside down or shifted | viewBox not `0 0 WIDTH HEIGHT`, or transforms the script does not know | reset the viewBox; flatten transforms |
| Letters dance on the baseline | drawn at slightly different positions | same baseline y in every file; `fontcheck.py` |
| Round letters look smaller than flat ones | no overshoot | 1 to 3% past the line |
| Rhythm uneven | side bearings set per letter by feel | space from n and o outward (see `font-design.md`) |
| Needs hundreds of kern pairs | spacing is wrong | fix bearings first |
| Kerned too tight after `--suggest` | the model closes gaps fully | scale the values down; look at the preview |
| Clipped at the top on Windows | glyph above winAscent | rebuild with `buildfont.py` (it sets win metrics from the glyphs), or lower the accent |
| Different line height on macOS and Windows | hhea, typo and win metrics disagree | `fontcheck.py` reports it |
| Bold made by adding an outline looks clogged | stroke expansion fills the counters | redraw: widen the letter, keep counters open |
| Looks soft on old Windows screens | no hinting | `ttfautohint`, or accept it |

## 6. Limits of the scripts

Know what the tools cannot tell you, and say so when it matters.

- **`kerncheck.py` uses a geometric model.** It measures white space between outlines in horizontal bands. It does not see the way a designer does, and on fonts that have kerning its figures are observations, not defects. Its suggestions are a first pass.
- **`fontcheck.py` checks construction, not beauty.** A font can pass and still be ugly. It assumes Latin letterforms.
- **`fallback.py` matches average width and line metrics.** Individual lines can still wrap differently. The built-in fallbacks cover Windows and macOS system fonts only.
- **`lint.py` reads CSS text, not the rendered page.** It does not resolve the cascade, variables or computed sizes, so it misses problems hidden behind custom properties and cannot know which rule wins. It does not read CSS-in-JS or utility classes in markup.
- **`fontpick.py` suggests from a fixed catalog** of open-source fonts. Check current availability and the license at the source before shipping, and read the actual file with `fontinfo.py`.
- **`buildfont.py` makes a simple font:** TrueType outlines, no hinting, pair kerning, ligatures, one master. Good for display faces, logos and prototypes; a text family for release belongs in a font editor.
- **`specimen.py` draws outlines without the browser's rasterizer.** Kerning is applied; other features are not. It shows shape and proportion, not exact on-screen rendering.
- **`scale.py` gives starting values** for line height and tracking. Adjust to the font: `fontinfo.py` says how.
- **Without a font file,** every statement about x-height, features or coverage is a guess. Say that you have not read the file.
