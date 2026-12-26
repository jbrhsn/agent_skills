"""Draws plain SVG shapes to pixels and reads and writes PNG, without a browser. Standard library only.
Knows path, rect, circle, ellipse, line, polyline, polygon, g; flat fills, strokes, transforms, opacity.
Anything else (text, gradients, masks, filters, pictures) raises Fancy: then a browser is needed."""
import math, re, struct, zlib
import xml.etree.ElementTree as ET
from pathlib import Path
import colour


class Fancy(ValueError):
    pass


# ---------- PNG ----------
def write_png(path, w, h, rgba):
    rows = b"".join(b"\0" + bytes(rgba[y * w * 4:(y + 1) * w * 4]) for y in range(h))
    c = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    Path(path).write_bytes(b"\x89PNG\r\n\x1a\n" + c(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 6, 0, 0, 0)) + c(b"IDAT", zlib.compress(rows, 8)) + c(b"IEND", b""))


def read_png(path):
    """(width, height, rgba bytearray)"""
    d = Path(path).read_bytes()
    if d[:8] != b"\x89PNG\r\n\x1a\n":
        raise Fancy("not a PNG")
    pos, idat, plte, trns = 8, [], b"", b""
    while pos < len(d):
        n = struct.unpack(">I", d[pos:pos + 4])[0]
        k, b = d[pos + 4:pos + 8], d[pos + 8:pos + 8 + n]
        pos += n + 12
        if k == b"IHDR":
            w, h, depth, kind, _, _, lace = struct.unpack(">IIBBBBB", b)
        elif k == b"PLTE":
            plte = b
        elif k == b"tRNS":
            trns = b
        elif k == b"IDAT":
            idat.append(b)
    if lace or depth not in (8, 16) and kind != 3:
        raise Fancy("an unusual kind of PNG")
    ch = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[kind]
    bpp, line = max(1, ch * depth // 8), (w * ch * depth + 7) // 8
    raw, prev, out = zlib.decompress(b"".join(idat)), bytearray(line), bytearray(w * h * 4)
    for y in range(h):
        f, row = raw[y * (line + 1)], bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        if f == 1:
            for i in range(bpp, line):
                row[i] = (row[i] + row[i - bpp]) & 255
        elif f == 2:
            row = bytearray((a + b) & 255 for a, b in zip(row, prev))
        elif f == 3:
            for i in range(line):
                row[i] = (row[i] + ((row[i - bpp] if i >= bpp else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(line):
                a, b, c = row[i - bpp] if i >= bpp else 0, prev[i], prev[i - bpp] if i >= bpp else 0
                p = a + b - c
                pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev, o = row, y * w * 4
        if depth == 16:
            row = row[::2]
        if kind == 3:
            idx = [(row[x * depth // 8] >> (8 - depth - x * depth % 8)) & ((1 << depth) - 1) for x in range(w)]
            for x, i in enumerate(idx):
                out[o + 4 * x:o + 4 * x + 4] = plte[3 * i:3 * i + 3] + (trns[i:i + 1] or b"\xff")
        else:
            px = out[o:o + 4 * w]
            grey = kind in (0, 4)
            for c in range(3):
                px[c::4] = row[0 if grey else c::ch]
            px[3::4] = row[ch - 1::ch] if kind in (4, 6) else b"\xff" * w
            out[o:o + 4 * w] = px
    return w, h, out


# ---------- shapes to polygons ----------
def mul(a, b):
    return (a[0] * b[0] + a[2] * b[1], a[1] * b[0] + a[3] * b[1], a[0] * b[2] + a[2] * b[3], a[1] * b[2] + a[3] * b[3],
            a[0] * b[4] + a[2] * b[5] + a[4], a[1] * b[4] + a[3] * b[5] + a[5])


def matrix(text):
    m = (1, 0, 0, 1, 0, 0)
    for name, args in re.findall(r"(\w+)\s*\(([^)]*)\)", text or ""):
        v = [float(x) for x in re.findall(r"-?[\d.]+(?:e-?\d+)?", args)]
        if name == "matrix":
            t = tuple(v)
        elif name == "translate":
            t = (1, 0, 0, 1, v[0], v[1] if len(v) > 1 else 0)
        elif name == "scale":
            t = (v[0], 0, 0, v[-1], 0, 0)
        elif name == "rotate":
            c, s = math.cos(math.radians(v[0])), math.sin(math.radians(v[0]))
            t = (c, s, -s, c, 0, 0)
            if len(v) == 3:
                t = mul(mul((1, 0, 0, 1, v[1], v[2]), t), (1, 0, 0, 1, -v[1], -v[2]))
        elif name in ("skewX", "skewY"):
            k = math.tan(math.radians(v[0]))
            t = (1, 0, k, 1, 0, 0) if name == "skewX" else (1, k, 0, 1, 0, 0)
        else:
            raise Fancy(f"transform {name}")
        m = mul(m, t)
    return m


def arc(x1, y1, rx, ry, rot, large, sweep, x2, y2):
    rx, ry = abs(rx), abs(ry)
    if not rx or not ry or (x1, y1) == (x2, y2):
        return [(x2, y2)]
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    a, b = c * dx + s * dy, -s * dx + c * dy
    k = a * a / rx ** 2 + b * b / ry ** 2
    if k > 1:
        rx, ry = rx * math.sqrt(k), ry * math.sqrt(k)
    q = math.sqrt(max(0, (rx * ry) ** 2 / ((rx * b) ** 2 + (ry * a) ** 2) - 1)) * (-1 if large == sweep else 1)
    cx, cy = q * rx * b / ry, -q * ry * a / rx
    t1, t2 = math.atan2((b - cy) / ry, (a - cx) / rx), math.atan2((-b - cy) / ry, (-a - cx) / rx)
    d = t2 - t1
    if sweep and d < 0:
        d += 2 * math.pi
    if not sweep and d > 0:
        d -= 2 * math.pi
    n = max(6, int(abs(d) * 14))
    out = []
    for i in range(1, n + 1):
        t = t1 + d * i / n
        px, py = rx * math.cos(t) + cx, ry * math.sin(t) + cy
        out.append((c * px - s * py + (x1 + x2) / 2, s * px + c * py + (y1 + y2) / 2))
    return out


def outline(d):
    """Path data -> [(points, closed)...]"""
    tok = re.findall(r"[MmLlHhVvCcSsQqTtAaZz]|-?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?", d)
    out, pts, i, x, y, sx, sy, cmd, last = [], [], 0, 0, 0, 0, 0, "", None

    def flat(*p):
        n = 18
        for k in range(1, n + 1):
            t, q = k / n, list(p)
            while len(q) > 1:
                q = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1]) for a, b in zip(q, q[1:])]
            pts.append(q[0])

    def flags():  # arc flags may be written without spaces: "01 10"
        nonlocal i
        got = []
        for _ in range(2):
            t = tok[i]
            got.append(int(t[0]))
            if len(t) > 1:
                tok[i] = t[1:]
            else:
                i += 1
        return got
    while i < len(tok):
        if tok[i].isalpha():
            cmd = tok[i]; i += 1
            if cmd in "Zz":
                if pts:
                    out.append((pts, True))
                pts, x, y, last = [], sx, sy, None
                continue
        up, rel = cmd.upper(), cmd.islower()

        def num():
            nonlocal i
            i += 1
            return float(tok[i - 1])
        ox, oy = (x, y) if rel else (0, 0)
        pt = lambda: (ox + num(), oy + num())
        if up == "M":
            if pts:
                out.append((pts, False))
            x, y = pt()
            sx, sy, pts, cmd = x, y, [(x, y)], "l" if rel else "L"
            continue
        if not pts:
            pts = [(x, y)]
        c1 = None
        if up == "L":
            x, y = pt(); pts.append((x, y))
        elif up == "H":
            x = ox + num(); pts.append((x, y))
        elif up == "V":
            y = oy + num(); pts.append((x, y))
        elif up in "CS":
            a = pt() if up == "C" else (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == "C" else (x, y)
            b, e = pt(), pt()
            flat((x, y), a, b, e); c1, (x, y) = ("C", b), e
        elif up in "QT":
            a = pt() if up == "Q" else (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == "Q" else (x, y)
            e = pt()
            flat((x, y), a, e); c1, (x, y) = ("Q", a), e
        elif up == "A":
            rx, ry, rot = num(), num(), num()
            large, sweep = flags()
            e = pt()
            pts += arc(x, y, rx, ry, rot, large, sweep, *e); x, y = e
        last = c1
    if pts:
        out.append((pts, False))
    return out


def ellipse(cx, cy, rx, ry):
    return [([(cx + rx * math.cos(t * math.pi / 36), cy + ry * math.sin(t * math.pi / 36)) for t in range(72)], True)]


def thicken(lines, w, cap, join):
    """A stroke as many small pieces that all turn the same way."""
    r, out = w / 2, []
    circle = lambda x, y: out.append([(x + r * math.cos(t * math.pi / 10), y + r * math.sin(t * math.pi / 10)) for t in range(20)])
    for pts, closed in lines:
        P = [p for i, p in enumerate(pts) if not i or math.dist(p, pts[i - 1]) > 1e-6]
        if closed and len(P) > 1 and math.dist(P[0], P[-1]) > 1e-6:
            P.append(P[0])
        if len(P) == 1:
            if cap == "round":
                circle(*P[0])
            continue
        for i, (a, b) in enumerate(zip(P, P[1:])):
            L = math.dist(a, b)
            ux, uy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
            if cap == "square" and not closed:
                a = (a[0] - ux * r, a[1] - uy * r) if i == 0 else a
                b = (b[0] + ux * r, b[1] + uy * r) if i == len(P) - 2 else b
            nx, ny = -uy * r, ux * r
            out.append([(a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny), (a[0] + nx, a[1] + ny)])
        inner = range(1, len(P) - 1) if not closed else range(len(P) - 1)
        for i in inner:
            p, a, b = P[i], P[i - 1] if i else P[-2], P[i + 1]
            u, v = [(p[0] - a[0]), (p[1] - a[1])], [(b[0] - p[0]), (b[1] - p[1])]
            lu, lv = math.hypot(*u), math.hypot(*v)
            cross, dot = (u[0] * v[1] - u[1] * v[0]) / lu / lv, (u[0] * v[0] + u[1] * v[1]) / lu / lv
            if abs(cross) < .02 and dot > 0:
                continue
            if join == "round" or abs(cross) < .3 and dot > 0:
                circle(*p)
            else:
                s = -1 if cross > 0 else 1
                p1 = (p[0] - s * u[1] / lu * r, p[1] + s * u[0] / lu * r)
                p2 = (p[0] - s * v[1] / lv * r, p[1] + s * v[0] / lv * r)
                poly = [p, p1, p2]
                if join == "miter" and dot > -.875:
                    t = r * math.tan(math.acos(max(-1, min(1, dot))) / 2)
                    poly = [p, p1, (p1[0] + u[0] / lu * t, p1[1] + u[1] / lu * t), p2]
                area = sum(q[0] * w_[1] - w_[0] * q[1] for q, w_ in zip(poly, poly[1:] + poly[:1]))
                out.append(poly if area > 0 else poly[::-1])
        if cap == "round" and not closed:
            circle(*P[0]); circle(*P[-1])
    return out


STYLE = ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "fill-rule", "opacity", "fill-opacity", "stroke-opacity", "color", "display")


def shapes(svg, inks=None):
    """[(polygons, rule, '#colour', opacity)...], viewBox"""
    try:
        root = ET.fromstring(svg)
    except ET.ParseError as e:
        raise Fancy(f"the SVG is not well formed: {e}")
    num = lambda e, k, d=0.0: float(re.match(r"-?[\d.]+", e.get(k, "") or str(d))[0])
    box = [float(v) for v in re.findall(r"-?[\d.]+", root.get("viewBox", ""))] or [0, 0, num(root, "width", 100), num(root, "height", 100)]
    out = []

    def walk(e, m, st, alpha):
        tag = str(e.tag).split("}")[-1]
        if tag in ("title", "desc", "metadata", "namedview") or not isinstance(e.tag, str):
            return
        if tag in ("defs", "style"):
            if len(e) or (e.text or "").strip():
                raise Fancy(f"<{tag}>")
            return
        if tag not in ("svg", "g", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon"):
            raise Fancy(f"<{tag}>")
        if any(k in e.attrib for k in ("mask", "clip-path", "filter")):
            raise Fancy("a mask, clip or filter")
        mine = {k: e.get(k) for k in STYLE if e.get(k) is not None}
        mine.update({k.strip(): v.strip() for k, _, v in (p.partition(":") for p in e.get("style", "").split(";")) if k.strip() in STYLE})
        alpha *= float(mine.pop("opacity", 1))
        st = {**st, **mine}
        if st.get("display") == "none":
            return
        m = mul(m, matrix(e.get("transform")))
        if tag in ("svg", "g"):
            for c in e:
                walk(c, m, st, alpha)
            return
        if tag == "path":
            lines = outline(e.get("d", ""))
        elif tag == "rect":
            x, y, w, h = (num(e, k) for k in ("x", "y", "width", "height"))
            rx = num(e, "rx", num(e, "ry")); ry = num(e, "ry", rx)
            rx, ry = min(rx, w / 2), min(ry, h / 2)
            lines = outline(f"M{x + rx} {y}H{x + w - rx}A{rx} {ry} 0 0 1 {x + w} {y + ry}V{y + h - ry}A{rx} {ry} 0 0 1 {x + w - rx} {y + h}H{x + rx}A{rx} {ry} 0 0 1 {x} {y + h - ry}V{y + ry}A{rx} {ry} 0 0 1 {x + rx} {y}Z") if rx else \
                [([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], True)]
        elif tag == "circle":
            lines = ellipse(num(e, "cx"), num(e, "cy"), num(e, "r"), num(e, "r"))
        elif tag == "ellipse":
            lines = ellipse(num(e, "cx"), num(e, "cy"), num(e, "rx"), num(e, "ry"))
        elif tag == "line":
            lines = [([(num(e, "x1"), num(e, "y1")), (num(e, "x2"), num(e, "y2"))], False)]
        else:
            v = [float(x) for x in re.findall(r"-?(?:\d+\.?\d*|\.\d+)", e.get("points", ""))]
            lines = [(list(zip(v[::2], v[1::2])), tag == "polygon")]
        to = lambda P: [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in P]

        def paint(v):
            if v in (None, "none", "transparent"):
                return None
            if v.lower() == "currentcolor":
                v = st.get("color", "#000000")
            c = colour.parse(v)
            if not c:
                raise Fancy(f"the colour {v[:40]}")
            return c
        c = paint(st.get("fill", "#000000"))
        if c and tag != "line":
            out.append(([to(p) for p, _ in lines], st.get("fill-rule", "nonzero"), c, alpha * float(st.get("fill-opacity", 1))))
        c, w = paint(st.get("stroke")), float(re.match(r"[\d.]+", st.get("stroke-width", "1"))[0])
        if c and w:
            out.append(([to(p) for p in thicken(lines, w, st.get("stroke-linecap", "butt"), st.get("stroke-linejoin", "miter"))], "nonzero", c, alpha * float(st.get("stroke-opacity", 1))))
            if m[0] * m[3] - m[1] * m[2] < 0:
                pass  # a mirrored stroke turns as a whole, the pieces still agree
    walk(root, (1, 0, 0, 1, 0, 0), {}, 1.0)
    return out, box


def bounds(items):
    pts = [p for polys, *_ in items for q in polys for p in q]
    if not pts:
        raise Fancy("nothing is drawn")
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return min(xs), min(ys), max(xs), max(ys)


def draw(svg, width, ground=None, height=None):
    """Paint to (w, h, rgba). The picture keeps its shape and is centred if a height is given."""
    items, (bx, by, bw, bh) = shapes(svg)
    h = height or max(1, round(width * bh / bw))
    k = min(width / bw, h / bh)
    ox, oy = (width - bw * k) / 2 - bx * k, (h - bh * k) / 2 - by * k
    buf = [0.0] * (width * h * 4)  # premultiplied
    if ground:
        r, g, b = colour.rgb(ground)
        buf = [float(r), float(g), float(b), 1.0] * (width * h)
    SUB = 5 if width * h < 400_000 else 3
    for polys, rule, col, alpha in items:
        edges = {}
        for P in polys:
            Q = [((x * k + ox), (y * k + oy) * SUB) for x, y in P]
            for (x1, y1), (x2, y2) in zip(Q, Q[1:] + Q[:1]):
                if y1 == y2:
                    continue
                d = 1
                if y1 > y2:
                    x1, y1, x2, y2, d = x2, y2, x1, y1, -1
                a, b = max(0, math.ceil(y1 - .5)), min(h * SUB - 1, math.ceil(y2 - .5) - 1)
                s = (x2 - x1) / (y2 - y1)
                for yy in range(a, b + 1):
                    edges.setdefault(yy, []).append((x1 + (yy + .5 - y1) * s, d))
        r, g, b = colour.rgb(col)
        by_row = {}
        for yy in edges:
            by_row.setdefault(yy // SUB, []).append(edges[yy])
        for y, subs in by_row.items():
            cover = {}
            solid = []
            for cross in subs:
                cross.sort()
                wind = 0
                for (x1, d), (x2, _) in zip(cross, cross[1:]):
                    wind += d
                    if (wind if rule == "nonzero" else wind & 1) and x2 > x1:
                        a, z = max(0.0, x1), min(float(width), x2)
                        if z <= a:
                            continue
                        i, j = int(a), min(int(z), width - 1)
                        if i == j:
                            cover[i] = cover.get(i, 0) + z - a
                        else:
                            cover[i] = cover.get(i, 0) + i + 1 - a
                            cover[j] = cover.get(j, 0) + z - j
                            if j - i > 1:
                                solid.append((i + 1, j))
            for a, z in solid:
                for x in range(a, z):
                    cover[x] = cover.get(x, 0) + 1
            for x, c in cover.items():
                a = min(1, c / SUB) * alpha
                o = (y * width + x) * 4
                q = 1 - a
                buf[o] = buf[o] * q + r * a; buf[o + 1] = buf[o + 1] * q + g * a; buf[o + 2] = buf[o + 2] * q + b * a; buf[o + 3] = buf[o + 3] * q + a
    out = bytearray(width * h * 4)
    for o in range(0, len(buf), 4):
        a = buf[o + 3]
        if a > 0:
            out[o:o + 4] = bytes((min(255, round(buf[o] / a)), min(255, round(buf[o + 1] / a)), min(255, round(buf[o + 2] / a)), min(255, round(a * 255))))
    return width, h, out


def pieces(w, h, rgba):
    """How many separate shapes and enclosed holes a one-colour picture has."""
    on = [rgba[4 * i + 3] >= 128 for i in range(w * h)]
    seen, count = [False] * (w * h), {True: 0, False: 0}
    for s in range(w * h):
        if seen[s]:
            continue
        v, stack, edge, size = on[s], [s], False, 0
        seen[s] = True
        while stack:
            i = stack.pop()
            size += 1
            x, y = i % w, i // w
            if x in (0, w - 1) or y in (0, h - 1):
                edge = True
            near = [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)]
            if v:
                near += [(x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1), (x + 1, y + 1)]
            for a, b in near:
                j = b * w + a
                if 0 <= a < w and 0 <= b < h and not seen[j] and on[j] == v:
                    seen[j] = True
                    stack.append(j)
        if size >= max(1, w * h * .0004) and (v or not edge):
            count[v] += 1
    return count[True], count[False]
