#!/usr/bin/env python3
"""lint an svg for geometry and composition defects.

usage: lint.py file.svg [--json] [--strict] [--icon | --no-icon]
exit code 1 when errors are found (or warnings with --strict).
"""
import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pathdata import PathError, tokenize  # noqa: E402

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_HREF = "{http://www.w3.org/1999/xlink}href"

ERROR, WARN, INFO = "error", "warn", "info"
LEVEL_ORDER = {ERROR: 0, WARN: 1, INFO: 2}

# tolerances, all in user units unless noted
EPS = 1e-4
CURVE_STEPS = 24
ICON_MAX_VIEWBOX = 64
MITER_WARN_DEG = 60.0
MITER_BEVEL_DEG = 29.0
KINK_MIN_DEG = 3.0
KINK_MAX_DEG = 45.0
NEAR_ALIGN_MIN = 0.05
NEAR_ALIGN_RATIO = 0.008
NEAR_ALIGN_SHAPE_RATIO = 0.1  # offsets above 10% of the smaller shape read as deliberate
GAP_TOLERANCE_RATIO = 0.004
INSET_TOLERANCE_RATIO = 0.02
RADIUS_TOLERANCE_MIN = 0.5
RADIUS_TOLERANCE_RATIO = 0.1
SCALE_TOLERANCE = 0.01
MAX_DECIMALS = 3
MAX_PAIR_REPORTS = 8
MAX_SHAPES_FOR_PAIRS = 400
DEFAULT_FONT_SIZE = 16.0
CHAR_WIDTH_NARROW = 0.5
CHAR_WIDTH_WIDE = 0.6
BOLD_FACTOR = 1.08
ASCENT = 0.8
DESCENT = 0.2
BASELINE_SHIFT = 0.35
BASELINE_TOLERANCE = 0.12
MANY_STROKE_WIDTHS = 3
CLOSE_STROKE_RATIO = 1.5

INHERITED = {
    "fill", "stroke", "stroke-width", "stroke-linejoin", "stroke-linecap",
    "stroke-miterlimit", "fill-rule", "font-size", "font-weight", "font-family",
    "text-anchor", "dominant-baseline", "visibility",
}
SHAPE_TAGS = {"path", "rect", "circle", "ellipse", "line", "polyline", "polygon"}
NOT_RENDERED = {"defs", "symbol", "clipPath", "mask", "marker", "pattern",
                "linearGradient", "radialGradient", "filter", "metadata", "style",
                "title", "desc", "script"}
NO_PAINT = {None, "none", "transparent"}
CENTRAL_BASELINES = {"central", "middle"}


@dataclass
class Issue:
    level: str
    code: str
    where: str
    message: str


@dataclass
class Seg:
    kind: str
    start: tuple
    end: tuple
    pts: list
    t0: tuple
    t1: tuple

    @property
    def curved(self):
        return self.kind != "L"


@dataclass
class Sub:
    segs: list = field(default_factory=list)
    closed: bool = False
    start: tuple = (0.0, 0.0)
    zero_segments: int = 0
    scaled_arcs: int = 0

    @property
    def points(self):
        pts = [self.segs[0].start] if self.segs else [self.start]
        for seg in self.segs:
            pts.extend(seg.pts)
        return pts

    @property
    def end(self):
        return self.segs[-1].end if self.segs else self.start


@dataclass
class Shape:
    label: str
    tag: str
    style: dict
    own: dict
    subs: list
    order: int
    parent: object
    stroke_width: float
    nonuniform: bool
    rect: object = None
    fill_specified: bool = True
    clipped: bool = False

    @property
    def organic(self):
        """a path with free bezier curves: hand-shaped, so near-alignment is not a defect."""
        return self.tag == "path" and any(seg.kind == "C" for sub in self.subs for seg in sub.segs)

    @property
    def stroked(self):
        return self.style.get("stroke") not in NO_PAINT and self.stroke_width > 0

    @property
    def filled(self):
        return self.style.get("fill", "black") not in NO_PAINT

    @property
    def bbox(self):
        pts = [p for sub in self.subs for p in sub.points]
        return bbox_of(pts) if pts else None

    @property
    def opacity(self):
        return to_float(self.own.get("opacity"), 1.0) * to_float(self.own.get("fill-opacity"), 1.0)


@dataclass
class Text:
    label: str
    style: dict
    own: dict
    lines: list
    order: int
    matrix: tuple
    font_size: float


# ---------- small math helpers ----------

def sub_v(a, b):
    return (a[0] - b[0], a[1] - b[1])


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def norm(v):
    return math.hypot(v[0], v[1])


def turn_angle(a, b):
    """angle in degrees between two direction vectors, 0 means straight on."""
    na, nb = norm(a), norm(b)
    if na < EPS or nb < EPS:
        return 0.0
    cos = max(-1.0, min(1.0, (a[0] * b[0] + a[1] * b[1]) / (na * nb)))
    return math.degrees(math.acos(cos))


def bbox_of(pts):
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def grow(box, amount):
    return (box[0] - amount, box[1] - amount, box[2] + amount, box[3] + amount)


def boxes_overlap(a, b):
    return a[0] < b[2] - EPS and b[0] < a[2] - EPS and a[1] < b[3] - EPS and b[1] < a[3] - EPS


def box_contains(outer, inner, slack=EPS):
    return (inner[0] >= outer[0] - slack and inner[1] >= outer[1] - slack
            and inner[2] <= outer[2] + slack and inner[3] <= outer[3] + slack)


def box_area(box):
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def point_in_box(p, box):
    return box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]


