# Geometry recipes

Compute, do not eyeball. Coordinates are in viewBox units, y grows downward, and "clockwise" means clockwise on screen.

## Contents

1. Safe area and the pixel grid
2. Rounded corners (fillets) and tangent points
3. Rounded rectangle as a path
4. Speech bubbles, tooltips, pins: one path with a tail
5. Smooth curve joins
6. Arcs, circles, pie slices
7. Regular polygons and stars
8. Even spacing and centering
9. Nested rounded shapes
10. Text in shapes
11. Arrows
12. Symmetry and optical corrections

## 1. Safe area and the pixel grid

- A stroke of width w extends w/2 on each side of the path. Safe area = viewBox inset by w/2 plus padding.
- Icon on a 24 grid with a 2 px stroke: keep points within 2..22 (1 for the stroke, 1 padding).
- Crisp lines at 1x: an odd width (1, 3) goes on x.5 coordinates, an even width (2, 4) on whole coordinates. A 1 px rect border is `x="3.5" y="3.5" width="9" height="9"`, not `x="3"`.

## 2. Rounded corners (fillets) and tangent points

To round a corner at point P where two edges meet at interior angle a with radius r:

- distance from P to each tangent point: t = r / tan(a / 2)
- tangent points: T1 = P + t x (unit vector toward the previous point), T2 = P + t x (unit vector toward the next point)
- draw: line to T1, then `A r r 0 0 sweep T2`, sweep 1 if the outline turns clockwise at P, else 0

For a 90 degree corner t = r. A straight edge must end exactly at T1. If it ends anywhere else on the arc, the join shows a bend.

Both edges must be at least t long, otherwise lower r.

A quadratic curve works as a cheap fillet too: `L T1 Q P T2`. The control point is the corner itself, so both joins are tangent by construction.

## 3. Rounded rectangle as a path

Clockwise from the top edge, corners use sweep 1:

```
M x+r y
H x+w-r   A r r 0 0 1 x+w y+r
V y+h-r   A r r 0 0 1 x+w-r y+h
H x+r     A r r 0 0 1 x y+h-r
V y+r     A r r 0 0 1 x+r y
Z
```

Use this form whenever something (a tail, a tab, a notch) must be attached to the outline. Otherwise use `<rect rx>`.

## 4. Speech bubbles, tooltips, pins: one path with a tail

Never stack a triangle on a rect. Insert the tail into the rounded-rect path on a straight edge.

Rules:

- The tail base lies on the straight part of an edge: at least r away from both corners of that edge.
- Base width: 1.5 to 2.5 x the corner radius. Tip angle at least 35 degrees.
- Blend the base into the edge with small quadratic fillets (section 2), so there is no hard corner where the tail leaves the body.
- `stroke-linejoin="round"` so the tip is not a spike.

Worked example, viewBox 100, stroke 3, body x 10..90, y 12..62, r 12, tail on the bottom edge pointing down-left to tip (24, 84):

```svg
<path d="M22 12 H78 A12 12 0 0 1 90 24 V50 A12 12 0 0 1 78 62
         H44 Q36 62 31 71 L24 84 L27 69 Q28.4 62 22 62
         A12 12 0 0 1 10 50 V24 A12 12 0 0 1 22 12 Z"
      fill="none" stroke="currentColor" stroke-width="3" stroke-linejoin="round"/>
```

How the tail was computed:

- Bottom edge runs right to left from x = 78 to x = 22 (the straight part). The tail base uses x = 44 down to x = 22, ending where the corner arc begins, so the left blend flows straight into the corner.
- Right side: `H44 Q36 62 31 71`. The control point (36, 62) is on the edge line, so the curve leaves the edge tangentially. It ends at (31, 71) heading along (31-36, 71-62) = (-5, 9); the line to the tip (24, 84) heads along (-7, 13), nearly the same direction, so the join is smooth.
- Left side: `L27 69 Q28.4 62 22 62`. The control point is where the tip-to-(27, 69) line, extended, crosses y = 62: x = 27 + 3 x (7 / 15) = 28.4. That makes the curve tangent to the tail edge at its start and to the bottom edge at its end.

General recipe for a blend at the base: pick the point B where the tail edge would hit the body edge, go back along the tail edge by a distance d to get the curve start, go along the body edge by d to get the curve end, and use B as the control point of a `Q`.

For a tooltip with a centered pointer, do the same symmetrically about the pointer axis: compute one side, mirror the other (section 12).

## 5. Smooth curve joins

Two beziers join smoothly at point J when the last control point of the first, J, and the first control point of the second are on one line: C_next = J + k x (J - C_prev), k > 0. With k = 1 use the shorthand `S` (cubic) or `T` (quadratic), which mirrors the handle for you.

