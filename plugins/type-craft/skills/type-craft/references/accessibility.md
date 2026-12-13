# Accessible type

Text that many people can read, and that readers can adjust.

## Contents

1. What WCAG requires of text
2. Zoom and resizing
3. Sizes
4. Text spacing
5. Font choice
6. Layout of text
7. Language and markup
8. User preferences
9. Checks

## 1. What WCAG requires of text

| Criterion | Level | Requirement |
|---|---|---|
| 1.4.4 Resize text | AA | text can be resized to 200% without loss of content or function |
| 1.4.10 Reflow | AA | at 320 CSS px wide (400% zoom on a 1280 screen) content reflows into one column without two-way scrolling |
| 1.4.12 Text spacing | AA | nothing is lost when the user sets line height 1.5, paragraph spacing 2 times the font size, letter spacing 0.12em, word spacing 0.16em |
| 1.4.5 Images of text | AA | use real text, not pictures of text (logos excepted) |
| 1.4.3 Contrast | AA | 4.5:1 for text, 3:1 for large text (see the color skill) |
| 1.4.8 Visual presentation | AAA | lines no longer than 80 characters, not justified, line spacing at least 1.5 in paragraphs, text resizable to 200% without horizontal scrolling |
| 3.1.1, 3.1.2 Language | A, AA | page language and language of passages are marked |

WCAG sets no minimum font size. The sizes below are practice, not law.

## 2. Zoom and resizing

Three different user actions must all work:

- **Browser zoom** (Ctrl +): scales everything. Works unless you block it.
- **Text-only zoom / default font size setting:** changes the root font size. Works only for sizes in rem, em or %.
- **Pinch zoom on phones.**

Rules:

- **Never** `user-scalable=no` or `maximum-scale=1` in the viewport tag. `lint.py` reports it as an error.
- **Never** `text-size-adjust: none`. Use `100%`.
- **Font sizes in rem.** Px sizes ignore the user's default size setting.
- **No px on the root:** `html { font-size: 16px }` overrides the user's choice. Leave it out or use `100%`.
- **Viewport units never alone.** `font-size: 4vw` does not grow with zoom at all. Inside `clamp()` with rem bounds and a rem + vw middle it works, as long as the maximum is at most 2.5 times the minimum; beyond that, zoom cannot reach 200% at some window widths.
- **Containers must grow with the text.** No fixed heights on elements that hold text. Use `min-height` and padding. Test at 200% zoom and with a 24px default font size.
- Media queries in em respond to the user's font size; px ones do not.

## 3. Sizes

| Text | Size |
|---|---|
| Body | 16px (1rem) or more; 18 to 20px for long reading |
| Secondary text, captions | 14px, not below 12px |
| Legal lines | 12px at the least |
| Interface labels, buttons | 14 to 16px; touch targets at least 24 by 24 CSS px (WCAG 2.2), better 44 |
| Input fields on phones | at least 16px, or iOS zooms the page on focus |

The right size depends on the font's x-height (`typecalc.py match`) and on viewing distance (`typecalc.py distance`). Older readers need more: by 60, the eye lets in about a third of the light it did at 20.

## 4. Text spacing

Design with the 1.4.12 values in mind and nothing can break:

- Line height near 1.5 for paragraphs. Unitless.
- Space between paragraphs, not just a line break.
- No fixed-height boxes; no `overflow: hidden` on text containers; no text in pseudo-elements that cannot grow.
- Do not set `letter-spacing` and `word-spacing` with `!important`; users override them with their own style sheets and extensions.

Test: apply this bookmarklet-style CSS and look for clipped or overlapping text.

```css
* { line-height: 1.5 !important; letter-spacing: 0.12em !important; word-spacing: 0.16em !important; }
p { margin-bottom: 2em !important; }
```

## 5. Font choice

What research and practice agree on:

- **Familiar, plain letterforms read fastest.** Unusual display fonts slow everyone.
- **Distinct letters:** I, l, 1 and O, 0 and rn against m should differ. Matters most for people with low vision and for anything typed back (codes, addresses).
- **Open apertures, generous x-height, moderate stroke contrast, regular weight.** Humanist sans serifs and sturdy text serifs do well.
- **Not too light, not too tight.** Thin weights and tight tracking fail first.
- **Italics and all capitals** in long runs are harder for everyone.
- Fonts designed with low vision in mind (Atkinson Hyperlegible) apply these principles strictly and are a safe choice.

Dyslexia: there is no good evidence that special "dyslexia fonts" help by their letter shapes. What helps is larger size, more letter and line spacing, shorter lines, left alignment, plain language, and letting people use the font they are used to. Do not promise more than that.

Serif or sans serif: on current screens neither is reliably more legible. Choose by quality and fit.

## 6. Layout of text

- Left-aligned, ragged right. Justified text creates uneven word gaps that are hard for many readers.
- Lines of 45 to 75 characters; never more than 80 for body text.
- Paragraphs short, headings frequent and descriptive.
- Do not center paragraphs.
- Enough contrast, but for long reading avoid pure white on pure black: bright text on black blooms for people with astigmatism.
- Do not put text over busy images without a solid or strongly blurred backing.
- Animated or scrolling text must be pausable.
- Underline links in running text, or give them another non-color cue.

## 7. Language and markup

- `<html lang="de">` and `lang` on passages in another language. It drives hyphenation, quotes, the right glyph variants and screen reader pronunciation.
- Real headings (`h1` to `h6`) in order, not bold paragraphs. Real lists. Real `<em>` and `<strong>` where emphasis carries meaning.
- Real text, not images of text. Icon fonts need text alternatives and break when users override fonts; prefer SVG.
- `text-transform: uppercase` on normally written text, not capitals typed into the source: some screen readers spell out capitalized words.
- Letter-spaced text should use `letter-spacing`, never spaces between letters.
- Do not use Unicode "fancy text" (mathematical bold, script letters) for styling. Screen readers read it as symbols or skip it.
- `font-display: swap` or `optional`, so text is visible while fonts load.

## 8. User preferences

- Respect the default font size (rem).
- Users may force their own fonts or spacing. A layout that survives 1.4.12 survives that.
- `prefers-reduced-motion`: no animated text effects.
- `prefers-contrast: more`: heavier weight for thin text, stronger borders.
- `forced-colors`: text takes system colors; do not rely on background images of text.
- Reader modes take your markup and drop your CSS: semantic markup is what remains.

## 9. Checks

```bash
python3 scripts/lint.py src/
```

Errors it reports: zoom blocked in the viewport tag, `text-size-adjust: none`, font sizes in viewport units alone. Warnings: fluid ranges too steep for 200% zoom, px on the root, text under 12px, tight line height on body text, hairline weights at text sizes, overlong lines.

By hand:

1. Zoom to 200% and to 400% at a 1280px window. Everything readable, no horizontal scroll, nothing cut off.
2. Set the browser's default font size to 24px. Text grows, layout holds.
3. Apply the text spacing test from section 4.
4. Read the page on a phone outdoors.
5. Listen to it with a screen reader for a minute.