def point_in_polygon(p, poly):
    inside, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > p[1]) != (yj > p[1]) and p[0] < (xj - xi) * (p[1] - yi) / (yj - yi) + xi:
            inside = not inside
        j = i
    return inside


def point_segment_distance(p, a, b):
    ab, ap = sub_v(b, a), sub_v(p, a)
    length2 = ab[0] ** 2 + ab[1] ** 2
    t = 0.0 if length2 < EPS else max(0.0, min(1.0, (ap[0] * ab[0] + ap[1] * ab[1]) / length2))
    return dist(p, (a[0] + t * ab[0], a[1] + t * ab[1]))


def point_polyline_distance(p, pts, closed):
    pairs = list(zip(pts, pts[1:]))
    if closed and pts:
        pairs.append((pts[-1], pts[0]))
    return min((point_segment_distance(p, a, b) for a, b in pairs), default=math.inf)


def signed_area(pts):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1])) / 2.0


def fmt(value):
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def to_float(value, default=0.0):
    if value is None:
        return default
    match = re.match(r"\s*([-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?)", str(value))
    return float(match.group(1)) if match else default


# ---------- transforms ----------

IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)
TRANSFORM_RE = re.compile(r"(matrix|translate|scale|rotate|skewX|skewY)\s*\(([^)]*)\)")


def mat_mul(m, n):
    return (m[0] * n[0] + m[2] * n[1], m[1] * n[0] + m[3] * n[1],
            m[0] * n[2] + m[2] * n[3], m[1] * n[2] + m[3] * n[3],
            m[0] * n[4] + m[2] * n[5] + m[4], m[1] * n[4] + m[3] * n[5] + m[5])


def apply(m, p):
    return (m[0] * p[0] + m[2] * p[1] + m[4], m[1] * p[0] + m[3] * p[1] + m[5])


def apply_vec(m, v):
    return (m[0] * v[0] + m[2] * v[1], m[1] * v[0] + m[3] * v[1])


def rotation_matrix(args):
    angle = math.radians(args[0])
    cos, sin = math.cos(angle), math.sin(angle)
    rot = (cos, sin, -sin, cos, 0.0, 0.0)
    if len(args) < 3:
        return rot
    cx, cy = args[1], args[2]
    return mat_mul(mat_mul((1, 0, 0, 1, cx, cy), rot), (1, 0, 0, 1, -cx, -cy))


def single_transform(name, args):
    if name == "matrix" and len(args) == 6:
        return tuple(args)
    if name == "translate" and args:
        return (1, 0, 0, 1, args[0], args[1] if len(args) > 1 else 0.0)
    if name == "scale" and args:
        return (args[0], 0, 0, args[1] if len(args) > 1 else args[0], 0, 0)
    if name == "rotate" and args:
        return rotation_matrix(args)
    if name == "skewX" and args:
        return (1, 0, math.tan(math.radians(args[0])), 1, 0, 0)
    if name == "skewY" and args:
        return (1, math.tan(math.radians(args[0])), 0, 1, 0, 0)
    return IDENTITY


def parse_transform(text):
    matrix = IDENTITY
    for name, raw in TRANSFORM_RE.findall(text or ""):
        args = [float(x) for x in re.split(r"[\s,]+", raw.strip()) if x]
        matrix = mat_mul(matrix, single_transform(name, args))
    return matrix


def scale_factors(m):
    return math.hypot(m[0], m[1]), math.hypot(m[2], m[3])


# ---------- segment builders ----------

def line_seg(a, b):
    d = sub_v(b, a)
    return Seg("L", a, b, [b], d, d)


def first_nonzero(*vectors):
    for v in vectors:
        if norm(v) > EPS:
            return v
    return (0.0, 0.0)


def cubic_seg(p0, c1, c2, p1):
    pts = []
    for i in range(1, CURVE_STEPS + 1):
        t = i / CURVE_STEPS
        u = 1 - t
        pts.append((u ** 3 * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t ** 3 * p1[0],
                    u ** 3 * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t ** 3 * p1[1]))
    t0 = first_nonzero(sub_v(c1, p0), sub_v(c2, p0), sub_v(p1, p0))
    t1 = first_nonzero(sub_v(p1, c2), sub_v(p1, c1), sub_v(p1, p0))
    return Seg("C", p0, p1, pts, t0, t1)


def quad_seg(p0, c, p1):
    c1 = (p0[0] + 2 / 3 * (c[0] - p0[0]), p0[1] + 2 / 3 * (c[1] - p0[1]))
    c2 = (p1[0] + 2 / 3 * (c[0] - p1[0]), p1[1] + 2 / 3 * (c[1] - p1[1]))
    seg = cubic_seg(p0, c1, c2, p1)
    seg.kind = "Q"
    return seg


def vector_angle(ux, uy):
    return math.atan2(uy, ux)


