"""Turns the description of a picture into an SVG: places shapes, objects, arrows and labels. Used by chapter.py. Standard library, Python 3.9.

picture(spec) -> (svg text, [problems]). The fields are described in references/pictures.md.
"""
import difflib
import gzip
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

W, PAD = 760, 24
INK, MUTED, PAPER, CARD, EDGE = "#1f2a44", "#566077", "#fbf6ec", "#ffffff", "#d9cfbb"
COL = {"red": "#c23b26", "green": "#14776b", "blue": "#2b66ab", "amber": "#9a6200", "purple": "#7a4a9e", "grey": "#566077", "ink": INK}
PALE = {"red": "#fbe3dd", "green": "#d9efe9", "blue": "#dde9f6", "amber": "#fdecc4", "purple": "#ece1f4", "grey": "#e9ebef", "ink": "#e9ebef"}
ORDER = ["blue", "amber", "green", "purple", "red"]
MOOD = {"wrong": "red", "right": "green"}
FONT = "Helvetica, Arial, 'Liberation Sans', sans-serif"
REG = [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278] + [556] * 10 + [278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584]
BOLD = [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278] + [556] * 10 + [333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584]
KINDS = ("scene", "steps", "page", "scale", "plane", "bars", "sum", "grid", "talk", "ladder", "timeline")
_things = None


class Bad(Exception):
    pass


def things():
    global _things
    if _things is None:
        p = Path(__file__).resolve().parent.parent / "assets" / "things.json.gz"
        _things = json.loads(gzip.decompress(p.read_bytes()))
    return _things


ALSO = {"phone": "mobile-phone", "smartphone": "mobile-phone", "computer": "laptop", "person": "person-standing", "man": "man-standing", "woman": "woman-standing",
        "walker": "person-walking", "runner": "person-running", "car": "automobile", "building": "office-building", "tower": "office-building", "pin": "round-pushpin",
        "document": "page-facing-up", "paper": "page-facing-up", "file": "page-facing-up", "clock": "mantelpiece-clock", "bulb": "light-bulb", "lightbulb": "light-bulb",
        "search": "magnifying-glass-tilted-left", "magnifier": "magnifying-glass-tilted-left", "tree": "deciduous-tree", "money": "money-bag", "tv": "television",
        "box": "package", "drop": "droplet", "wave": "water-wave", "waves": "water-wave", "letter": "envelope", "mail": "envelope", "email": "e-mail", "plug": "electric-plug", "lightning": "high-voltage",
        "tick": "check-mark-button", "check": "check-mark-button", "cross": "cross-mark", "boat": "sailboat", "mountain": "snow-capped-mountain", "earth": "globe-showing-europe-africa",
        "globe": "globe-showing-europe-africa", "calculator": "abacus", "group": "busts-in-silhouette", "people": "busts-in-silhouette", "question": "red-question-mark",
        "exclamation": "red-exclamation-mark", "ruler": "straight-ruler", "scales": "balance-scale", "target": "bullseye", "cup": "hot-beverage", "coffee": "hot-beverage", "kettle": "teapot",
        "lamp": "couch-and-lamp", "ear": "ear", "speech": "speech-balloon", "thought": "thought-balloon", "camera": "camera", "lock": "locked", "flag": "triangular-flag",
        "manager": "office-worker", "doctor": "health-worker", "developer": "technologist", "worker": "construction-worker", "happy": "slightly-smiling-face", "sad": "frowning-face",
        "worried": "worried-face", "angry": "angry-face", "thinking": "thinking-face", "surprised": "astonished-face", "heart": "red-heart", "bin": "wastebasket", "trash": "wastebasket",
        "ship": "passenger-ship", "road": "motorway", "sieve": "basket", "book": "open-book", "library": "books", "map": "world-map", "cabinet": "file-cabinet", "folder": "file-folder"}


def find(word, n=12):
    """Names of objects for a word: exact, containing, similar."""
    w = re.sub(r"[\s_]+", "-", str(word).strip().lower())
    t = things()
    hits = [w] if w in t else []
    if ALSO.get(w) in t:
        hits.append(ALSO[w])
    hits += sorted((k for k in t if w in k.split("-")), key=len) + sorted((k for k in t if w in k), key=len)
    hits += difflib.get_close_matches(w, list(t), 6, .72)
    return list(dict.fromkeys(hits))[:n]


def find_exact(name):
    w = re.sub(r"[\s_]+", "-", str(name).strip().lower())
    return w in ("page", "card", "dot") or w in things() or ALSO.get(w) in things()


def resolve(name):
    w = re.sub(r"[\s_]+", "-", str(name).strip().lower())
    if w in ("page", "card", "dot"):
        return w
    if w in things():
        return w
    if ALSO.get(w) in things():
        return ALSO[w]
    raise Bad(f'no object is called "{name}". Near it: {", ".join(find(name, 8)) or "nothing"}. Search with: chapter.py things WORD. For something that does not exist use "card" with a `word`')


# ---------- text ----------
def tw(s, size, bold=False):
    t = BOLD if bold else REG
    n = 0
    for c in str(s):
        o = ord(c)
        n += t[o - 32] if 32 <= o < 127 else 1000 if o > 0x2e7f else 0 if 0x300 <= o < 0x370 else 780 if 0x900 <= o < 0xe00 else 600
    return n * size / 1000 * 1.03


def wrap(s, size, width, bold=False):
    out, line = [], ""
    for part in str(s).split("\n"):
        for w in part.split():
            t = (line + " " + w).strip()
            if line and tw(t, size, bold) > width:
                out.append(line)
                line = w
            else:
                line = t
        out.append(line)
        line = ""
    return [x for x in out if x] or [""]


def text(x, y, s, size=15, color=INK, bold=False, anchor="middle", halo=None):
    h = f' stroke="{halo}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"' if halo else ""
    return f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" text-anchor="{anchor}"{" font-weight=" + chr(34) + "700" + chr(34) if bold else ""}{h}>{escape(str(s))}</text>'


def block(x, y, s, size, width, color=INK, bold=False, anchor="middle", halo=None, lead=1.28):
    """Wrapped text whose first line has its top at y. Returns svg and height."""
    ls = wrap(s, size, width, bold)
    return "".join(text(x, y + size * .82 + i * size * lead, l, size, color, bold, anchor, halo) for i, l in enumerate(ls)), len(ls) * size * lead


def hue(c, default="ink"):
    c = str(c or default).lower()
    if c not in COL:
        raise Bad(f'colour "{c}" does not exist. Use one of: {", ".join(COL)}')
    return c


def rect(x, y, w, h, fill=CARD, stroke=None, r=8, sw=2, extra=""):
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{sw}"' if stroke else "") + f"{extra}/>"


_n = [0]


def thing(name, cx, cy, size, flip=False, fade=False, word="", color="ink"):
    """An object with its centre at cx, cy."""
    x, y = cx - size / 2, cy - size / 2
    o = ' opacity=".35"' if fade else ""
    if name == "dot":
        return f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{size * .16:.1f}" fill="{COL[color]}" stroke="#fff" stroke-width="2"{o}/>'
    if name == "page":
        w = size * .78
        s = rect(cx - w / 2, y, w, size, CARD, INK, 4)
        s += "".join(rect(cx - w * .34, y + size * (.16 + .16 * i), w * (.68 if i % 2 else .5), size * .06, COL[color] if i == 0 else "#b9c0cd", None, 1) for i in range(5))
        return f"<g{o}>{s}</g>"
    if name == "card":
        w = max(size * 1.5, tw(word, 15, True) + 22)
        return f"<g{o}>{rect(cx - w / 2, cy - size * .36, w, size * .72, PALE[color], COL[color])}{text(cx, cy + 5, word, 15, COL[color], True)}</g>"
    body = things()[name]
    if 'id="' in body:                              # the same object twice in one page must not share its gradients
        _n[0] += 1
        body = re.sub(r'(id="|url\(#|href="#)', lambda m: m.group(1) + f"u{_n[0]}-", body)
    k = size / 32
    t = f"translate({x + size:.1f} {y:.1f}) scale({-k:.3f} {k:.3f})" if flip else f"translate({x:.1f} {y:.1f}) scale({k:.3f})"
    return f'<g transform="{t}"{o}>{body}</g>'


