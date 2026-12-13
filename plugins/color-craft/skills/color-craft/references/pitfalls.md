# When color looks wrong

Symptom, cause, fix. Use it to diagnose a palette or to review one before delivery.

## Palette and scale

| Symptom | Cause | Fix |
|---|---|---|
| Scale looks uneven: some steps jump, others barely differ | built with HSL lightness or by eye | regenerate in OKLCH (`scale.py`) |
| Yellow, lime or cyan scale looks washed out next to blue | same HSL lightness is far brighter for those hues | match OKLCH lightness across hues |
| Light tints look dirty or grayish | chroma too low for the lightness, or mixed with gray | follow the gamut: light tints near the maximum chroma available |
| Dark shades look muddy or brown | chroma dropped too fast, or hue fixed while darkening warm colors | keep some chroma; shift warm hues slightly toward red when darkening |
| Dark shades look neon | full chroma at low lightness | damp chroma toward the dark end |
| Tint has the wrong hue (light blue looks purple, light red looks pink) | hue is not constant with lightness | nudge the hue a few degrees for light steps |
| Colors look different on another screen | out-of-gamut values clipped differently, or P3 without fallback | emit in-gamut sRGB, add P3 only behind a media query |
| Brand color looks different in the scale | it was forced onto step 500 | pin it to the step nearest its own lightness |

## Interface

| Symptom | Cause | Fix |
|---|---|---|
| Everything shouts | too many saturated colors, accent used everywhere | neutral base, one accent, 60-30-10 |
| Flat, no hierarchy | lightness values too close | check in grayscale; widen lightness between levels |
| Grays look cold, dead or greenish next to the brand | pure gray, or simultaneous contrast | tint neutrals toward the brand hue |
| Interface feels harsh | pure black on pure white | near-black on near-white |
| Text shimmers or is hard to focus on | saturated text on a saturated background of similar lightness | separate lightness, desaturate one of them |
| Muted text is unreadable | chosen by looks, never checked | solve it for 4.5:1 on the darkest surface it sits on |
| Borders vanish, or dominate | one border color for every job | a quiet decorative border and a 3:1 border for controls |
| Button label hard to read | white text kept on a light or mid-tone brand color | dark label, or darken the fill |
| Disabled looks like enabled, or is invisible | no dedicated token | a disabled pair with clearly lower but legible contrast |
| Semi-transparent text or fills look different everywhere | alpha depends on what is underneath | solid tokens; reserve alpha for overlays |
| 30 slightly different grays and blues in the code | colors typed in by hand | `audit.py`, merge near-duplicates into tokens |

## Dark mode

| Symptom | Cause | Fix |
|---|---|---|
| Looks like a photo negative | lightness inverted mechanically | design it: dark gray base, lighter raised surfaces, adjusted accents |
| Bright text glows, blurs | pure white on pure black | off-white on dark gray |
| Cards do not separate from the page | relying on shadows | lighter surface per elevation level, or a subtle border |
| Accent colors vibrate | light-mode saturation on a dark background | lighter, about 10% less chroma |
| Passes 4.5:1 but still hard to read | WCAG 2 overrates dark pairs | check APCA, raise contrast |
| Smearing when scrolling on phones | pure black pixels switching on OLED | dark gray |
| Tinted backgrounds look like neon blocks | light-mode tints reused | dark tints (L about 0.26) with light text |
| Fades and overlays show a colored band | hard-coded light-mode color in a gradient | build fades from the surface token |

## Gradients

| Symptom | Cause | Fix |
|---|---|---|
| Gray or muddy middle | sRGB interpolation between far-apart hues | `in oklch`, or a vivid middle stop |
| Unexpected hues in the middle | OKLCH took a path through them | `in oklab`, or choose the other hue direction |
| Dark dip in the middle | sRGB interpolation | `in oklab` |
| Visible stripes | banding: too few color steps over too many pixels | grain, more contrast, shorter gradient |
| Hard line where a fade begins or ends | linear ramp (Mach band) | eased stops |
| Gray fringe when fading out | fading to `transparent` | fade to the same color at alpha 0 |
| Gradient looks flat or vibrates | both ends at the same lightness | give it a lightness direction |
| Grain looks like dirt | too strong, too coarse, or colored | opacity under 0.1, fine monochrome noise |
| Page looks generated, like every template | the stock blue, indigo, violet, purple or pink gradient (indigo to violet, purple to pink, purple glow on black) | build the gradient from the brand hue, or drop it (`gradients.md` section 9); `gradient.py` and `audit.py` flag it |
| Headline looks like a template | words filled with a gradient (`background-clip: text`) | a solid color; let weight and size carry the emphasis |

## Charts

| Symptom | Cause | Fix |
|---|---|---|
| Legend colors cannot be matched to the chart | too many categories | six or fewer, direct labels, group the rest |
| Two series look the same to some readers | hue-only difference, red against green | published color-blind safe set, vary lightness and markers |
| A heatmap shows edges that are not in the data | rainbow colormap | sequential ramp with monotonic lightness |
| One side of a diverging scale looks more important | arms differ in lightness or chroma | matched arms, neutral middle |
| A series looks like an error | chart red equals ui danger red | separate chart palette |
| Light series invisible on white | under 3:1 against the background | darker color, or an outline |

## Process

| Symptom | Cause | Fix |
|---|---|---|
| Palette looked fine as swatches, bad in the product | judged in isolation | preview in a ui mock, on the real backgrounds |
| Accessibility problems found after launch | never checked, or checked only body text | run the contrast report on every promised pair; cvd check on colors that must differ |
| Claimed accessible, but checks were skipped | skipping was not recorded | say plainly at delivery what was and was not checked |
| Exact brand color demanded where it fails contrast | brand rules written for print | keep the brand color for logo and large shapes, use a passing step for text and controls, and say why |