def arc_seg(p0, rx, ry, rotation, large, sweep, p1):
    """endpoint to center conversion from the svg spec, returns (seg, radii_were_scaled)."""
    rx, ry = abs(rx), abs(ry)
    if rx < EPS or ry < EPS:
        return line_seg(p0, p1), False
    phi = math.radians(rotation)
    cos, sin = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x1, y1 = cos * dx + sin * dy, -sin * dx + cos * dy
    lam = x1 * x1 / (rx * rx) + y1 * y1 / (ry * ry)
    scaled = lam > 1 + 1e-3
    if lam > 1:
        rx, ry = rx * math.sqrt(lam), ry * math.sqrt(lam)
    num = rx * rx * ry * ry - rx * rx * y1 * y1 - ry * ry * x1 * x1
    den = rx * rx * y1 * y1 + ry * ry * x1 * x1
    coef = math.sqrt(max(0.0, num / den)) * (-1 if bool(large) == bool(sweep) else 1)
    cxp, cyp = coef * rx * y1 / ry, -coef * ry * x1 / rx
    cx = cos * cxp - sin * cyp + (p0[0] + p1[0]) / 2
    cy = sin * cxp + cos * cyp + (p0[1] + p1[1]) / 2
    th1 = vector_angle((x1 - cxp) / rx, (y1 - cyp) / ry)
    dth = vector_angle((-x1 - cxp) / rx, (-y1 - cyp) / ry) - th1
    if sweep and dth < 0:
        dth += 2 * math.pi
    if not sweep and dth > 0:
        dth -= 2 * math.pi

    def point(theta):
        return (cos * rx * math.cos(theta) - sin * ry * math.sin(theta) + cx,
                sin * rx * math.cos(theta) + cos * ry * math.sin(theta) + cy)

    def tangent(theta):
        sign = 1 if dth >= 0 else -1
        return (sign * (-cos * rx * math.sin(theta) - sin * ry * math.cos(theta)),
                sign * (-sin * rx * math.sin(theta) + cos * ry * math.cos(theta)))

    pts = [point(th1 + dth * i / CURVE_STEPS) for i in range(1, CURVE_STEPS)] + [p1]
    return Seg("A", p0, p1, pts, tangent(th1), tangent(th1 + dth)), scaled


def reflect(point, about):
    return (2 * about[0] - point[0], 2 * about[1] - point[1])


def build_subpaths(tokens):
    """turn path tokens into subpaths of absolute segments."""
    subs, cur = [], None
    pos = start = (0.0, 0.0)
    last_ctrl, last_kind = None, ""
    for cmd, a in tokens:
        up, rel = cmd.upper(), cmd.islower()

        def pt(x, y):
            return (pos[0] + x, pos[1] + y) if rel else (x, y)

        if up == "M":
            pos = start = pt(a[0], a[1])
            cur = Sub(start=start)
            subs.append(cur)
            last_ctrl, last_kind = None, up
            continue
        if cur is None or cur.closed:
            cur = Sub(start=pos)
            subs.append(cur)
        if up == "Z":
            if dist(pos, start) > EPS:
                cur.segs.append(line_seg(pos, start))
            cur.closed, pos = True, start
            last_ctrl, last_kind = None, up
            continue
        ctrl, seg, scaled = None, None, False
        if up == "L":
            end = pt(a[0], a[1])
        elif up == "H":
            end = (pos[0] + a[0] if rel else a[0], pos[1])
        elif up == "V":
            end = (pos[0], pos[1] + a[0] if rel else a[0])
        elif up == "C":
            c1, ctrl, end = pt(a[0], a[1]), pt(a[2], a[3]), pt(a[4], a[5])
            seg = cubic_seg(pos, c1, ctrl, end)
        elif up == "S":
            c1 = reflect(last_ctrl, pos) if last_kind in "CS" and last_ctrl else pos
            ctrl, end = pt(a[0], a[1]), pt(a[2], a[3])
            seg = cubic_seg(pos, c1, ctrl, end)
        elif up == "Q":
            ctrl, end = pt(a[0], a[1]), pt(a[2], a[3])
            seg = quad_seg(pos, ctrl, end)
        elif up == "T":
            ctrl = reflect(last_ctrl, pos) if last_kind in "QT" and last_ctrl else pos
            end = pt(a[0], a[1])
            seg = quad_seg(pos, ctrl, end)
        else:
            end = pt(a[5], a[6])
            if dist(pos, end) > EPS:
                seg, scaled = arc_seg(pos, a[0], a[1], a[2], a[3], a[4], end)
        degenerate = dist(pos, end) < EPS and (seg is None or len(bbox_points(seg)) == 0)
        if degenerate:
            cur.zero_segments += 1
        else:
            cur.segs.append(seg or line_seg(pos, end))
            cur.scaled_arcs += int(scaled)
        pos, last_ctrl, last_kind = end, ctrl, up
    return [s for s in subs if s.segs or s.zero_segments]


def bbox_points(seg):
    """points of a segment that are away from its start, empty for a dot."""
    return [p for p in seg.pts if dist(p, seg.start) > EPS]


def transform_sub(sub, m):
    segs = [Seg(s.kind, apply(m, s.start), apply(m, s.end), [apply(m, p) for p in s.pts],
                apply_vec(m, s.t0), apply_vec(m, s.t1)) for s in sub.segs]
    return Sub(segs, sub.closed, apply(m, sub.start), sub.zero_segments, sub.scaled_arcs)


# ---------- basic shapes to path data ----------

def rect_radii(own):
    w, h = to_float(own.get("width")), to_float(own.get("height"))
    rx, ry = own.get("rx"), own.get("ry")
    rx_v = to_float(rx if rx is not None else ry)
    ry_v = to_float(ry if ry is not None else rx)
    return w, h, rx_v, ry_v


def rect_path(own):
    x, y = to_float(own.get("x")), to_float(own.get("y"))
    w, h, rx, ry = rect_radii(own)
    rx, ry = min(rx, w / 2), min(ry, h / 2)
    if w <= 0 or h <= 0:
        return ""
    if rx <= 0 or ry <= 0:
        return f"M{x} {y}H{x + w}V{y + h}H{x}Z"
    return (f"M{x + rx} {y}H{x + w - rx}A{rx} {ry} 0 0 1 {x + w} {y + ry}V{y + h - ry}"
            f"A{rx} {ry} 0 0 1 {x + w - rx} {y + h}H{x + rx}A{rx} {ry} 0 0 1 {x} {y + h - ry}"
            f"V{y + ry}A{rx} {ry} 0 0 1 {x + rx} {y}Z")


