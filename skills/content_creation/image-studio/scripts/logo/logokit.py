"""Shapes, letters and the parts of a logo. A concept file starts with `from logokit import *`; references/logo_logokit.md explains it.

Coordinates: x to the right, y DOWN, any size; 0 to 1000 is handy. Angles in degrees, clockwise, 0 points right.
Shapes never change: every operation gives a new one.
"""
import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

import skia
import uharfbuzz as hb

__all__ = ["Shape", "circle", "ellipse", "rect", "squircle", "poly", "ngon", "star", "ring", "arc", "wedge", "line", "curve", "path", "glyph", "text",
           "letters", "text_on_circle", "union", "load", "math", "concept", "palette", "mark", "word", "tagline", "icon", "mono", "on_dark", "lockup", "avatar"]


class LogoError(Exception):
    """A mistake in a concept file, with what to do about it."""


def number(v):
    return f"{v:.2f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(v) < 0.005 else f"{v:.2f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- shapes

class Shape:
    def __init__(self, p):
        self.p = p

    # combining
    def _op(self, other, kind):
        if not isinstance(other, Shape):
            raise LogoError(f"only shapes can be combined, not {type(other).__name__}; letters() gives a list, use union(list)")
        try:
            return Shape(skia.Op(self.p, other.p, kind))
        except RuntimeError:
            pass
        try:                                              # edges that lie almost on each other: a hair's breadth apart is enough
            return Shape(skia.Op(self.p, other.move(0.013, 0.017).p, kind))
        except RuntimeError:
            raise LogoError("these two shapes cannot be combined, their edges lie almost on each other; move or grow one by 0.5")

    def __add__(self, o): return self._op(o, skia.PathOp.kUnion_PathOp)
    def __sub__(self, o): return self._op(o, skia.PathOp.kDifference_PathOp)
    def __and__(self, o): return self._op(o, skia.PathOp.kIntersect_PathOp)
    def __xor__(self, o): return self._op(o, skia.PathOp.kXOR_PathOp)

    # moving
    def _map(self, m):
        q = skia.Path()
        self.p.transform(m, q)
        return Shape(q)

    def move(self, dx=0, dy=0): return self._map(skia.Matrix.Translate(dx, dy))

    def scale(self, sx, sy=None, about=None):
        x, y = about or self.center
        m = skia.Matrix.Translate(x, y)
        m.preScale(sx, sx if sy is None else sy)
        m.preTranslate(-x, -y)
        return self._map(m)

    def rotate(self, deg, about=None):
        x, y = about or self.center
        m = skia.Matrix()
        m.setRotate(deg, x, y)
        return self._map(m)

    def skew(self, deg):
        """Lean to the right, the baseline y=0 stays."""
        m = skia.Matrix()
        m.setSkew(-math.tan(math.radians(deg)), 0)
        return self._map(m)

    def mirror(self, x=None, y=None):
        """The reflection at the vertical line x, or at the horizontal line y."""
        if x is None and y is None:
            raise LogoError("mirror() needs x= or y=, the line to reflect at")
        m = skia.Matrix.Translate(2 * x if x is not None else 0, 2 * y if y is not None else 0)
        m.preScale(-1 if x is not None else 1, -1 if y is not None else 1)
        return self._map(m)

    def repeat(self, n, about=(500, 500), sweep=360):
        """n copies turned around a point, joined."""
        return union([self.rotate(i * sweep / n, about) for i in range(n)])

    def fit(self, x, y, w, h):
        """Scale without distortion and centre in the box."""
        k = min(w / self.w, h / self.h)
        s = self.scale(k, about=(0, 0))
        return s.move(x + w / 2 - s.center[0], y + h / 2 - s.center[1])

    # outline
    def grow(self, d, corner="round"):
        """Wider by d on every side; a negative d makes it thinner. corner: round, miter, bevel."""
        if not d:
            return self
        edge = stroked(self.p, 2 * abs(d), "butt", corner)
        return self + edge if d > 0 else self - edge

    def outline(self, width):
        """Only the contour, drawn inside the shape."""
        return self - self.grow(-width, "miter")

    def round(self, r, inner=0):
        """Round the corners that point out by r, and those that point in by `inner`. Anything thinner than 2r disappears."""
        s = self.grow(-r, "miter").grow(r) if r else self
        return s.grow(inner).grow(-inner) if inner else s

    # measuring
    @property
    def bounds(self):
        b = self.p.computeTightBounds()
        return b.left(), b.top(), b.right(), b.bottom()

    @property
    def w(self): return self.bounds[2] - self.bounds[0]
    @property
    def h(self): return self.bounds[3] - self.bounds[1]

    @property
    def center(self):
        l, t, r, b = self.bounds
        return (l + r) / 2, (t + b) / 2

    @property
    def empty(self): return self.p.isEmpty() or self.w < 1e-6 or self.h < 1e-6

    def segments(self):
        """(verb, points) with true curves: circles as cubics, not as many small pieces."""
        it = skia.Path.Iter(self.p, False)
        while True:
            verb, pts = it.next()
            name = str(verb).split(".")[-1][1:].split("_")[0]
            if name == "Done":
                return
            pts = [(q.x(), q.y()) for q in pts]
            if name == "Conic":
                k = 4 / 3 * it.conicWeight() / (1 + it.conicWeight())
                a, c, b = pts
                pts = [a, (a[0] + k * (c[0] - a[0]), a[1] + k * (c[1] - a[1])), (b[0] + k * (c[0] - b[0]), b[1] + k * (c[1] - b[1])), b]
                name = "Cubic"
            yield name, pts

    @property
    def nodes(self): return sum(1 for v, _ in self.segments() if v != "Close")

    def svg(self):
        out = []
        for verb, pts in self.segments():
            letter = {"Move": "M", "Line": "L", "Quad": "Q", "Cubic": "C", "Close": "Z"}[verb]
            use = pts if verb == "Move" else [] if verb == "Close" else pts[1:]
            out.append(letter + " ".join(f"{number(x)} {number(y)}" for x, y in use))
        return "".join(out)

    @property
    def fill_rule(self): return "evenodd" if self.p.getFillType() == skia.PathFillType.kEvenOdd else "nonzero"


def union(shapes):
    shapes = list(shapes)
    if not shapes:
        raise LogoError("union() got an empty list")
    out = shapes[0]
    for s in shapes[1:]:
        out = out + s
    return out


def stroked(p, width, cap, join):
    paint = skia.Paint(Style=skia.Paint.kStroke_Style, StrokeWidth=width, StrokeMiter=8,
                       StrokeCap={"butt": skia.Paint.kButt_Cap, "round": skia.Paint.kRound_Cap, "square": skia.Paint.kSquare_Cap}[cap],
                       StrokeJoin={"miter": skia.Paint.kMiter_Join, "round": skia.Paint.kRound_Join, "bevel": skia.Paint.kBevel_Join}[join])
    out = skia.Path()
    paint.getFillPath(p, out, None, 20)
    return Shape(skia.Simplify(out))


def circle(cx, cy, r): return Shape(skia.Path.Circle(cx, cy, r))
def ellipse(cx, cy, rx, ry): return Shape(skia.Path.Oval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)))


