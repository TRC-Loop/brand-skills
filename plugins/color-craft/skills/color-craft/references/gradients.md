# Gradients

## Contents

1. Interpolation space
2. Choosing the colors
3. Stops and easing
4. Fades and scrims
5. Banding
6. Grain
7. Multi-color, mesh and aurora backgrounds
8. Text on gradients
9. Gradients that look generated
10. Recipes
11. Checklist

## 1. Interpolation space

A gradient is a path between colors. The space decides which colors lie on that path.

| Space | Path | Result | Use for |
|---|---|---|---|
| sRGB | straight line in screen values | midpoints darker and duller; complementary pairs pass through gray | legacy only |
| OKLab | straight line in perceptual space | even lightness, no hue detour, chroma dips a little between distant hues | the default: fades, two related colors, light to dark |
| OKLCH | arc around the hue wheel | keeps chroma high, passes through the hues in between | vivid blends between different hues; rainbows |

How to choose:

- Hues less than about 60 degrees apart: OKLab and OKLCH look alike. Use OKLab.
- Far-apart hues, and you want it vivid: OKLCH. Check which hues it passes through; blue to yellow goes through green on the short way round, through pink and red on the long way (`--hue longer`).
- Far-apart hues, and you want a direct blend with no extra hues: OKLab, and accept a quieter middle, or add a middle stop.
- One end is gray, white or black: OKLab. In OKLCH a gray has no real hue, and some implementations invent one.

`gradient.py --preview sheet.png` draws all three so you can compare, and warns about gray middles and hue detours.

## 2. Choosing the colors

- **Neighboring hues blend cleanly** (analogous, 20 to 60 degrees apart). Complementary pairs need help: a middle stop or OKLCH.
- **Give the gradient a lightness direction.** A gradient where both ends have the same lightness looks flat and vibrates; one that gets lighter toward a corner reads as light falling on a surface.
- **Lighter end toward the light source,** usually the top or top left.
- **Small differences look expensive.** For ui surfaces, shift lightness by 0.03 to 0.08 and hue by 10 to 20 degrees. Big rainbow sweeps belong in hero art, not behind text.
- **Match chroma.** A vivid color fading into a dull one looks dirty. Keep chroma similar, or fade chroma deliberately toward a neutral.
- **Shift hue as you darken:** shadows a little cooler (toward blue or purple), highlights a little warmer (toward yellow). This is why hue-shifted scales look richer than pure lightness ramps.

## 3. Stops and easing

- **Two stops are often enough** when the browser interpolates in OKLab or OKLCH.
- **Baked stops** reproduce the perceptual path anywhere (older browsers, SVG, canvas, native): `gradient.py --stops 9` writes them. Between baked stops the renderer interpolates in sRGB, which is fine when the stops are close. Use 7 to 9 for most gradients, 12 or more for long hue arcs.
- **Linear gradients show an edge** where they start and end, because the eye is sensitive to sudden changes in slope (Mach bands). Ease the ends: `--ease smooth` distributes the change along a smoothstep curve.
- **Hard stops** (two stops at the same position) make stripes: `#f00 0 50%, #00f 50% 100%`.
- **Midpoint hints** (`red, 30%, blue`) move the halfway point without adding a color.
- **Angle:** for subtle surface gradients use vertical or a slight diagonal. Remember that `to bottom right` depends on the box's aspect ratio; an explicit angle does not.

## 4. Fades and scrims

- **Never fade to the keyword `transparent` across colors.** It means transparent black, and some renderers pass through gray on the way. Fade to the same color with alpha 0: `rgb(0 0 0 / 0)` for a black scrim, the surface color at alpha 0 for a content fade.
- **A linear alpha ramp has a visible edge.** Use an eased scrim: `gradient.py "#000" --scrim --angle 180` produces nine alpha stops along a smoothstep curve.
- **Scrim strength for text over photos:** the text must pass contrast against the lightest spot behind it. Usually alpha 0.5 to 0.7 behind the text, fading to 0.
- **Content fades** (scroll edges) should use the exact surface color, taken from the token, or the fade will show as a tinted band in dark mode.

## 5. Banding

Banding is visible steps in a gradient. An 8-bit channel has 256 levels; a gradient that covers few levels over many pixels shows each level as a stripe.

- **Worst cases:** dark gradients, low-contrast gradients, large areas, near-grays. A fade from L 0.20 to 0.15 over 1600px has only a few dozen distinct colors, so each band is tens of pixels wide.
- `gradient.py --length 1600` estimates the band width and warns above 4px.
- **Fixes, in order:** add grain (section 6); increase the difference between the ends; make the gradient shorter; add a slight hue shift so the three channels step at different places; use a radial or angled gradient so bands are not aligned with the screen edges.
- Video and image compression make banding worse. For exported images use PNG, or dither.