def ellipse_path(cx, cy, rx, ry):
    if rx <= 0 or ry <= 0:
        return ""
    return f"M{cx - rx} {cy}A{rx} {ry} 0 1 1 {cx + rx} {cy}A{rx} {ry} 0 1 1 {cx - rx} {cy}Z"


def points_path(own, close):
    nums = re.findall(r"[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?", own.get("points", ""))
    pairs = [f"{nums[i]} {nums[i + 1]}" for i in range(0, len(nums) - 1, 2)]
    return ("M" + "L".join(pairs) + ("Z" if close else "")) if len(pairs) > 1 else ""


def shape_path(tag, own):
    if tag == "path":
        return own.get("d", "")
    if tag == "rect":
        return rect_path(own)
    if tag == "circle":
        r = to_float(own.get("r"))
        return ellipse_path(to_float(own.get("cx")), to_float(own.get("cy")), r, r)
    if tag == "ellipse":
        return ellipse_path(to_float(own.get("cx")), to_float(own.get("cy")),
                            to_float(own.get("rx")), to_float(own.get("ry")))
    if tag == "line":
        return (f"M{to_float(own.get('x1'))} {to_float(own.get('y1'))}"
                f"L{to_float(own.get('x2'))} {to_float(own.get('y2'))}")
    return points_path(own, close=(tag == "polygon"))


# ---------- document model ----------

def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def own_attributes(el):
    own = {local(k): v for k, v in el.attrib.items()}
    for part in own.get("style", "").split(";"):
        if ":" in part:
            key, value = part.split(":", 1)
            own[key.strip()] = value.strip()
    return own


class Document:
    def __init__(self, root):
        self.root = root
        self.shapes, self.texts, self.issues = [], [], []
        self.counts = {}
        self.order = 0
        self.viewbox = self.read_viewbox()
        self.walk(root, {}, IDENTITY, None, False)

    def read_viewbox(self):
        nums = [float(x) for x in re.split(r"[\s,]+", self.root.get("viewBox", "").strip()) if x]
        if len(nums) == 4 and nums[2] > 0 and nums[3] > 0:
            return (nums[0], nums[1], nums[0] + nums[2], nums[1] + nums[3])
        w, h = to_float(self.root.get("width")), to_float(self.root.get("height"))
        return (0.0, 0.0, w, h) if w > 0 and h > 0 else None

    @property
    def size(self):
        return max(self.viewbox[2] - self.viewbox[0], self.viewbox[3] - self.viewbox[1])

    def add(self, level, code, where, message):
        self.issues.append(Issue(level, code, where, message))

    def label(self, tag, own):
        self.counts[tag] = self.counts.get(tag, 0) + 1
        return f"{tag}#{own['id']}" if own.get("id") else f"{tag}[{self.counts[tag]}]"

    def walk(self, el, inherited, matrix, parent, clipped):
        tag = local(el.tag)
        if tag in NOT_RENDERED:
            return
        own = own_attributes(el)
        if own.get("display") == "none":
            return
        style = dict(inherited)
        style.update({k: v for k, v in own.items() if k in INHERITED})
        matrix = mat_mul(matrix, parse_transform(own.get("transform")))
        # a clip or mask on this element or an ancestor trims the geometry on purpose
        clipped = clipped or own.get("clip-path", "none") != "none" or own.get("mask", "none") != "none"
        if tag in SHAPE_TAGS:
            self.add_shape(tag, own, style, matrix, parent, clipped)
        elif tag == "text":
            self.add_text(el, own, style, matrix)
            return
        for child in el:
            self.walk(child, style, matrix, el, clipped)

    def add_shape(self, tag, own, style, matrix, parent, clipped):
        label = self.label(tag, own)
        try:
            subs = build_subpaths(tokenize(shape_path(tag, own)))
        except PathError as exc:
            self.add(ERROR, "bad-path", label, str(exc))
            return
        sx, sy = scale_factors(matrix)
        scale = math.sqrt(abs(matrix[0] * matrix[3] - matrix[1] * matrix[2]))
        fixed = own.get("vector-effect") == "non-scaling-stroke"
        has_stroke = style.get("stroke") not in NO_PAINT
        width = to_float(style.get("stroke-width"), 1.0) * (1.0 if fixed else scale) if has_stroke else 0.0
        nonuniform = not fixed and abs(sx - sy) > SCALE_TOLERANCE * max(sx, sy, EPS)
        self.order += 1
        shape = Shape(label, tag, style, own, [transform_sub(s, matrix) for s in subs],
                      self.order, parent, width, nonuniform, fill_specified="fill" in style, clipped=clipped)
        if tag == "rect" and abs(matrix[1]) < EPS and abs(matrix[2]) < EPS:
            shape.rect = rect_radii(own)
        self.shapes.append(shape)

    def add_text(self, el, own, style, matrix):
        size = to_float(style.get("font-size"), DEFAULT_FONT_SIZE)
        x, y = to_float(own.get("x")), to_float(own.get("y"))
        lines = []
        if (el.text or "").strip():
            lines.append([x, y, el.text.strip()])
        for child in el:
            if local(child.tag) != "tspan":
                continue
            content = "".join(child.itertext()).strip()
            new_line = child.get("x") is not None or child.get("dy") is not None or child.get("y") is not None
            if new_line or not lines:
                x = to_float(child.get("x"), x)
                dy = child.get("dy", "0")
                y = to_float(child.get("y"), y) + to_float(dy) * (size if dy.strip().endswith("em") else 1.0)
                lines.append([x, y, content])
            else:
                lines[-1][2] += " " + content
            if (child.tail or "").strip() and lines:
                lines[-1][2] += " " + child.tail.strip()
        self.order += 1
        self.texts.append(Text(self.label("text", own), style, own, lines, self.order, matrix, size))


