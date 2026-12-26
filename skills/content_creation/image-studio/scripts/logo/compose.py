"""Puts mark and word together, colours them, draws them, and measures them."""
import math

import numpy as np
import skia
from PIL import Image
from scipy import ndimage

from logokit import LogoError, Shape, text, union

FORMS = ["horizontal", "stacked", "mark", "word", "icon"]


# ---------------------------------------------------------------- colours

def stops(color):
    """(first, last, angle) of a colour or gradient."""
    body, _, angle = color.partition("@")
    a, _, b = body.partition(">")
    return a, b or a, float(angle or 0)


def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def light(h):
    v = [c / 255 / 12.92 if c / 255 <= 0.04045 else ((c / 255 + 0.055) / 1.055) ** 2.4 for c in rgb(h)]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    """The weakest contrast between two colours, gradients included."""
    pairs = [(light(x), light(y)) for x in stops(a)[:2] for y in stops(b)[:2]]
    return min((max(p) + 0.05) / (min(p) + 0.05) for p in pairs)


def colour(logo, role, theme):
    c = logo.colors
    if theme in ("black", "white"):
        return "#000000" if theme == "black" else "#FFFFFF"
    if theme == "dark":
        role = {"ink": "light", "paper": "dark", "accent": "accent_dark" if "accent_dark" in c else "accent",
                "accent2": "accent2_dark" if "accent2_dark" in c else "accent2"}.get(role, role)
    if role in c:
        return c[role]
    if role.startswith("#"):
        return role
    raise ValueError(f"unknown colour '{role}': use ink, accent, accent2, paper or #RRGGBB")


def ground(logo, theme): return {"color": logo.colors["paper"], "dark": logo.colors["dark"], "black": "#FFFFFF", "white": "#000000"}[theme]


# ---------------------------------------------------------------- putting together

def one_colour(layers, how):
    """All layers as one shape. `how`: the designer's own shape, a gap to cut between colours, or None."""
    if isinstance(how, Shape):
        return how
    keep = []
    for shape, color in layers:
        if color == "paper":
            keep = [(s - shape, c) for s, c in keep]
            continue
        if how:
            edge = shape.grow(how)
            keep = [(s if c == color else s - edge, c) for s, c in keep]
        keep.append((shape, color))
    keep = [s for s, _ in keep if not s.empty]
    return union(keep)


def forms(logo):
    """The forms this logo has."""
    m, w = bool(logo.mark), bool(logo.word)
    return [f for f, ok in (("horizontal", m and w), ("stacked", m and w), ("mark", m), ("word", w), ("icon", bool(logo.icon))) if ok]


def primary(logo):
    p = logo.lock["primary"]
    return p if p in forms(logo) else forms(logo)[0]


def small(logo):
    """The form for the smallest places."""
    return "icon" if logo.icon else "mark" if logo.mark else "word"


def box_of(shapes):
    b = [s.bounds for s in shapes]
    return min(x[0] for x in b), min(x[1] for x in b), max(x[2] for x in b), max(x[3] for x in b)


