# Color theory that matters in practice

## Contents

1. Three dimensions
2. Color spaces and when to use each
3. Gamut
4. Harmony
5. Proportion and hierarchy
6. Perception effects
7. Temperature, weight, meaning
8. Building a palette from nothing

## 1. Three dimensions

Every color has lightness (how bright), chroma (how colorful) and hue (which color). Saturation is chroma relative to lightness; the terms are often mixed up.

Lightness is the one that matters most. Shape, depth, hierarchy and legibility all come from lightness differences. A design that works in grayscale will work in color. A design that only works in color will fail for many people and in many conditions.

A quick test for any palette: convert it to gray (`cvd.py` prints a gray column). If elements that should differ now look the same, fix lightness before touching hue.

## 2. Color spaces and when to use each

| Space | What it is | Use it for | Do not use it for |
|---|---|---|---|
| sRGB / hex | how screens are driven | final values, compatibility | choosing or adjusting colors |
| HSL | a simple reshaping of RGB | quick tweaks, reading existing CSS | comparing lightness across hues: yellow and blue at L 50% look nothing alike |
| OKLCH | perceptual: L, C, H | generating scales and themes, picking colors | nothing; it is the default here |
| OKLab | the same space in rectangular form | mixing, gradients, color difference | picking by hue |
| CIE L* (tone) | lightness tied to luminance | contrast planning: tone gap 50 gives at least 4.5:1, gap 40 at least 3:1 | hue or chroma work |
| HCT | Google's Material space, tone = CIE L* | Material themes | general use outside Material tooling |
| Display P3 | a wider gamut than sRGB | extra-vivid accents on capable screens, with an sRGB fallback | base colors |

OKLCH numbers to remember: L runs 0 to 1 (often written as a percent), C runs from 0 (gray) to about 0.37 at the edge of sRGB and is usually 0.1 to 0.2 for ui accents, H is an angle: about 30 red, 70 orange, 100 yellow, 145 green, 195 cyan, 250 blue, 300 purple, 350 pink.

Two known quirks of OKLCH: its lightness reads slightly dark for deep blues, and hue is not perfectly stable when you change lightness a lot (a blue pushed very light can drift toward purple). Look at the result.

## 3. Gamut

A screen can only show some colors. The available chroma depends on lightness and hue: yellow is vivid only when light, blue only when dark, and nothing is vivid near white or black.

- Asking for more chroma than exists gives a clipped color with a shifted hue. Reduce chroma instead (the scripts do).
- This is why a 50-950 scale cannot keep the same chroma at every step, and why light tints always look pastel.
- `convert.py` prints the most chroma available at a color's lightness and hue.

## 4. Harmony

Harmony schemes pick hues that relate by angle. They are a starting point for hue only.

| Scheme | Angles | Character | Typical use |
|---|---|---|---|
| Monochromatic | one hue | calm, cohesive | most product ui, with one accent |
| Analogous | plus and minus 30 | natural, low tension | illustrations, backgrounds, gradients |
| Complementary | 180 | maximum hue contrast | one accent against a dominant color |
| Split complementary | 150 and 210 | contrast with less tension | accent pair |
| Triadic | 120 and 240 | lively, balanced | playful brands, charts |
| Tetradic, square | 60/180/240, or 90 steps | rich, hard to balance | only with one dominant color |

Which wheel:

- **OKLCH** rotates hue at equal lightness and chroma. Best for ui because the results have equal visual weight.
- **RYB** is the painter's wheel of classic color theory: red opposite green, blue opposite orange, yellow opposite purple. Use it when the user wants the traditional pairings.
- **HSL** is the RGB wheel: red opposite cyan. Complements are right for light mixing, but lightness jumps around.

`harmony.py --wheel` supports all three. Colors from a harmony with the same lightness will not separate in grayscale; vary lightness when they sit side by side.

## 5. Proportion and hierarchy

- **60-30-10:** about 60% dominant (usually a neutral), 30% secondary, 10% accent. An accent used everywhere stops being an accent.
- **Area changes color.** The same color looks more saturated on a large area than on a small one. Lower chroma for backgrounds, raise it for small elements like icons and thin lines.
- **One job per color.** If blue means "interactive", do not also use it for decoration.
- **Rank by contrast.** The most important element gets the most contrast against its surroundings, through lightness first.

## 6. Perception effects

| Effect | What happens | What to do |
|---|---|---|
| Simultaneous contrast | a color looks lighter on dark, darker on light, and shifts away from its surround's hue | judge colors on the background they will sit on; preview in both modes |
| Helmholtz-Kohlrausch | saturated colors look brighter than grays of the same luminance | saturated text needs a little more contrast than the ratio suggests; saturated fills look heavier |
| Vibration | saturated complements of similar lightness shimmer at their border (red on green, blue on red) | separate their lightness, lower one's chroma, or put a neutral between them |
| Chromostereopsis | pure red and pure blue seem to sit at different depths | avoid saturated red text on blue and the reverse |
| Bezold-Brucke, Abney | hue seems to shift as lightness or chroma changes | when a tint looks like the wrong hue, nudge the hue a few degrees |
| Halation | bright text on pure black glows and smears, worse with astigmatism | off-white on dark gray instead of white on black |
| Adaptation | the eye recalibrates to the dominant color, so neutrals pick up the opposite tint | tint neutrals toward the brand hue so they do not look off-color |

## 7. Temperature, weight, meaning

- Warm hues (red, orange, yellow) advance and feel active. Cool hues (blue, green, purple) recede and feel calm. Warm accents on cool neutrals is a reliable pairing.
- Dark and saturated colors look heavy; light and muted colors look light. Use this to balance a layout.
- Color meaning is cultural and contextual: red signals danger in most interfaces, luck in China, loss or gain depending on the market for financial data. Green for success and red for error are conventions worth following in ui. Beyond those, do not present color psychology as fact; ask about audience and sector instead.

## 8. Building a palette from nothing

1. Pick one brand hue. Decide its role: accent on neutral ui, or a dominant color.
2. Generate tinted neutrals from that hue (chroma about 0.01 to 0.02).
3. Add status colors only as needed: success green, warning amber, danger red, info blue. If the brand hue is close to one of them, move the status hue 15 to 20 degrees away so they do not get confused.
4. Add a second accent only if something needs to be distinguished that lightness and the first accent cannot handle.
5. Check contrast, check color-blind safety for anything that must be told apart, render, look.
