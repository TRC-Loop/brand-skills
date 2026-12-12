# Defect catalog

Each entry: what you see, why it happens, how to fix it, and what catches it. `lint: code` means `scripts/lint.py` reports it under that code. `render` means only the contact sheet shows it, so look for it.

## Contents

1. Strokes and corners
2. Paths and curves
3. Shapes built from parts
4. Text
5. Spacing, alignment, proportion
6. Fills, color, transparency
7. Canvas, scaling, pixels
8. Document and references

## 1. Strokes and corners

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Long spike on a sharp corner | default `stroke-linejoin="miter"`; spike length is width / sin(angle/2) | `stroke-linejoin="round"` (or `bevel`) | lint: `miter-spike` |
| One corner is cut flat, the others are pointed | angle under about 29 degrees exceeds `stroke-miterlimit` 4 and falls back to bevel | round joins, or raise the miter limit on purpose | lint: `miter-fallback` |
| Notch at the corner where a closed shape starts | path draws a line back to the start instead of `Z`, so it has two caps, not a join | end the subpath with `Z` | lint: `unclosed-return` |
| Tiny gap in an outline | endpoint lands near the start, not on it | `Z`, or fix the coordinate | lint: `near-closed` |
| Notch where two separate lines meet | butt caps of two elements do not fill the corner | one path, or round caps | lint: `butt-joint` |
| Stroke cut off at the edge | geometry touches the viewBox, half the stroke is outside | inset by half the stroke width | lint: `stroke-clipped` |
| Stroke thicker on some sides | non-uniform `scale()` on a stroked shape | bake the scale into coordinates, or `vector-effect="non-scaling-stroke"` | lint: `stretched-stroke` |
| Parts look like they belong to different drawings | several stroke widths with no system | one width for icons, two or three clear steps elsewhere | lint: `mixed-strokes` |
| Stray dot or blob | zero-length segment with round caps | remove it | lint: `zero-length` |
| Line ends look chopped | butt caps on open strokes | `stroke-linecap="round"` when the style is round | render |
| Dashes bunch up or break at corners | dash pattern does not divide the path length | pick dash + gap that divides the length, or use `pathLength` | render |
| Hairline vanishes when small | stroke under 1 px at the display size | thicker stroke, or a simplified small-size variant | render (16 px tile) |

## 2. Paths and curves

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Dent or kink in a curve | handles on both sides of a join are not collinear | make control point, join, control point lie on one line; `S`/`T` do it for you | lint: `kink` |
| Straight edge meets a rounded corner with a visible bend | the line ends on the arc, not at its tangent point | end the line at the tangent point (see geometry.md, fillets) | lint: `kink` |
| Corner bends inward | arc sweep flag is wrong | clockwise outline, convex corner: sweep 1 | render |
| Arc goes the long way round | large-arc flag is wrong | 0 for arcs under 180 degrees | render |
| Arc is bigger or flatter than written | radius is less than half the endpoint distance, so the renderer scales it up | compute the radius from the chord | lint: `arc-radius` |
| Lumpy circle | hand-written bezier circle with wrong handle length | use `<circle>`, or handle length 0.5523 x r | render |
| Corner radius ignored | `rx` larger than half the side is clamped | use the pill radius on purpose, or lower it | lint: `radius-clamped` |
| Lopsided "symmetric" shape | each half was written separately | compute one half, mirror it: x' = 2 x cx - x | render |
| Wobbly outline | too many nodes, each slightly off | fewer segments; prefer arcs and primitives | render |

## 3. Shapes built from parts

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Speech bubble: stroke runs across the tail's base | tail drawn as a second element on top of the body | one path for body and tail | lint: `stacked-joint` |
| Speech bubble: tail's straight edges collide with the rounded corner | tail base sits inside the corner radius | base on the straight part, at least one radius from the corner, with small blends | lint: `stacked-joint`, render |
| Tail tip is a needle or a spike | sharp tip with miter join | round join; tip angle of 35 degrees or more | lint: `miter-spike` |
| Same problem on map pins, tabs, tooltips, callouts, badges with ribbons, flags on poles | parts stacked instead of merged | one path per outline | lint: `stacked-joint`, render |
| Line pokes out past an arrowhead | line runs to the tip | end the line at the head's base | render |
| Arrowhead overlaps its target | no gap | stop the tip a few units short | render |
| Arrowheads change size with the line | marker scales with stroke width | `markerUnits="userSpaceOnUse"`, or draw heads as paths | render |
| Background shows through between touching shapes | two antialiased edges share a border | overlap them slightly, or merge into one shape | render (zoom tiles) |
| Band between nested rounded shapes is thicker at corners | inner radius equals outer radius | inner = outer - inset | lint: `corner-radius` |
| Line visible through a shape that should hide it | relies on a fill that does not match the background | stop the line at the shape's edge | render (dark row) |