A line joins a curve smoothly when the curve's nearest control point lies on the extension of the line.

Join angles between about 3 and 45 degrees read as mistakes. Either make the join smooth (0 degrees) or make it an obvious corner.

## 6. Arcs, circles, pie slices

`A rx ry rotation large-arc sweep x y`

- sweep 1 = clockwise on screen, 0 = counter-clockwise
- large-arc 1 = take the arc longer than 180 degrees
- The radius must be at least half the distance between start and end. If it is smaller the renderer scales it up and the shape is not what you wrote.
- Point on a circle: (cx + r cos t, cy + r sin t). With y down, t = 0 is 3 o'clock and positive t goes clockwise. For 12 o'clock use t = -90 degrees.
- Full circle as a path: two half arcs, `M cx-r cy A r r 0 1 1 cx+r cy A r r 0 1 1 cx-r cy Z`. One arc cannot draw a full circle.
- Pie slice from angle t1 to t2 (clockwise): `M cx cy L p(t1) A r r 0 large 1 p(t2) Z`, large = 1 if t2 - t1 > 180 degrees.
- Donut segment: outer arc with sweep 1, line in, inner arc with sweep 0, `Z`.
- Bezier circle quadrant: handle length 0.5523 x r. Prefer `<circle>`.

## 7. Regular polygons and stars

- n-gon, first vertex at the top: point i = (cx + r cos(-90 + i x 360/n), cy + r sin(-90 + i x 360/n)).
- Star: alternate outer radius R and inner radius r at steps of 180/n degrees. For a classic five-point star r = 0.382 x R.
- Round the numbers to 2 decimals and close with `Z`. Use round joins; star tips are 36 degrees and spike badly with miter joins.

## 8. Even spacing and centering

- n items of width w in a span from a to b with equal gaps and no outer margin: gap = (b - a - n x w) / (n - 1), x_i = a + i x (w + gap).
- With equal outer margins too: gap = (b - a - n x w) / (n + 1), x_i = a + gap + i x (w + gap).
- For circles use centers: cx_i = a + r + i x (2r + gap).
- Center a block of width w in a span a..b: x = a + (b - a - w) / 2.
- Check: the last item must end exactly at b (or b - gap). If it does not, the arithmetic is wrong.

## 9. Nested rounded shapes

- Inner radius = outer radius - inset. If that is 0 or less, the inner shape has square corners.
- With strokes, radii refer to the path centerline. The visible outer corner is r + w/2, the inner one r - w/2.
- A stroked rounded rect with r < w/2 has a sharp inner corner. Keep r >= w/2 for a round inside.

## 10. Text in shapes

SVG text does not wrap, shrink or report its size, so estimate and leave margin.

- Width estimate: 0.6 x font-size x characters for a typical sans (0.5 is a tight lower bound, bold adds about 8 percent, monospace is exactly 0.6).
- Box width = text width + 2 x padding, padding at least 0.6 x font-size.
- Horizontal centering: `text-anchor="middle"` with x at the box center.
- Vertical centering: y = box center + 0.35 x font-size. This works in every renderer. `dominant-baseline="central"` does the same in browsers but some renderers ignore it.
- Multiple lines: `<tspan x="cx" dy="1.2em">` per extra line. First baseline y = center - (lines - 1) x 0.6 x font-size + 0.35 x font-size, for a 1.2 line height.
- Text inherits `fill` and `stroke` from its group. Inside a stroke-style group set `fill="currentColor" stroke="none"` on the text.
- Always include a generic font fallback: `font-family="Inter, system-ui, sans-serif"`.

## 11. Arrows

- Head length about 3 to 4 x the stroke width, head width about the same.
- The shaft ends at the base of the head, not at the tip. Otherwise the square end of the line sticks out beside the point.
- Leave a gap of 2 to 4 units between the tip and the target, and between the tail and the source.
- A head drawn as its own filled path is the most predictable: tip (x, y), base corners (x - L, y - W/2) and (x - L, y + W/2) for an arrow pointing right. Rotate with `transform="rotate(angle x y)"`.
- Connectors route around boxes with right-angle segments. Never through a box or a label.

## 12. Symmetry and optical corrections

- Mirror about a vertical axis at cx: x' = 2 x cx - x. Compute one half, generate the other. Reverse the point order and flip arc sweep flags when mirroring a path.
- A triangle's visual center is its centroid, one third of the height from the base. A play icon centered by bounding box looks too far left: shift it toward the tip by about 1/6 of its width.
- Round and pointed shapes look smaller than squares of the same size. Let them overshoot by 2 to 4 percent when they sit next to squares.
- Horizontal strokes look thicker than vertical ones of the same width. Only correct this in logos, and only after rendering.
