# Color for interfaces

## Contents

1. Three layers of tokens
2. Semantic roles
3. Numbered scales
4. Neutrals
5. States
6. Status colors
7. Dark mode
8. The HSL offset method
9. Brand colors that do not cooperate

## 1. Three layers of tokens

1. **Primitives:** raw scales (`blue-500`, `gray-200`). Never used directly in components.
2. **Semantic tokens:** roles (`background`, `text-muted`, `primary`). These change between light and dark.
3. **Component tokens (optional):** `button-bg` pointing at a semantic token, for large systems.

Components reference semantic tokens. Themes swap what the semantic tokens point at. A color literal inside a component is a bug.

## 2. Semantic roles

`theme.py` (OKLCH method) produces these for light and dark:

| Token | Job | Contrast it is solved for |
|---|---|---|
| `background` | page | |
| `surface`, `surface-2` | cards, panels, inputs; each one step further from the page | |
| `border` | decorative separators | none, intentionally quiet |
| `border-strong` | borders that identify a control (inputs, checkboxes) | 3:1 on background |
| `text` | body text, headings | far above 4.5:1 |
| `text-muted` | secondary text | 4.5:1 on every surface |
| `primary`, `on-primary` | filled buttons and their label | 4.5:1 between them |
| `primary-hover`, `primary-active` | pressed states | contrast only increases |
| `primary-subtle`, `primary-text` | tinted backgrounds, links, text buttons | 4.5:1 |
| `focus` | focus ring | 3:1 on background |
| `success`, `warning`, `danger`, `info` with `on-*`, `*-subtle`, `*-text` | status | 4.5:1 per pair |

Rename them to the project's convention on export (`--prefix`), but keep the jobs.

## 3. Numbered scales

| Layout | Steps | Use when |
|---|---|---|
| Tailwind | 50 to 950, 11 steps | the project uses Tailwind or wants generic shades |
| Radix | 1 to 12, one job per step | you want the scale itself to say where each step goes |
| Material | tones 0 to 100 | Material/Android theming, or you want contrast by tone arithmetic |

**Tailwind style.** Lightness falls in near-even steps; chroma follows the gamut, peaking in the middle. The seed is pinned to its nearest step, which is not always 500: a dark navy lands around 800, a yellow around 200 or 300. Do not force a brand color to 500.

**Radix style.** Each step has a job:

| Steps | Job |
|---|---|
| 1, 2 | app background, subtle background |
| 3, 4, 5 | component background: normal, hover, active or selected |
| 6, 7, 8 | borders: subtle, ui element and focus ring, hovered |
| 9, 10 | solid background, hovered solid background |
| 11, 12 | low-contrast text, high-contrast text |

Step 9 is the seed. `scale.py` moves steps 11 and 12 until they reach 4.5:1 and 7:1 on step 2, and reports whether text on step 9 should be light or dark.

**Material style.** Tone is CIE L*, so contrast is predictable: a tone gap of 50 gives at least 4.5:1, a gap of 40 at least 3:1. Roles map to tones (light: primary 40, on-primary 100, container 90; dark: primary 80, on-primary 20, container 30). `--roles` prints the full mapping. The script works in OKLCH with CIE tone, which is close to but not identical with Google's HCT.

## 4. Neutrals

- **Tint them.** Give grays the brand hue at chroma 0.01 to 0.02. Pure gray next to a colored brand looks dead or slightly off-color. `--neutral pure|tinted|strong` controls this.
- **Avoid the extremes for large areas.** Near-white (L about 0.985) and near-black (L about 0.17 for dark backgrounds, 0.21 for light-mode text) are easier on the eye than #fff and #000, and leave room for something lighter or darker.
- **Plan about ten steps** and reuse them. A codebase with 30 grays has no system; `audit.py` counts them.
- Warm neutrals (hue 60 to 90) feel friendly and editorial; cool neutrals (hue 240 to 270) feel technical.

## 5. States

- **Hover and active** shift lightness by about 0.04 to 0.05 per step, in the direction that increases contrast with the label.
- **Selected:** a subtle tinted background plus an indicator that is not color (a check, a bar, weight).
- **Focus:** a ring with 3:1 against the background next to it, at least 2px. Do not remove outlines without a replacement.
- **Disabled:** reduced contrast is allowed (WCAG exempts disabled controls) but keep it legible, and never signal disabled by color alone.
- **Error fields:** red border plus icon or text. The border needs 3:1.

## 6. Status colors

Conventional hues in OKLCH: success about 150, warning about 80, danger about 27, info about 245.