def text_boxes(text, char_width):
    """estimated bounding box per line, in root coordinates."""
    factor = char_width * (BOLD_FACTOR if text.style.get("font-weight") in ("bold", "600", "700", "800", "900") else 1.0)
    anchor = text.style.get("text-anchor", "start")
    central = text.style.get("dominant-baseline", text.own.get("dominant-baseline")) in CENTRAL_BASELINES
    boxes = []
    for x, y, content in text.lines:
        width = len(content) * text.font_size * factor
        left = x - {"middle": width / 2, "end": width}.get(anchor, 0.0)
        top = y - text.font_size * (0.5 if central else ASCENT)
        bottom = y + text.font_size * (0.5 if central else DESCENT)
        corners = [apply(text.matrix, p) for p in ((left, top), (left + width, top), (left, bottom), (left + width, bottom))]
        boxes.append(bbox_of(corners))
    return boxes


def union(boxes):
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def closed_outline(shape):
    """points of the first closed subpath, or None."""
    for sub in shape.subs:
        if sub.closed and len(sub.points) > 2:
            return sub.points
    return None


# ---------- document level checks ----------

def check_root(doc, raw):
    if doc.root.get("viewBox") is None:
        doc.add(ERROR, "no-viewbox", "svg", "root has no viewBox, so the image cannot scale; add viewBox=\"0 0 W H\"")
    if not doc.root.tag.startswith("{" + SVG_NS + "}"):
        doc.add(ERROR, "no-xmlns", "svg", f"root is missing xmlns=\"{SVG_NS}\"; the file will not render standalone")
    longest = max((len(m) for m in re.findall(r"\.(\d+)", raw)), default=0)
    if longest > MAX_DECIMALS:
        doc.add(INFO, "precision", "svg", f"numbers with up to {longest} decimals; {MAX_DECIMALS - 1} is enough, run optimize.py")


def check_ids(doc, raw):
    seen, ids = set(), set()
    for el in doc.root.iter():
        ident = el.get("id")
        if ident in seen:
            doc.add(ERROR, "duplicate-id", f"#{ident}", "id is used more than once; references will hit the wrong element")
        if ident:
            seen.add(ident)
            ids.add(ident)
    refs = set(re.findall(r"url\(\s*['\"]?#([^)'\"\s]+)", raw))
    for el in doc.root.iter():
        href = el.get("href") or el.get(XLINK_HREF) or ""
        if href.startswith("#"):
            refs.add(href[1:])
    for ref in sorted(refs - ids):
        doc.add(ERROR, "missing-ref", f"#{ref}", "referenced id does not exist; the paint, clip or use will silently fail")


# ---------- geometry checks ----------

def check_open_paths(doc, shape):
    for sub in shape.subs:
        if sub.closed or len(sub.segs) < 1 or not shape.stroked:
            continue
        gap = dist(sub.start, sub.end)
        if len(sub.segs) >= 2 and gap < EPS:
            doc.add(ERROR, "unclosed-return", shape.label,
                    "path returns to its start point without Z; the start corner gets two caps instead of a join. end with Z")
        elif len(sub.segs) >= 2 and gap < 1.5 * shape.stroke_width:
            doc.add(WARN, "near-closed", shape.label,
                    f"path ends {fmt(gap)} away from its start; close it with Z or move the endpoint")
        bends = len(sub.segs) >= 2 or sub.segs[0].curved
        if shape.filled and bends and gap > EPS:
            level = WARN if shape.fill_specified else ERROR
            reason = "" if shape.fill_specified else " (fill defaults to black)"
            doc.add(level, "open-path-filled", shape.label,
                    f"open stroked path is also filled{reason}; add fill=\"none\"")
            return


def joins_of(sub):
    pairs = list(zip(sub.segs, sub.segs[1:]))
    if sub.closed and len(sub.segs) > 1:
        pairs.append((sub.segs[-1], sub.segs[0]))
    return pairs


def check_joins(doc, shape):
    if not shape.stroked:
        return
    join = shape.style.get("stroke-linejoin", "miter")
    limit = to_float(shape.style.get("stroke-miterlimit"), 4.0)
    for sub in shape.subs:
        for prev, nxt in joins_of(sub):
            turn = turn_angle(prev.t1, nxt.t0)
            interior = 180.0 - turn
            where = f"({fmt(nxt.start[0])}, {fmt(nxt.start[1])})"
            if (prev.curved or nxt.curved) and KINK_MIN_DEG <= turn <= KINK_MAX_DEG:
                doc.add(WARN, "kink", shape.label,
                        f"join at {where} turns {fmt(turn)} deg; it is almost smooth, so it reads as a dent. "
                        "make the tangents collinear or make it a real corner")
            if join != "miter" or interior >= MITER_WARN_DEG or interior < 1.0:
                continue
            ratio = 1.0 / max(math.sin(math.radians(interior) / 2), EPS)
            if ratio > limit:
                doc.add(WARN, "miter-fallback", shape.label,
                        f"{fmt(interior)} deg corner at {where} exceeds the miter limit and is cut to a bevel, "
                        "unlike the other corners; set stroke-linejoin=\"round\"")
            else:
                doc.add(WARN, "miter-spike", shape.label,
                        f"{fmt(interior)} deg corner at {where} with a miter join sticks out "
                        f"{fmt(ratio * shape.stroke_width / 2)} past the point; set stroke-linejoin=\"round\"")


