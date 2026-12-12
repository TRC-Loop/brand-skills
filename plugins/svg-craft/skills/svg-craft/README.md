# svg-craft

A skill for Claude that draws clean SVGs and checks them before delivery: icons, logos, illustrations, diagrams and charts.

It makes Claude compute coordinates instead of guessing them, lint the result for geometry and composition defects, render a contact sheet and look at it, then optimize the file.

## What it catches

Miter spikes, unclosed paths, kinked curves, clipped strokes, stretched strokes, speech bubble tails stacked on the body, text overflowing its shape, off-center text, uneven gaps, near-misses in alignment, mismatched nested corner radii, mixed stroke widths, filled holes, stacked opacity, blurry 1 px lines, duplicate or missing ids, and more. See `references/defects.md` for the full catalog.

## Install

- **Claude (web, desktop):** zip the `svg-craft` folder so the folder is at the top level of the zip, then upload it under Customize > Skills.
- **Claude Code:** copy the folder to `~/.claude/skills/svg-craft/`, or install it through a plugin marketplace that lists it.

## Requirements

- Python 3.8+ (standard library only)
- awk (any POSIX awk)
- For rendering: `rsvg-convert` (librsvg) or `pip install cairosvg`

## Scripts

```bash
python3 scripts/lint.py file.svg              # geometry and composition checks
python3 scripts/render.py file.svg            # contact sheet png for visual review
python3 scripts/optimize.py file.svg --mode both   # readable + minified
LC_ALL=C awk -f scripts/stats.awk file.svg           # quick facts
LC_ALL=C awk -v p=2 -f scripts/round.awk file.svg    # dependency-free decimal rounding
```

`optimize.py` never overwrites its input: it writes `file.opt.svg` and/or `file.min.svg`, or the path given with `-o`.

Keep `LC_ALL=C` on the awk scripts. In a decimal-comma locale awk misreads `28.4` as `28`; `round.awk` refuses to run there rather than corrupt the file.

They work without Claude too.

## Which model to use

SVG quality depends a lot on the model. Based on the author's experience:

| Model | Result |
|---|---|
| Fable 5.2, low effort or higher | recommended |
| Opus, medium effort or higher | recommended |
| Sonnet | works, more defects; expect more lint and fix rounds |
| Haiku | not recommended for drawing |

The skill cannot choose the model. Pick it before you start.

## Limits

- The composition checks are heuristics. Text width is estimated, not measured.
- CSS in `<style>` blocks and `<use>` references are not resolved by the linter.
- Wrong arc flags and optical centering can only be seen in the render.

## License

MIT
