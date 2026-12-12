---
name: svg-craft
description: Draw clean, defect-free SVGs (icons, logos, illustrations, diagrams, charts) and check them before delivery. Use this whenever you write or edit SVG markup by hand, when the user asks for an icon, logo, badge, speech bubble, illustration, diagram or any vector graphic, when an SVG looks off (weird corners, spikes, clipped strokes, text spilling out of a shape, uneven spacing, blurry lines), or when the user wants an SVG linted, cleaned up, optimized or minified. Also use it for inline SVG inside HTML or JSX. Not for raster image editing or for charts drawn by a plotting library.
license: MIT
---

# SVG craft

SVG defects come from two habits: placing things by eye, and never looking at the result. This skill replaces both. Every coordinate is computed, then a linter and a rendered contact sheet check the result before the user sees it.

## Workflow

Follow these steps in order for every SVG you create or change.

### 1. Ask once, up front

Ask all of this in one go, then do not interrupt again. Skip anything the user already said. If nobody is there to answer, take the defaults and say which you took.

- **Type:** icon, logo, illustration, or diagram/chart. Default: infer it.
- **Canvas:** viewBox size. Default: 24x24 for icons, otherwise fit the content.
- **Style:** stroke or filled, stroke width, `currentColor` or fixed colors. Default: `currentColor` for icons, fixed colors otherwise.
- **Output:** readable, minified, or both. Default: readable.

### 2. Plan the geometry in numbers

Before writing markup, write down the plan as numbers: the grid, the safe area (viewBox minus half the stroke width, plus padding), key points, radii, gaps. Derive positions with arithmetic (see `references/geometry.md`), never by feel. If two things should be equal, aligned or symmetric, compute one from the other.

Read `references/composition.md` for the rules of the type you are drawing. Read `references/geometry.md` whenever the drawing has rounded corners, tails or pointers, arcs, text in shapes, repeated items, or nested rounded shapes.

### 3. Write the SVG

Core rules. Each one prevents a defect in `references/defects.md`.

- **Root:** always `xmlns` and `viewBox`. Without them the file does not render standalone or scale.
- **One outline, one path:** a shape made of parts (bubble and tail, pin and point, tab and body) is a single path. Stacked parts leave a stroke running across the joint and edges that do not blend.
- **Close with `Z`:** never draw a line back to the start. Without `Z` the start corner gets two caps and shows a notch.
- **`fill="none"` on every stroked line or curve:** fill defaults to black.
- **Joins and caps:** set `stroke-linejoin="round"` and `stroke-linecap="round"` unless the design wants sharp corners. Default miter joins grow spikes on sharp angles.
- **Stay inside:** keep geometry at least half a stroke width inside the viewBox, or the stroke is cut off.
- **Smooth means collinear:** where two curves, or a line and a curve, should join smoothly, the control point, the join and the next control point lie on one line. A straight edge enters a rounded corner at the corner's tangent point, not somewhere on the arc.
- **Arcs:** sweep flag 1 turns clockwise on screen. Going clockwise around a shape, convex corners use `0 0 1`. The radius must be at least half the distance between the endpoints.
- **Nested rounded shapes:** inner radius = outer radius minus the inset.
- **Text never wraps:** estimate width as 0.6 x font-size x characters, size the shape from the text plus padding, and break lines with `<tspan x dy>`. To center vertically set `y` to center + 0.35 x font-size; `y` is the baseline.
- **Order is depth:** later elements paint over earlier ones. Lines stop at shape edges rather than hiding under a fill.
- **Transparency on the group:** overlapping shapes with their own opacity get darker where they overlap.
- **No non-uniform scale on strokes:** it stretches the stroke too. Bake the scale into the coordinates.
- **Icons:** one stroke width; odd widths on x.5 coordinates, even widths on whole coordinates, so lines stay crisp at 1x.
- **Unique ids**, prefixed if the SVG will be inlined in a page with others.

### 4. Lint

```bash
python3 scripts/lint.py drawing.svg
```

Fix every error. For each warning, fix it or be able to say why it is intended; the composition checks are heuristics and can be wrong. `--icon` and `--no-icon` override the automatic icon detection (viewBox up to 64). `--json` gives machine-readable output.

### 5. Render and look

```bash
python3 scripts/render.py drawing.svg -o sheet.png
```

Open `sheet.png` and study it. It shows the SVG at 16, 32, 64 and 128 px on light and dark backgrounds, one large view, and pixel-zoomed views of the two smallest sizes. Use `--sizes 200,400 --no-zoom` for diagrams and illustrations. The linter cannot see these, so check them by eye:

- arcs bulging the wrong way, pie slices taking the long way round
- optical centering (a play triangle centered by bounding box looks too far left)
- arrowheads: the line pokes past the tip, or the tip overlaps its target
- anything invisible or low-contrast on the dark background
- detail that turns to mush at 16 px
- lopsided symmetry, parts that do not look like one object
- real text width against its container (the linter only estimates)

If anything looks off, fix it and go back to step 4. Do not deliver an SVG you have not looked at. If no renderer is available (`rsvg-convert` or `pip install cairosvg`), say so plainly instead of implying the visual check ran.

### 6. Optimize and deliver

```bash
python3 scripts/optimize.py drawing.svg --mode readable   # or min, or both
LC_ALL=C awk -f scripts/stats.awk drawing.opt.svg
```

`optimize.py` rounds numbers (2 decimals, `--precision` to change), strips comments, metadata, editor attributes, empty groups and default values, and parses path data properly. It never overwrites the source: without `-o`, readable mode writes `drawing.opt.svg` and min mode writes `drawing.min.svg` (`--mode both` writes both). With `-o out.svg --mode both` you get `out.svg` and `out.min.svg`. It prints the paths it wrote; lint and deliver those files, not the source. Lint the optimized file once more, since rounding can open a gap.

`LC_ALL=C awk -v p=2 -f scripts/round.awk in.svg > out.svg` is a dependency-free rounder for quick jobs. Keep the `LC_ALL=C`: in a decimal-comma locale (German, French and others) awk misreads numbers, so the script refuses to run without it. It leaves path data with glued arc flags alone; use `optimize.py` for minified input.

Deliver the SVG with one line on what was checked. Mention any warning you chose to keep.

## Editing someone else's SVG

Run `stats.awk` and `lint.py` first to see what you are dealing with, render it, then change as little as needed. Do not restructure exported files unless asked.

## Reference files

- `references/defects.md`: catalog of defects with cause, fix and which check catches each. Read it when diagnosing an SVG that looks wrong.
- `references/geometry.md`: formulas and worked examples (rounded corners, speech bubble tails, arcs, polygons, spacing, text boxes, arrowheads).
- `references/composition.md`: rules per type (icons, logos, illustrations, diagrams and charts).
