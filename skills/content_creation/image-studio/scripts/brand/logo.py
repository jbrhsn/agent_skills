"""Logo versions and small-size tests. Standard library only; a browser is needed only for joined scripts and gradients."""
import html, re, shutil
from pathlib import Path
import art, browser, colour, ttf
import browser_setup as setup
import brandfile as bf
from brandfile import Stop, say

NS = 'xmlns="http://www.w3.org/2000/svg"'
f2 = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") if "." in f"{v:.2f}" else f"{v:.2f}"
SMALL = [(16, "browser tab"), (32, "comment picture"), (64, "video list")]


# ---------- cleaning and recolouring ----------
def clean(text):
    """A drawing we can work with: no scripts, no outside links, simple class styles written on the shapes, black made visible."""
    text = re.sub(r"(?s)<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->|<script\b.*?</script>|<script\b[^>]*/>|<foreignObject\b.*?</foreignObject>|<metadata\b.*?</metadata>", "", text)
    text = re.sub(r"\son\w+\s*=\s*(\"[^\"]*\"|'[^']*')", "", text)
    text = re.sub(r"\s(?:xlink:)?href\s*=\s*([\"'])(?!#).*?\1", "", text)
    text = re.sub(r"<(/?)svg:", r"<\1", text)
    text = re.sub(r"\s(?:inkscape|sodipodi|serif|sketch|xml|xlink|bx|vectornator|figma):[\w-]+=(\"[^\"]*\"|'[^']*')", "", text)
    text = re.sub(r"(?s)<(sodipodi|inkscape):[\w-]+\b.*?(?:/>|</\1:[\w-]+>)", "", text)
    m = re.search(r"(?s)<svg\b.*</svg>", text)
    if not m:
        raise Stop("this file has no <svg>...</svg> in it.")
    text = m[0]
    rules = {}
    for css in re.findall(r"(?s)<style\b[^>]*>(.*?)</style>", text):
        css = re.sub(r"<!\[CDATA\[|\]\]>|/\*.*?\*/", "", css, flags=re.S)
        for names, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
            for n in names.split(","):
                rules.setdefault(n.strip(), []).extend(p.partition(":")[::2] for p in body.split(";") if ":" in p)
    if rules and all(re.fullmatch(r"[.#]?[\w-]+", n) for n in rules):
        def put(t):
            if t[0].startswith("</"):
                return t[0]
            mine = [*rules.get(t[1], [])]
            for c in (re.search(r"\sclass=[\"']([^\"']*)", t[0]) or ["", ""])[1].split():
                mine += rules.get("." + c, [])
            i = re.search(r"\sid=[\"']([^\"']*)", t[0])
            mine += rules.get("#" + i[1], []) if i else []
            extra = "".join(f' {k.strip()}="{html.escape(v.strip())}"' for k, v in dict((k.strip(), v) for k, v in mine).items() if k in art.STYLE and not re.search(rf"\s{k}=", t[0]))
            return re.sub(r"(\s*/?>)$", lambda e: extra + e[0], t[0]) if extra else t[0]
        text = re.sub(r"<([\w-]+)\b(?:[^>\"']|\"[^\"]*\"|'[^']*')*>", put, re.sub(r"(?s)<style\b.*?</style>", "", text))
    head = re.match(r"<svg\b[^>]*>", text)[0]
    new = head if "xmlns=" in head else head.replace("<svg", f"<svg {NS}", 1)
    if not re.search(r"\sfill=", new) and "fill:" not in new:
        new = new[:-1] + ' fill="#000000">'
    return new + text[len(head):]


PAINT = re.compile(r"(\s(?:fill|stroke|stop-color|color)=[\"']|(?<=[\"';\s])(?:fill|stroke|stop-color|color)\s*:\s*)([^\"';]+)")


def colours(svg):
    out = {}
    for m in PAINT.finditer(svg):
        c = colour.parse(m[2])
        if c:
            out[c] = out.get(c, 0) + 1
    return list(out)


def recolour(svg, swap):
    return PAINT.sub(lambda m: m[1] + swap.get(colour.parse(m[2]) or "", m[2]), svg)


def neighbours(svg):
    """Which colours touch the ground, and which colours touch each other."""
    w, h, px = art.draw(svg, 160)
    known = colours(svg)
    cell = []
    for i in range(w * h):
        o = 4 * i
        if px[o + 3] < 128:
            cell.append(None)
        else:
            v = colour.lab_of(*map(colour.lin, px[o:o + 3]))
            cell.append(min(known, key=lambda k: sum((a - b) ** 2 for a, b in zip(v, LAB(k)))))
    out, meet, size = {}, {}, {}
    for i, a in enumerate(cell):
        size[a] = size.get(a, 0) + 1
        x, y = i % w, i // w
        for j, edge in ((i + 1, x == w - 1), (i + w, y == h - 1), (i - 1, x == 0), (i - w, y == 0)):
            b = None if edge else cell[j]
            if a and b is None:
                out[a] = out.get(a, 0) + 1
            elif a and b != a:
                meet.setdefault(a, {}).setdefault(b, 0)
                meet[a][b] += 1
    total = {a: out.get(a, 0) + sum(meet.get(a, {}).values()) for a in size if a}
    return {a for a in total if out.get(a, 0) > .12 * total[a]}, {a: {b for b, n in m.items() if n > .1 * total[a]} for a, m in meet.items() if a}


_lab = {}


def LAB(h):
    if h not in _lab:
        _lab[h] = colour.lab(h)
    return _lab[h]


