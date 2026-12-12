# Rules per type

## Contents

1. Icons
2. Logos and marks
3. Illustrations
4. Diagrams and charts
5. Inline SVG in HTML or JSX

## 1. Icons

- **Grid:** 24x24 unless told otherwise (16 and 20 are also common). Live area 2..22, so there is 1 unit of padding outside a 2 px stroke.
- **One stroke width** for the whole icon, and the same across a set. 2 on a 24 grid, 1.5 for a lighter set, 1 on a 16 grid.
- **Root attributes carry the style:** `fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"`. Do not repeat them on every path.
- **Pixel grid:** even widths on whole coordinates, odd widths on x.5. Keep to whole and half units; avoid values like 7.3.
- **Gaps:** at least 2 units between parallel strokes on a 24 grid, or they merge at small sizes.
- **Corner radius:** one or two radii for the whole set (for example 2 and 1).
- **Detail budget:** if it does not read in the 16 px tile of the contact sheet, remove detail. Do not shrink it.
- **Filled icons:** one path per color, holes cut with `fill-rule="evenodd"` or reversed winding, no strokes.
- **Sets:** same grid, stroke, radius, cap and join style, and similar visual weight. Render them side by side.
- No text, no gradients, no fixed colors unless asked.

## 2. Logos and marks

- **Build from primitives and exact relations:** circles, arcs, lines at set angles (0, 30, 45, 60, 90), lengths that are multiples of one unit. Write the construction down before the path.
- **Few nodes:** every extra point is a chance for a wobble.
- **Fills over strokes** for the final mark, so it scales without stroke surprises. If the design is stroke-based, keep one width and round joins.
- **Symmetry is computed,** not drawn twice (geometry.md, section 12).
- **Wordmarks:** text set in a font depends on that font being installed. Say so, and offer to convert the text to paths in a tool the user has, or keep `<text>` with a fallback stack if that is acceptable.
- **Colors:** fixed, few, and defined once. Provide a single-color version (`currentColor`) too if asked.
- **Check at 32 px and on the dark background.** A mark that fails there needs a simpler small-size variant.
- **Tight viewBox** with even padding. No stray transforms on the root.

## 3. Illustrations

- **Plan layers back to front.** Later elements cover earlier ones.
- **Palette first:** 3 to 6 colors with roles (background, main, shade, highlight, accent, line). Reuse them. Do not invent a new hex per shape.
- **One outline style:** either no outlines, or one stroke width and color throughout, with round joins.
- **Closed shapes for fills.** Overlap neighbors by a unit or more instead of butting edges together, so no background shows through the seam.
- **Curves:** few, long segments with smooth joins (geometry.md, section 5). Prefer arcs and ellipses where the shape allows.
- **Shading:** flat shapes clipped to their parent, or group-level opacity. Not per-shape opacity on overlapping pieces.
- **Gradients and filters** only with a purpose. Give ids a prefix. Enlarge filter regions so shadows are not cut off.
- **Bleed:** backgrounds may run to the viewBox edge. Everything else stays in the safe area.
- Fixed colors do not adapt to dark mode. If the illustration has no background of its own, check it on both rows of the contact sheet.

## 4. Diagrams and charts

- **Size boxes from their labels:** width = 0.6 x font-size x characters + 2 x padding. Same height for boxes of the same kind.
- **Lay out on a grid:** fixed column and row pitch. Compute every x and y from the pitch (geometry.md, section 8).
- **Gaps:** at least 40 units between boxes that are connected, so arrows have room.
- **Text:** 12 to 16 px at display size, never under 11. Centered with y = center + 0.35 x font-size. A generic font fallback.
- **Arrows:** start and stop at box edges with a small gap, never cross a box or label, heads as in geometry.md section 11. One arrow style.
- **Labels** sit inside their box or beside their line, not on top of a line.
- **Colors mean something:** one color per category, neutral for the rest. Do not rely on color alone; add a label or pattern.
- **Charts:** compute a scale function first (value to pixel), then derive every bar, point and tick from it. Bars share one width and one gap. Axis ticks at round values. Leave room for the longest axis label; `text-anchor="end"` labels extend left from x.
- **Both themes:** fixed dark text on a transparent background disappears in dark mode. Give the diagram its own background rect, or use `currentColor` for lines and text.
- Render at the real display width (`render.py --sizes 400,800 --no-zoom`) and read every label.

## 5. Inline SVG in HTML or JSX

- Keep `viewBox`. Size with CSS or `width`/`height`.
- JSX uses camelCase attributes: `strokeWidth`, `strokeLinecap`, `strokeLinejoin`, `fillRule`, `clipPath`, `className`.
- Ids are global to the page. Prefix them, or generate unique ones per instance.
- Decorative icons get `aria-hidden="true"`. Meaningful ones get `role="img"` and a `<title>`.
- `currentColor` picks up the CSS `color` of the parent, which is what makes icons follow text color and theme.
- Lint the SVG as a standalone file (add `xmlns`) before pasting it into the page.