## 6. Grain

A little noise hides banding and gives flat color a physical feel.

- **Keep it subtle:** opacity 0.04 to 0.10 with `mix-blend-mode: overlay` or `soft-light`. If you notice the grain before the color, it is too strong.
- **Monochrome noise** for a neutral film look. Colored noise looks like a broken display.
- **Fine grain:** `baseFrequency` 0.6 to 0.9 with `feTurbulence type="fractalNoise"`. Lower values give blotches, not grain.
- **Cost:** an SVG filter over a large area is repainted on scroll and animation. For big or animated areas use a small tiled noise PNG (128 to 256px) as a background image instead.
- **Do not put grain over text.** Apply it to the background layer, below content, with `pointer-events: none`.
- **Dark mode:** `overlay` has little effect on very dark colors; use `soft-light` or `screen` at lower opacity.

`gradient.py --grain` prints a ready SVG filter and CSS.

## 7. Multi-color, mesh and aurora backgrounds

- **Stacked radial gradients** are the simple way: two to four large, soft `radial-gradient()` blobs of related hues over a base color, each fading to alpha 0.
- **Keep hues within about 90 degrees** of each other, or separate distant hues with the base color, so overlaps do not turn muddy.
- **Blur makes it soft, grain makes it clean.** Heavy blur over few colors bands badly; add grain.
- **Lower chroma and contrast behind content.** A background competes with everything on it. Dim it or cover it with a scrim where text sits.
- **Conic gradients** suit color wheels, pie-style fills and sheen effects. Repeat the first color at the end to avoid a seam.
- True mesh gradients do not exist in CSS; approximate with stacked radials, or export an image from a design tool.

## 8. Text on gradients

- Check contrast against the lightest and the darkest point under the text, not the average.
- If either fails, narrow the gradient's lightness range, move the text, or add a scrim.
- Gradient-filled text (`background-clip: text`) needs every color in the gradient to pass against the page, and needs a solid fallback color.

## 9. Gradients that look generated

One family of gradients shows up on so many generated and templated pages that it now reads as "made by a template": vivid blue, indigo, violet, purple and pink blended into each other. Do not reach for it by default.

The usual suspects:

| Look | Typical values |
|---|---|
| Indigo to violet | `#6366f1` to `#8b5cf6` (Tailwind `from-indigo-500 to-violet-500`) |
| Blue to purple | `#3b82f6` to `#a855f7` |
| Purple to pink | `#7928ca` to `#ff0080` |
| Indigo, purple, pink in a row | `from-indigo-500 via-purple-500 to-pink-500` |
| Cyan to violet "aurora" | `#06b6d4` to `#8b5cf6` |
| Periwinkle to plum | `#667eea` to `#764ba2` |

The same palette in other forms counts too: purple glow blobs on a near-black hero, a violet radial "spotlight" behind a headline, and headline words filled with a blue-to-purple gradient.

`gradient.py` and `audit.py` flag this look: every stop vivid (chroma 0.08 or more), all hues between cyan and pink, at least one stop in the indigo to purple range, and at least 12 degrees of hue between stops. A one-hue ramp such as navy to blue does not count.

Use it only when the brand really is violet or the user asks for it. Instead:

- **Build from the brand hue.** One hue from light to dark, or the brand color with a 20 to 40 degree hue shift toward a neighbor (section 2).
- **Fade the brand color into a tinted neutral** instead of into a second loud hue.
- **Warm or earthy pairs** if the brand allows: amber to rose, sand to terracotta, moss to teal.
- **No gradient at all.** A flat brand color with good type and spacing looks more deliberate than a stock gradient.
- **Gradient text** is a template look in any color (`references/pitfalls.md`). Use a solid color for headlines.

## 10. Recipes

```bash
# vivid two-hue hero gradient, compared in three spaces
python3 scripts/gradient.py "#f97316" "#e11d48" --space oklch --angle 135 --preview g.png

# subtle surface sheen
python3 scripts/gradient.py "oklch(98% 0.01 260)" "oklch(95% 0.02 280)" --angle 180

# dark background, checked for banding, with grain
python3 scripts/gradient.py "#1e293b" "#0f172a" --length 1600 --grain

# eased black scrim for text over an image
python3 scripts/gradient.py "#000" --scrim --angle 0

# svg gradient stops
python3 scripts/gradient.py "#06b6d4" "#3b82f6" --svg
```

## 11. Checklist

- Not the stock purple-blue gradient, unless the brand is violet or the user asked (section 9)
- Interpolation space chosen on purpose, and written explicitly (`in oklab`, `in oklch`)
- No gray or muddy middle
- A clear lightness direction
- Fallback with baked stops if older browsers or SVG matter
- Fades go to the same color at alpha 0
- Banding checked on large or dark gradients; grain added if needed
- Text contrast checked at the worst point
