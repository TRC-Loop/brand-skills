---
name: color-craft
description: Choose, generate, check and export color for interfaces, brands, charts and graphics. Use this whenever the user asks for a color palette, theme, design tokens, dark mode or light/dark colors, brand colors, a color scale (Tailwind 50-950, Radix 1-12, Material tones), accent or status colors, color harmonies (complementary, triadic, analogous), a monochrome or grayscale scheme, gradients (stops, interpolation, banding, grain, scrims), chart or data visualization colors, contrast or WCAG or APCA checks, color-blind safety, converting between hex, rgb, hsl and oklch, or cleaning up the colors in a codebase. Also use it when colors look off (muddy, washed out, vibrating, gray gradient middle, unreadable text) or the user wants colors derived from one brand color, even if they never say "palette". Covers the HSL offset method of the older hsl-palette skill as one of its modes.
license: MIT
---

# Color craft

Good color is mostly arithmetic done in the right space, then checked with your eyes. This skill computes colors in OKLCH (where equal numbers look equally light), verifies contrast and color-blind safety with scripts, renders a preview, and exports in the format the project uses.

Do not pick colors by feel and type hex values from memory. Run the scripts, read their notes, look at the preview.

## Workflow

### 1. Ask once, up front

One round of questions, then no more interruptions. Skip what the user already said. If nobody can answer, take the defaults and say which you took.

- **Purpose:** ui theme, numbered scale, brand palette or harmony, gradient, chart colors, or an audit of existing colors.
- **Starting point:** brand color or hue, plus any colors that are fixed and must not change.
- **Method:** OKLCH (default) or the HSL offset method (quick, predictable, less even).
- **Shape:** semantic roles, Tailwind 50-950, Radix 1-12, Material tones, or several. Light, dark or both (default both).
- **Export:** format (CSS variables, Tailwind v4, design tokens JSON, SCSS, TypeScript, Kotlin, Go) and notation (hex, rgb, hsl, oklch). Always ask; do not guess the format. For web output with a vivid brand, offer Display P3 values (`--p3`).
- **Existing light theme, no dark mode?** Derive the dark mode from it with `darkmode.py` instead of starting over, so the light mode stays untouched.
- **Accessibility checks:** WCAG 2 AA (default), AAA, or skip. Also whether to run the color-blind check on colors that must be told apart.

If the user skips the checks, do not run them, do not claim the result is accessible, and say in one line at delivery that contrast was not checked.

### 2. Generate with the scripts

All scripts live in `scripts/`, need only Python 3.8+, and accept hex, `rgb()`, `hsl()`, `oklch()` and basic color names. Every generator takes `--format`, `--notation`, `--prefix`, `-o`.

| Task | Command |
|---|---|
| Light and dark ui theme | `python3 scripts/theme.py "#3b82f6"` |
| Same, HSL offset method | `python3 scripts/theme.py "#3b82f6" --method hsl` |
| Monochrome theme | `python3 scripts/theme.py "#3b82f6" --mono` |
| Tailwind scale | `python3 scripts/scale.py "#3b82f6" --style tailwind --name brand` |
| Radix scale | `python3 scripts/scale.py "#3b82f6" --style radix` |
| Material tones or roles | `python3 scripts/scale.py "#3b82f6" --style material [--roles]` |
| Harmony | `python3 scripts/harmony.py "#3b82f6" --scheme triadic --wheel oklch` |
| Gradient | `python3 scripts/gradient.py "#f97316" "#e11d48" --space oklch --preview g.png` |
| Dark mode for an existing light palette | `python3 scripts/darkmode.py src/tokens.css --dark class` (also .json or `name=color` pairs) |
| Wide-gamut (P3) values | add `--p3` to any generator (css, tailwind, json) |
| Chart palette | `python3 scripts/dataviz.py categorical --set okabe-ito --n 5` |
| Chart ramp from the brand | `python3 scripts/dataviz.py sequential --seed "#3b82f6" --n 7` |
| Convert one color | `python3 scripts/convert.py "oklch(70% 0.2 150)"` |
| Audit a codebase | `python3 scripts/audit.py src/` (folders are walked; `node_modules`, `dist`, `build` and dot folders are skipped) |