def head(x, y, a, color, s=11):
    p = [(x, y)] + [(x - s * math.cos(a + d), y - s * math.sin(a + d)) for d in (.45, -.45)]
    return '<path d="M' + " L".join(f"{u:.1f} {v:.1f}" for u, v in p) + f' Z" fill="{color}"/>'


def cross(x, y, color=None, s=10):
    return f'<path d="M{x - s} {y - s} L{x + s} {y + s} M{x + s} {y - s} L{x - s} {y + s}" stroke="{color or COL["red"]}" stroke-width="5" stroke-linecap="round" fill="none"/>'


def arrow(pts, color, dash=False, tip=True, both=False, sw=3):
    (x1, y1), (x2, y2) = pts[-2], pts[-1]
    a = math.atan2(y2 - y1, x2 - x1)
    q = list(pts)
    if tip:
        q[-1] = (x2 - 8 * math.cos(a), y2 - 8 * math.sin(a))
    s = '<path d="M' + " L".join(f"{u:.1f} {v:.1f}" for u, v in q) + f'" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"' + (' stroke-dasharray="2 8"' if dash else "") + "/>"
    if tip:
        s += head(x2, y2, a, color)
    if both:
        b = math.atan2(pts[0][1] - pts[1][1], pts[0][0] - pts[1][0])
        s += head(*pts[0], b, color)
    return s


# ---------- boxes that must stay free ----------
def hit(a, b, m=0):
    return a[0] < b[2] + m and a[2] > b[0] - m and a[1] < b[3] + m and a[3] > b[1] - m


def along(pts, step=9):
    out = []
    for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x2 - x1, y2 - y1) / step))
        out += [(x1 + (x2 - x1) * i / n - 3, y1 + (y2 - y1) * i / n - 3, x1 + (x2 - x1) * i / n + 3, y1 + (y2 - y1) * i / n + 3) for i in range(n + 1)]
    return out


def place(options, size, area, busy):
    """The first free of the wished places for a box. Each option is its centre. Returns box and whether it is really free."""
    w, h = size
    best, least = None, 1e9
    for i, (cx, cy) in enumerate(options):
        cx = min(max(cx, area[0] + w / 2 + 5), area[2] - w / 2 - 5)
        cy = min(max(cy, area[1] + h / 2 + 4), area[3] - h / 2 - 4)
        b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
        bad = sum(1 for o in busy if hit(b, o, 1))
        if not bad:
            return b, True
        if bad + i * .01 < least:
            best, least = b, bad + i * .01
    return best, False


def around(b, w, h, gap=5):
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    r = [(cx, b[3] + gap + h / 2), (cx, b[1] - gap - h / 2), (b[2] + gap + w / 2, cy), (b[0] - gap - w / 2, cy)]
    r += [(b[2] + gap + w / 2, b[1] + h / 2), (b[0] - gap - w / 2, b[1] + h / 2), (b[2] + gap + w / 2, b[3] - h / 2), (b[0] - gap - w / 2, b[3] - h / 2)]
    return r + [(cx + d, y) for d in (-50, 50, -90, 90) for y in (b[3] + gap + h / 2, b[1] - gap - h / 2)]


# ---------- the kinds ----------
def need(d, *keys):
    for k in keys:
        if d.get(k) in (None, "", []):
            raise Bad(f"`{k}` is missing in {json.dumps(d, ensure_ascii=False)[:90]}")


BACK = {"plain": (CARD, None), "sky": ("#dcebf7", "#8fb98a"), "night": ("#1c2a4a", "#4f7f63"), "room": ("#f3ead9", "#d6bf99"), "street": ("#e6edf4", "#b9bfc9"), "water": ("#e3f1f8", "#7db8d8")}


