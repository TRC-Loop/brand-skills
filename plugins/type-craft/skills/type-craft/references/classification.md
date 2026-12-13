# Classification: serif, sans serif, monospace and the rest

Classes describe structure. Structure predicts where a font works.

## Contents

1. Serif
2. Sans serif
3. Slab serif
4. Monospace
5. Semi-monospace
6. Display, script and others
7. Which class for which job
8. System font stacks

## 1. Serif

Letters with small finishing strokes. Serifs and stroke contrast give words a strong horizontal flow, which suits long reading.

| Style | Look | Examples (open source) | Use |
|---|---|---|---|
| Old-style (humanist, garalde) | diagonal stress, low to medium contrast, bracketed serifs, small x-height | EB Garamond, Crimson Pro, Alegreya, Vollkorn, Libre Caslon | books, long articles, anything literary |
| Transitional | nearly vertical stress, more contrast, sharper serifs | Source Serif 4, Libre Baskerville, Newsreader, Spectral, STIX Two | news, reports, general body text; the safest serif class on screens |
| Didone (modern) | vertical stress, extreme contrast, hairline unbracketed serifs | Bodoni Moda, Gloock | large headlines, fashion, luxury. Hairlines vanish at text sizes |
| Glyphic, flared | strokes that flare at the ends, chiseled feel | Cinzel (capitals), Marcellus | titles, inscriptions |

Screen notes: choose serifs with sturdy thin strokes and a moderate x-height for body text. Old-style faces need 1 to 2px more than a sans to look the same size.

## 2. Sans serif

No serifs, usually low contrast.

| Style | Look | Examples (open source) | Use |
|---|---|---|---|
| Grotesque | 19th-century, slightly irregular, some contrast, quirky details | Schibsted Grotesk, Libre Franklin, Archivo, Work Sans | headlines, editorial, brands that want some grit |
| Neo-grotesque | uniform, neutral, closed apertures, horizontal terminals | Hanken Grotesk, Host Grotesk, Public Sans | interfaces, corporate, anywhere type should disappear |
| Geometric | built from circles and straight lines, single-story a | Albert Sans, Jost, Urbanist, Red Hat Display | logos, headlines, short text. Tiring in long paragraphs; o, a, e look alike |
| Humanist | proportions of written letters, open apertures, real italics | Source Sans 3, Fira Sans, Alegreya Sans, Atkinson Hyperlegible | body text, small sizes, signage, accessibility. The most readable sans class |

Neo-grotesques are the default of the last decade, which is exactly why Inter, Roboto and Helvetica-likes now look generic. A grotesque or humanist sans does the same job with more character.

## 3. Slab serif

Heavy, block-like serifs with low contrast. Sturdy at every size.

- **Geometric slabs** (Zilla Slab, Aleo): modern, friendly.
- **Clarendons** (Besley): bracketed slabs with ball terminals, warm and retro.
- **Humanist slabs** (Bitter): made for comfortable screen reading.

Use for headlines with weight, or body text that must survive poor screens.

## 4. Monospace

Every character has the same advance width. That is a constraint from typewriters and terminals: the i is stretched with wide serifs and the m is squeezed.

- **Good for:** code, terminals, tabular data that must align by character, text where every character matters (keys, IDs, hashes), plain-text alignment.
- **Bad for:** running text. Uneven density and wide letter spacing slow reading and take about 20 to 30% more room.
- **As a style:** monospace says "technical", "raw" or "typed". As labels and captions on a marketing page it has become a cliché (see `ai-tells.md`). Use it where it has a job.

What to look for in a coding font: clear 0 O, 1 l I, distinct brackets and punctuation, a comfortable width, real italics if you want them for comments. Coding ligatures (`=>`, `!=`) are a taste; they must be optional.

Styles: grotesque monos (Commit Mono, Source Code Pro, Spline Sans Mono), humanist monos (Fira Code, Sometype Mono), typewriter monos (IBM Plex Mono, Courier Prime), pixel monos (Departure Mono).

A monospace still benefits from kerning-free, hint-friendly design: `kerncheck.py` reports that kerning does not apply.

## 5. Semi-monospace

Fonts between monospace and proportional. They keep the typewriter voice and fix its worst spacing.

| Kind | How it works | Examples |
|---|---|---|
| Duospace | all characters one width, except a few wide ones (m, w, M, W) that get one and a half cells | iA Writer Duo |
| Quasi-proportional | three or four fixed widths: narrow for i and l, wide for m and w | iA Writer Quattro |
| Texture healing | stays on the monospace grid, but neighbors trade space where one letter is cramped and the next has room | Monaspace |
| Variable mono-to-sans | one font with an axis from monospace to proportional | Recursive |
| Proportional typewriter | a typewriter design with normal proportional spacing | Courier Prime Sans, the proportional cuts of Input (Input needs a paid license for publishing) |

Use them for writing apps, notes, long-form text that wants a draft or technical feel, and interfaces that mix code and prose. Do not use them where columns must align by character: only true monospace guarantees that (texture healing does keep the grid).

## 6. Display, script and others

- **Display:** any font drawn for large sizes. Tight spacing, fine details, strong personality. Never for body text. Under about 24px it breaks.
- **Script:** based on handwriting or calligraphy. Never in all capitals, never letter-spaced (the connections break).
- **Blackletter:** gothic scripts. Mastheads and certificates. Carries strong historical baggage in German contexts, so use with care.
- **Handwriting, comic:** informal. One short line at most.
- **Pixel, bitmap:** only at exact multiples of their native size.
- **Symbol and icon fonts:** prefer SVG icons; icon fonts fail with font blockers and screen readers.

## 7. Which class for which job

| Job | First choice | Also works | Avoid |
|---|---|---|---|
| App or dashboard ui | neo-grotesque or humanist sans | grotesque | didone, script, light weights |
| Long articles | transitional or old-style serif, humanist sans | slab | geometric sans, monospace |
| Marketing headlines | grotesque, geometric, display serif, slab | didone at large sizes | text faces set huge without tightening |
| Data tables, prices | sans with tabular figures | monospace for IDs and code | proportional oldstyle figures |
| Code | monospace | texture-healing mono | proportional fonts |
| Notes, writing apps | semi-monospace, humanist sans, text serif | monospace | display faces |
| Small print, captions | humanist sans with large x-height and open apertures | sturdy transitional serif | high contrast, small x-height, thin weights |
| Signage, slides seen from afar | humanist or grotesque sans, medium weight | slab | condensed, thin, script |
| Logos | anything, drawn or adjusted by hand | | an untouched default font |

## 8. System font stacks

No download, no layout shift, no license question, and the text matches the platform. Good for body text of apps and tools.

```css
/* interface sans */
font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Noto Sans", "Helvetica Neue", Arial, sans-serif;

/* humanist sans */
font-family: Seravek, "Gill Sans Nova", Ubuntu, Calibri, "DejaVu Sans", source-sans-pro, sans-serif;

/* transitional serif */
font-family: Charter, "Bitstream Charter", "Sitka Text", Cambria, serif;

/* old-style serif */
font-family: "Iowan Old Style", "Palatino Linotype", "URW Palladio L", P052, serif;

/* monospace */
font-family: ui-monospace, "Cascadia Code", "Source Code Pro", Menlo, Consolas, "DejaVu Sans Mono", monospace;
```

Limits: you do not control the exact look, metrics differ per platform, and `system-ui` can pick an unsuitable font for some languages. Test on the platforms that matter.