def check_viewbox(doc, shape):
    box = shape.bbox
    if not box or not doc.viewbox or shape.clipped:
        return
    if not box_contains(doc.viewbox, box, 0.01):
        doc.add(WARN, "outside-viewbox", shape.label,
                f"geometry {tuple(float(fmt(v)) for v in box)} extends outside the viewBox and is clipped")
    elif shape.stroked and not box_contains(doc.viewbox, grow(box, shape.stroke_width / 2), 0.01):
        doc.add(ERROR, "stroke-clipped", shape.label,
                f"stroke is clipped by the viewBox; inset the shape by half the stroke width ({fmt(shape.stroke_width / 2)})")


def check_segments(doc, shape):
    # rect, circle and ellipse are expanded to paths here; a zero-length edge in a
    # fully rounded rect is an artifact of that expansion and draws nothing
    zero = sum(s.zero_segments for s in shape.subs) if shape.tag not in ("rect", "circle", "ellipse") else 0
    if zero:
        doc.add(WARN, "zero-length", shape.label, f"{zero} zero-length segment(s); they add stray caps or dots")
    if any(s.scaled_arcs for s in shape.subs):
        doc.add(WARN, "arc-radius", shape.label,
                "arc radius is smaller than half the distance between its endpoints; the renderer scales it up, "
                "so the curve is not what was written")
    if shape.rect:
        w, h, rx, ry = shape.rect
        if rx > w / 2 + EPS or ry > h / 2 + EPS:
            doc.add(WARN, "radius-clamped", shape.label,
                    f"corner radius {fmt(max(rx, ry))} is more than half the side; it is clamped to {fmt(min(w, h) / 2)}")
    if shape.stroked and shape.nonuniform:
        doc.add(WARN, "stretched-stroke", shape.label,
                "non-uniform scale also stretches the stroke; bake the scale into the geometry "
                "or add vector-effect=\"non-scaling-stroke\"")


def check_winding(doc, shape):
    closed = [s.points for s in shape.subs if s.closed and len(s.points) > 2]
    if not shape.filled or len(closed) < 2 or shape.style.get("fill-rule", "nonzero") != "nonzero":
        return
    for inner in closed:
        for outer in closed:
            if inner is outer or not box_contains(bbox_of(outer), bbox_of(inner)):
                continue
            same = signed_area(inner) * signed_area(outer) > 0
            if same and point_in_polygon(inner[0], outer):
                doc.add(WARN, "hole-filled", shape.label,
                        "inner subpath winds the same way as the outer one, so the hole is filled; "
                        "reverse its direction or set fill-rule=\"evenodd\"")
                return


def is_whole(value):
    return abs(value - round(value)) < 0.01


def check_pixel_grid(doc, shape):
    width = shape.stroke_width
    if not shape.stroked or not is_whole(width):
        return
    odd = int(round(width)) % 2 == 1
    for sub in shape.subs:
        for seg in sub.segs:
            if seg.kind != "L":
                continue
            for axis in (0, 1):
                if abs(seg.start[axis] - seg.end[axis]) > EPS:
                    continue
                on_whole = is_whole(seg.start[axis])
                on_half = is_whole(seg.start[axis] - 0.5)
                if (odd and on_whole) or (not odd and on_half):
                    want = "x.5" if odd else "whole"
                    doc.add(WARN, "blurry-line", shape.label,
                            f"{fmt(width)}px straight stroke at {'xy'[axis]}={fmt(seg.start[axis])} straddles two pixel rows at 1x; "
                            f"put {'odd' if odd else 'even'} widths on {want} coordinates")
                    return


# ---------- pair checks ----------

def check_stacked_opacity(doc):
    hits = 0
    for i, a in enumerate(doc.shapes):
        for b in doc.shapes[i + 1:]:
            if a.parent is not b.parent or a.opacity >= 1 or b.opacity >= 1:
                continue
            if a.bbox and b.bbox and boxes_overlap(a.bbox, b.bbox):
                hits += 1
                if hits <= MAX_PAIR_REPORTS:
                    doc.add(WARN, "stacked-opacity", f"{a.label} + {b.label}",
                            "both shapes are transparent and overlap, so the overlap is darker; "
                            "put opacity on a parent <g> instead")


def open_ends(shape):
    """(point, outward direction) for each end of each open subpath."""
    ends = []
    for sub in shape.subs:
        if not sub.closed and sub.segs:
            ends.append((sub.start, (-sub.segs[0].t0[0], -sub.segs[0].t0[1])))
            ends.append((sub.end, sub.segs[-1].t1))
    return ends


def check_butt_joints(doc):
    stroked = [s for s in doc.shapes if s.stroked and s.style.get("stroke-linecap", "butt") == "butt"]
    for i, a in enumerate(stroked):
        for b in stroked[i + 1:]:
            for pa, da in open_ends(a):
                for pb, db in open_ends(b):
                    turn = turn_angle(da, (-db[0], -db[1]))
                    if dist(pa, pb) < 0.01 and KINK_MIN_DEG < turn < 180 - KINK_MIN_DEG:
                        doc.add(WARN, "butt-joint", f"{a.label} + {b.label}",
                                f"two strokes meet at ({fmt(pa[0])}, {fmt(pa[1])}) with butt caps, leaving a notch; "
                                "draw them as one path or use round caps")
                        break
                else:
                    continue
                break


def near_outline(point, shape, reach):
    for sub in shape.subs:
        if not sub.closed:
            continue
        pts = sub.points
        if point_polyline_distance(point, pts, True) <= reach:
            return True
    return False