def scene(d, x, y, w, notes):
    h = float(d.get("height", 250))
    back = d.get("back", "plain")
    if back not in BACK:
        raise Bad(f'`back` is "{back}". Use one of: {", ".join(BACK)}')
    sky, ground = BACK[back]
    dark = back == "night"
    fg, halo = ("#ffffff", sky) if dark else (INK, sky)
    gh = 34 if ground else 0
    s = rect(x, y, w, h, sky, None, 8)
    if ground:
        s += f'<path d="M{x} {y + h - gh} H{x + w} V{y + h - 8} Q{x + w} {y + h} {x + w - 8} {y + h} H{x + 8} Q{x} {y + h} {x} {y + h - 8} Z" fill="{ground}"/>'
    area = (x, y, x + w, y + h)
    items = d.get("things") or []
    if not items:
        raise Bad("a scene needs `things`")
    pos, over, busy, texts = {}, "", [], []
    base = float(d.get("_base") or (min(64, w / 5) if w < 500 else min(92, max(64, w / (len(items) + 2)))))
    for i, t in enumerate(items):
        need(t, "is", "at")
        name = resolve(t["is"])
        size = base * float(t.get("size", 1))
        at = t["at"]
        if not isinstance(at, list) or len(at) != 2:
            raise Bad(f'`at` of {t["is"]} must be [across, up], both 0 to 100, or [across, "ground"]')
        cx = x + w * float(at[0]) / 100
        cy = y + h - gh * .55 - size / 2 if at[1] == "ground" else y + h - h * float(at[1]) / 100
        cw = max(size * 1.5, tw(t.get("word", ""), 15, True) + 22) if name == "card" else size * .32 if name == "dot" else size
        ch = size * .72 if name == "card" else size * .32 if name == "dot" else size
        cx, cy = min(max(cx, x + cw / 2 + 4), x + w - cw / 2 - 4), min(max(cy, y + ch / 2 + 4), y + h - ch / 2 - 2)
        k = str(t.get("name") or t["is"])
        if k in pos:
            k = f"{k} {i + 1}"
        b = (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)
        m = min(cw, ch) * .16
        for o, q in pos.items():
            if hit((b[0] + m, b[1] + m, b[2] - m, b[3] - m), q["box"]) and not (t.get("on") == o or items[q["i"]].get("on") == k or t.get("behind") or items[q["i"]].get("behind")):
                notes.append(f'"{k}" and "{o}" lie on each other. Move one, or give the front one "on": "{o}" if that is meant')
        pos[k] = {"box": b, "c": (cx, cy), "r": min(cw, ch) / 2 if name != "card" else ch / 2, "i": i, "t": t}
        col = hue(t.get("color"))
        g = thing(name, cx, cy, size, bool(t.get("flip")), bool(t.get("fade")), t.get("word", ""), col)
        if t.get("crossed"):
            g += cross(cx, cy, None, size * .32)
        if t.get("sends"):
            to = {"down": 90, "up": -90, "left": 180, "right": 0}.get(t["sends"], 90)
            for j in range(1, 5):
                r = size * .45 + j * min(26, h / 11)
                a, z = math.radians(to - 38), math.radians(to + 38)
                over += f'<path d="M{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f} A{r:.1f} {r:.1f} 0 0 1 {cx + r * math.cos(z):.1f} {cy + r * math.sin(z):.1f}" fill="none" stroke="{"#f2b134" if dark else COL["amber"]}" stroke-width="3" opacity="{1 - j * .17:.2f}" stroke-linecap="round"/>'
                busy += along([(cx + r * math.cos(math.radians(to + q)), cy + r * math.sin(math.radians(to + q))) for q in (-38, -19, 0, 19, 38)])
        s += g
        if not t.get("behind"):
            busy.append(b)

    def edge(p, q, gap=5):
        """The point on the rim of p that looks at q."""
        (cx, cy), b = p["c"], p["box"]
        dx, dy = q[0] - cx, q[1] - cy
        n = math.hypot(dx, dy) or 1
        k = min((b[2] - b[0]) / 2 / abs(dx) if dx else 1e9, (b[3] - b[1]) / 2 / abs(dy) if dy else 1e9) * n
        k = min(k, p["r"] * 1.12) if p["t"]["is"] != "card" else k
        return cx + dx / n * (k + gap), cy + dy / n * (k + gap)

    lines = []
    for a in d.get("arrows") or []:
        need(a, "from", "to")
        for e in ("from", "to", "via", "blocked_by"):
            if a.get(e) and a[e] not in pos:
                raise Bad(f'arrow {e} "{a[e]}": no thing has this name. There are: {", ".join(pos)}')
        c = COL[hue(a.get("color"), "ink")] if a.get("color") or not dark else "#f2b134"
        p, q = pos[a["from"]], pos[a["to"]]
        if a.get("blocked_by"):
            z = pos[a["blocked_by"]]
            e = edge(z, p["c"], 12)
            pts = [edge(p, z["c"]), e]
            over += arrow(pts, c if a.get("color") else COL["red"], a.get("style") == "dashed", False) + cross(*e, COL["red"] if not dark else "#ff8a73")
        elif a.get("via"):
            m = pos[a["via"]]
            v = edge(m, ((p["c"][0] + q["c"][0]) / 2, (p["c"][1] + q["c"][1]) / 2), 2)
            pts = [edge(p, v), v, edge(q, v)]
            way, straight = math.dist(p["c"], v) + math.dist(v, q["c"]), math.dist(p["c"], q["c"]) or 1
            turn = math.pi - abs(abs(math.atan2(p["c"][1] - v[1], p["c"][0] - v[0]) - math.atan2(q["c"][1] - v[1], q["c"][0] - v[0])) - math.pi)
            if way < straight * 1.15 or turn > math.radians(140):
                notes.append(f'the way from "{a["from"]}" over "{a["via"]}" to "{a["to"]}" hardly bends, so nobody sees a bounce. Put "{a["via"]}" behind "{a["to"]}" or far to the side, higher up')
            over += arrow(pts, c, a.get("style") == "dashed")
        else:
            pts = [edge(p, q["c"]), edge(q, p["c"])]
            for k, o in pos.items():
                if k not in (a["from"], a["to"]) and not o["t"].get("behind"):
                    b = o["box"]
                    m = (b[2] - b[0]) * .2
                    if any(hit(z, (b[0] + m, b[1] + m, b[2] - m, b[3] - m)) for z in along(pts)):
                        notes.append(f'the arrow from "{a["from"]}" to "{a["to"]}" runs through "{k}". Move "{k}", or use "blocked_by" or "via" if that is meant')
            over += arrow(pts, c, a.get("style") == "dashed", a.get("tip") is not False, bool(a.get("both")))
        busy += along(pts)
        lines.append((a, pts, c))
    for k, p in pos.items():
        t = p["t"]
        if t.get("label"):
            texts.append((str(t["label"]), p["box"], None, COL[hue(t["color"])] if t.get("color") and not dark else fg, True))
    for a, pts, c in lines:
        if a.get("label"):
            i = len(pts) // 2 - 1 if len(pts) == 2 else 0
            (x1, y1), (x2, y2) = pts[i], pts[i + 1]
            texts.append((str(a["label"]), None, (x1, y1, x2, y2), c, False))
    for t, p in ((p["t"], p) for p in pos.values()):
        if t.get("says"):
            ls = wrap(t["says"], 15, min(170, w * .55))
            bw, bh = max(tw(l, 15) for l in ls) + 22, len(ls) * 19 + 14
            b = p["box"]
            opt = [(p["c"][0] + dx, b[1] - 12 - bh / 2) for dx in (0, bw * .35, -bw * .35)] + [(b[2] + 14 + bw / 2, b[1] + bh / 2 - 6), (b[0] - 14 - bw / 2, b[1] + bh / 2 - 6)]
            q, ok = place(opt, (bw, bh), area, busy)
            if not ok:
                notes.append(f'no free room for what "{t.get("name") or t["is"]}" says. Give it more space, shorten it, or raise `height`')
            busy.append(q)
            side = p["c"][0] < q[0] or p["c"][0] > q[2]
            tx = min(max(p["c"][0], q[0] + 16), q[2] - 16)
            if q[3] <= b[1] + 2 and not side:
                tail = f"M{tx - 7} {q[3] - 1} L{p['c'][0]:.1f} {min(q[3] + 11, b[1] + 6):.1f} L{tx + 7} {q[3] - 1}"
            else:
                ex, sx = (q[0], -1) if q[0] > p["c"][0] else (q[2], 1)
                ty = min(max(p["c"][1], q[1] + 14), q[3] - 14)
                tail = f"M{ex - sx} {ty - 7} L{ex + sx * 11} {ty} L{ex - sx} {ty + 7}"
            over += rect(q[0], q[1], bw, bh, "#fff", INK, 10) + f'<path d="{tail}" fill="#fff" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
            over += "".join(text((q[0] + q[2]) / 2, q[1] + 21 + i * 19, l, 15) for i, l in enumerate(ls))
    for label, b, line, c, bold in texts:
        ls = wrap(label, 15, min(180, w * .5), bold)
        lw, lh = max(tw(l, 15, bold) for l in ls), len(ls) * 18
        if b:
            opt = around(b, lw, lh)
        else:
            x1, y1, x2, y2 = line
            n = math.hypot(x2 - x1, y2 - y1) or 1
            nx, ny = -(y2 - y1) / n, (x2 - x1) / n
            r = abs(nx) * lw / 2 + abs(ny) * lh / 2 + 7
            opt = [(x1 + (x2 - x1) * f + nx * r * sg, y1 + (y2 - y1) * f + ny * r * sg) for f in (.5, .35, .65, .2, .8) for sg in (-1, 1)]
        q, ok = place(opt, (lw, lh), area, busy)
        if not ok:
            notes.append(f'no free room for the label "{label[:40]}". Move its thing, shorten the label, or raise `height`')
        busy.append(q)
        over += "".join(text((q[0] + q[2]) / 2, q[1] + 14 + i * 18, l, 15, c, bold, "middle", halo) for i, l in enumerate(ls))
    top = min((b[1] for b in busy), default=y) - y
    if w > 500 and top > h * .45:
        notes.append(f"the upper {top / h * 100:.0f}% of the scene is empty. Set `height` to about {h - top + 40:.0f}, or use the room")
    looks = {}
    for t in items:
        q = resolve(t["is"])
        if t.get("label") and re.match(r"(person|man|woman|boy|girl|people)\b", q) and looks.setdefault(q, t["label"]) != t["label"]:
            notes.append(f'"{looks[q]}" and "{t["label"]}" are the same figure, "{q}". Give each a look of its own, such as man-standing, woman-standing, old-man, woman-office-worker')
    return s + over, h