def for_ground(svg, ground, ink, primary=None):
    """Colours that would vanish on this ground get the nearest tone that shows; near-greys take the ink."""
    try:
        outer, meet = neighbours(svg)
    except art.Fancy:
        outer, meet = set(colours(svg)), {}
    swap = {}
    need = 3.8 if colour.lch(ground)[0] < .35 else 3      # mid tones look dimmer on near-black than the number says
    for c in outer:
        if colour.contrast(c, ground) < need:
            swap[c] = ink if colour.lch(c)[1] < .05 or colour.lch(c)[0] < .3 else colour.readable(c, ground, need)
    for c in set(colours(svg)) - outer:
        near = [swap.get(b, b) for b in meet.get(c, ())]
        if swap and near and min(colour.contrast(c, n) for n in near) < 2.5 and any(b in swap for b in meet.get(c, ())):
            swap[c] = max((ground, ink), key=lambda k: min(colour.contrast(k, n) for n in near))
    return recolour(svg, swap), swap


def one_colour(svg, name="k"):
    """The drawing in a single colour. Inner shapes that carry the picture are cut out of it."""
    try:
        outer, _ = neighbours(svg)
    except art.Fancy:
        outer = set(colours(svg))
    ref = max(outer or colours(svg), key=lambda c: 0, default="#000000")
    cut = {c for c in set(colours(svg)) - outer if colour.contrast(c, ref) >= 1.6}
    flat = re.sub(r"(?s)<defs\b.*?</defs>", "", re.sub(r"url\(#[^)]*\)", "#000000", svg))
    if not cut:
        return PAINT.sub(lambda m: m[1] + ("currentColor" if colour.parse(m[2]) else m[2]), flat), None
    mask = PAINT.sub(lambda m: m[1] + (m[2] if not colour.parse(m[2]) else "#000000" if colour.parse(m[2]) in cut else "#ffffff"), flat)
    head = re.match(r"<svg\b[^>]*>", mask)[0]
    x, y, w, h = [float(v) for v in re.findall(r"-?[\d.]+", re.search(r"viewBox=[\"']([^\"']+)", head)[1])]
    fill = re.search(r"\sfill=[\"'][^\"']*[\"']", head)
    inner = f"<g{fill[0] if fill else ''}>{mask[len(head):-len('</svg>')]}</g>"
    return f'<svg {NS} viewBox="{f2(x)} {f2(y)} {f2(w)} {f2(h)}"><defs><mask id="cut-{name}">{inner}</mask></defs>' \
           f'<rect x="{f2(x)}" y="{f2(y)}" width="{f2(w)}" height="{f2(h)}" fill="currentColor" mask="url(#cut-{name})"/></svg>', mask


def pixels(svg, width, tint=None, height=None):
    """Draw; with a tint, the one-colour version in that colour."""
    if not tint:
        return art.draw(svg, width, None, height)
    plain, mask = one_colour(svg)
    if not mask:
        return art.draw(plain.replace("currentColor", tint), width, None, height)
    w, h, px = art.draw(mask, width, None, height)
    r, g, b = colour.rgb(tint)
    for o in range(0, len(px), 4):
        px[o + 3] = px[o + 3] * px[o] // 255
        px[o], px[o + 1], px[o + 2] = r, g, b
    return w, h, px


# ---------- putting parts together ----------
def tight(svg):
    """(inside, x, y, w, h) of what is really drawn."""
    items, box = art.shapes(svg)
    a, b, c, d = art.bounds(items)
    a, b, c, d = max(a, box[0]), max(b, box[1]), min(c, box[0] + box[2]), min(d, box[1] + box[3])
    head = re.match(r"<svg\b[^>]*>", svg)[0]
    keep = "".join(m[0] for m in re.finditer(r"\s(?:fill|stroke|stroke-width|stroke-linecap|stroke-linejoin|fill-rule|style|color)=(\"[^\"]*\"|'[^']*')", head))
    return f"<g{keep}>{svg[len(head):-len('</svg>')].strip()}</g>", a, b, c - a, d - b


def compose(parts, w, h):
    """parts: (tight part, x, y, scale)"""
    body = "\n".join(f'<g transform="translate({f2(x - p[1] * k)} {f2(y - p[2] * k)}) scale({k:.5g})">{p[0]}</g>' for p, x, y, k in parts)
    return f'<svg {NS} viewBox="0 0 {f2(w)} {f2(h)}">\n{body}\n</svg>'


def wordmark(lines, font_file, ink, spacing=0.0, middle=False):
    """Letters as shapes, one <path> per letter, so each can be edited."""
    f = ttf.Font(font_file)
    y, body = 0, []
    wide = [f.letters(line, 200, spacing)[1] for line in lines]
    for n, line in enumerate(lines):
        parts, _ = f.letters(line, 200, spacing)
        y += 0 if not n else 200 * (f.cap / f.upm) * 1.42 if line == line.upper() else 200 * (f.cap / f.upm) * 1.62
        body.append(f'<g id="line-{n + 1}" transform="translate({f2((max(wide) - wide[n]) / 2 if middle else 0)} {f2(y)})">' + "".join(f'\n<path id="l{n + 1}-{i + 1}" data-letter="{html.escape(c)}" d="{d}"/>' for i, (c, d) in enumerate(parts)) + "\n</g>")
    svg = f'<svg {NS} viewBox="-9999 -9999 19998 19998" fill="{ink}">' + "\n".join(body) + "</svg>"
    p = tight(svg)
    return f'<svg {NS} viewBox="{f2(p[1])} {f2(p[2])} {f2(p[3])} {f2(p[4])}" fill="{ink}">\n' + "\n".join(body) + "\n</svg>", 200 * f.cap / f.upm