Each script prints notes on stderr (what it adjusted and why). Read them and pass the relevant ones on to the user.

Read the matching reference before you decide anything by hand:

- `references/ui-color.md` for themes, scales, roles, states, dark mode
- `references/theory.md` for color models, harmony, perception effects, proportion
- `references/monochrome.md` for single-hue and grayscale design
- `references/gradients.md` for interpolation, stops, banding, grain, scrims, mesh
- `references/dataviz.md` for chart colors
- `references/accessibility.md` for WCAG 2, APCA, color blindness
- `references/css-color.md` for modern CSS color syntax and fallbacks
- `references/pitfalls.md` when a palette looks wrong and you need to diagnose it
- `references/ai-tells.md` when a page looks generated: stock gradients, Tailwind's default indigo, neon glows, glass panels, rainbow badges

### 3. Check (unless the user skipped it)

```bash
python3 scripts/contrast.py FG BG [--kind text|large|ui] [--level aa|aaa] [--fix]
python3 scripts/contrast.py --pairs pairs.txt
python3 scripts/cvd.py C1 C2 C3 ...
```

`theme.py` already prints a contrast report for every pair it promises. WCAG 2 decides pass or fail. APCA is printed next to it as advice, because WCAG 2 overrates contrast between dark colors; pairs that pass WCAG 2 but sit under APCA Lc 60 (text) or 45 (ui) are marked `<- apca weak` and summed up in one note per mode. Pass that note on: name the weak pairs, which are usually dark-mode muted and status text. Fix every failure (`--fix` suggests the nearest passing color) or tell the user plainly which pair fails and why you left it.

Run `cvd.py` only on colors that must be distinguished from each other: chart series, status colors, tags. Not on a whole theme.

### 4. Render and look

```bash
python3 scripts/preview.py palette.json -o sheet.png [--cvd]
```

Generate the palette with `--format json -o palette.json` first. The sheet shows swatches and, for themes, a small interface mock in each mode. Open it and check what numbers cannot show: do the neutrals feel related to the brand, does anything vibrate or look muddy, is the hierarchy clear, do status colors read as their meaning, does dark mode look designed and not inverted. If no PNG renderer exists (`rsvg-convert` or `pip install cairosvg`) the script writes SVG; say so if you could not look at it.

### 5. Export and deliver

Re-run the generator with the format and notation the user chose, for example `--format css --notation oklch --fallback --dark media`. `scripts/exporters.py` holds the formats; all generators share them.

Deliver the tokens, then in a few lines: what was checked and passed, anything that failed or was adjusted (a moved primary, dark text on a button), and what was skipped. Components must reference tokens, never raw color values.

## Rules that hold everywhere

- **Compute in OKLCH, output in whatever the project uses.** HSL and RGB lightness do not match what the eye sees.
- **Lightness does the work.** Hierarchy, contrast and legibility come from lightness differences. Hue and chroma are seasoning.
- **Never rely on color alone** for meaning. Pair it with text, an icon, a pattern or position.
- **Stay in gamut.** Very light and very dark colors cannot be vivid. The scripts reduce chroma instead of clipping; do the same by hand.
- **Tint neutrals slightly** toward the brand hue, and avoid pure black on pure white for large areas.
- **Dark mode is designed, not inverted:** lighter surfaces mean higher elevation, accents get lighter and a bit less saturated.
- **One accent is enough.** Add hues only when they carry meaning.
- **No stock purple-blue gradient.** Indigo to violet, blue to purple, purple to pink and purple glows on black are what generated pages use by reflex. Use them only when the brand is violet or the user asks; otherwise build gradients from the brand hue (`references/gradients.md` section 9). `gradient.py` and `audit.py` flag them.
- **No template defaults by reflex.** Tailwind's indigo on slate, neon glows on black, glass panels and rainbow tags make a page look generated. Derive colors from the brand instead (`references/ai-tells.md`); `audit.py` reports them under "generated look".
- **Be honest about limits.** If a brand color cannot meet contrast as it is, say so and offer the nearest color that can.