def steps(d, x, y, w, notes):
    st = d.get("steps") or []
    if not 2 <= len(st) <= 5:
        raise Bad("`steps` needs 2 to 5 entries, each with thing, word and line")
    n, gap = len(st), 26 if d.get("arrows", True) else 14
    cw = (w - gap * (n - 1)) / n
    parts, tall = [], 0
    same = [resolve(t["thing"]) for t in st if t.get("thing") and not t.get("draw")]
    for z in {z for z in same if same.count(z) > 1}:
        raise Bad(f'two cards show the same object, "{z}". The reader can\'t tell their words apart: give each its own, or a small drawing with `draw`')
    for i, t in enumerate(st):
        need(t, "word")
        if not t.get("thing") and not t.get("draw"):
            raise Bad(f'the card "{t["word"]}" needs `draw` (a small scene, plane or page) or `thing`')
        said = str(t["word"]).lower()                       # a card called Red is red
        c = COL[hue(t.get("color"), said if said in COL else ORDER[i % 5])]
        z = min(76, cw * .62)
        ln, lh = block(0, 0, t.get("line", ""), 15, cw - 18) if t.get("line") else ("", 0)
        ws = 18 if tw(t["word"], 18, True) < cw - 12 else 15
        if max(tw(q, ws, True) for q in str(t["word"]).split()) > cw - 8:
            notes.append(f'the word "{t["word"]}" is too long for its card: at most about {int(cw / 11)} letters')
        wl, wh = block(0, 0, t["word"], ws, cw - 12, c, True)
        mini = ""
        if t.get("draw"):
            k = next((k for k in ("scene", "plane", "page") if isinstance(t["draw"], dict) and t["draw"].get(k)), None)
            if not k:
                raise Bad(f'`draw` of the card "{t["word"]}" holds one of scene, plane, page')
            dd = t["draw"][k] if k != "page" else t["draw"]
            if k == "scene":
                dd = {"height": 108, "_base": cw / 3.6, **dd}
            own = []
            mini, z = DRAW[k](dd, x + i * (cw + gap) + 6, 0, cw - 12, own)
            notes.extend(f'card "{t["word"]}": {q}' for q in own)
        parts.append((t, c, z, ln, wl, wh, i, mini))
        tall = max(tall, wh + 4 + lh + 12)
    s, big = "", max(q[2] for q in parts)
    tall += 24 + big
    for t, c, z, ln, wl, wh, i, mini in parts:
        cx = x + i * (cw + gap) + cw / 2
        s += rect(cx - cw / 2, y, cw, tall, CARD, c, 10)
        top = 6 if mini else 14
        if mini:
            s += f'<g transform="translate(0 {y + 6 + (big - z) / 2:.1f})">{mini}</g>'
        else:
            s += thing(resolve(t["thing"]), cx, y + 14 + big / 2, z, bool(t.get("flip")), False, t.get("label", ""), "ink")
        if t.get("crossed"):
            s += cross(cx, y + top + big / 2, None, min(z, 76) * .3)
        s += f'<g transform="translate({cx:.1f} {y + 24 + big:.1f})">{wl}</g><g transform="translate({cx:.1f} {y + 28 + big + wh:.1f})">{ln}</g>'
        if d.get("number", d.get("arrows", True)):
            s += f'<circle cx="{cx - cw / 2 + 16:.1f}" cy="{y + 16:.1f}" r="11" fill="{c}"/>' + text(cx - cw / 2 + 16, y + 21, i + 1, 14, "#fff", True)
        if i < n - 1 and d.get("arrows", True):
            s += arrow([(cx + cw / 2 + 4, y + tall / 2), (cx + cw / 2 + gap - 3, y + tall / 2)], INK)
    if d.get("loop"):
        a, b = x + cw / 2, x + w - cw / 2
        s += arrow([(b, y + tall + 3), (b, y + tall + 20), (a, y + tall + 20), (a, y + tall + 4)], INK)
        tall += 24
    for g in d.get("groups") or []:
        a, b = x + (int(g["from"]) - 1) * (cw + gap), x + (int(g["to"]) - 1) * (cw + gap) + cw
        c = COL[hue(g.get("color"))]
        s += f'<path d="M{a + 2} {y + tall + 8} V{y + tall + 16} H{b - 2} V{y + tall + 8}" fill="none" stroke="{c}" stroke-width="3"/>' + text((a + b) / 2, y + tall + 36, g["label"], 15, c, True)
    return s, tall + (44 if d.get("groups") else 0)


def page(d, x, y, w, notes):
    """A document made of lines, with cuts and marks."""
    s, yy, pw, table = "", y + 14, w - 24, None
    x0 = x + 12
    ls = d.get("page") or []
    if not ls:
        raise Bad("a page needs lines")
    cuts = ""
    for i, l in enumerate(ls):
        if "heading" in l:
            g, h = block(x0 + 10, yy, l["heading"], 16, pw - 20, COL[hue(l.get("color"))], True, "start")
        elif "text" in l:
            g, h = block(x0 + 10, yy, l["text"], 15, pw - 20, COL[hue(l.get("color"))], False, "start")
        elif "row" in l:
            cs = l["row"]
            cw = (pw - 16) / len(cs)
            first = i == 0 or "row" not in ls[i - 1]
            h, g = 26, ""
            for j, c in enumerate(cs):
                if tw(c, 14, first) > cw - 12:
                    notes.append(f'"{c}" is too long for its table cell')
                g += f'<rect x="{x0 + 8 + j * cw:.1f}" y="{yy:.1f}" width="{cw:.1f}" height="26" fill="{"#ffe9a8" if l.get("mark") else "#e9ebef" if first and l.get("head", True) else "#fff"}" stroke="#b9c0cd"/>' + text(x0 + 14 + j * cw, yy + 18, c, 14, INK, first and l.get("head", True), "start")
        elif "grey" in l:
            h = 13 * int(l["grey"])
            g = "".join(rect(x0 + 10, yy + 3 + 13 * j, (pw - 20) * (.95 if j % 3 != 2 else .6), 6, "#cdd3dd", None, 3) for j in range(int(l["grey"])))
        elif "cut" in l:
            c = COL[hue(l.get("color"), "red")]
            lab = l["cut"] if isinstance(l["cut"], str) else ""
            lw = tw(lab, 14, True) + 10 if lab else 0
            cuts += f'<path d="M{x0 - 4} {yy + 10} H{x0 + pw - 6 - lw}" stroke="{c}" stroke-width="3" stroke-dasharray="9 6"/>' + thing("scissors", x0 - 2, yy + 10, 24) + (text(x0 + pw - 8, yy + 15, lab, 14, c, True, "end") if lab else "")
            yy += 24
            continue
        else:
            raise Bad(f"a line of a page is heading, text, row, grey or cut, not {json.dumps(l)[:60]}")
        if l.get("mark"):
            g = rect(x0 + 5, yy - 2, pw - 10, h + 2, "#ffe9a8", None, 4) + g
        s += g
        yy += h + (0 if "row" in l and i + 1 < len(ls) and "row" in ls[i + 1] else 6)
    h = yy - y + 8
    return rect(x0, y + 4, pw, h - 8, CARD, INK, 6) + s + cuts, h