## 4. Text

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Text runs out of its box | SVG text never wraps or shrinks | size the box from the text, shorten, or `<tspan>` lines | lint: `text-overflow`, `text-tight` |
| Text cut off at the canvas edge | long label, or `text-anchor="end"` near x = 0 | move the anchor, check the estimated width | lint: `text-clipped` |
| Text sits too high in its box | `y` is the baseline, not the center | y = center + 0.35 x font-size | lint: `text-baseline` |
| Labels collide | placed without checking extents | move or shorten | lint: `text-overlap` |
| Text hidden | a filled shape is drawn after it | move the text later in the file | lint: `text-covered` |
| Text invisible | `fill="none"` inherited from a stroke-style group | set `fill` on the text, `stroke="none"` | render |
| Text has a fat outline | stroke inherited from the group | `stroke="none"` on text | render |
| Width differs on another machine | font not installed, fallback is wider | give a generic fallback (`sans-serif`); for logos convert text to paths | render |
| Multi-line text off-center | block centered by its first baseline | first y = center - (lines - 1) x line-height / 2 + 0.35 x size | render |
| Tiny unreadable labels | font size chosen in viewBox units without thinking of display size | at least 11 px at the size it will be shown | render |

## 5. Spacing, alignment, proportion

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Uneven gaps in a row or column | positions typed by eye | x_i = x_0 + i x (width + gap) | lint: `uneven-gaps` |
| Edges almost line up | off by a fraction | align exactly, or separate clearly | lint: `near-aligned` (primitives and straight or arc paths only; free bezier shapes are skipped) |
| Padding differs between sides | box not derived from its content | box = content + 2 x padding | render |
| Centered item looks off-center | bounding-box center is not the visual center (triangles, arrows, letters) | center the centroid; nudge and re-render | render |
| Circle looks smaller than the square next to it | round shapes need to overshoot | make round and pointed shapes slightly larger than square ones | render |
| Drawing hugs one side of the canvas | no margin plan | set a safe area first, center the content's bounding box in it | render |

## 6. Fills, color, transparency

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Curve or open line filled with a black blob | fill defaults to black | `fill="none"` | lint: `open-path-filled` |
| Hole in a shape is filled in (donut, letter counters, frames) | inner subpath winds the same way as the outer | reverse the inner direction, or `fill-rule="evenodd"` | lint: `hole-filled` |
| Darker patch where shapes overlap | opacity on each shape | opacity on the parent group | lint: `stacked-opacity` |
| Darker dots where a transparent stroke crosses itself | stroke opacity on a self-overlapping path | opacity on a group, solid stroke inside | render |
| Disappears in dark mode | hard-coded black or near-black | `currentColor` for icons; check the dark row | render |
| Gradient or clip missing | reference to an id that does not exist | fix the id | lint: `missing-ref` |
| Wrong gradient after inlining several SVGs | two elements share an id | unique, prefixed ids | lint: `duplicate-id` |
| Shadow or glow cut off in a box shape | default filter region is too small | enlarge the filter's x, y, width, height | render |
| Thin halo around clipped art | antialiased clip edge over a contrasting background | extend the art under the clip edge, avoid a backing shape of another color | render |

## 7. Canvas, scaling, pixels

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| Does not scale, or crops when resized | no `viewBox` | add it | lint: `no-viewbox` |
| Blank when opened as a file | no `xmlns` | add it | lint: `no-xmlns` |
| Content cut off | geometry outside the viewBox, often from `rotate()` without a center or `text-anchor` | keep everything in the safe area; rotate about a point: `rotate(a cx cy)` | lint: `outside-viewbox` (skips shapes under a `clip-path` or `mask`, which trim on purpose) |
| Blurry 1 px lines in icons | odd stroke width on whole coordinates | odd widths on x.5, even widths on whole numbers | lint: `blurry-line` |
| Icon turns to mush at 16 px | too much detail, gaps under 1 px | fewer strokes, gaps of at least 1 px at the smallest size | render (zoom tiles) |
| Lots of empty space around the art | viewBox much larger than the content | tighten the viewBox, keep even padding | render |
| Squashed or letterboxed | width/height ratio differs from the viewBox | match the ratio or set `preserveAspectRatio` on purpose | render |

## 8. Document and references

| Defect | Cause | Fix | Caught by |
|---|---|---|---|
| File will not parse | unescaped `&` or `<` in text, unclosed tag | escape as `&amp;` and `&lt;` | lint: `xml` |
| Path is ignored from some point on | bad path data | fix the command or number | lint: `bad-path` |
| Bloated file | 6+ decimals, editor metadata, empty groups | `optimize.py` | lint: `precision`, stats.awk |
| Style rules leak between inlined SVGs | generic class names in `<style>` | presentation attributes, or prefixed classes | render in context |
