# Monochrome

Monochrome means one hue, or none. With hue removed, everything has to be done with lightness, chroma, space, weight and texture. It is the strictest test of a design and often the cleanest result.

## Contents

1. Kinds of monochrome
2. Building the scale
3. Hierarchy without hue
4. Tinted grays
5. One accent
6. State and status without hue
7. Monochrome in dark mode
8. Images, icons, gradients
9. Common mistakes

## 1. Kinds of monochrome

| Kind | What it is | Feels |
|---|---|---|
| Achromatic | pure grays, chroma 0 | neutral, technical, stark |
| Tinted neutral | grays carrying a hint of one hue (chroma 0.005 to 0.02) | refined, quietly branded |
| Single hue | one hue across the full lightness range with real chroma | bold, immersive, poster-like |
| Monochrome plus one accent | any of the above with a single contrasting color used sparingly | focused; the accent gets all the attention |
| Duotone | two colors mapped to shadows and highlights | graphic, editorial |

```bash
python3 scripts/theme.py "#3b82f6" --mono                    # tinted neutrals, ink-colored primary
python3 scripts/theme.py "#3b82f6" --mono --neutral pure     # achromatic
python3 scripts/scale.py "#3b82f6" --style tailwind          # single-hue scale
python3 scripts/harmony.py "#3b82f6" --scheme mono
```

## 2. Building the scale

- **Space the steps by perceived lightness** (OKLCH L), not by HSL lightness or by eye. Nine to twelve steps cover an interface.
- **Steps should be told apart at a glance** where they touch: at least about 0.03 in L for adjacent surfaces, more for anything that carries meaning.
- **Leave headroom.** Do not use the lightest and darkest step for ordinary surfaces and text; keep them for emphasis.
- **Single hue: let chroma breathe.** Peak chroma in the middle steps, low chroma at the light and dark ends. Constant chroma is impossible in gamut and looks artificial.
- **Single hue: allow a small hue drift.** Light steps a few degrees toward yellow, dark steps toward blue or purple (`scale.py --hue-shift`). A scale with a fixed hue can look flat; a drift of 10 to 20 degrees across the whole range still reads as one color.

## 3. Hierarchy without hue

With no color to point at things, use these, roughly in order of strength:

1. **Lightness contrast.** The most important thing gets the most contrast with its surroundings.
2. **Size and weight.** A heavier or larger element reads as more important at the same color.
3. **Fill against outline.** A filled button outranks an outlined one, which outranks plain text.
4. **Space.** Isolation draws attention.
5. **Inversion.** A dark block in a light layout (or the reverse) is the monochrome equivalent of an accent color.
6. **Texture and line.** Hairlines, patterns, grain.

Limit text to three levels: primary, secondary, tertiary. In a light theme that is roughly L 0.2, 0.45 to 0.5, and 0.6 for non-essential text only (0.6 on white is under 4.5:1). More levels turn into mush.

## 4. Tinted grays

Pure gray is rarely the best gray.

- A cool tint (hue 240 to 270) feels crisp and technical. A warm tint (hue 60 to 90) feels paper-like and friendly.
- Keep chroma between 0.005 and 0.02. Above that it stops reading as gray.
- **Tint consistently.** Mixing warm and cool grays in one interface looks like a mistake. `audit.py` shows when a codebase has done this.
- You can raise chroma slightly in the darkest steps (deep navy or deep brown in place of black) for richness.
- Next to a strong brand color, a neutral looks tinted toward the opposite hue. Tinting it toward the brand hue cancels that.

## 5. One accent

- Use it for one job: the primary action, or the current selection, or live data. Not all three.
- Keep it to a few percent of the screen. Its power comes from scarcity.
- In a tinted-neutral scheme, an accent of the same hue is the calmest choice; the complement is the loudest.
- The accent still has to pass contrast, and still must not be the only signal.

## 6. State and status without hue

Strict monochrome has no red for errors and no green for success.

| Need | Monochrome solution |
|---|---|
| Hover, pressed | lightness shift of one step |
| Selected | inverted fill, or a heavier border plus a check mark |
| Focus | a 2px ring in the ink color, offset from the element |
| Disabled | lower contrast plus a not-allowed cursor or label |
| Error | icon and message text, heavier border; the wording carries the meaning |
| Success | check icon and message |
| Charts | lightness ramp for ordered data; patterns, dashes, markers and direct labels for categories |

For most products the honest answer is to keep status colors as the one exception to monochrome. Errors benefit from red. `theme.py --mono` keeps them; drop them only if the design really calls for it.

## 7. Monochrome in dark mode

- Dark gray background, not black; raise surfaces by lightening them.
- The usable lightness range is narrower in dark mode. Plan fewer surface levels (three is plenty).
- Text at L about 0.93, secondary about 0.7, never pure white on pure black.
- Check with APCA: mid-gray on dark gray is exactly where the WCAG 2 ratio is too optimistic.
- Banding shows most in dark monochrome gradients. Add grain.

## 8. Images, icons, gradients

- **Photos:** convert to grayscale, or apply a duotone so they sit in the palette. Full-color photos in a monochrome layout become the accent, which may be what you want.
- **Icons:** one stroke weight, ink color, `currentColor`.
- **Monochrome gradients:** interpolate in OKLab; keep the lightness range small for surfaces (0.03 to 0.08); they band easily, so check and add grain.
- **Duotone:** map the dark color to shadows and the light color to highlights; keep a clear lightness gap between the two or the image loses its form.

## 9. Common mistakes

- Too many grays with too little difference between them
- Secondary text so light that it fails contrast
- Mixing warm and cool grays
- Pure #000 on pure #fff over large areas
- Borders doing the work that spacing or a surface step should do
- Using opacity for gray text: it changes with the background and makes contrast unpredictable. Use solid tokens.
- A "monochrome" design that silently depends on a red error state nobody designed