def scale(d, x, y, w, notes):
    a, b = float(d.get("from", 0)), float(d["to"]) if "to" in d else None
    if b is None or b <= a:
        raise Bad("a scale needs `from` and a larger `to`")
    x0, x1 = x + 22, x + w - 22
    X = lambda v: x0 + (x1 - x0) * (min(max(float(v), a), b) - a) / (b - a)
    marks = sorted(d.get("marks") or [], key=lambda m: float(m["at"]))
    for m in marks:
        if not a <= float(m["at"]) <= b:
            notes.append(f'the mark {m["at"]} lies outside the scale {a:g} to {b:g}')
    # labels of marks in rows above the bar
    rows, placed = [], []
    for m in marks:
        ls = wrap(m.get("label", ""), 15, 170, True)
        lw = max(tw(l, 15, True) for l in ls)
        cx = min(max(X(m["at"]), x + lw / 2 + 4), x + w - lw / 2 - 4)
        r = 0
        while r < len(rows) and any(abs(cx - c) < (lw + o) / 2 + 12 for c, o in rows[r]):
            r += 1
        if r == len(rows):
            rows.append([])
        rows[r].append((cx, lw))
        placed.append((m, ls, cx, r))
    deep = [max([len(p[1]) for p in placed if p[3] == r] or [0]) * 18 + 10 for r in range(len(rows))]
    mv = d.get("moves") or []
    top = y + sum(deep) + (34 if mv else 14)
    s, bh, last = "", 44, a
    bands = d.get("bands") or [{"to": b, "label": ""}]
    low, names = 0, []
    for i, g in enumerate(bands):
        e = float(g.get("to", b))
        c = hue(g.get("color"), ORDER[i % 5])
        s += rect(X(last), top, X(e) - X(last), bh, PALE[c], COL[c], 0)
        lab = str(g.get("label", ""))
        if lab and tw(lab, 15, True) < X(e) - X(last) - 6:
            cut = [X(last), *sorted(X(m["at"]) for m in marks if last < float(m["at"]) < e), X(e)]
            p, q = max(zip(cut, cut[1:]), key=lambda z: z[1] - z[0])           # the widest part that no mark crosses
            names.append(text((p + q) / 2, top + 27, lab, 15, COL[c], True, "middle", PALE[c]))
        elif lab:
            t, hh = block((X(last) + X(e)) / 2, top + bh + 26, lab, 14, max(60, X(e) - X(last) + 16), COL[c], True)
            s += t
            low = max(low, hh)
        last = e
    ticks = sorted({a, b, *(float(g.get("to", b)) for g in bands)})
    s += "".join(text(X(t), top + bh + 18, f"{t:g}", 14, MUTED) for t in ticks)
    u = d.get("unit", "")
    foot = 24 + low
    if u:
        s += text(x + w / 2, top + bh + foot + 15, u, 14, MUTED)
        foot += 20
    for m, ls, cx, r in placed:
        c = COL[hue(m.get("color"))]
        yb = y + sum(deep[:r + 1]) - 8
        s = f'<path d="M{cx:.1f} {yb:.1f} L{X(m["at"]):.1f} {top - 2} V{top + bh}" stroke="{c}" stroke-width="3" fill="none"/>' + s + f'<path d="M{X(m["at"]):.1f} {top} V{top + bh}" stroke="{c}" stroke-width="4"/>'
        s += "".join(text(cx, yb - 6 - 18 * (len(ls) - 1 - i), l, 15, c, True, "middle", CARD) for i, l in enumerate(ls))
    for m in mv:
        p, q = X(m["from"]), X(m["to"])
        s += f'<path d="M{p:.1f} {top - 6} Q{(p + q) / 2:.1f} {top - 32} {q - (6 if q > p else -6):.1f} {top - 9}" fill="none" stroke="{COL["red"]}" stroke-width="3"/>' + head(q, top - 4, .75 if q > p else 2.4, COL["red"])
    return s + "".join(names), top + bh + foot - y + 4


def plane(d, x, y, w, notes):
    """Points, rings and lines with true distances."""
    xr, yr = d.get("x") or [0, 10], d.get("y") or [0, 10]
    axes = bool(d.get("axes"))
    l, b0 = (34, 26) if axes else (8, 8)
    k = (w - l - 10) / (xr[1] - xr[0])
    if (yr[1] - yr[0]) * k > 380:
        k = 380 / (yr[1] - yr[0])
    pw, ph = (xr[1] - xr[0]) * k, (yr[1] - yr[0]) * k
    ox, oy = x + l + (w - l - 10 - pw) / 2, y + 8
    X, Y = (lambda v: ox + (v - xr[0]) * k), (lambda v: oy + ph - (v - yr[0]) * k)
    P = {}
    for p in d.get("points") or []:
        need(p, "name", "at")
        P[p["name"]] = p
        if not (xr[0] <= p["at"][0] <= xr[1] and yr[0] <= p["at"][1] <= yr[1]):
            raise Bad(f'the point "{p["name"]}" lies outside x {xr}, y {yr}')
    if not P and not d.get("areas") and not d.get("lines"):
        raise Bad("a plane needs `points`, `areas` or `lines`")
    s, busy, area = "", [], (ox if axes else x, y, x + w, oy + ph + (0 if axes else b0))
    if axes or d.get("grid"):
        st = next(q for q in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000) if (xr[1] - xr[0]) / q <= 13)
        v = math.ceil(xr[0] / st) * st
        while v <= xr[1]:
            s += f'<path d="M{X(v):.1f} {oy} V{oy + ph:.1f}" stroke="#dfe3ea" stroke-width="1"/>' + (text(X(v), oy + ph + 18, f"{v:g}", 14, MUTED) if axes else "")
            v += st
        v = math.ceil(yr[0] / st) * st
        while v <= yr[1]:
            s += f'<path d="M{ox:.1f} {Y(v):.1f} H{ox + pw:.1f}" stroke="#dfe3ea" stroke-width="1"/>' + (text(ox - 6, Y(v) + 5, f"{v:g}", 14, MUTED, False, "end") if axes else "")
            v += st
    named = []
    for q in d.get("areas") or []:
        need(q, "from", "to")
        c = hue(q.get("color"), "blue")
        (x1, y1), (x2, y2) = q["from"], q["to"]
        a, b, u, v = X(min(x1, x2)), Y(max(y1, y2)), X(max(x1, x2)), Y(min(y1, y2))
        s += f'<rect x="{a:.1f}" y="{b:.1f}" width="{u - a:.1f}" height="{v - b:.1f}" fill="{PALE[c]}"/><path d="M{a:.1f} {b:.1f} H{u:.1f}" stroke="{COL[c]}" stroke-width="2"/>'
        if q.get("label"):
            named.append((str(q["label"]), (a + u) / 2, (b + v) / 2, COL[c], PALE[c], u - a, b - 13))
        busy += along([(a, b), (u, b)])
    R = {}
    for i, r in enumerate(d.get("rings") or []):
        need(r, "around", "r")
        if r["around"] not in P:
            raise Bad(f'ring around "{r["around"]}": there is no such point')
        c = COL[hue(r.get("color"), ORDER[i % 5])]
        px, py = P[r["around"]]["at"]
        rr = float(r["r"])
        R.setdefault(r["around"], []).append(rr)
        if px - rr < xr[0] - .01 or px + rr > xr[1] + .01 or py - rr < yr[0] - .01 or py + rr > yr[1] + .01:
            notes.append(f'the ring around "{r["around"]}" is cut off. It needs x {px - rr:g} to {px + rr:g}, y {py - rr:g} to {py + rr:g}')
        s += f'<circle cx="{X(px):.1f}" cy="{Y(py):.1f}" r="{rr * k:.1f}" fill="none" stroke="{c}" stroke-width="3"' + (' stroke-dasharray="8 6"' if r.get("style") == "dashed" else "") + "/>"
        q = [(X(px + rr * math.cos(z * math.pi / 24)), Y(py + rr * math.sin(z * math.pi / 24))) for z in range(49)]
        busy += along(q)
    for c0 in d.get("curves") or []:
        q = [(X(u), Y(v)) for u, v in c0["through"]]
        c = COL[hue(c0.get("color"), "blue")]
        s += '<path d="M' + " L".join(f"{u:.1f} {v:.1f}" for u, v in q) + f'" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round"/>'
        busy += along(q)
    ends = []
    for q in d.get("lines") or []:
        ab = []
        for e in ("from", "to"):
            v = q.get(e)
            if isinstance(v, list) and len(v) == 2:
                ab.append(v)
            elif isinstance(v, str) and v in P:
                ab.append(P[v]["at"])
            else:
                raise Bad(f'line `{e}` {json.dumps(v)}: give the name of a point or [x, y]')
        c = COL[hue(q.get("color"))]
        pts = [(X(u), Y(v)) for u, v in ab]
        n = math.dist(*pts)
        if q.get("arrow") and isinstance(q["to"], str) and n > 40 and not P[q["to"]].get("is"):         # the head ends before the dot
            pts[1] = tuple(e - (e - o) * 12 / n for o, e in zip(*pts))
        s += arrow(pts, c, q.get("style") == "dashed", bool(q.get("arrow")))
        busy += along(pts)
        if q.get("label"):
            ends.append((q["label"], pts, c))
    for n, p in P.items():
        for on in p.get("on") or []:
            if on not in R:
                raise Bad(f'"{n}" shall lie on the ring of "{on}", which has none')
            far = math.dist(p["at"], P[on]["at"])
            if min(abs(far - r) for r in R[on]) * k > 2.5:
                notes.append(f'"{n}" does not lie on the ring around "{on}": its distance is {far:.2f}, the ring has {", ".join(f"{r:g}" for r in R[on])}. Correct the ring or the point')
        cx, cy = X(p["at"][0]), Y(p["at"][1])
        z = 40 * float(p.get("size", 1))
        if p.get("is"):
            s += thing(resolve(p["is"]), cx, cy, z)
            b = (cx - z / 2, cy - z / 2, cx + z / 2, cy + z / 2)
        else:
            s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="8" fill="{COL[hue(p.get("color"))]}" stroke="#fff" stroke-width="2"/>'
            b = (cx - 8, cy - 8, cx + 8, cy + 8)
        busy.append(b)
        p["_b"] = b
    for n, p in P.items():
        lab = p.get("label", n)
        if lab:
            lw = tw(lab, 15, True)
            q, ok = place([o for g in (3, 12, 24) for o in around(p["_b"], lw, 17, g)], (lw, 17), area, busy)
            if not ok and not d.get("rings"):
                notes.append(f'no free room for the label "{lab}"')
            busy.append(q)
            s += text((q[0] + q[2]) / 2, q[1] + 14, lab, 15, COL[hue(p.get("color"))], True, "middle", CARD)
    for q in d.get("angles") or []:
        need(q, "at", "from", "to")
        v = []
        for e in ("at", "from", "to"):
            if isinstance(q[e], str) and q[e] not in P:
                raise Bad(f'angle `{e}` "{q[e]}": there is no such point')
            v.append(P[q[e]]["at"] if isinstance(q[e], str) else q[e])
        (ax, ay), a, b = (X(v[0][0]), Y(v[0][1])), *[math.atan2(Y(p[1]) - Y(v[0][1]), X(p[0]) - X(v[0][0])) for p in v[1:]]
        if (b - a) % (2 * math.pi) > math.pi:
            a, b = b, a
        b = a + (b - a) % (2 * math.pi)
        if b - a < math.radians(4):
            notes.append("an angle of less than 4 degrees can't be seen. Take a case with a wider one")
        c, r = COL[hue(q.get("color"), "red")], float(q.get("r", 46))
        s += f'<path d="M{ax + r * math.cos(a):.1f} {ay + r * math.sin(a):.1f} A{r} {r} 0 0 1 {ax + r * math.cos(b):.1f} {ay + r * math.sin(b):.1f}" fill="none" stroke="{c}" stroke-width="3"/>'
        busy += along([(ax + r * math.cos(a + (b - a) * j / 8), ay + r * math.sin(a + (b - a) * j / 8)) for j in range(9)])
        lab = str(q.get("label") or f"{math.degrees(b - a):.0f}°")
        lw, m = tw(lab, 15, True), (a + b) / 2
        p, ok = place([(ax + (r + g + lw / 2) * math.cos(m + t), ay + (r + g + 4) * math.sin(m + t)) for g in (8, 18, 30) for t in (0, .2, -.2, .4, -.4)], (lw, 17), area, busy)
        busy.append(p)
        s += text((p[0] + p[2]) / 2, p[1] + 14, lab, 15, c, True, "middle", CARD)
    for lab, u, v, c, pale, room, above in named:
        lw = tw(lab, 15)
        q, ok = place([(u, v), (u, v + 20), (u, v - 20), (u - room / 4, v), (u + room / 4, v), (u, above), (u - room / 4, above), (u + room / 4, above)], (lw, 17), area, busy)
        if not ok or lw > room:
            notes.append(f'no free room for the label "{lab}" in its area')
        busy.append(q)
        s += text((q[0] + q[2]) / 2, q[1] + 14, lab, 15, c, False, "middle", pale)
    for lab, ((x1, y1), (x2, y2)), c in ends:
        n = math.hypot(x2 - x1, y2 - y1) or 1
        nx, ny, lw = -(y2 - y1) / n, (x2 - x1) / n, tw(lab, 15)
        r = abs(nx) * lw / 2 + abs(ny) * 9 + 7
        q, ok = place([(x1 + (x2 - x1) * f + nx * r * g, y1 + (y2 - y1) * f + ny * r * g) for f in (.5, .35, .65) for g in (-1, 1)], (lw, 17), area, busy)
        busy.append(q)
        s += text((q[0] + q[2]) / 2, q[1] + 14, lab, 15, c, False, "middle", CARD)
    if axes and (d.get("x_name") or d.get("y_name")):
        s += text(x + w / 2, oy + ph + 38, "  ·  ".join(z for z in (f'across: {d["x_name"]}' if d.get("x_name") else "", f'up: {d["y_name"]}' if d.get("y_name") else "") if z), 14, MUTED)
        b0 += 20
    for p in P.values():
        p.pop("_b", None)
    return s, ph + 8 + b0