def compose(logo, form, theme="color", tag=False):
    """[(shape, colour)] of a form. The word is 1000 high, so all forms share one scale."""
    flat = theme in ("black", "white")

    def part(name):
        layers = getattr(logo, name)
        if theme == "dark" and name in logo.dark:
            return logo.dark[name]
        if theme == "white" and name + "_white" in logo.dark:
            return logo.dark[name + "_white"]
        how = logo.mono_icon if name == "icon" and logo.mono_icon else logo.mono if name == "mark" or not isinstance(logo.mono, Shape) else None
        return [(one_colour(layers, how), "ink")] if flat else layers

    def placed(name, k, dx, dy): return [(s.scale(k, about=(0, 0)).move(dx, dy), c) for s, c in part(name)]

    if form in ("mark", "icon"):
        l, t, r, b = box_of([s for s, _ in getattr(logo, form)])
        out = placed(form, 1000 / max(r - l, b - t), 0, 0)
    else:
        l, t, r, _ = box_of([s for s, _ in logo.word])
        k = 1000 / max(1e-6, logo.base - t)
        wide = (r - l) * k
        out, x, y = [], 0, 0
        line = []
        if tag and logo.tag:
            tl, tt, tr, _ = box_of([s for s, _ in logo.tag])
            tk = logo.tag_size * 1000 / -tt
            down = 320 + logo.tag_size * 1000
            centred = form == "stacked" or (form == "word" and logo.lock["primary"] == "stacked")
            line = [(s.scale(tk, about=(0, 0)).move(((wide - (tr + tl) * tk) / 2) if centred else -tl * tk, down), "ink" if flat else c) for s, c in logo.tag]
        if form != "word":
            ml, mt, mr, mb = box_of([s for s, _ in logo.mark])
            stacked = form == "stacked"
            mk = 1000 * logo.lock["stack_scale" if stacked else "scale"] / (mb - mt)
            if stacked:
                out = placed("mark", mk, wide / 2 - (ml + mr) / 2 * mk, -1000 - logo.lock["stack_gap"] * 1000 - mb * mk)
            else:
                x = (mr - ml) * mk + logo.lock["gap"] * 1000
                y = 500 - (box_of([s for s, _ in line])[3] / 2 if line else 0)
                out = placed("mark", mk, -ml * mk, -(mt + mb) / 2 * mk)
        out = out + placed("word", k, x - l * k, y - logo.base * k) + [(s.move(x, y), c) for s, c in line]
    return [(s, colour(logo, c, theme)) for s, c in out]


# ---------------------------------------------------------------- drawing

def paint_for(color, box):
    a, b, angle = stops(color)
    p = skia.Paint(AntiAlias=True, Color=skia.Color(*rgb(a)))
    if a != b:
        (x1, y1), (x2, y2) = gradient_line(box, angle)
        p.setShader(skia.GradientShader.MakeLinear([skia.Point(x1, y1), skia.Point(x2, y2)], [skia.Color(*rgb(a)), skia.Color(*rgb(b))]))
    return p


def gradient_line(box, angle):
    l, t, r, b = box
    dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    half = (abs(dx) * (r - l) + abs(dy) * (b - t)) / 2
    x, y = (l + r) / 2, (t + b) / 2
    return (x - dx * half, y - dy * half), (x + dx * half, y + dy * half)


def paint(canvas, items, x, y, w, h, align="center", center=None):
    """Draw [(shape, colour)] as large as fits in the box. center: this point of the drawing goes to the middle of the box."""
    l, t, r, b = box_of([s for s, _ in items])
    cx, cy = center or ((l + r) / 2, (t + b) / 2)
    if center:                                            # keep every edge inside
        k = min(w / 2 / max(cx - l, r - cx), h / 2 / max(cy - t, b - cy))
    else:
        k = min(w / (r - l), h / (b - t))
    ox = x + w / 2 - cx * k if align == "center" else x - l * k
    canvas.save()
    canvas.translate(ox, y + h / 2 - cy * k)
    canvas.scale(k, k)
    for s, c in items:
        canvas.drawPath(s.p, paint_for(c, s.bounds))
    canvas.restore()
    return k


def surface(w, h, scale=1, bg=None):
    s = skia.Surface(round(w * scale), round(h * scale))
    c = s.getCanvas()
    if bg:
        c.clear(skia.Color(*rgb(bg)))
    c.scale(scale, scale)
    return s, c


def picture(s):
    return Image.fromarray(s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType), "RGBA")


def caption_font(s):
    """Inter, or the first typeface that can write these letters; None if there is none."""
    for f in ("Inter", "Anek Malayalam", "Anek Tamil", "Anek Devanagari", "Reem Kufi"):
        try:
            text(s, f)
            return f
        except LogoError:
            pass


def label(canvas, s, x, y, size=13, color="#6B7280", weight=500, align="left", most=None):
    font = caption_font(s) if s.strip() else None
    if not font:
        return
    k = size / 1000
    t = text(s, font, weight).scale(k, about=(0, 0))
    if most and t.w > most:
        while len(s) > 4 and t.w > most:
            s = s[:-2]
            t = text(s.rstrip() + "…", font, weight).scale(k, about=(0, 0))
    canvas.drawPath(t.move(x - {"left": 0, "center": t.w / 2, "right": t.w}[align], y).p, skia.Paint(AntiAlias=True, Color=skia.Color(*rgb(color))))