# ---------- pictures into shapes ----------
def loops(w, h, a):
    """Outlines of a soft mask (0..255) at half strength, with the edge placed between pixels."""
    at = lambda x, y: a[y * w + x] if 0 <= x < w and 0 <= y < h else 0
    cut = lambda p, q: (127.5 - p) / (q - p)
    nxt = {}
    for y in range(-1, h):
        for x in range(-1, w):
            p, q, r, s = at(x, y), at(x + 1, y), at(x + 1, y + 1), at(x, y + 1)
            k = (p > 127.5) | (q > 127.5) << 1 | (r > 127.5) << 2 | (s > 127.5) << 3
            if k in (0, 15):
                continue
            T, R = ("h", x, y), ("v", x + 1, y)
            B, L = ("h", x, y + 1), ("v", x, y)
            pairs = {1: [(T, L)], 2: [(R, T)], 3: [(R, L)], 4: [(B, R)], 5: [(T, L), (B, R)], 6: [(B, T)], 7: [(B, L)],
                     8: [(L, B)], 9: [(T, B)], 10: [(R, T), (L, B)], 11: [(R, B)], 12: [(L, R)], 13: [(T, R)], 14: [(L, T)]}[k]
            for m, n in pairs:
                nxt[m] = n
    where = lambda e: (e[1] + .5 + cut(at(e[1], e[2]), at(e[1] + 1, e[2])), e[2] + .5) if e[0] == "h" else (e[1] + .5, e[2] + .5 + cut(at(e[1], e[2]), at(e[1], e[2] + 1)))
    out = []
    while nxt:
        start, e = next(iter(nxt)), None
        pts, e = [], start
        while e in nxt:
            pts.append(where(e))
            e = nxt.pop(e)
        area = abs(sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1]))) / 2
        if len(pts) > 3 and area > 3:
            out.append(pts)
    return out


def thin(P, eps):
    """Fewer points, same shape."""
    if len(P) < 4:
        return P
    far = max(range(len(P)), key=lambda i: (P[i][0] - P[0][0]) ** 2 + (P[i][1] - P[0][1]) ** 2)

    def go(Q):
        keep, todo = {0, len(Q) - 1}, [(0, len(Q) - 1)]
        while todo:
            a, b = todo.pop()
            (x1, y1), (x2, y2) = Q[a], Q[b]
            L = ((x2 - x1) ** 2 + (y2 - y1) ** 2) ** .5 or 1e-9
            best, at = eps, None
            for i in range(a + 1, b):
                d = abs((x2 - x1) * (y1 - Q[i][1]) - (x1 - Q[i][0]) * (y2 - y1)) / L
                if d > best:
                    best, at = d, i
            if at:
                keep.add(at)
                todo += [(a, at), (at, b)]
        return [Q[i] for i in sorted(keep)]
    return go(P[:far + 1])[:-1] + go(P[far:] + P[:1])[:-1]