def bars(d, x, y, w, notes):
    """Bars to scale."""
    rs = d.get("bars") or []
    if not rs:
        raise Bad("`bars` needs rows with label and value")
    top = max([float(r["value"]) for r in rs] + [float(d.get("_top", 0))])
    if min(float(r["value"]) for r in rs) < 0 or top <= 0:
        raise Bad("bars need values of 0 or more. For values below zero use `sum`")
    if top / max(1e-9, min(float(r["value"]) or top for r in rs)) > 60:
        notes.append("the smallest bar will hardly be visible beside the largest: use a table in the text, or say the comparison in words")
    lw = min(w * .36, max(tw(r["label"], 15, True) for r in rs) + 12)
    vw = max(tw(r.get("text", f'{r["value"]:g}' + (" " + d["unit"] if d.get("unit") else "")), 15, True) for r in rs) + 14
    s, yy = "", y + 6
    for i, r in enumerate(rs):
        c = hue(r.get("color"), "blue")
        ls = wrap(r["label"], 15, lw - 8, True)
        h = max(34, len(ls) * 18 + 6)
        bw = max(2, (w - lw - vw) * float(r["value"]) / top)
        s += "".join(text(x + lw - 8, yy + h / 2 + 5 + (j - (len(ls) - 1) / 2) * 18, l, 15, INK, True, "end") for j, l in enumerate(ls))
        s += rect(x + lw, yy + h / 2 - 14, bw, 28, COL[c], None, 3) + text(x + lw + bw + 8, yy + h / 2 + 5, r.get("text", f'{r["value"]:g}' + (" " + d["unit"] if d.get("unit") else "")), 15, COL[c], True, "start")
        yy += h + 8
    return s, yy - y