def rect(x, y, w, h, r=0):
    """r: one radius for all corners, or four, from the top left clockwise."""
    box, p = skia.Rect.MakeXYWH(x, y, w, h), skia.Path()
    if not isinstance(r, (tuple, list)):
        r = [r] * 4
    rr = skia.RRect()
    rr.setRectRadii(box, [skia.Point(min(v, w / 2, h / 2) if len(set(r)) == 1 else v, min(v, w / 2, h / 2) if len(set(r)) == 1 else v) for v in r])
    p.addRRect(rr)
    return Shape(p)


def squircle(cx, cy, size, n=5):
    """The soft square of app icons; n=2 is a circle, a large n a square."""
    steps, pts = 48, []
    for i in range(steps):
        c, s = math.cos(2 * math.pi * i / steps), math.sin(2 * math.pi * i / steps)
        k = size / 2 / (abs(c) ** n + abs(s) ** n) ** (1 / n)
        pts.append((cx + k * c, cy + k * s))
    return Shape(through(pts, True, 1))


def poly(points, r=0):
    """A closed polygon; r rounds every corner, or a list gives one radius per corner."""
    n, p = len(points), skia.Path()
    if n < 3:
        raise LogoError("poly() needs three points or more; line() draws a line")
    rs = list(r) if isinstance(r, (tuple, list)) else [r] * n
    if len(rs) != n:
        raise LogoError(f"poly() got {len(rs)} radii for {n} corners")
    a, b = points[-1], points[0]
    p.moveTo((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    for i in range(n):
        here, nxt = points[i], points[(i + 1) % n]
        if rs[i]:
            p.arcTo(here[0], here[1], (here[0] + nxt[0]) / 2, (here[1] + nxt[1]) / 2, rs[i])
        else:
            p.lineTo(*here)
    p.close()
    return Shape(skia.Simplify(p))


def ngon(cx, cy, radius, n, turn=0, r=0):
    """A regular polygon with a corner at the top."""
    return poly([(cx + radius * math.sin(math.radians(turn + 360 * i / n)), cy - radius * math.cos(math.radians(turn + 360 * i / n))) for i in range(n)], r)


def star(cx, cy, outer, inner, n=5, turn=0, r=0):
    pts = []
    for i in range(2 * n):
        q, a = (inner if i % 2 else outer), math.radians(turn + 180 * i / n)
        pts.append((cx + q * math.sin(a), cy - q * math.cos(a)))
    return poly(pts, r)


def ring(cx, cy, r, width): return circle(cx, cy, r) - circle(cx, cy, r - width)


def wedge(cx, cy, r, start, end):
    """A slice of a circle between two angles."""
    p = skia.Path()
    p.moveTo(cx, cy)
    p.arcTo(skia.Rect.MakeLTRB(cx - r, cy - r, cx + r, cy + r), start, end - start, False)
    p.close()
    return Shape(p)


def arc(cx, cy, r, start, end, width, cap="round"):
    """Part of a ring; r is the middle of the line. cap: round or butt."""
    if abs(end - start) >= 360:
        return ring(cx, cy, r + width / 2, width)
    o, i = r + width / 2, r - width / 2
    box = lambda q: skia.Rect.MakeLTRB(cx - q, cy - q, cx + q, cy + q)
    p = skia.Path()
    p.arcTo(box(o), start, end - start, True)
    if i > 0:
        p.arcTo(box(i), end, start - end, False)
    else:
        p.lineTo(cx, cy)
    p.close()
    out = Shape(p)
    if cap == "round":
        for a in (start, end):
            out += circle(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), width / 2)
    return out


def line(points, width, cap="round", join="round"):
    """A line of straight pieces with a constant width."""
    p = skia.Path()
    p.moveTo(*points[0])
    for q in points[1:]:
        p.lineTo(*q)
    return stroked(p, width, cap, join)


def through(points, closed, tension):
    """A smooth path through points (Catmull-Rom)."""
    n, p = len(points), skia.Path()
    at = (lambda i: points[i % n]) if closed else (lambda i: points[max(0, min(n - 1, i))])
    p.moveTo(*points[0])
    for i in range(n if closed else n - 1):
        a, b, c, d = at(i - 1), at(i), at(i + 1), at(i + 2)
        k = tension / 6
        p.cubicTo(b[0] + (c[0] - a[0]) * k, b[1] + (c[1] - a[1]) * k, c[0] - (d[0] - b[0]) * k, c[1] - (d[1] - b[1]) * k, *c)
    if closed:
        p.close()
    return p


def curve(points, width=None, cap="round", closed=False, tension=1):
    """A smooth line through the points. With width: a line of that width. Without: the filled area inside."""
    p = through(points, closed or width is None, tension)
    return stroked(p, width, cap, "round") if width else Shape(skia.Simplify(p))


TOKEN = re.compile(r"[MmLlHhVvCcSsQqTtAaZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def arc_numbers(d):
    """The two flags of an arc may be written without a space: a1 1 0 01.5.5 becomes a1 1 0 0 1 .5 .5"""
    num = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"
    one = re.compile(rf"\s*,?\s*({num})\s*,?\s*({num})\s*,?\s*({num})\s*,?\s*([01])\s*,?\s*([01])\s*,?\s*({num})\s*,?\s*({num})")
    out = []
    for part in re.split(r"(?=[MmLlHhVvCcSsQqTtAaZz])", d):
        if part[:1] in ("A", "a"):
            out.append(part[0] + " " + " ".join(" ".join(m) for m in one.findall(part[1:])))
        else:
            out.append(part)
    return " ".join(out)


def parse(d):
    toks, p, i = TOKEN.findall(arc_numbers(d)), skia.Path(), 0
    x = y = sx = sy = 0.0
    cmd, last, ctrl = "", "", (0, 0)
    take = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "T": 2, "A": 7, "Z": 0}
    while i < len(toks):
        if toks[i].isalpha():
            cmd = toks[i]
            i += 1
        elif not cmd or cmd in "Zz":
            raise LogoError("path(): a number stands where a command such as M or L is expected")
        c = cmd.upper()
        v = toks[i:i + take[c]]
        if len(v) < take[c] or any(t.isalpha() for t in v):
            raise LogoError(f"path(): the command {cmd} needs {take[c]} numbers")
        v, i = [float(t) for t in v], i + take[c]
        rel = cmd.islower()
        if rel and c in "MLCSQT":
            v = [a + (y if k % 2 else x) for k, a in enumerate(v)]
        if c == "M":
            x, y = sx, sy = v
            p.moveTo(x, y)
            cmd = "l" if rel else "L"
        elif c in "LHV":
            x, y = v if c == "L" else (v[0] + (x if rel else 0), y) if c == "H" else (x, v[0] + (y if rel else 0))
            p.lineTo(x, y)
        elif c in "CS":
            if c == "S":
                v = [2 * x - ctrl[0], 2 * y - ctrl[1]] + v if last in "CS" and last else [x, y] + v
            p.cubicTo(*v)
            ctrl, (x, y) = (v[2], v[3]), v[4:]
        elif c in "QT":
            if c == "T":
                v = [2 * x - ctrl[0], 2 * y - ctrl[1]] + v if last in "QT" and last else [x, y] + v
            p.quadTo(*v)
            ctrl, (x, y) = (v[0], v[1]), v[2:]
        elif c == "A":
            x, y = (v[5] + x, v[6] + y) if rel else v[5:]
            p.arcTo(v[0], v[1], v[2], skia.Path.kLarge_ArcSize if v[3] else skia.Path.kSmall_ArcSize,
                    skia.PathDirection.kCW if v[4] else skia.PathDirection.kCCW, x, y)
        else:
            p.close()
            x, y = sx, sy
        last = c
    return p


def path(d, rule="nonzero"):
    """A filled shape from SVG path data."""
    p = parse(d)
    p.setFillType(skia.PathFillType.kEvenOdd if rule == "evenodd" else skia.PathFillType.kWinding)
    return Shape(skia.Simplify(p))


# ---------------------------------------------------------------- letters

SCRIPTS = Path(__file__).resolve().parent
FONTS = json.loads((SCRIPTS / "fonts.json").read_text(encoding="utf-8"))
_faces, FOLDER = {}, [None]                               # FOLDER: where the concept files lie, for fonts and drawings of the user


def fonts_dir():
    beside = Path(sys.prefix).parent / "fonts"              # setup puts the fonts beside the Python that runs this
    if beside.is_dir():
        return beside
    from setup import repo_root
    return repo_root() / "assets" / "tools" / "fonts"


def own_file(name):
    here = FOLDER[0] or Path.cwd()
    found = [f for f in (Path(name), here / name, here.parent / name) if f.is_file()]
    if not found:
        raise LogoError(f"file not found: {name}; give it as seen from the logo folder, such as source/drawing.svg")
    return found[0]


def face(name, weight):
    """(font, axes, file) for a name from fonts.json or a font file of the user."""
    if Path(name).suffix.lower() in (".ttf", ".otf"):
        file = own_file(name)
    else:
        entry = next((f for f in FONTS["fonts"] if f["name"].lower() == name.lower()), None)
        if not entry:
            raise LogoError(f"no font called '{name}'. Run `logo.py fonts` for the list, or give a .ttf or .otf file")
        file = fonts_dir() / Path(min(entry["files"], key=lambda f: abs(f.get("weight", weight) - weight))["path"]).name
        if not file.is_file():
            raise LogoError(f"the font {name} is not installed; run setup.py")
    if file not in _faces:
        fc = hb.Face(hb.Blob.from_file_path(str(file)))
        _faces[file] = fc, {a.tag: a for a in fc.axis_infos}
    fc, axes = _faces[file]
    return hb.Font(fc), axes, file


class Pen:
    def __init__(self, path): self.p = path
    def moveTo(self, a): self.p.moveTo(a[0], -a[1])
    def lineTo(self, a): self.p.lineTo(a[0], -a[1])
    def curveTo(self, a, b, c): self.p.cubicTo(a[0], -a[1], b[0], -b[1], c[0], -c[1])
    def qCurveTo(self, a, b): self.p.quadTo(a[0], -a[1], b[0], -b[1])
    def closePath(self): self.p.close()
    def endPath(self): pass


USED = []                                                 # fonts of the concept that is being read, for the notes on licences


def letters(s, font="Inter", weight=500, size=1000, tracking=0, kern=None, features=None, **axes):
    """One line as a list of shapes, one per letter, in their places; baseline at y=0, start at x=0.

    tracking: space between letters, in thousandths of the size. kern: {0: -20} moves everything after the first letter closer by 20.
    features: {"liga": False, "ss01": True}. axes: width=, opsz=, SOFT=, WONK=, if the font has them.
    """
    f, have, file = face(font, weight)
    want = {"wght": weight, **{("wdth" if k == "width" else k): v for k, v in axes.items()}}
    unknown = [k for k in want if k != "wght" and k not in have]
    if unknown:
        raise LogoError(f"{font} has no axis {', '.join(unknown)}; it has {', '.join(have) or 'none'}")
    if "opsz" in have and "opsz" not in want:
        want["opsz"] = have["opsz"].max_value               # a logo is display type
    f.set_variations({k: max(have[k].min_value, min(have[k].max_value, v)) for k, v in want.items() if k in have})
    if font not in USED:
        USED.append(font)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(f, buf, features or {})
    k, x, out, groups, seen = size / f.face.upem, 0.0, [], {}, []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0:
            raise LogoError(f"{font} has no letter '{s[info.cluster]}'; choose another font (`logo.py fonts --text \"{s}\"` shows those that can write it)")
        if info.cluster not in groups:
            if seen:
                x += tracking * size / 1000 + (kern or {}).get(len(seen) - 1, 0) * size / 1000
            groups[info.cluster] = skia.Path()
            seen.append(info.cluster)
        one = skia.Path()
        f.draw_glyph_with_pen(info.codepoint, Pen(one))
        m = skia.Matrix.Translate(x + pos.x_offset * k, -pos.y_offset * k)
        m.preScale(k, k)
        groups[info.cluster].addPath(one, m)
        x += pos.x_advance * k
    for c in seen:
        if not groups[c].isEmpty():
            out.append(Shape(skia.Simplify(groups[c])))
    if not out:
        raise LogoError("there are no letters to draw")
    return out


def text(s, font="Inter", weight=500, size=1000, tracking=0, leading=1.0, align="left", **more):
    """One shape from one or more lines (\\n). The baseline of the first line is y=0, each further line is leading * size lower."""
    rows = []
    for i, row in enumerate(s.split("\n")):
        shape = union(letters(row, font, weight, size, tracking, **more))
        l, _, r, _ = shape.bounds
        rows.append(shape.move({"left": -l, "center": -(l + r) / 2, "right": -r}[align], i * leading * size))
    return union(rows)


def glyph(s, font="Inter", weight=500, height=1000, **more):
    """A letter as a shape, exactly `height` tall, with its top left at 0,0."""
    g = text(s, font, weight, 1000, **more)
    g = g.scale(height / g.h, about=(0, 0))
    return g.move(-g.bounds[0], -g.bounds[1])


def text_on_circle(s, cx, cy, r, font="Inter", weight=600, size=100, tracking=60, side="top", at=None, **more):
    """Letters around a circle with their feet on radius r. side: top (read clockwise) or bottom (read from left to right below)."""
    row = letters(s, font, weight, size, tracking, **more)
    left, right, out = row[0].bounds[0], row[-1].bounds[2], []
    cap = -min(l.bounds[1] for l in row)
    top = side == "top"
    turn = 0 if at is None else at
    radius = r if top else r + cap                         # below, the heads point to the middle, so the same ring is used
    for l in row:
        x = l.center[0]
        a = (x - (left + right) / 2) / (r + cap / 2)
        moved = l.move(cx - x, cy - radius if top else cy + radius)
        out.append(moved.rotate(math.degrees(a if top else -a) + turn, (cx, cy)))
    return union(out)


# ---------------------------------------------------------------- drawings of the user

def matrix_of(value):
    m = skia.Matrix()
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", value or ""):
        v = [float(t) for t in re.findall(r"[-+\d.eE]+", args)]
        if name == "matrix":
            m.preConcat(skia.Matrix.MakeAll(v[0], v[2], v[4], v[1], v[3], v[5], 0, 0, 1))
        elif name == "translate":
            m.preTranslate(v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            m.preScale(v[0], v[-1])
        elif name == "rotate":
            m.preRotate(v[0], *(v[1:3] if len(v) > 2 else (0, 0)))
        else:
            raise LogoError(f"load(): the transform {name} is not supported; redraw this part with the shapes of the kit")
    return m


def load(name):
    """The filled shapes of an SVG file, as a list of (shape, colour) from back to front."""
    out, skipped = [], set()

    def walk(el, m, fill, rule):
        tag = el.tag.split("}")[-1]
        css = dict(re.findall(r"([\w-]+)\s*:\s*([^;]+)", el.get("style") or ""))
        fill = css.get("fill", el.get("fill", fill)).strip()
        rule = css.get("fill-rule", el.get("fill-rule", rule)).strip()
        here = skia.Matrix.Concat(m, matrix_of(el.get("transform")))
        g = lambda k, d=0: float(re.sub(r"[a-z%]+$", "", el.get(k) or str(d)))
        shape = None
        if tag in ("defs", "clipPath", "mask", "title", "desc", "metadata", "symbol", "style"):
            return
        if tag == "path":
            shape = path(el.get("d") or "", rule)
        elif tag == "rect":
            shape = rect(g("x"), g("y"), g("width"), g("height"), g("rx", g("ry")))
        elif tag in ("circle", "ellipse"):
            shape = ellipse(g("cx"), g("cy"), g("r") or g("rx"), g("r") or g("ry"))
        elif tag == "polygon":
            v = [float(t) for t in re.findall(r"[-+\d.eE]+", el.get("points"))]
            shape = poly(list(zip(v[::2], v[1::2])))
        elif tag in ("text", "image", "use", "line", "polyline"):
            skipped.add(tag)
        if shape and css.get("stroke", el.get("stroke", "none")) != "none":
            skipped.add("stroke")
        if shape and fill != "none" and not shape.empty:
            out.append((shape._map(here), fill))
        for kid in el:
            walk(kid, here, fill, rule)

    walk(ET.parse(own_file(name)).getroot(), skia.Matrix(), "#000000", "nonzero")
    if skipped:
        NOTES.append(f"load({name}) leaves out: {', '.join(sorted(skipped))}")
    if not out:
        raise LogoError(f"{name} has no filled shapes; trace a picture of it with `logo.py trace`")
    return out


# ---------------------------------------------------------------- the parts of a logo

KINDS = ["wordmark", "lettermark", "monogram", "pictorial", "abstract", "negative-space", "combination", "emblem", "mascot", "line-art"]
NOTES = []


class Logo:
    def __init__(self, file):
        self.file, self.name, self.kind, self.idea = Path(file), "", "", ""
        self.colors = {"ink": "#111111", "accent": "#E4572E", "accent2": "#F2B134", "paper": "#FFFFFF", "dark": "#111111", "light": "#FFFFFF"}
        self.mark, self.icon, self.word, self.tag, self.mono = [], [], [], [], None
        self.dark, self.mono_icon = {}, None
        self.base, self.tag_size, self.bend = 0.0, 0.0, 14
        self.lock = {"primary": None, "scale": 1.9, "gap": 0.55, "stack_scale": 3.2, "stack_gap": 0.9}
        self.face = {"bg": None, "scale": 0.7}


NOW = [None]


def logo():
    if NOW[0] is None:
        NOW[0] = Logo("untitled.py")
    return NOW[0]


def layers(items, where):
    out = []
    for i in items:
        shape, color = i if isinstance(i, tuple) else (i, "ink")
        if not isinstance(shape, Shape):
            raise LogoError(f"{where}() takes shapes, or (shape, colour) pairs; it got {type(shape).__name__}")
        if shape.empty:
            raise LogoError(f"{where}(): one shape is empty; a cut or an overlap left nothing of it")
        out.append((shape, color))
    return out


def concept(name, kind, idea):
    """name: a word or two for the user. kind: one of KINDS. idea: one sentence, what is seen and why it fits."""
    if kind not in KINDS:
        raise LogoError(f"kind must be one of: {', '.join(KINDS)}")
    l = logo()
    l.name, l.kind, l.idea = name, kind, idea


def palette(**colors):
    """ink, accent, accent2, paper; dark and light: ground and ink of the version on dark; accent_dark, accent2_dark: brighter there. '#a>#b@90' is a gradient."""
    known = {"ink", "accent", "accent2", "paper", "dark", "light", "accent_dark", "accent2_dark"}
    for k, v in colors.items():
        if k not in known:
            raise LogoError(f"palette() knows {', '.join(sorted(known))}, not {k}")
        if not re.fullmatch(r"#[0-9a-fA-F]{6}(>#[0-9a-fA-F]{6}(@-?\d+)?)?", v):
            raise LogoError(f"palette({k}): write a colour as #1A2B3C, or a gradient as #1A2B3C>#4D5E6F@90")
    logo().colors.update(colors)


def mark(*items): logo().mark = layers(items, "mark")


def icon(*items):
    """A simpler form for very small places, when the mark itself is too detailed or there is only a word."""
    logo().icon = layers(items, "icon")


def word(first, *more, color="ink", base=0, **style):
    """The name: a string with font, weight, tracking ..., or shapes of your own that stand on y=base."""
    l = logo()
    if isinstance(first, str):
        l.word = [(text(first, **style), color)]
        l.base = first.count("\n") * style.get("leading", 1.0) * style.get("size", 1000)
    else:
        if style:
            raise LogoError("word(): font settings go with a string; give shapes their style in letters()")
        l.word, l.base = layers((first, *more), "word"), base


def tagline(s, font="Inter", weight=500, tracking=120, size=0.3, color="ink", **more):
    """A small second line. size: height of its capitals as a share of the word's height."""
    logo().tag, logo().tag_size = [(text(s, font, weight, 1000, tracking, **more), color)], size


def mono(*shapes, gap=None, icon=None):
    """The one-colour version: your own shapes, or gap=14 to cut a line between layers that touch. icon: one shape for icon()."""
    l = logo()
    if icon:
        l.mono_icon = layers([icon], "mono")[0][0]
    if shapes:
        l.mono = union(shapes)
    elif gap:
        l.mono = gap
    elif not icon:
        raise LogoError("mono() needs shapes, gap= or icon=")


def on_dark(mark=None, icon=None, white=None, icon_white=None):
    """Other drawings for dark ground, for what must not be turned round, such as a face. mark, icon: lists of layers.
    white, icon_white: one shape for the version in white only. The places stay the same as in mark() and icon()."""
    d = logo().dark
    for key, items in (("mark", mark), ("icon", icon)):
        if items:
            d[key] = layers(items, "on_dark")
    for key, shape in (("mark_white", white), ("icon_white", icon_white)):
        if shape:
            d[key] = layers([shape], "on_dark")


def lockup(primary=None, **sizes):
    """primary: horizontal, stacked, mark or word. scale, gap: mark beside the word; stack_scale, stack_gap: above it. All in heights of the word."""
    l = logo()
    if primary not in (None, "horizontal", "stacked", "mark", "word") or set(sizes) - set(l.lock):
        raise LogoError("lockup() takes primary= horizontal, stacked, mark or word, and scale, gap, stack_scale, stack_gap")
    l.lock.update(sizes, primary=primary or l.lock["primary"])


def avatar(bg=None, scale=0.7):
    """The round profile picture. bg: paper, dark, ink, accent or a colour; scale: how much of the circle the mark fills."""
    logo().face.update(bg=bg, scale=scale)