- **Warning is the hard one.** Yellow is only yellow when light, so it takes dark text. Never white text on yellow or amber.
- **Red and green are the classic color-blind confusion pair.** Give them different lightness and always pair with an icon or label.
- If the brand is red, error needs another signal (icon, placement); if the brand is green, the same for success.
- Each status needs four tokens: solid, text on solid, subtle background, text on subtle.

## 7. Dark mode

Dark mode is a second design, not an inversion.

- **Background:** dark gray, not black (L about 0.15 to 0.2, like the widely used #121212). Pure black makes bright text glow, smears on OLED when scrolling, and leaves no room for anything darker.
- **Elevation is lightness.** Higher surfaces are lighter. Shadows barely show on dark, so do not rely on them.
- **Text:** off-white (L about 0.93), not #fff. Muted text still needs 4.5:1.
- **Accents:** lighter and slightly less saturated than in light mode (L 0.65 to 0.8, chroma times about 0.9). Saturated colors vibrate against dark surfaces.
- **Keep the same roles.** Only the values change.
- **Subtle backgrounds** become dark tints (L about 0.26) with light text of the same hue.
- **Check with APCA.** WCAG 2 ratios overstate contrast between dark colors: a pair can pass 4.5:1 and still be hard to read. `contrast.py` flags this.
- **Images and illustrations:** consider dimming slightly; large bright areas glare in a dark interface.

### Adding dark mode to an existing light theme

`darkmode.py` reads the light tokens (a CSS file with custom properties, palette JSON, or `name=color` pairs) and writes a dark block with the same names, in each token's own notation (shadcn's bare `222.2 84% 4.9%` included):

```bash
python3 scripts/darkmode.py src/globals.css --dark class -o dark.css
```

It sorts each token into a role and maps it by the rules above:

| Role | Found by | Dark value |
|---|---|---|
| Background | name (`background`, `bg`, `page` ...) or `--background NAME` | L 0.165, the light background's tint |
| Surface | light (L 0.85 or more): cards, muted fills, subtle tints, light borders | above the dark background by twice its light-mode distance, so whatever stood out still does, and elevated layers are lighter |
| Fill | has an `on-x` / `x-foreground` partner, or is colored but under 3:1 on the page | L held in 0.62 to 0.80, chroma times 0.9 |
| State | `x-hover`, `x-active`, `x-pressed`, `x-selected` of a fill | the same distance from its fill, still moving away from the fill's text |
| Text on a fill | `on-x`, `x-foreground` | the same contrast against the dark fill as against the light one; flips between light and dark text as needed |
| Ink | everything else: text, muted text, icons, colored text, borders | the same WCAG ratio against the dark background as against the light one, so hierarchy and pass levels carry over |
| Overlay | translucent neutrals such as `rgba(0,0,0,.08)` | black becomes white at the same opacity |

It prints every token with its role and the ratio before and after, and names any token that drops below the WCAG level it passed in light mode (very high ratios are capped, because text stops at L 0.93). Look at the result with `preview.py` before shipping; contrast carries over, taste does not.

## 8. The HSL offset method

`theme.py --method hsl`. One hue, fixed offsets:

| Role | Light L | Dark L |
|---|---|---|
| background | 96 | 8 |
| card | 92 | 12 |
| secondary | 88 | 16 |
| border | 82 | 22 |
| text | 8 | 94 |

Neutrals use the brand hue at saturation 10. Primary is the hue at saturation 85, lightness 62 in both modes. Surfaces step away from the background: darker in light mode, lighter in dark mode.

It is fast, easy to explain and easy to tweak by hand. Its limit: HSL lightness is not perceptual, so the same offsets look different at different hues, and a primary at L 62 passes contrast with white for some hues and fails for others. Always read the contrast report. Use the OKLCH method when the theme has to be even across hues or must meet contrast without hand-tuning.

## 9. Brand colors that do not cooperate

| Problem | What to do |
|---|---|
| White text fails on the brand color | darken the color for filled buttons (the script suggests the nearest passing value), or use dark text on it |
| Brand color too light to see on white (yellow, lime, pale colors) | use it for fills with dark text and borders; use a darker step of the same hue for text and links |
| Brand color too dark to see on dark backgrounds (navy, deep green) | use a lighter step of the same hue in dark mode; keep the original for logos |
| Brand color is neon or out of gamut | keep it for the logo and small highlights; use a slightly calmer version for large areas |
| Brand color collides with a status color | shift the status hue 15 to 20 degrees, and never rely on hue alone |
| The user insists on the exact color | `--keep-seed`, then report every pair that fails so the decision is informed |