def total(d, x, y, w, notes):
    """Parts that are added and taken away, as steps, with the zones the result falls into."""
    ps = d.get("sum") or []
    if len(ps) < 2:
        raise Bad("`sum` needs at least two parts with label and value")
    vals, run = [], 0.0
    for p in ps:
        vals.append((run, run + float(p["value"])))
        run += float(p["value"])
    if "result" in d and abs(float(d["result"]) - run) > 1e-6:
        raise Bad(f'the parts add up to {run:g}, not {d["result"]:g}')
    lo, hi = min(0, *(min(v) for v in vals)), max(1e-9, *(max(v) for v in vals))
    for p, (a, b) in zip(ps, vals):
        if abs(b - a) < (hi - lo) * .025 and b != a:
            notes.append(f'the part "{p["label"]}" is too small to see beside the others. Leave out the large part and show only what changes, or use `grid`')
    zones = d.get("zones") or []
    for z in zones:
        hi = max(hi, float(z["from"]) + .01)
    h, zw = 190, (max(tw(z["label"], 15, True) for z in zones) + 20 if zones else 0)
    Y = lambda v: y + 26 + h - (v - lo) / (hi - lo) * h
    n = len(ps) + 1
    cw = (w - zw - 20) / n
    s = ""
    zs = sorted(zones, key=lambda z: float(z["from"]))
    for i, z in enumerate(zs):
        a, b = max(lo, float(z["from"])), float(zs[i + 1]["from"]) if i + 1 < len(zs) else hi * 1.08
        c = hue(z.get("color"), ORDER[i % 5])
        if b > a:
            s += f'<rect x="{x + 6:.1f}" y="{Y(b):.1f}" width="{w - 12:.1f}" height="{Y(a) - Y(b):.1f}" fill="{PALE[c]}"/>' + text(x + w - 12, (Y(a) + Y(b)) / 2 + 5, z["label"], 15, COL[c], True, "end")
    s += f'<path d="M{x + 6} {Y(0):.1f} H{x + w - zw - 6}" stroke="{MUTED}" stroke-width="2"/>'
    deep = 0
    for i, p in enumerate([*ps, {"label": d.get("result_label", "total"), "value": run, "_r": True}]):
        a, b = (0, run) if p.get("_r") else vals[i]
        cx = x + 14 + cw * (i + .5)
        c = hue(p.get("color"), "ink" if p.get("_r") else "green" if b >= a else "red")
        t, bt = min(Y(a), Y(b)), max(Y(a), Y(b))
        s += rect(cx - cw * .34, t, cw * .68, max(3, bt - t), COL[c], None, 3)
        lab = f'{p["value"]:g}' if p.get("_r") else f'{p["value"]:+g}'.replace("-", "\u2212")
        s += text(cx, t - 7, lab, 17, COL[c], True, "middle", CARD if not zones else "#fff")
        g, hh = block(cx, y + h + 34, p["label"], 15, cw - 6, INK, bool(p.get("_r")))
        s += g
        deep = max(deep, hh)
        if i < len(ps) and not p.get("_r"):
            s += f'<path d="M{cx + cw * .34:.1f} {Y(b):.1f} H{cx + cw * .66:.1f}" stroke="{MUTED}" stroke-width="1.5" stroke-dasharray="4 4"/>'
    return s, h + 40 + deep


def grid(d, x, y, w, notes):
    cs, rs, ms = d.get("columns") or [], d.get("rows") or [], d.get("cells") or []
    if not cs or not rs or len(ms) != len(rs) or any(len(m) != len(cs) for m in ms):
        raise Bad("`grid` needs columns, rows, and cells with one list per row and one entry per column")
    lw = min(w * .42, max(tw(r, 15) for r in rs) + 14)
    cw = (w - lw - 8) / len(cs)
    hd = max(len(wrap(c, 14, cw - 6, True)) for c in cs) * 17 + 8
    rh = 32
    s = ""
    for a in d.get("highlight") or []:
        if not str(a).isdigit() or not 1 <= int(a) <= len(cs):
            raise Bad(f"`highlight` counts columns from 1 to {len(cs)}, not {a!r}. For rows: `highlight_rows`")
        s += rect(x + lw + (int(a) - 1) * cw, y + 2, cw, hd + rh * len(rs) + 4, PALE["green"], None, 4)
    for j, c in enumerate(cs):
        g, _ = block(x + lw + cw * (j + .5), y + 6, c, 14, cw - 6, MUTED, True)
        s += g
    for i, r in enumerate(rs):
        yy = y + hd + rh * i
        for j, l in enumerate(wrap(r, 15, lw - 10)[:1]):
            if i + 1 in (d.get("highlight_rows") or []):
                s += rect(x + 1, yy + 1, w - 2, rh - 1, PALE["green"], None, 4)
            if l != str(r):
                notes.append(f'the row name "{r}" is too long')
            s += text(x + 2, yy + 21, l, 15, INK, False, "start")
        s += f'<path d="M{x} {yy + rh:.1f} H{x + w}" stroke="{EDGE}" stroke-width="1"/>'
        for j, v in enumerate(ms[i]):
            cx, cy = x + lw + cw * (j + .5), yy + rh / 2
            if v in ("ok", "bad"):
                c = COL["green" if v == "ok" else "red"]
                s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="11" fill="{c}"/>' + (f'<path d="M{cx - 5:.1f} {cy:.1f} l4 4 l7 -8" fill="none" stroke="#fff" stroke-width="2.5"/>' if v == "ok" else f'<path d="M{cx - 4:.1f} {cy - 4:.1f} l8 8 m0 -8 l-8 8" stroke="#fff" stroke-width="2.5"/>')
            elif v in ("", None, ".", "empty"):
                s += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="3" fill="#c4c9d3"/>'
            else:
                if tw(v, 14) > cw - 6:
                    notes.append(f'"{v}" is too long for its cell')
                s += text(cx, cy + 5, v, 14)
    return s, hd + rh * len(rs) + 8


def talk(d, x, y, w, notes):
    s, yy, sides = "", y + 6, {}
    ts = d.get("talk") or []
    if not 1 <= len(ts) <= 6:
        raise Bad("`talk` needs 1 to 6 turns with who and says")
    looks = {}
    for t in ts:
        need(t, "who", "says")
        k = str(t.get("name") or t["who"])
        if not find_exact(t["who"]):                        # a role such as "customer"
            t = {**t, "who": "woman-standing" if len(sides) % 2 and k not in sides or sides.get(k) is False else "man-standing", "name": t.get("name") or t["who"]}
        q = resolve(t["who"])
        if looks.setdefault(q, k) != k:
            notes.append(f'"{looks[q]}" and "{k}" have the same face, "{q}". Give each `who` of its own, such as man-standing, woman-standing, old-man, woman-office-worker')
        left = sides.setdefault(k, len(sides) % 2 == 0)
        c = hue(t.get("color"))
        ls = wrap(t["says"], 15, w * .56)
        bw, bh = max(tw(l, 15) for l in ls) + 24, max(38, len(ls) * 19 + 16)
        z = 46
        ix = x + 28 if left else x + w - 28
        nm = t.get("name", "")
        s += thing(resolve(t["who"]), ix, yy + z / 2, z, not left)
        if nm:
            s += text(x + 4 if left else x + w - 4, yy + z + 15, nm, 14, MUTED, True, "start" if left else "end")
        bx = x + 64 if left else x + w - 64 - bw
        e, g = (bx, -1) if left else (bx + bw, 1)
        s += rect(bx, yy, bw, bh, PALE[c] if t.get("color") else CARD, COL[c], 10) + f'<path d="M{e - g} {yy + 14} L{e + g * 10} {yy + 21} L{e - g} {yy + 28}" fill="{PALE[c] if t.get("color") else CARD}" stroke="{COL[c]}" stroke-width="2"/>'
        s += "".join(text(bx + 12, yy + 24 + i * 19 + (bh - len(ls) * 19 - 16) / 2, l, 15, INK, False, "start") for i, l in enumerate(ls))
        side = t.get("note")
        if side:
            nw = w - 64 - bw - 74
            nx = bx + bw + 14 if left else bx - 14
            if nw < 90:
                notes.append(f'no room for the note "{side}" beside its bubble: shorten the text')
            g2, _ = block(nx, yy + 10, side, 14, max(70, nw), COL[c], True, "start" if left else "end")
            s += g2
        yy += max(bh, z + (20 if nm else 0)) + 10
    return s, yy - y