def traced(w, h, a, eps=.22):
    return "".join("M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in thin(p, eps)) + "Z" for p in loops(w, h, a))


def shrink(w, h, px, most):
    k = max(1, -(-max(w, h) // most))
    if k == 1:
        return w, h, px
    W, H, out = w // k, h // k, bytearray((w // k) * (h // k) * 4)
    for y in range(H):
        for x in range(W):
            r = g = b = a = 0
            for yy in range(y * k, y * k + k):
                for o in range((yy * w + x * k) * 4, (yy * w + x * k + k) * 4, 4):
                    q = px[o + 3]
                    r += px[o] * q; g += px[o + 1] * q; b += px[o + 2] * q; a += q
            if a:
                out[(y * W + x) * 4:(y * W + x) * 4 + 4] = bytes((r // a, g // a, b // a, a // (k * k)))
    return W, H, out


def from_picture(w, h, px):
    """A flat logo picture -> (svg or None, colours). None when it has too many colours to be shapes."""
    w, h, px = shrink(w, h, px, 900)
    edge = [4 * i for i in range(w)] + [4 * (w * (h - 1) + i) for i in range(w)] + [4 * w * i for i in range(h)] + [4 * (w * i + w - 1) for i in range(h)]
    count = {}
    for o in edge:
        k = (px[o] >> 3, px[o + 1] >> 3, px[o + 2] >> 3) if px[o + 3] > 250 else None
        count.setdefault(k, []).append(o)
    top = max(count, key=lambda k: len(count[k]))
    # the ground is what fills most of the edge, unless the edge is see-through
    ground = colour.hexa(*px[count[top][0]:count[top][0] + 3]) if top and None not in count and len(count[top]) > .4 * len(edge) else None
    seen = {}
    for o in range(0, len(px), 4 * max(1, w * h // 60000)):
        if px[o + 3] > 200:
            k = (px[o] >> 4, px[o + 1] >> 4, px[o + 2] >> 4)
            v = seen.setdefault(k, [0, 0, 0, 0])
            v[0] += 1; v[1] += px[o]; v[2] += px[o + 1]; v[3] += px[o + 2]
    total = sum(v[0] for v in seen.values()) or 1
    groups = []
    for n, r, g, b in sorted(seen.values(), reverse=True):
        c = colour.hexa(r / n, g / n, b / n)
        near = next((x for x in groups if colour.gap(x[0], c) < .07), None)
        if near:
            near[1] += n
        else:
            groups.append([c, n])
    ink = total - sum(n for c, n in groups if ground and colour.gap(c, ground) < .07)
    main = [c for c, n in groups if n > .012 * ink]
    # soft edges make in-between colours: drop those that lie between two bigger ones and never fill an area
    size = dict(map(tuple, groups))
    code = [px[o] >> 3 << 10 | px[o + 1] >> 3 << 5 | px[o + 2] >> 3 if px[o + 3] > 200 else -1 for o in range(0, len(px), 4)]
    filled = {}
    for y in range(1, h - 1, 2):
        for i in range(y * w + 1, y * w + w - 1, 2):
            v = code[i]
            if v >= 0 and v == code[i - 1] == code[i + 1] == code[i - w] == code[i + w]:
                filled[v] = filled.get(v, 0) + 1
    solid = {c: 0 for c in main}
    for v, n in filled.items():
        c = colour.hexa((v >> 10 << 3) + 4, (v >> 5 & 31) * 8 + 4, (v & 31) * 8 + 4)
        k = min(main, key=lambda m: colour.gap(m, c)) if main else None
        if k and colour.gap(k, c) < .07:
            solid[k] += 4 * n
    keep = []
    for c in main:
        between = any(colour.gap(a, c) + colour.gap(c, b) < colour.gap(a, b) * 1.06 for a in keep for b in keep if a != b)
        if not between or solid[c] > .2 * size[c] / total * w * h:
            keep.append(c)
    covered = sum(n for c, n in groups if min(colour.gap(c, k) for k in keep) < .12) / total
    if len(keep) > 6 or covered < .85:
        return None, keep
    inks = [c for c in keep if ground is None or colour.gap(c, ground) > .05]
    if not inks:
        return None, keep
    # paint order: each layer also lies under the ones above it, so no thin gaps show
    lin = {c: colour.rgb(c) for c in inks + ([ground] if ground else [])}
    names = list(lin)
    near = {}
    which, close = [], []
    for o in range(0, len(px), 4):
        k = (px[o] >> 2, px[o + 1] >> 2, px[o + 2] >> 2)
        if k not in near:
            d, n = min((sum((4 * a + 2 - b) ** 2 for a, b in zip(k, lin[n])), n) for n in names)
            near[k] = n, d < 600
        n, ok = near[k]
        clear = px[o + 3] < 128
        which.append(None if clear or n == ground else n)
        close.append(None if clear or not ok else n)
    order = sorted(inks, key=lambda c: -which.count(c))
    if ground and len(order) == 1:  # true soft edge: how far each pixel is from the ground to the ink
        g, i = lin[ground], lin[order[0]]
        d = [b - a for a, b in zip(g, i)]
        L = sum(v * v for v in d)
        alpha = [max(0, min(255, round(255 * sum((px[4 * n + c] - g[c]) * d[c] for c in range(3)) / L))) for n in range(w * h)]
        layers = [(order[0], alpha)]
    elif len(order) == 1:
        layers = [(order[0], [px[4 * n + 3] for n in range(w * h)])]
    else:
        rank = {c: n for n, c in enumerate(order)}
        masks = [[255 if k in rank and rank[k] >= n else 0 for k in which] for n in range(len(order))]
        for i, mix in shares(w, h, px, close, lin):
            for n, a in enumerate(masks):
                a[i] = round(255 * sum(v for c, v in mix if rank.get(c, -1) >= n))
        layers = list(zip(order, masks))
    body = "\n".join(f'<path fill="{c}" fill-rule="evenodd" d="{traced(w, h, a)}"/>' for c, a in layers)
    svg = f'<svg {NS} viewBox="0 0 {w} {h}">\n{body}\n</svg>'
    p = tight(svg)
    return svg.replace(f'viewBox="0 0 {w} {h}"', f'viewBox="{f2(p[1])} {f2(p[2])} {f2(p[3])} {f2(p[4])}"'), order


def shares(w, h, px, close, lin):
    """For each edge pixel, how much of it belongs to each of the two flat colours beside it."""
    for y in range(h):
        for x in range(w):
            i = y * w + x
            c, o = close[i], 4 * i
            see = px[o + 3] / 255
            if c and see > .98 or see < .02:
                continue
            count = {}
            for yy in range(max(0, y - 2), min(h, y + 3)):
                for k in close[yy * w + max(0, x - 2):yy * w + min(w, x + 3)]:
                    if k:
                        count[k] = count.get(k, 0) + 1
            if not count:
                continue
            p = px[o:o + 3]
            best = None
            few = sorted(count, key=count.get, reverse=True)[:4]
            for m, a in enumerate(few):
                A = lin[a]
                for b in few[m + 1:] or ([a] if len(few) == 1 else []):
                    d = [q - r for q, r in zip(lin[b], A)]
                    L = sum(v * v for v in d)
                    s = max(0, min(1, sum((p[n] - A[n]) * d[n] for n in range(3)) / L)) if L else 0
                    off = sum((A[n] + s * d[n] - p[n]) ** 2 for n in range(3))
                    if best is None or off < best[0]:
                        best = off, a, b, s
            _, a, b, s = best
            yield i, ((a, (1 - s) * see), (b, s * see))


def symbol(svg):
    """The part of a full logo that stands apart: (its shapes, side) or None. Wide empty strips divide symbol and words."""
    try:
        w, h, px = pixels(svg, 900)
    except art.Fancy:
        return None
    for side in ("left", "top"):
        n, m = (w, h) if side == "left" else (h, w)
        used = [any(px[4 * ((j * w + i) if side == "left" else (i * w + j)) + 3] > 60 for j in range(m)) for i in range(n)]
        gaps, start = [], None
        for i, u in enumerate(used):
            if not u and start is None:
                start = i
            elif u and start is not None:
                gaps.append((i - start, start)); start = None
        gaps.sort(reverse=True)
        if not gaps or side == "left" and len(gaps) > 1 and gaps[0][0] < 1.5 * gaps[1][0]:
            continue
        cut = gaps[0][1]
        W, H = (cut, h) if side == "left" else (w, cut)
        part = bytearray(b"".join(bytes(px[4 * y * w:4 * (y * w + W)]) for y in range(H)))
        rows = [y for y in range(H) if any(part[4 * (y * W + x) + 3] > 60 for x in range(W))]
        cols = [x for x in range(W) if any(part[4 * (y * W + x) + 3] > 60 for y in rows)]
        if not rows or not cols:
            continue
        pw, ph = cols[-1] - cols[0] + 1, rows[-1] - rows[0] + 1
        if .45 < pw / ph < 2.2 and max(pw, ph) > .1 * w:
            s, _ = from_picture(W, H, part)
            if s:
                return s, side
    return None


# ---------- small-size tests ----------
def small_test(svg):
    """What is lost when the mark is tiny. Returns (faults, notes)."""
    bad, note = [], []
    p = tight(svg)
    box = max(p[3], p[4])
    sq = compose([(p, (box - p[3]) / 2, (box - p[4]) / 2, 1)], box, box)
    big = pixels(sq, 256, "#000000")
    parts, holes = art.pieces(*big)
    for size, where in SMALL[:2]:
        w, h, px = pixels(sq, size, "#000000")
        s, o = art.pieces(w, h, px)
        ink = sum(px[3::4]) / 255 / (w * h)
        soft = sum(1 for v in px[3::4] if 40 < v < 215) / max(1, sum(1 for v in px[3::4] if v >= 40))
        line = []
        if parts > 1 and s < parts:
            line.append(f"{parts} separate parts become {s}")
        if o < holes:
            line.append(f"{holes} open space{'s' if holes > 1 else ''} inside become{'' if holes > 1 else 's'} {o}")
        if soft > .72:
            line.append("its lines are thinner than a pixel, so it turns grey")
        if ink < .1:
            line.append("very little of the square is filled")
        if line:
            (bad if size == 32 else note).append(f"mark at {size} px ({where}): " + "; ".join(line) + ". Use fewer, thicker shapes and wider gaps.")
    if max(p[3], p[4]) > 2.2 * min(p[3], p[4]):
        note.append("the mark is very long for a round profile picture. Use one letter or a compact shape for it.")
    if parts > 7:
        note.append(f"the mark has {parts} separate pieces. People remember one shape.")
    return bad, note


class Sheet:
    """A picture to paste other pictures and words on."""
    def __init__(self, w, h, ground):
        self.w, self.h, self.px = w, h, bytearray(bytes((*colour.rgb(ground), 255)) * (w * h))

    def box(self, x, y, w, h, c):
        row = bytes((*colour.rgb(c), 255)) * w
        for yy in range(y, y + h):
            self.px[(yy * self.w + x) * 4:(yy * self.w + x + w) * 4] = row

    def put(self, pic, x, y, big=1, circle=False):
        w, h, px = pic
        for yy in range(h * big):
            for xx in range(w * big):
                if circle and (xx + .5 - w * big / 2) ** 2 + (yy + .5 - h * big / 2) ** 2 > (w * big / 2) ** 2:
                    continue
                X, Y = x + xx, y + yy
                if 0 <= X < self.w and 0 <= Y < self.h:
                    s, o = (yy // big * w + xx // big) * 4, (Y * self.w + X) * 4
                    a = px[s + 3]
                    if a:
                        for c in range(3):
                            self.px[o + c] = (px[s + c] * a + self.px[o + c] * (255 - a)) // 255

    def words(self, text, x, y, size, c, file):
        d, w = ttf.Font(file).path(text, size)
        if d:
            self.put(art.draw(f'<svg {NS} viewBox="0 {-size} {w + 4} {size * 1.4}"><path fill="{c}" d="{d}"/></svg>', int(w + 4)), x, y - size)

    def save(self, path):
        art.write_png(path, self.w, self.h, self.px)


def fit(svg, w, h):
    p = tight(svg)
    k = min(w / p[3], h / p[4])
    return art.draw(svg_of(p), max(1, round(p[3] * k))) if "mask" not in svg else None


def svg_of(p):
    return f'<svg {NS} viewBox="{f2(p[1])} {f2(p[2])} {f2(p[3])} {f2(p[4])}">{p[0]}</svg>'


# ---------- the command ----------
def make(b, full=None, mark=None, word=None, lines=None, font=None, weight=None, spacing=0.0, tint="ink", initials=None, own_dark=None, avatar=None):
    """Write every version into brand/logo and test them. Returns (faults, notes, files)."""
    c, out, bad, note = b.c, b.dir / "logo", [], []
    src = out / "source"
    src.mkdir(parents=True, exist_ok=True)
    disp = b.type.get("display", {})
    fam, wt = font or disp.get("family"), int(weight or disp.get("weight", 700))
    ink = c["light.brand-shape"] if tint == "brand" else c["light.on-surface"]
    face = bf.letters(fam, wt, b.dir) if fam else None

    def load(path, what):
        path = Path(path)
        if not path.is_file():
            raise Stop(f"{path} does not exist.")
        if path.resolve().parent != src.resolve():
            keep = src / f"{what}-original{path.suffix.lower()}"
            shutil.copyfile(path, keep)
        if path.suffix.lower() == ".svg":
            s = clean(path.read_text(encoding="utf-8-sig"))
            try:
                return svg_of(tight(s))
            except art.Fancy as e:
                if "<text" in s:
                    raise Stop(f"{path.name} holds real text, which changes with the fonts on each computer. Turn the letters into shapes: bk.py logo --text \"NAME\" makes them, one path per letter.")
                raise Stop(f"{path.name} uses {e}, which cannot be split into versions. Save a flat copy without gradients, masks or filters (plain fills and strokes), or give a PNG of a flat version.")
        import measure
        w, h, px = measure.picture(path, b.dir)
        s, cols = from_picture(w, h, px)
        if not s:
            raise Stop(f"{path.name} has too many colours or shades to become clean shapes ({len(cols)} main colours). Ask for the original SVG or a flat version. For a photo, draw a simple mark instead.")
        note.append(f"{path.name} was a picture, so its outline was traced. If an original SVG exists, use that: edges will be cleaner.")
        return s

    if own_dark and not full:
        raise Stop("--dark is the user's version of --full for dark ground. Give both.")
    if own_dark:
        own_dark = load(own_dark, "dark")
    cap = centred = None
    if full:
        full = load(full, "full")
    if mark:
        mark = load(mark, "mark")
        (src / "mark.svg").write_text(mark, encoding="utf-8")
    if word:
        word = load(word, "word")
        if tint == "brand" or len(colours(word)) == 1:
            word = recolour(word, {k: ink for k in colours(word)})
    elif not full:
        lines = [x.strip() for x in (lines or b.name).split("|") if x.strip()]
        text = "".join(lines)
        if not fam:
            raise Stop("there is no headline font yet. Set typography.display in DESIGN.md first.")
        if any(0x0590 <= ord(ch) <= 0x109F or 0x1780 <= ord(ch) <= 0x18AF for ch in text):
            word = joined_word(b, lines, wt, src, note)
        elif not face:
            raise Stop(f"the letters of {fam} cannot be read as shapes. Put a .ttf file of it in {b.dir.name}/fonts, or choose --font from `bk.py fonts`.")
        else:
            gone = ttf.Font(face[0]).missing(text)
            if gone:
                raise Stop(f"{fam} has no shapes for: {' '.join(gone)}. Choose another --font, or put the full .ttf in {b.dir.name}/fonts.")
            if abs(face[1] - wt) > 120:
                note.append(f"the wordmark uses {fam} {face[1]}, the nearest ready weight to {wt}.")
            word, cap = wordmark(lines, face[0], ink, spacing)
            if len(lines) > 1:
                centred = recolour(c_ := wordmark(lines, face[0], ink, spacing, True)[0], {k: ink for k in colours(c_)})
        if word:
            word = recolour(word, {k: ink for k in colours(word)})
            (src / "word.svg").write_text(word, encoding="utf-8")
    drawn = bool(mark)
    if not mark and (initials or not full and word):
        first = (initials or re.sub(r"[^\w]", "", b.name)[:1]).strip() or "A"
        if face and not ttf.Font(face[0]).missing(first):
            mark, _ = wordmark([first], face[0], ink, 0)
            note.append("no mark was given, so small places use the letter " + first + ". It works, but it is plain. A mark with one idea is better: references/brand_logo.md.")
    kinds = {}
    if full:
        kinds["full"] = full
        found = None if mark else symbol(full)
        if found:
            mark = found[0]
            (src / "mark.svg").write_text(mark, encoding="utf-8")
            note.append(f"the mark was taken from the {found[1]} part of the full logo. Look at it in proof.png. If it is not the symbol, give the right one with --mark.")
        kinds["mark"] = mark or full
        if not mark:
            note.append("only the full logo was given. At small sizes a shorter mark is needed: give it with --mark, cut it out of the SVG, or use --initials D.")
    else:
        if word:
            kinds["word"] = word
        if mark:
            kinds["mark"] = mark
        if word and mark and drawn:
            m, t = tight(mark), tight(word)
            line_h = cap or t[4]
            n = len(lines) if lines else 1
            mh = t[4] * 1.02 if n > 1 else line_h * 1.75
            k = mh / m[4]
            if m[3] * k > 2.4 * mh:
                k = 2.4 * mh / m[3]
            mw, mh, H = m[3] * k, m[4] * k, max(m[4] * k, t[4])
            gap = .3 * mh if n > 1 else .42 * line_h
            mid = (cap / 2 + (-t[2] - cap)) if cap and n == 1 else t[4] / 2  # middle of the capitals, not of the tails
            top = max(mh / 2, mid)
            H = max(top + mh / 2, top - mid + t[4])
            kinds["full"] = compose([(m, 0, top - mh / 2, k), (t, mw + gap, top - mid, 1)], mw + gap + t[3], H)
            big = 1.9 if n == 1 else 1.25
            k2 = line_h * big * 1.5 / m[4] if n == 1 else t[4] * .95 / m[4]
            t = tight(centred) if centred else t
            W = max(t[3], m[3] * k2)
            kinds["stacked"] = compose([(m, (W - m[3] * k2) / 2, 0, k2), (t, (W - t[3]) / 2, m[4] * k2 + line_h * .62, 1)], W, m[4] * k2 + line_h * .62 + t[4])
        elif word:
            kinds["full"] = word
    if "mark" not in kinds:
        note.append("there is no mark for small places yet. Draw one: references/brand_logo.md.")

    files, made = [], {}
    for name, svg in kinds.items():
        light, s1 = for_ground(svg, c["light.surface"], c["light.on-surface"])
        dark, s2 = (own_dark, {}) if own_dark and name == "full" else for_ground(svg, c["dark.surface"], c["dark.on-surface"])
        mono, mask = one_colour(svg, name)
        made[name] = {"light": light, "dark": dark, "svg": svg}
        for kind, s in (("on-light", light), ("on-dark", dark), ("one-colour", mono)):
            p = out / f"{name}-{kind}.svg"
            p.write_text(s + "\n", encoding="utf-8")
            files.append(p)
        wide = 512 if name == "mark" else 1200
        for kind, pic in (("on-light", lambda: pixels(light, wide)), ("on-dark", lambda: pixels(dark, wide)), ("white", lambda: pixels(svg, wide, "#ffffff")), ("black", lambda: pixels(svg, wide, "#000000"))):
            p = out / f"{name}-{kind}.png"
            art.write_png(p, *pic())
            files.append(p)
        for where, s in (("light", s1), ("dark", s2)):
            if s and (name == "full" or name == "mark" and "full" not in kinds):
                note.append(f"on the {where} ground the logo uses " + ", ".join(f"{b_} in place of {a}" for a, b_ in s.items()) + ": the first colour was too faint there. Expected, not a fault.")
    if "mark" in made:
        svg = made["mark"]["svg"]
        x, y = small_test(svg)
        if made["mark"]["svg"] is full:  # nobody drew it for small places, so this is a gap, not a mistake
            x, y = [], [f"as a small picture the full logo does not hold: {i}" for i in x] + y
        if full:                         # the user's own logo is never redrawn, so this is something to tell them and not a fault to repair
            x, y = [], [f"{i} It is their logo, so it stays: tell the user, and offer a simpler mark for small places." for i in x] + y
        bad += x; note += y
        files += own_round(avatar, src, out, b) if avatar else round_pictures(b, svg, out)
    proof(b, made, out / "proof.png")
    files.append(out / "proof.png")
    return bad, note, files


def on_ground(svg, ground, size, share=.62, ink=None):
    """The mark in the middle of a square, small enough for a circle to be cut from it."""
    p = tight(svg)
    diag = (p[3] ** 2 + p[4] ** 2) ** .5
    k = min(size * share / max(p[3], p[4]), size * .8 / diag)
    ink = ink or colour.on(ground)
    s = Sheet(size, size, ground)
    fine, _ = for_ground(svg, ground, colour.on(ground))
    flat = any(colour.contrast(c, ground) < 2 for c in colours(svg)) or len(colours(svg)) == 1
    pic = pixels(svg_of(p), max(1, round(p[3] * k)), ink if flat else None) if flat else pixels(svg_of(tight(fine)), max(1, round(p[3] * k)))
    s.put(pic, (size - pic[0]) // 2, (size - pic[1]) // 2)
    return s


def round_ground(b, svg):
    """The signature colour, unless a mark of several colours would lose them there."""
    # paper-coloured details inside a mark are holes, not a second colour
    try:
        outer, meet = neighbours(svg)
        seen = set(outer) | set(meet)
    except art.Fancy:
        seen = set(colours(svg))
    tones = {c for c in seen if colour.contrast(c, b.c["light.surface"]) >= 1.5}
    if len(tones) > 1:
        for g in ("primary", "light.surface", "dark.surface"):
            if all(colour.contrast(c, b.c[g]) >= 2 for c in tones):
                return b.c[g], colour.on(b.c[g])
    return b.c["primary"], b.c["on-primary"]


def round_pictures(b, svg, out):
    files = []
    ground, ink = round_ground(b, svg)
    a = on_ground(svg, ground, 800, ink=ink)
    a.save(out / "avatar.png")
    files.append(out / "avatar.png")
    fav = on_ground(svg, ground, 64, .8, ink)
    fav.save(out / "favicon.png")
    return files + [out / "favicon.png"]


def own_round(path, src, out, b):
    """The user's own profile picture, only made smaller."""
    import base64
    path = Path(path)
    if path.suffix.lower() not in (".png", ".jpg", ".jpeg", ".webp"):
        raise Stop(f"{path.name}: --avatar takes a PNG, JPG or WebP. An SVG goes to --mark.")
    if not path.is_file():
        raise Stop(f"{path} does not exist.")
    if path.resolve().parent != src.resolve():
        shutil.copyfile(path, src / f"avatar-original{path.suffix.lower()}")
    kind, files = {"jpg": "jpeg"}.get(path.suffix[1:].lower(), path.suffix[1:].lower()), []
    for name, size in (("avatar.png", 800), ("favicon.png", 64)):
        html_ = f'<body style="margin:0;background:#fff"><img style="display:block;width:{size}px;height:{size}px;object-fit:cover" src="data:image/{kind};base64,{base64.b64encode(path.read_bytes()).decode()}">'
        data = browser.shot(html_, out, max(size, 500), max(size, 500))
        if not data:
            raise Stop("a browser is needed to make their profile picture smaller. " + setup.missing())
        w, h, px = _png(data, out)
        art.write_png(out / name, size, size, b"".join(bytes(px[y * w * 4:(y * w + size) * 4]) for y in range(size)))
        files.append(out / name)
    return files


def _png(data, folder):
    import tempfile
    with tempfile.TemporaryDirectory(dir=folder) as t:
        f = Path(t) / "x.png"
        f.write_bytes(data)
        return art.read_png(f)


def proof(b, made, path):
    """One picture that shows every version and the small sizes."""
    c, label = b.c, bf.LETTERS / "hanken-grotesk-500.ttf"
    W = 1600
    s = Sheet(W, 1170, "#e9e9ea")
    say_ = lambda t, x, y: s.words(t, x, y, 21, "#3b3b40", label)
    full = made.get("full") or made.get("word") or made["mark"]
    grounds = [("light ground", c["light.surface"], full["light"], None), ("dark ground", c["dark.surface"], full["dark"], None),
               ("signature colour", c["primary"], full["svg"], c["on-primary"])]
    for i, (n, g, svg, tint) in enumerate(grounds):
        x = 40 + i * 515
        s.box(x, 60, 490, 300, g)
        say_(n, x, 48)
        p = tight(svg)
        k = min(370 / p[3], 190 / p[4])
        pic = pixels(svg_of(p), round(p[3] * k), tint)
        s.put(pic, x + (490 - pic[0]) // 2, 60 + (300 - pic[1]) // 2)
    row = [("stacked", c["light.surface"], "light", None), ("mark", c["dark.surface"], "dark", None), ("one colour", "#ffffff", "svg", "#000000")]
    for i, (n, g, key, tint) in enumerate(row):
        x = 40 + i * 515
        what = made.get({"one colour": "full"}.get(n, n)) or full
        s.box(x, 420, 490, 300, g)
        say_(n if n != "stacked" or n in made else "full, on light", x, 408)
        p = tight(what[key])
        k = min(350 / p[3], 210 / p[4])
        pic = pixels(svg_of(p), round(p[3] * k), tint)
        s.put(pic, x + (490 - pic[0]) // 2, 420 + (300 - pic[1]) // 2)
    if "mark" in made:
        x = 40
        ground, ink = round_ground(b, made["mark"]["svg"])
        for size, where in SMALL:
            tile = on_ground(made["mark"]["svg"], ground, size, .8, ink)
            big = 256 // size
            say_(f"{size} px, {where}", x, 772)
            s.put((size, size, tile.px), x, 790, big)
            s.put((size, size, tile.px), x, 1070)
            x += 300
        say_("and at real size", 740, 1110)
        for g, tone in ((c["light.surface"], "light"), (c["dark.surface"], "dark")):
            s.box(x, 790, 256, 256, g)
            say_(f"round, on {tone}", x, 772)
            a = on_ground(made["mark"]["svg"], ground, 176, ink=ink)
            s.put((176, 176, a.px), x + 40, 830, 1, True)
            x += 300
    s.save(path)


def joined_word(b, lines, weight, src, note):
    """Malayalam and other joined scripts: a browser shapes the letters, then their outline is traced."""
    import base64
    t = b.type.get("native") or b.type["display"]
    f = bf.font(t["family"], b.dir)
    need = "".join(lines)
    gone = bf.lacks(f, need) if f else None
    if not f or gone:
        raise Stop(f"{t['family']} does not have {' '.join(gone or [])}. Set `typography.native` in DESIGN.md to a font with these letters, such as Anek Malayalam.")
    got = src / "word-shot.png"
    page = src / "word-shot.html"
    faces = []
    for x in f.get("faces", []):
        if any(bf.in_range(ord(ch), x["range"]) for ch in need):
            faces.append(f"@font-face{{font-family:W;font-weight:{x['weight']};src:url(data:font/woff2;base64,{base64.b64encode((bf.FONTS / x['file']).read_bytes()).decode()});unicode-range:{x['range']}}}")
    for p, w in f.get("own", []):
        faces.append(f"@font-face{{font-family:W;font-weight:{w if isinstance(w, int) else f'{w[0]} {w[1]}'};src:url(data:font/ttf;base64,{base64.b64encode(p.read_bytes()).decode()})}}")
    n = max(len(x) for x in lines)
    size = min(260, round(2300 / n))
    H = round(size * 1.7 * len(lines)) + 80
    want = "\n".join(lines) + f"|{t['family']}|{weight}"
    html_ = f"""<!doctype html><meta charset="utf-8"><!-- {html.escape(want)} --><style>{''.join(faces)}
html,body{{margin:0;background:#fff;overflow:hidden}}p{{margin:0;padding:40px;width:1700px;height:{H - 80}px;font:{weight} {size}px/1.6 W;color:#000;white-space:pre;text-align:left}}</style><p>{html.escape(chr(10).join(lines))}</p>"""
    old = page.read_text(encoding="utf-8") if page.exists() else ""
    if not (got.exists() and html_ == old):
        got.unlink(missing_ok=True)
        page.write_text(html_, encoding="utf-8")
        data = browser.shot(html_, src, 1800, H)
        if data:
            got.write_bytes(data)
    if not got.exists():
        raise Stop(f"this script joins its letters, so a browser must draw it once and none was found.\nOpen {page} in any browser tool at 1800x{H}, save a screenshot as {got}, and run the same command again.")
    w, h, px = art.read_png(got)
    s, _ = from_picture(w, h, px)
    if not s:
        raise Stop(f"{got.name} does not show clean black letters on white. Take the screenshot again.")
    note.append("the letters were shaped by a browser and turned into outlines. Ask someone who reads the script to look at the spelling.")
    return s