def check_stacked_joints(doc):
    stroked = [s for s in doc.shapes if s.stroked]
    for part in stroked:
        ends = [p for p, _ in open_ends(part)]
        if len(ends) != 2:
            continue
        for body in stroked:
            if body is part or not closed_outline(body):
                continue
            reach = max(part.stroke_width, body.stroke_width)
            # an attached part (tail, tab, pointer) has two separate base points on the
            # body and sticks out of it; a loop that returns to its start, or a shape
            # lying inside the body, is something else
            if dist(ends[0], ends[1]) <= reach or box_contains(body.bbox, part.bbox, reach):
                continue
            if all(near_outline(p, body, reach) for p in ends):
                doc.add(WARN, "stacked-joint", f"{part.label} on {body.label}",
                        "open stroked part is attached to a stroked shape by overlapping it; the body's stroke "
                        "runs across the joint and the edges do not blend. merge both into one path")
                break


def check_concentric(doc):
    rects = [s for s in doc.shapes if s.rect and s.bbox]
    for outer in rects:
        for inner in rects:
            if inner is outer or not box_contains(outer.bbox, inner.bbox):
                continue
            a, b = outer.bbox, inner.bbox
            insets = (b[0] - a[0], b[1] - a[1], a[2] - b[2], a[3] - b[3])
            inset, r_out, r_in = insets[0], outer.rect[2], inner.rect[2]
            even = max(insets) - min(insets) <= INSET_TOLERANCE_RATIO * doc.size
            if not even or inset <= EPS or r_out <= 0:
                continue
            want = max(0.0, r_out - inset)
            if abs(r_in - want) > max(RADIUS_TOLERANCE_MIN, RADIUS_TOLERANCE_RATIO * r_out):
                doc.add(WARN, "corner-radius", f"{inner.label} in {outer.label}",
                        f"inner radius is {fmt(r_in)} but outer {fmt(r_out)} minus inset {fmt(inset)} gives {fmt(want)}; "
                        "the band between them is uneven at the corners")


def check_stroke_widths(doc, icon):
    widths = sorted({round(s.stroke_width, 2) for s in doc.shapes if s.stroked})
    if len(widths) < 2:
        return
    listed = ", ".join(fmt(w) for w in widths)
    close = any(b / a < CLOSE_STROKE_RATIO for a, b in zip(widths, widths[1:]))
    if icon:
        doc.add(WARN, "mixed-strokes", "svg", f"icon uses {len(widths)} stroke widths ({listed}); use one")
    elif len(widths) > MANY_STROKE_WIDTHS:
        doc.add(WARN, "mixed-strokes", "svg", f"{len(widths)} stroke widths ({listed}); keep to two or three with clear steps")
    elif close:
        doc.add(INFO, "mixed-strokes", "svg", f"stroke widths {listed} are close enough to look accidental")


def check_gaps(doc):
    for axis, name in ((0, "row"), (1, "column")):
        other = 1 - axis
        groups = {}
        for s in doc.shapes:
            box = s.bbox
            if not box:
                continue
            size = (round(box[2] - box[0], 1), round(box[3] - box[1], 1))
            center = round((box[other] + box[other + 2]) / 2, 1)
            groups.setdefault((size, center), []).append(s)
        for members in groups.values():
            if len(members) < 3:
                continue
            members.sort(key=lambda s: s.bbox[axis])
            gaps = [b.bbox[axis] - a.bbox[axis + 2] for a, b in zip(members, members[1:])]
            if min(gaps) >= -EPS and max(gaps) - min(gaps) > GAP_TOLERANCE_RATIO * doc.size:
                doc.add(WARN, "uneven-gaps", f"{members[0].label} ... {members[-1].label}",
                        f"{name} of {len(members)} equal shapes has gaps {', '.join(fmt(g) for g in gaps)}; "
                        "compute positions so the gaps are equal")


ALIGN_KEYS = (("left", lambda b: b[0]), ("right", lambda b: b[2]), ("top", lambda b: b[1]),
              ("bottom", lambda b: b[3]), ("center x", lambda b: (b[0] + b[2]) / 2),
              ("center y", lambda b: (b[1] + b[3]) / 2))


def check_alignment(doc):
    limit = NEAR_ALIGN_RATIO * doc.size
    found = []
    # free bezier shapes are placed by eye on purpose (illustrations, organic marks);
    # their bounding boxes almost lining up is noise, not a defect
    geometric = [s for s in doc.shapes if s.bbox and not s.organic]
    for i, a in enumerate(geometric):
        for b in geometric[i + 1:]:
            smaller = min(max(box[2] - box[0], box[3] - box[1]) for box in (a.bbox, b.bbox))
            pair_limit = min(limit, NEAR_ALIGN_SHAPE_RATIO * smaller)
            for name, key in ALIGN_KEYS:
                delta = abs(key(a.bbox) - key(b.bbox))
                if NEAR_ALIGN_MIN < delta <= pair_limit:
                    found.append((f"{a.label} / {b.label}", name, delta))
                    break
    for where, name, delta in found[:MAX_PAIR_REPORTS]:
        doc.add(WARN, "near-aligned", where, f"{name} edges differ by {fmt(delta)}; align them exactly or separate them clearly")
    if len(found) > MAX_PAIR_REPORTS:
        doc.add(INFO, "near-aligned", "svg", f"{len(found) - MAX_PAIR_REPORTS} more near-aligned pairs not listed")


# ---------- text checks ----------

def container_of(doc, text, center):
    best = None
    for shape in doc.shapes:
        box = shape.bbox
        if shape.order > text.order or not box or not closed_outline(shape):
            continue
        if point_in_box(center, box) and (best is None or box_area(box) < box_area(best.bbox)):
            best = shape
    return best