def ladder(d, x, y, w, notes):
    """Questions in order. Each has a way out; what remains goes down."""
    qs, s, yy = d.get("ladder") or [], "", y + 4
    if not qs:
        raise Bad("`ladder` needs questions with ask, exit_if and exit")
    bw = w * .5
    for i, q in enumerate(qs):
        need(q, "ask", "exit_if", "exit")
        c = hue(q.get("color"), ORDER[i % 5])
        ls, es = wrap(q["ask"], 15, bw - 60, True), wrap(q["exit"], 15, w - bw - 110, True)
        h = max(46, len(ls) * 19 + 16, len(es) * 19 + 16)
        s += rect(x, yy, bw, h, CARD, INK, 10) + f'<circle cx="{x + 22}" cy="{yy + h / 2:.1f}" r="12" fill="{INK}"/>' + text(x + 22, yy + h / 2 + 5, i + 1, 14, "#fff", True)
        s += "".join(text(x + 42, yy + h / 2 + 5 + (j - (len(ls) - 1) / 2) * 19, l, 15, INK, True, "start") for j, l in enumerate(ls))
        s += arrow([(x + bw + 3, yy + h / 2), (x + bw + 78, yy + h / 2)], COL[c]) + text(x + bw + 38, yy + h / 2 - 8, q["exit_if"], 15, COL[c], True)
        s += rect(x + bw + 82, yy, w - bw - 82, h, PALE[c], COL[c], 10)
        s += "".join(text(x + bw + 82 + (w - bw - 82) / 2, yy + h / 2 + 5 + (j - (len(es) - 1) / 2) * 19, l, 15, COL[c], True) for j, l in enumerate(es))
        yy += h
        if i < len(qs) - 1 or d.get("end"):
            s += arrow([(x + bw / 2, yy + 2), (x + bw / 2, yy + 26)], INK)
            if q.get("else"):
                s += text(x + bw / 2 + 14, yy + 19, q["else"], 15, INK, True, "start")
            yy += 29
    if d.get("end"):
        ls = wrap(d["end"], 16, bw - 20, True)
        s += rect(x, yy, bw, len(ls) * 20 + 20, COL["green"], None, 10) + "".join(text(x + bw / 2, yy + 26 + j * 20, l, 16, "#fff", True) for j, l in enumerate(ls))
        yy += len(ls) * 20 + 20
    return s, yy - y + 4


def timeline(d, x, y, w, notes):
    ev = d.get("timeline") or []
    if not 2 <= len(ev) <= 6:
        raise Bad("`timeline` needs 2 to 6 events with when and what")
    n = len(ev)
    cw = w / n
    s, deep, ly = "", 0, y + 74
    for z in d.get("zones") or []:
        c = hue(z.get("color"), "grey")
        a, b = x + (int(z["from"]) - 1) * cw + 3, x + int(z["to"]) * cw - 3
        s += f'<rect x="{a:.1f}" y="{y}" width="{b - a:.1f}" height="@@" rx="8" fill="{PALE[c]}"/>' + text((a + b) / 2, y + 20, z["label"], 15, COL[c], True)
    s += f'<path d="M{x + 10} {ly} H{x + w - 10}" stroke="{INK}" stroke-width="3"/>'
    for i, e in enumerate(ev):
        need(e, "when", "what")
        cx, c = x + cw * (i + .5), hue(e.get("color"))
        if e.get("thing"):
            s += thing(resolve(e["thing"]), cx, ly - 32, 36)
        s += f'<circle cx="{cx:.1f}" cy="{ly}" r="9" fill="{COL[c]}" stroke="#fff" stroke-width="2"/>'
        a, h1 = block(cx, ly + 18, e["when"], 16, cw - 10, COL[c], True)
        b, h2 = block(cx, ly + 20 + h1, e["what"], 15, cw - 12)
        s += a + b
        deep = max(deep, h1 + h2)
    h = 74 + 28 + deep
    return s.replace("@@", f"{h:.0f}"), h


DRAW = {"scene": scene, "steps": steps, "page": page, "scale": scale, "plane": plane, "bars": bars, "sum": total, "grid": grid, "talk": talk, "ladder": ladder, "timeline": timeline}
INSIDE = ("scene", "scale", "plane")


def picture(spec):
    notes = []
    panels = spec.get("panels") or [spec]
    if not 1 <= len(panels) <= 3:
        raise Bad("a picture has 1 to 3 `panels`")
    stack = bool(spec.get("stack"))
    n = 1 if stack else len(panels)
    gap = 18
    pw = (W - 2 * PAD - gap * (n - 1)) / n
    s, y = "", PAD - 4
    if spec.get("title"):
        g, h = block(W / 2, y, spec["title"], 22, W - 2 * PAD, INK, True)
        s += g
        y += h + 8
    done = []
    tops = [float(r.get("value", 0)) for p in panels if isinstance(p.get("bars"), list) for r in p["bars"]]
    if len(panels) > 1 and len({p.get("unit") for p in panels if p.get("bars")}) == 1:         # one scale for all panels
        panels = [{**p, "_top": max(tops)} if p.get("bars") else p for p in panels]
    for i, p in enumerate(panels):
        ks = [k for k in KINDS if p.get(k)]
        if len(ks) != 1:
            raise Bad(f'panel {i + 1} needs exactly one of: {", ".join(KINDS)}' + (f'. It has {", ".join(ks)}' if ks else ""))
        k = ks[0]
        if k in INSIDE:
            if not isinstance(p[k], dict):
                raise Bad(f"`{k}` must be an object with its own fields")
            d = p[k]
        else:
            d = p if not isinstance(p[k], dict) else p[k]
        c = COL[hue(p.get("color"), MOOD.get(p.get("mood"), "ink"))]
        if pw < 330 and k in ("steps", "ladder", "talk", "sum", "timeline", "grid") and not stack:
            raise Bad(f'"{k}" needs the full width. Put "stack": true beside `panels`, or use one panel')
        x = PAD if stack else PAD + i * (pw + gap)
        th = 0
        t = ""
        if p is not spec and p.get("title"):
            t, th = block(x + pw / 2, 0, p["title"], 17, pw - 8, c, True)
            th += 5
        boxed = k in ("plane", "bars", "sum", "grid", "scale")
        m = 10 if boxed else 0
        g, h = DRAW[k](d, x + m, 0, pw - 2 * m, notes)
        cap, ch = block(x + pw / 2, 0, p["caption"], 15, pw - 8, c if p.get("mood") else INK, bool(p.get("mood"))) if p is not spec and p.get("caption") else ("", 0)
        done.append(dict(x=x, t=t, th=th, g=g, h=h + (8 if boxed else 0), cap=cap, ch=ch, box=boxed, c=c, framed=k == "scene", lab=p.get("then")))
    if stack:
        for i, q in enumerate(done):
            s += f'<g transform="translate(0 {y:.1f})">{q["t"]}</g>'
            y += q["th"]
            s += (rect(q["x"], y, pw, q["h"], CARD, EDGE) if q["box"] else "") + f'<g transform="translate(0 {y + (4 if q["box"] else 0):.1f})">{q["g"]}</g>'
            y += q["h"] + 8
            s += f'<g transform="translate(0 {y:.1f})">{q["cap"]}</g>'
            y += q["ch"] + (12 if i < len(done) - 1 else 0)
    else:
        th, h = max(q["th"] for q in done), max(q["h"] for q in done)
        for q in done:
            s += f'<g transform="translate(0 {y + th - q["th"]:.1f})">{q["t"]}</g>'
            top = y + th
            if q["box"]:
                s += rect(q["x"], top, pw, h, CARD, EDGE)
            s += f'<g transform="translate(0 {top + (4 if q["box"] else 0):.1f})">{q["g"]}</g>'
            if q["framed"]:
                s += rect(q["x"], top, pw, q["h"], "none", q["c"] if q["c"] != INK else EDGE, 8)
            s += f'<g transform="translate(0 {top + h + 9:.1f})">{q["cap"]}</g>'
        y += th + h + (9 if any(q["ch"] for q in done) else 2) + max(q["ch"] for q in done)
    if spec.get("note"):
        g, h = block(W / 2, y + 7, spec["note"], 16, W - 2 * PAD, INK, True)
        s += g
        y += h + 9
    H = math.ceil(y + PAD - 8)
    alt = escape(str(spec.get("alt", "")))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" font-family="{FONT}">'
            f"<title>{alt}</title>{rect(1, 1, W - 2, H - 2, PAPER, EDGE, 14)}{s}</svg>\n"), notes