def middle(items):
    """The optical middle: half way between the middle of the box and the centre of mass."""
    l, t, r, b = box_of([s for s, _ in items])
    s, c = surface(200, 200)
    k = paint(c, [(q, "#000000") for q, _ in items], 0, 0, 200, 200)
    a = np.asarray(picture(s))[..., 3] / 255
    yy, xx = np.mgrid[0:200, 0:200] + 0.5
    mx, my = (a * xx).sum() / a.sum(), (a * yy).sum() / a.sum()
    return (l + r) / 2 + (mx - 100) / k / 2, (t + b) / 2 + (my - 100) / k / 2


def badge(canvas, logo, x, y, size, shape="circle", theme=None):
    """The profile picture or app icon."""
    bg = logo.face["bg"] or "paper"
    ground_hex = colour(logo, bg, "color")
    if theme is None:
        deep = light(stops(ground_hex)[0]) < 0.3
        seen = all(contrast(colour(logo, c, "dark"), ground_hex) >= 1.8 for _, c in getattr(logo, small(logo)) if c != "paper")
        theme = "color" if bg == "paper" else "dark" if deep and seen else "white" if deep else "black"
    p = skia.Path.Circle(x + size / 2, y + size / 2, size / 2) if shape == "circle" else squircle_path(x, y, size) if shape == "app" else skia.Path.Rect(skia.Rect.MakeXYWH(x, y, size, size))
    canvas.drawPath(p, paint_for(ground_hex, (x, y, x + size, y + size)))
    items = compose(logo, small(logo), theme)
    c = middle(items)
    l, t, r, b = box_of([s for s, _ in items])
    # the farthest corner of the drawing decides how large it may be
    far = reach(items, c)
    k = size / 2 * logo.face["scale"] / far
    canvas.save()
    canvas.translate(x + size / 2 - c[0] * k, y + size / 2 - c[1] * k)
    canvas.scale(k, k)
    for s, col in items:
        canvas.drawPath(s.p, paint_for(col, s.bounds))
    canvas.restore()


def reach(items, c):
    return max(math.dist(q, c) for s, _ in items for v, pts in s.segments() for q in pts)


def squircle_path(x, y, size):
    from logokit import squircle
    return squircle(x + size / 2, y + size / 2, size).p


# ---------------------------------------------------------------- measuring

def silhouette(items, size=640):
    """What is drawn, as a mask. A hairline thinner than a pixel still counts, or it would escape the measuring."""
    s, c = surface(size, size)
    paint(c, [(q, "#000000") for q, _ in items], 8, 8, size - 16, size - 16)
    return np.asarray(picture(s))[..., 3] > 30


def thin(ink, t):
    """Is some part of the ink narrower than t pixels? Pointed corners do not count."""
    r = t / 2
    if r < 0.75 or not ink.any():
        return False
    inside = ndimage.distance_transform_edt(np.pad(ink, 1))[1:-1, 1:-1]
    core = inside >= r
    if not core.any():
        return True
    back = ndimage.distance_transform_edt(~core) < r + 0.8
    lost, n = ndimage.label(ink & ~back)
    return bool(n) and ndimage.sum_labels(np.ones_like(lost), lost, range(1, n + 1)).max() > 1.4 * t * t


def holds(ink):
    """(size from which every line is a pixel wide, the same for every gap); the size is that of the longer side in pixels."""
    ys, xs = np.nonzero(ink)
    cut = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    side = max(cut.shape)
    air = np.pad(~cut, 40, constant_values=True)
    sizes = [16, 20, 24, 32, 48, 64, 96, 128, 200, 300]
    first = lambda area: next((s for s in sizes if not thin(area, side / s)), 400)
    return first(np.pad(cut, 40)), first(air)


def alike(a, b):
    """How much two silhouettes cover the same place, 0 to 1."""
    f = lambda m: np.asarray(Image.fromarray(m).resize((96, 96)))
    a, b = f(a), f(b)
    return (a & b).sum() / max(1, (a | b).sum())


def nearly_symmetric(ink):
    ys, xs = np.nonzero(ink)
    cut = ink[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    other = cut[:, ::-1]
    v = (cut & other).sum() / (cut | other).sum()
    return 0.93 < v < 0.985
