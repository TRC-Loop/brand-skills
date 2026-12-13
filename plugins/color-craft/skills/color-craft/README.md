# color-craft

A skill for Claude that chooses, generates, checks and exports color: ui themes, scales, harmonies, monochrome schemes, gradients and chart palettes.

Colors are computed in OKLCH, checked for contrast (WCAG 2, with APCA as advice) and color-blind safety, rendered to a preview sheet, and exported in the format your project uses. The fixed-offset HSL method of the older `hsl-palette` skill is included as `theme.py --method hsl`.

## What it does

| Area | Script |
|---|---|
| Light and dark theme with semantic roles | `theme.py` |
| Tailwind 50-950, Radix 1-12, Material tones and roles | `scale.py` |
| Complementary, analogous, triadic and other harmonies on the OKLCH, HSL or RYB wheel | `harmony.py` |
| Gradients: interpolation space, baked stops, easing, scrims, banding estimate, grain | `gradient.py` |
| Dark mode derived from an existing light palette (CSS, JSON or pairs) | `darkmode.py` |
| Chart palettes: categorical, sequential, diverging; ramps from a brand color | `dataviz.py` |
| Contrast: WCAG 2 pass or fail, APCA advice, nearest passing fix | `contrast.py` |
| Color-blind simulation and confusable pairs | `cvd.py` |
| Conversion between hex, rgb, hsl, oklch, display-p3 | `convert.py` |
| Preview sheet with swatches and a ui mock | `preview.py` |
| Audit of the colors used in a codebase, including generated-look habits | `audit.py`, `colors.awk` |

Exports: CSS variables, Tailwind v4, design tokens JSON (DTCG 2025.10), SCSS, TypeScript, Kotlin, Go. Notations: hex, rgb, hsl, oklch. `--p3` adds Display P3 values for vivid tokens (CSS, Tailwind, JSON).

## Install

- **Claude (web, desktop):** zip the `color-craft` folder so the folder is at the top level of the zip, then upload it under Customize > Skills.
- **Claude Code:** copy the folder to `~/.claude/skills/color-craft/`, or install it through a plugin marketplace that lists it.

## Requirements

- Python 3.8+ (standard library only)
- awk (any POSIX awk) for `colors.awk`
- For PNG previews: `rsvg-convert` (librsvg) or `pip install cairosvg`. Without them, previews are written as SVG.

## Quick start

```bash
python3 scripts/theme.py "#3b82f6" --format css --notation oklch --fallback
python3 scripts/scale.py "#3b82f6" --style radix
python3 scripts/gradient.py "#f97316" "#e11d48" --space oklch --preview g.png
python3 scripts/contrast.py "#6b7280" "#ffffff" --fix
python3 scripts/theme.py "#3b82f6" --format json -o t.json && python3 scripts/preview.py t.json -o t.png
```

The scripts work without Claude too.

## Accessibility checks

On by default. The skill asks once whether to check against WCAG 2 AA, AAA, or to skip. If checks are skipped, it says so at delivery and does not call the result accessible.

## Limits

- WCAG 2 is the pass/fail standard. APCA is not yet an official standard and is reported as advice.
- Color-blind simulation models full dichromacy; the distance thresholds are a working heuristic.
- The Material-style scale is computed in OKLCH with CIE tone. It is close to, not identical with, Google's HCT.
- Generated categorical chart palettes are not tested the way the published sets are.
- Scripts generate sRGB colors. Display P3 is reported by `convert.py` and documented, not generated.

## License

MIT