def check_text_fit(doc, text):
    if not text.lines:
        return
    narrow, wide = union(text_boxes(text, CHAR_WIDTH_NARROW)), union(text_boxes(text, CHAR_WIDTH_WIDE))
    center = ((narrow[0] + narrow[2]) / 2, (narrow[1] + narrow[3]) / 2)
    if doc.viewbox and not box_contains(doc.viewbox, narrow, 0.01):
        doc.add(ERROR, "text-clipped", text.label, "text runs outside the viewBox; check x, text-anchor and length")
    box = container_of(doc, text, center)
    if box is None:
        return
    inner = grow(box.bbox, -box.stroke_width / 2)
    hint = (f"estimated width {fmt(wide[2] - wide[0])}, room {fmt(inner[2] - inner[0])}; "
            "svg text never wraps: widen the shape, shorten the text, or break lines with <tspan>")
    if narrow[0] < inner[0] - EPS or narrow[2] > inner[2] + EPS:
        doc.add(ERROR, "text-overflow", f"{text.label} in {box.label}", "text is wider than its container; " + hint)
    elif wide[0] < inner[0] or wide[2] > inner[2]:
        doc.add(WARN, "text-tight", f"{text.label} in {box.label}", "text may touch or cross the container edge; " + hint)
    if narrow[1] < inner[1] - EPS or narrow[3] > inner[3] + EPS:
        doc.add(ERROR, "text-overflow", f"{text.label} in {box.label}", "text block is taller than its container")
    check_baseline(doc, text, box)


def check_baseline(doc, text, box):
    central = text.style.get("dominant-baseline", text.own.get("dominant-baseline")) in CENTRAL_BASELINES
    if central or len(text.lines) != 1:
        return
    y = apply(text.matrix, (text.lines[0][0], text.lines[0][1]))[1]
    mid = (box.bbox[1] + box.bbox[3]) / 2
    if abs(y - mid) < BASELINE_TOLERANCE * text.font_size:
        doc.add(WARN, "text-baseline", f"{text.label} in {box.label}",
                f"y={fmt(y)} is the box center, but y sets the baseline, so the text sits too high; "
                f"use y={fmt(mid + BASELINE_SHIFT * text.font_size)} (center + {BASELINE_SHIFT} x font-size)")


def check_text_overlap(doc):
    boxes = [(t, union(text_boxes(t, CHAR_WIDTH_NARROW))) for t in doc.texts if t.lines]
    for i, (a, box_a) in enumerate(boxes):
        for b, box_b in boxes[i + 1:]:
            if boxes_overlap(box_a, box_b):
                doc.add(WARN, "text-overlap", f"{a.label} + {b.label}", "two labels overlap; move one or shorten it")


def check_text_covered(doc):
    for text in doc.texts:
        if not text.lines:
            continue
        box = union(text_boxes(text, CHAR_WIDTH_NARROW))
        center = ((box[0] + box[2]) / 2, (box[1] + box[3]) / 2)
        for shape in doc.shapes:
            outline = closed_outline(shape)
            if shape.order > text.order and shape.filled and shape.opacity >= 1 and outline \
                    and point_in_polygon(center, outline):
                doc.add(WARN, "text-covered", f"{text.label} under {shape.label}",
                        "a filled shape is drawn after this text and covers it; later elements paint on top")
                break


# ---------- driver ----------

def lint(path, icon=None):
    with open(path, encoding="utf-8") as handle:
        raw = handle.read()
    try:
        root = ET.fromstring(raw.encode("utf-8"))
    except ET.ParseError as exc:
        return [Issue(ERROR, "xml", "svg", f"not well-formed xml: {exc}")]
    doc = Document(root)
    check_root(doc, raw)
    check_ids(doc, raw)
    if doc.viewbox is None:
        return doc.issues
    is_icon = icon if icon is not None else doc.size <= ICON_MAX_VIEWBOX
    for shape in doc.shapes:
        check_open_paths(doc, shape)
        check_joins(doc, shape)
        check_viewbox(doc, shape)
        check_segments(doc, shape)
        check_winding(doc, shape)
        if is_icon:
            check_pixel_grid(doc, shape)
    if len(doc.shapes) <= MAX_SHAPES_FOR_PAIRS:
        check_stacked_opacity(doc)
        check_butt_joints(doc)
        check_stacked_joints(doc)
        check_concentric(doc)
        check_gaps(doc)
        check_alignment(doc)
    check_stroke_widths(doc, is_icon)
    for text in doc.texts:
        check_text_fit(doc, text)
    check_text_overlap(doc)
    check_text_covered(doc)
    return sorted(doc.issues, key=lambda i: LEVEL_ORDER[i.level])


def report(issues, as_json):
    if as_json:
        print(json.dumps([i.__dict__ for i in issues], indent=2))
        return
    for issue in issues:
        print(f"{issue.level.upper():5} {issue.code:17} {issue.where}: {issue.message}")
    counts = {lvl: sum(1 for i in issues if i.level == lvl) for lvl in LEVEL_ORDER}
    print(f"\n{counts[ERROR]} error(s), {counts[WARN]} warning(s), {counts[INFO]} note(s)")


def main():
    parser = argparse.ArgumentParser(description="lint an svg for geometry and composition defects")
    parser.add_argument("file")
    parser.add_argument("--json", action="store_true", help="machine readable output")
    parser.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    parser.add_argument("--icon", dest="icon", action="store_true", default=None, help="force icon checks (pixel grid, one stroke width)")
    parser.add_argument("--no-icon", dest="icon", action="store_false", help="skip icon checks")
    args = parser.parse_args()
    issues = lint(args.file, args.icon)
    report(issues, args.json)
    failing = {ERROR, WARN} if args.strict else {ERROR}
    sys.exit(1 if any(i.level in failing for i in issues) else 0)


if __name__ == "__main__":
    main()
