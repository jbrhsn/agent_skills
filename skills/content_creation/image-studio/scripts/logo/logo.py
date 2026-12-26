"""Logos from concept files: draws them, measures them, shows them side by side and in use, and writes the final files.

  logo.py start  --dir DIR --name "Nila"          the folder with brief.md
  logo.py audit  FILE ... --dir DIR               measure and show logos or pictures the user gave
  logo.py trace  FILE --dir DIR [--colors 3]      a drawing or old logo as SVG shapes, for load()
  logo.py fonts  [--text "Nila"] [--class serif | --names "Jost,Syne"] [--weight 600] --dir DIR     the name in many typefaces
  logo.py make   --dir DIR [--only 03,05]         draw and check the concepts, write a board
  logo.py proof  03b --dir DIR                    one logo in all its forms and in use
  logo.py export 03b --dir DIR                    the final files, after the user's yes
  logo.py next   --dir DIR                        where the work stands
"""
import argparse
import hashlib
import io
import re
import shutil
import sys
import traceback
from pathlib import Path
from xml.sax.saxutils import escape

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import numpy as np
    import skia
    from PIL import Image, ImageFilter, ImageOps
    from scipy import ndimage

    import logokit as kit
except ImportError as e:
    sys.exit(f"ERROR: {e}. Run setup.py, then start this script with assets/tools/venv/bin/python (Windows: assets\\tools\\venv\\Scripts\\python.exe)")
from compose import (badge, box_of, colour, compose, contrast, forms, gradient_line, ground, holds, alike, label, light, middle, nearly_symmetric, paint,
                     picture, primary, rgb, silhouette, small, stops, surface)

BRIEF = """# {name}

name: {name}
picked: none
final: none

<!-- picked and final hold the user's own choice, such as 03 or 03b, and are only written after they said it. -->

## What it is

## For whom, and what they should feel

## Three words it must say, and one it must never say

## Where it will be seen, smallest place first

## Material from the user, and what it tells

## What others in this field look like, and how this one stands apart

## Raw ideas (at least 20, one line each)

## The concepts to draw, and why these
"""


def die(text): sys.exit("ERROR: " + text)


class Place:
    def __init__(self, folder):
        self.home = Path(folder).resolve()
        self.brief, self.concepts, self.work = self.home / "brief.md", self.home / "concepts", self.home / "_work"

    def need(self):
        if not self.brief.is_file():
            die(f"no brief.md in {self.home}; begin with `logo.py start --dir ... --name ...`")
        return self

    def field(self, key):
        m = re.search(rf"^{key}:[ \t]*(.*)$", self.brief.read_text(encoding="utf-8"), re.M)
        return m[1].strip() if m else ""

    def files(self, only=None):
        """Concept files, in order. '03' also takes 03a, 03b; '03b' only that one."""
        found = sorted(f for f in self.concepts.glob("*.py") if re.match(r"\d\d[a-z]?_", f.name))
        odd = [f.name for f in self.concepts.glob("*.py") if f not in found]
        if odd:
            print(f"CHECK  left out, the name must look like 03_fold.py or 03b_fold.py: {', '.join(odd)}")
        if only:
            keys = [k.strip() for k in only.split(",")]
            hits = {k: [f for f in found if number_of(f) == k or (len(k) == 2 and number_of(f)[:2] == k)] for k in keys}
            if bad := [k for k, v in hits.items() if not v]:
                die(f"no concept {', '.join(bad)}; there are {', '.join(number_of(f) for f in found) or 'none'}")
            found = [f for f in found if any(f in v for v in hits.values())]
        return found


def state(files):
    """A fingerprint of the concept files, to see whether a board still shows them."""
    return hashlib.sha256(b"".join(f.name.encode() + f.read_bytes() for f in files)).hexdigest()[:16]


def number_of(f): return re.match(r"\d\d[a-z]?", f.name)[0]


def read(file):
    """Run a concept file. Returns (logo, problem)."""
    kit.NOW[0], kit.FOLDER[0] = kit.Logo(file), file.parent
    kit.USED.clear()
    kit.NOTES.clear()
    try:
        exec(compile(file.read_text(encoding="utf-8"), str(file), "exec"), {"__name__": "concept", "__file__": str(file)})
    except Exception as e:
        lines = [f.lineno for f in traceback.extract_tb(e.__traceback__) if f.filename == str(file)]
        return None, f"line {lines[-1] if lines else getattr(e, 'lineno', '?')}: {e if isinstance(e, kit.LogoError) else type(e).__name__ + ': ' + str(e)}"
    logo = kit.NOW[0]
    logo.fonts, logo.notes = list(kit.USED), list(kit.NOTES)
    if not logo.name:
        return None, "concept(name, kind, idea) is missing"
    if not logo.mark and not logo.word:
        return None, "neither mark() nor word() is given"
    try:
        for layer in logo.mark + logo.icon + logo.word + logo.tag + sum(logo.dark.values(), []):
            colour(logo, layer[1], "color")
        for f in forms(logo):
            compose(logo, f, "black")
    except (ValueError, kit.LogoError) as e:
        return None, str(e)
    return logo, None


# ---------------------------------------------------------------- checks

def check(logo):
    """(level, text) for what can be measured."""
    out, c = [("CHECK", n) for n in logo.notes], logo.colors
    used = {k for _, k in logo.mark + logo.word + logo.icon + logo.tag if k != "paper"}
    later = {k for name in ("mark", "icon") for _, k in logo.dark.get(name, getattr(logo, name))} | {k for _, k in logo.word + logo.tag}
    for role in sorted(used | later - {"paper", "dark"}):
        for theme, where, there in (("color", "paper", used), ("dark", "dark", later)):
            if role not in there:
                continue
            v = contrast(colour(logo, role, theme), ground(logo, theme))
            need = 3 if role == "ink" else 2
            if v < need:
                out.append(("FIX" if role == "ink" else "CHECK", f"{role} on {where} has a contrast of {v:.1f}, wanted {need}" + ("" if theme == "color" else "; set light= or accent_dark= in palette()")))
    if len(used) > 3:
        out.append(("CHECK", f"{len(used)} colours; two are usually enough"))
    s = small(logo)
    if s == "word" and logo.word:
        items = compose(logo, "word", "black")
        l, t, r, b = box_of([q for q, _ in items])
        if r - l > 1.8 * (b - t):
            out.append(("CHECK", "no form for a round profile picture: add icon(), for example the first letter with the same detail"))
    ink = silhouette(compose(logo, s, "black"))
    line, gap = holds(ink)
    logo.holds = max(line, gap)
    if s != "word" and logo.holds > 32:
        what = " and ".join(w for w, v in (("lines", line), ("gaps", gap)) if v > 32)
        out.append(("CHECK", f"{what} of the {s} are under a pixel wide below {logo.holds} px; make them wider, or add a simpler icon()"))
    if logo.mark:
        n = sum(q.nodes for q, _ in logo.mark)
        if n > 260 and logo.kind not in ("emblem", "mascot"):
            out.append(("CHECK", f"the mark has {n} points; a simpler form is remembered better"))
        if logo.kind in ("abstract", "pictorial", "negative-space", "line-art") and nearly_symmetric(silhouette(compose(logo, "mark", "black"))):
            out.append(("CHECK", "the mark is almost symmetric, but not quite: use mirror(), or make the difference clear"))
        plain = [x for x in logo.mark if x[1] != "paper"]
        if logo.mono is None and touching(plain):
            out.append(("CHECK", "layers of different colours touch and melt together in one colour: add mono(gap=14) or mono(shape)"))
    if logo.icon and not logo.mono_icon and not isinstance(logo.mono, (int, float)) and touching([x for x in logo.icon if x[1] != "paper"]):
        out.append(("CHECK", "layers of the icon() melt together in one colour: add mono(icon=shape)"))
    if primary(logo) in ("horizontal", "stacked", "word"):
        items = compose(logo, primary(logo), "black")
        l, t, r, b = box_of([q for q, _ in items])
        px = max(holds(silhouette(items, 1400)))
        logo.min_width = round(px * (r - l) / max(r - l, b - t))
        if px > 200:
            out.append(("CHECK", f"the whole logo needs {logo.min_width} px of width before every line is a pixel wide; a heavier weight or more tracking helps"))
    return out


def touching(items):
    for i, (a, ca) in enumerate(items):
        for b, cb in items[i + 1:]:
            if ca != cb and not (a.grow(2) & b).empty:
                return True
    return False


# ---------------------------------------------------------------- the board

GREY, LINE = "#6B7280", "#E5E7EB"


def fill(canvas, x, y, w, h, color, r=0):
    canvas.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), r, r, skia.Paint(AntiAlias=True, Color=skia.Color(*rgb(color))))


def frame(canvas, x, y, w, h, color=LINE):
    canvas.drawRect(skia.Rect.MakeXYWH(x + .5, y + .5, w - 1, h - 1), skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, Color=skia.Color(*rgb(color))))


def inset(x, y, w, h, part_x, part_y):
    return x + w * part_x, y + h * part_y, w * (1 - 2 * part_x), h * (1 - 2 * part_y)


def board(entries, scale):
    """entries: (number, logo). Black first, because the form has to carry the idea; then on paper, on dark, and small."""
    n = len(entries)
    cols = n if n <= 3 else 2 if n == 4 else 3 if n in (5, 6, 9) else 4
    rows, W = -(-n // cols), 1540
    w, h = W / cols, {1: 620, 2: 520, 3: 470}.get(cols, 385)
    s, c = surface(W, rows * h, scale, "#FFFFFF")
    for i, (num, logo) in enumerate(entries):
        x, y = i % cols * w, i // cols * h
        label(c, num, x + 16, y + 28, 17, "#111111", 800)
        label(c, logo.name, x + 16 + 14 * len(num), y + 28, 14, "#111111", 600, most=w * 0.5)
        label(c, logo.kind, x + w - 16, y + 28, 12, GREY, align="right")
        top, tile = h * 0.52, h * 0.27
        paint(c, compose(logo, primary(logo), "black"), *inset(x, y + 34, w, top - 34, 0.14, 0.13))
        for k, theme in enumerate(("color", "dark")):
            tx = x + k * w / 2
            fill(c, tx, y + top, w / 2, tile, stops(ground(logo, theme))[0])
            paint(c, compose(logo, primary(logo), theme), *inset(tx, y + top, w / 2, tile, 0.14, 0.2))
        px, row = x + 16, y + top + tile
        for size in (48, 32, 20):
            badge(c, logo, px, row + (h - top - tile - size) / 2, size)
            px += size + 12
        for size in (32, 16):
            paint(c, compose(logo, small(logo), "black"), px, row + (h - top - tile - size) / 2, size, size)
            px += size + 12
        label(c, f"holds from {logo.holds} px" if small(logo) != "word" else "no icon yet", x + w - 16, row + (h - top - tile) / 2 + 4, 11, GREY, align="right", most=x + w - 24 - px)
        frame(c, x, y, w, h)
    return picture(s).convert("RGB")


def make(a):
    place = Place(a.dir).need()
    files = place.files(a.only)
    if not files:
        die(f"no concepts yet; write concepts/01_name.py (references/logo_logokit.md shows how)")
    entries, bad, seen = [], 0, {}
    for f in files:
        logo, problem = read(f)
        if problem:
            print(f"FIX    {f.name}: {problem}")
            bad += 1
            continue
        for level, t in check(logo):
            print(f"{level:<6} {number_of(f)}: {t}")
            bad += level == "FIX"
        logo.shadow = silhouette(compose(logo, small(logo) if small(logo) != "word" else "word", "black"), 256)
        for other, o in entries:
            if not a.only and small(logo) == small(o) and alike(logo.shadow, o.shadow) > 0.82:
                print(f"CHECK  {number_of(f)} and {other} have nearly the same outline; they are one idea, not two")
        entries.append((number_of(f), logo))
    if not entries:
        sys.exit(1)
    if not a.only and len(entries) >= 6:
        kinds = {l.kind for _, l in entries}
        if len(kinds) < 4:
            print(f"CHECK  only {len(kinds)} kinds of logo ({', '.join(sorted(kinds))}); the user is to choose between different kinds, at least 4")
        for what, get in (("typeface", lambda l: l.fonts[-1] if l.fonts else None), ("ink colour", lambda l: l.colors["ink"].upper())):
            vals = [get(l) for _, l in entries if get(l)]
            top = max(set(vals), key=vals.count) if vals else None
            if top and vals.count(top) > len(entries) / 2:
                print(f"CHECK  {vals.count(top)} of {len(entries)} concepts have the {what} {top}")
    name = "concepts" if not a.only else "concepts_" + a.only.replace(",", "_").replace(" ", "")
    place.work.mkdir(exist_ok=True)
    pages = [entries[i:i + 8] for i in range(0, len(entries), 8)] if len(entries) > 9 else [entries]
    for i, page in enumerate(pages):
        part = f"{name}_{i + 1}" if len(pages) > 1 else name
        board(page, 1).save(place.work / f"{part}.jpg", quality=90)
        board(page, 2).save(place.home / f"{part}.png")
        print(f"Look at {place.work / part}.jpg; the user gets {place.home / part}.png")
    if not a.only and not bad:
        (place.work / "board.txt").write_text(state(files))
    if bad:
        print(f"{bad} to FIX")
        sys.exit(1)


# ---------------------------------------------------------------- one logo in use

def one(place, key):
    files = [f for f in place.files() if number_of(f) == key]
    if len(files) != 1:
        die(f"no single concept {key}; there are {', '.join(number_of(f) for f in place.files()) or 'none'}")
    logo, problem = read(files[0])
    if problem:
        die(f"{files[0].name}: {problem}")
    return files[0], logo


def construction(c, logo, form, x, y, w, h):
    """The outline with its box, its middle, and the free space around it."""
    items = compose(logo, form, "black")
    l, t, r, b = box_of([q for q, _ in items])
    free = clear(logo, form)
    k = min(w / (r - l + 2 * free), h / (b - t + 2 * free))
    c.save()
    c.translate(x + w / 2 - (l + r) / 2 * k, y + h / 2 - (t + b) / 2 * k)
    c.scale(k, k)
    pen = lambda col, wide, dash=None: skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=wide / k, Color=skia.Color(*rgb(col)),
                                                 PathEffect=skia.DashPathEffect.Make([4 / k, 4 / k], 0) if dash else None)
    for q, _ in items:
        c.drawPath(q.p, skia.Paint(AntiAlias=True, Color=skia.Color(17, 17, 17, 26)))
        c.drawPath(q.p, pen("#111111", 1.2))
    c.drawRect(skia.Rect.MakeLTRB(l, t, r, b), pen("#2563EB", 1))
    c.drawRect(skia.Rect.MakeLTRB(l - free, t - free, r + free, b + free), pen("#2563EB", 1, True))
    c.drawLine((l + r) / 2, t - free, (l + r) / 2, b + free, pen("#F43F5E", 1, True))
    c.drawLine(l - free, (t + b) / 2, r + free, (t + b) / 2, pen("#F43F5E", 1, True))
    c.restore()


def clear(logo, form):
    """Free space: half the height of the word, or a quarter of the mark."""
    return 500 if form in ("horizontal", "stacked", "word") else 250


def proof_sheet(logo, title, scale):
    W, H = 1540, 1120
    s, c = surface(W, H, scale, "#FFFFFF")
    lead, all_forms = primary(logo), forms(logo)
    cell = lambda x, y, w, h, bg, note, on="#FFFFFF": (fill(c, x, y, w, h, bg), label(c, note, x + 16, y + 26, 12, GREY if light(bg) > 0.3 else "#C7CBD1"))
    paper, dark = stops(logo.colors["paper"])[0], stops(logo.colors["dark"])[0]
    # the logo itself
    cell(0, 0, 900, 400, paper, title)
    paint(c, compose(logo, lead, "color", True), *inset(0, 0, 900, 400, 0.17, 0.25))
    cell(900, 0, 640, 400, dark, "on dark")
    paint(c, compose(logo, lead, "dark", True), *inset(900, 0, 640, 400, 0.17, 0.27))
    # other forms
    other = next((f for f in ("stacked", "horizontal", "word", "mark") if f in all_forms and f != lead), lead)
    cell(0, 400, 385, 320, "#FFFFFF", f"{other}, black")
    paint(c, compose(logo, other, "black"), *inset(0, 400, 385, 320, 0.2, 0.22))
    cell(385, 400, 385, 320, "#000000", f"{lead}, white")
    paint(c, compose(logo, lead, "white"), *inset(385, 400, 385, 320, 0.14, 0.24))
    cell(770, 400, 385, 320, "#FFFFFF", "outline, middle, free space")
    construction(c, logo, "mark" if logo.mark else lead, *inset(770, 400, 385, 320, 0.08, 0.14))
    cell(1155, 400, 385, 320, "#FFFFFF", "64, 32, 16 px, and 16 px enlarged")
    x = 1175
    for size in (64, 32, 16):
        paint(c, compose(logo, small(logo), "color"), x, 560 - size / 2, size, size)
        x += size + 16
    tiny, tc = surface(16, 16, 1, paper)
    paint(tc, compose(logo, small(logo), "color"), 0, 0, 16, 16)
    c.drawImageRect(tiny.makeImageSnapshot(), skia.Rect.MakeXYWH(1360, 480, 160, 160))
    frame(c, 1360, 480, 160, 160)
    # in use
    y, h = 720, 400
    name = logo_name(logo)
    cell(0, y, 560, h, "#FFFFFF", "channel or blog")
    fill(c, 24, y + 44, 512, 110, dark, 12)
    paint(c, compose(logo, lead, "dark"), 60, y + 66, 440, 66)
    badge(c, logo, 24, y + 176, 112)
    c.drawCircle(80, y + 232, 56, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, Color=skia.Color(*rgb(LINE))))
    label(c, name, 156, y + 212, 26, "#111111", 700, most=370)
    fill(c, 156, y + 228, 230, 9, LINE, 4)
    fill(c, 156, y + 246, 160, 9, LINE, 4)
    fill(c, 156, y + 266, 96, 26, "#111111", 13)
    for k in range(4):
        badge(c, logo, 24 + k * 130, y + 330, 30)
        fill(c, 62 + k * 130, y + 336, 70, 7, LINE, 3)
        fill(c, 62 + k * 130, y + 349, 46, 7, LINE, 3)
    cell(560, y, 420, h, "#EEF0F3", "phone and browser")
    for k in range(4):
        bx = 596 + k * 90
        fill(c, bx, y + 60, 72, 72, ["#D5D9E0", "#C9CED7", None, "#D5D9E0"][k] or "#FFFFFF", 17) if k != 2 else badge(c, logo, bx, y + 60, 72, "app")
        label(c, name if k == 2 else "", bx + 36, y + 150, 11, "#374151", align="center", most=84)
    fill(c, 584, y + 196, 372, 170, "#FFFFFF", 10)
    fill(c, 584, y + 196, 372, 40, "#DDE1E7", 10)
    fill(c, 596, y + 204, 190, 32, "#FFFFFF", 7)
    paint(c, compose(logo, small(logo), "color"), 606, y + 212, 16, 16)
    label(c, name, 630, y + 224, 12, "#374151", most=140)
    paint(c, compose(logo, "horizontal" if "horizontal" in all_forms else lead, "color"), 604, y + 254, 170, 34, "left")
    fill(c, 604, y + 312, 330, 9, LINE, 4)
    fill(c, 604, y + 331, 250, 9, LINE, 4)
    cell(980, y, 560, h, "#D9D5CE", "card and sign")
    fill(c, 1010, y + 60, 300, 172, paper, 4)
    paint(c, compose(logo, lead, "color", True), *inset(1010, y + 60, 300, 172, 0.2, 0.28))
    fill(c, 1150, y + 196, 300, 172, dark, 4)
    paint(c, compose(logo, small(logo), "dark"), *inset(1150, y + 196, 300, 172, 0.2, 0.26))
    for x0, y0, w0, h0 in ((0, 0, 900, 400), (0, 400, 385, 320), (770, 400, 385, 320), (1155, 400, 385, 320), (0, 720, 560, 400)):
        frame(c, x0, y0, w0, h0)
    return picture(s).convert("RGB")


def logo_name(logo): return PLACE[0].field("name") or logo.name


PLACE = [None]


def proof(a):
    place = PLACE[0] = Place(a.dir).need()
    file, logo = one(place, a.number)
    for level, t in check(logo):
        print(f"{level:<6} {a.number}: {t}")
    title = f"{a.number}  {logo.name}"
    place.work.mkdir(exist_ok=True)
    proof_sheet(logo, title, 1).save(place.work / f"proof_{a.number}.jpg", quality=90)
    proof_sheet(logo, title, 2).save(place.home / f"proof_{a.number}.png")
    print(f"Look at {place.work / f'proof_{a.number}.jpg'}; the user gets {place.home / f'proof_{a.number}.png'}")


# ---------------------------------------------------------------- final files

def svg_of(items, title, pad=0.0):
    l, t, r, b = box_of([q for q, _ in items])
    body, defs, k = [], [], 1000 / max(r - l, b - t)
    items = [(q.move(-l, -t).scale(k, about=(0, 0)), c) for q, c in items]
    w, h = (r - l) * k, (b - t) * k
    for i, (q, c) in enumerate(items):
        a, z, angle = stops(c)
        paint_ = a
        if a != z:
            (x1, y1), (x2, y2) = gradient_line(q.bounds, angle)
            defs.append(f'<linearGradient id="g{i}" gradientUnits="userSpaceOnUse" x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}">'
                        f'<stop stop-color="{a}"/><stop offset="1" stop-color="{z}"/></linearGradient>')
            paint_ = f"url(#g{i})"
        rule = ' fill-rule="evenodd"' if q.fill_rule == "evenodd" else ""
        body.append(f'<path fill="{paint_}"{rule} d="{q.svg()}"/>')
    d = f"<defs>{''.join(defs)}</defs>" if defs else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h:.2f}" role="img"><title>{escape(title)}</title>{d}' + "".join(body) + "</svg>\n")


def png_of(items, side):
    l, t, r, b = box_of([q for q, _ in items])
    k = side / max(r - l, b - t)
    s, c = surface(max(1, round((r - l) * k)), max(1, round((b - t) * k)))
    c.clear(skia.ColorTRANSPARENT)
    paint(c, items, 0, 0, s.width(), s.height())
    return picture(s)


def pdf_of(items, file):
    l, t, r, b = box_of([q for q, _ in items])
    k = 600 / max(r - l, b - t)
    stream = skia.FILEWStream(str(file))
    with skia.PDF.MakeDocument(stream) as doc:
        with doc.page((r - l) * k, (b - t) * k) as c:
            paint(c, items, 0, 0, (r - l) * k, (b - t) * k)
    stream.flush()


def cmyk(h):
    r, g, b = [v / 255 for v in rgb(h)]
    k = 1 - max(r, g, b)
    return "0 0 0 100" if k == 1 else " ".join(str(round(100 * (1 - v - k) / (1 - k))) for v in (r, g, b)) + f" {round(100 * k)}"


def export(a):
    place = PLACE[0] = Place(a.dir).need()
    file, logo = one(place, a.number)
    if place.field("final") != a.number:
        die(f"brief.md says `final: {place.field('final') or 'none'}`. Show the user proof_{a.number}.png, and after their yes write `final: {a.number}`")
    problems = [t for level, t in check(logo) if level == "FIX"]
    if problems:
        die("; ".join(problems))
    name = logo_name(logo)
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "logo"
    stamp = hashlib.sha256(file.read_bytes() + name.encode()).hexdigest()[:16]
    final, out = place.home / "final", place.work / "final_new"      # moved into place only when all is written
    if out.exists():
        shutil.rmtree(out)
    for d in ("svg", "png", "pdf", "social", "source"):
        (out / d).mkdir(parents=True, exist_ok=True)
    wanted = [(f, False) for f in forms(logo)] + [(f, True) for f in ("horizontal", "stacked", "word") if logo.tag and f in forms(logo) and (f != "word" or not logo.mark)]
    for form, tag in wanted:
        for theme in ("color", "dark", "black", "white"):
            items, stem = compose(logo, form, theme, tag), f"{slug}_{form}{'_tagline' if tag else ''}_{ {'dark': 'on-dark'}.get(theme, theme)}"
            (out / "svg" / f"{stem}.svg").write_text(svg_of(items, name), encoding="utf-8")
            png_of(items, 2400).save(out / "png" / f"{stem}.png", optimize=False)
            if theme in ("color", "black"):
                pdf_of(items, out / "pdf" / f"{stem}.pdf")
    for stem, size, shape in ((f"{slug}_profile_800", 800, "full"), (f"{slug}_app-icon_1024", 1024, "full")):
        s, c = surface(size, size)
        badge(c, logo, 0, 0, size, shape)
        picture(s).convert("RGB").save(out / "social" / f"{stem}.png")
    ico = []
    for size in (16, 32, 48, 180):
        s, c = surface(size, size)
        c.clear(skia.ColorTRANSPARENT)
        paint(c, compose(logo, small(logo), "color"), size * .04, size * .04, size * .92, size * .92)
        ico.append(picture(s))
    ico[2].save(out / "social" / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)], append_images=ico[:2])
    s, c = surface(180, 180)
    badge(c, logo, 0, 0, 180, "full")
    picture(s).convert("RGB").save(out / "social" / "apple-touch-icon.png")
    proof_sheet(logo, name, 2).save(out / "overview.png")
    (out / "source" / file.name).write_bytes(file.read_bytes())
    (out / "source" / "stamp.txt").write_text(stamp + "\n")
    (out / "brand.md").write_text(brand(logo, name, slug), encoding="utf-8")
    if final.exists():
        old = final / "source" / "stamp.txt"
        if not old.is_file() or old.read_text().strip() != stamp:
            n = next(i for i in range(1, 1000) if not (place.home / f"final_old_{i}").exists())
            final.rename(place.home / f"final_old_{n}")
            print(f"The earlier files are kept in final_old_{n}/")
    shutil.copytree(out, final, dirs_exist_ok=True)
    shutil.rmtree(out)
    print(f"{sum(1 for f in final.rglob('*') if f.is_file())} files in {final}")
    clean(place)


def clean(place):
    """After the final files: remove the boards and proofs this script drew. Brief, sources and concept files stay for later changes."""
    drawn = [f for f in place.home.glob("*.png") if re.fullmatch(r"concepts(_[\da-z_]+)?|proof_\d\d[a-z]?", f.stem)]
    for f in drawn:
        f.unlink()
    shutil.rmtree(place.work, ignore_errors=True)
    print(f"Removed _work/ and {len(drawn)} boards and proofs; `make` and `proof` draw them again")


def brand(logo, name, slug):
    c = logo.colors
    used = {k for _, k in logo.mark + logo.word + logo.icon + logo.tag}
    rows = []
    for role, note in (("ink", "main colour"), ("accent", "accent"), ("accent2", "second accent"), ("paper", "ground"), ("dark", "dark ground"),
                       ("light", "main colour on dark"), ("accent_dark", "accent on dark"), ("accent2_dark", "second accent on dark")):
        if role in c and (role in used or role in ("paper", "dark", "light") or role.replace("_dark", "") in used):
            for h in dict.fromkeys(stops(c[role])[:2]):
                rows.append(f"| {note} | `{h.upper()}` | {' '.join(map(str, rgb(h)))} | {cmyk(h)} |")
    plain = {k for _, k in logo.mark + logo.word + logo.icon + logo.tag}
    dark = {k for name in ("mark", "icon") for _, k in logo.dark.get(name, [])}
    for h in sorted(k for k in plain | dark if k.startswith("#")):
        for one_ in dict.fromkeys(stops(h)[:2]):
            rows.append(f"| {'in the drawing' if h in plain else 'in the drawing on dark'} | `{one_.upper()}` | {' '.join(map(str, rgb(one_)))} | {cmyk(one_)} |")
    fonts = []
    for f in logo.fonts:
        e = next((x for x in kit.FONTS["fonts"] if x["name"] == f), None)
        fonts.append(f"- {f}: " + (("Apache 2.0" if e["files"][0]["path"].startswith("apache") else "SIL Open Font License 1.1") + f", free also for commerce, https://fonts.google.com/specimen/{f.replace(' ', '+')}" if e
                                   else "your own file; check that its licence allows a logo"))
    lead = primary(logo)
    least = f"- Smallest width of the whole logo: {max(60, logo.min_width)} px on a screen. Below that use the {small(logo)}.\n" if hasattr(logo, "min_width") else ""
    return f"""# {name}: how to use the logo

{logo.idea}

## Which file

| For | File |
|---|---|
| Website, print, anything that can take it | `svg/{slug}_{lead}_color.svg`, on dark ground `svg/{slug}_{lead}_on-dark.svg` |
| Where only pictures are accepted | the same names in `png/` (transparent) |
| A printer | `pdf/` |
| Profile picture of a channel, blog or shop | `social/{slug}_profile_800.png` |
| App icon, browser tab | `social/{slug}_app-icon_1024.png`, `social/favicon.ico`, `social/apple-touch-icon.png` |
| Stamp, engraving, fax, one-colour print | the names with `black` or `white` |

## Colours

| Use | Hex | RGB | CMYK (calculated; have the printer check it) |
|---|---|---|---|
{chr(10).join(rows)}

## Type

{chr(10).join(fonts) or '- drawn by hand, no typeface'}

The letters in the files are shapes, so no font has to be installed.

## Rules

- Free space around it: half the height of the word; around the mark alone a quarter of its height.
{least}- The {small(logo)} holds from {logo.holds} px.
- Do not stretch, turn, outline, recolour or shade it, and do not put it on a busy picture.

## Before you use it in business

Nobody has checked this logo against registered trade marks. Search for the name and for similar pictures (a reverse image search, and the trade mark register of your country), and ask a lawyer before you register it.
"""


# ---------------------------------------------------------------- what the user gave

def open_any(file, side=1600):
    """A picture or SVG as RGBA."""
    file = Path(file)
    if not file.is_file():
        die(f"file not found: {file}")
    if file.suffix.lower() == ".svg":
        dom = skia.SVGDOM.MakeFromStream(skia.MemoryStream(file.read_bytes(), True))
        if not dom:
            die(f"{file.name} cannot be read as SVG; export it as PNG")
        size = dom.containerSize()
        w, h = size.width(), size.height()
        if not w or not h or w < 2:
            m = re.search(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)', file.read_text(encoding="utf-8", errors="replace"))
            w, h = (float(m[1]), float(m[2])) if m else (1000, 1000)
        k = side / max(w, h)
        s = skia.Surface(max(1, round(w * k)), max(1, round(h * k)))
        c = s.getCanvas()
        c.clear(skia.ColorTRANSPARENT)
        dom.setContainerSize(skia.Size(w * k, h * k))
        dom.render(c)
        im = picture(s)
        if not im.getchannel("A").getextrema()[1]:
            die(f"{file.name} draws nothing here; export it as PNG")
        return im
    try:
        return ImageOps.exif_transpose(Image.open(file)).convert("RGBA")
    except OSError:
        die(f"{file.name} is not a picture this script can read; export it as PNG, JPG or SVG")


def ink_of(im):
    """(mask of what is drawn, colour behind it or None if transparent)."""
    a = np.asarray(im).astype(int)
    if (a[..., 3] < 20).mean() > 0.03:
        drawn = a[..., 3] > 127
        white = drawn & (a[..., :3].min(axis=2) > 235)
        return (drawn & ~white if white.sum() < 0.7 * drawn.sum() else drawn), None      # white inside a coloured logo is a gap
    edge = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]])[:, :3]
    bg = np.median(edge, axis=0)
    return np.abs(a[..., :3] - bg).sum(axis=2) > 90, "#%02X%02X%02X" % tuple(int(v) for v in bg)


def main_colours(im, mask, most=6):
    """[(hex, share)] of the drawn part; shades of one colour are counted together."""
    inner = ndimage.binary_erosion(mask, iterations=2)     # without the blended pixels along the edges
    flat = ndimage.generic_gradient_magnitude(np.asarray(im.convert("L")).astype(float), ndimage.sobel) < 60
    inner &= flat
    px = np.asarray(im)[..., :3][inner if inner.sum() > 0.05 * mask.sum() else mask]
    if not len(px):
        return []
    px = px[np.linspace(0, len(px) - 1, min(len(px), 40000)).astype(int)]
    keys, counts = np.unique(px // 16, axis=0, return_counts=True)
    out = []
    for i in np.argsort(-counts):
        mid = px[(px // 16 == keys[i]).all(axis=1)].mean(axis=0)
        near = next((o for o in out if np.abs(o[0] - mid).sum() < 70), None)
        if near:
            near[1] += counts[i]
        else:
            out.append([mid, counts[i]])
    out = sorted(out, key=lambda o: -o[1])
    return [("#%02X%02X%02X" % tuple(int(v) for v in m), n / len(px)) for m, n in out if n / len(px) > 0.015][:most]


def fitted(im, w, h):
    k = min(w / im.width, h / im.height)
    return im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)


def on(im, bg):
    out = Image.new("RGBA", im.size, bg)
    out.alpha_composite(im)
    return out.convert("RGB")


def audit(a):
    place = Place(a.dir)
    place.work.mkdir(parents=True, exist_ok=True)
    rows = []
    for file in a.files:
        im = open_any(file)
        if max(im.size) > 1600:
            im = fitted(im, 1600, 1600)
        mask, bg = ink_of(im)
        cols = main_colours(im, mask)
        print(f"\n{Path(file).name}: {im.width}x{im.height}" + (", transparent" if bg is None else f", on {bg}"))
        photo = len(cols) > 5 or sum(s for _, s in cols) < 0.7
        if not mask.any():
            print("  nothing stands out from the background")
            continue
        ys, xs = np.nonzero(mask)
        box = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        print("  colours: " + ", ".join(f"{h} {s:.0%}" for h, s in cols))
        if photo:
            print("  a photo, or a logo with gradients and shading: judge it by eye, the measures below say little")
        w, h = box[2] - box[0], box[3] - box[1]
        cut, m = im.crop(box), mask[box[1]:box[3], box[0]:box[2]]
        if bg is not None:                                 # the ground becomes transparent, for the view on dark
            arr = np.asarray(cut).copy()
            arr[..., 3] = np.where(m, 255, 0)
            cut = Image.fromarray(arr, "RGBA")
        line, gap = holds(m)
        behind = bg or "#FFFFFF"
        print(f"  shape {w / h:.2f}:1, lines hold from {line if line < 400 else 'over 300'} px, gaps from {gap if gap < 400 else 'over 300'} px (longer side)")
        if w / h > 2.2 or h / w > 2.2:
            print("  too long for a round profile picture: it needs a short form")
        weak = [f"{h_} {contrast(h_, behind):.1f}" for h_, s in cols if s > 0.05 and (1 if bg else 1.1) <= contrast(h_, behind) < 2.5]
        if weak:
            print(f"  weak contrast to the ground {behind}: " + ", ".join(weak))
        if min(im.size) < 300 and Path(file).suffix.lower() != ".svg":
            print("  small picture: trace gives rough edges, redraw it with the shapes of the kit")
        rows.append((Path(file).name, im, cut, m))
    if not rows:
        return
    H, sheet = 250, Image.new("RGB", (1540, 250 * len(rows)), "white")
    for i, (_, im, cut, m) in enumerate(rows):
        flat = on(cut, "white")
        shade = Image.fromarray(np.where(m, 0, 255).astype("uint8")).convert("RGB")
        blurred = ImageOps.expand(fitted(flat, 170, 160), 20, "white").filter(ImageFilter.GaussianBlur(6))
        x = 0
        for w, part, bg in ((420, on(im, "white"), "white"), (300, shade, "white"), (240, blurred, "white"), (300, on(cut, "#15181E"), "#15181E")):
            tile = Image.new("RGB", (w, H), bg)
            f = fitted(part, w - 40, H - 40)
            tile.paste(f, ((w - f.width) // 2, (H - f.height) // 2))
            sheet.paste(tile, (x, i * H))
            x += w
        x += 16
        for size in (64, 32, 16):
            f = fitted(flat, size, size)
            sheet.paste(f, (x, i * H + (H - f.height) // 2))
            x += size + 12
        f = fitted(flat, 16, 16).resize((96, max(6, round(96 * fitted(flat, 16, 16).height / fitted(flat, 16, 16).width))) if cut.width >= cut.height else (max(6, round(96 * fitted(flat, 16, 16).width / 16)), 96), Image.NEAREST)
        sheet.paste(f, (1540 - 100, i * H + (H - f.height) // 2))
    out = place.work / "audit.jpg"
    sheet.save(out, quality=90)
    print(f"\nLook at {out}: as given, one colour, squinting, on dark, 64, 32 and 16 px, and 16 px enlarged")


def trace(a):
    import vtracer
    place = Place(a.dir)
    im = open_any(a.file)
    k = max(1, 1600 / max(im.size))
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    mask, bg = ink_of(im)
    smooth = dict(mode="spline", filter_speckle=8, corner_threshold=50, length_threshold=6.0, simplify=0.8)
    if a.colors <= 1:
        soft = Image.fromarray(np.where(mask, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.5)).convert("RGBA")
        svg = vtracer.convert_pixels(soft.tobytes(), *soft.size, config=vtracer.Config(clustering="bw", **smooth))
    else:
        cols = [h for h, _ in main_colours(im, mask, a.colors)] + [bg or "#FFFFFF"]
        flat = on(im, bg or "#FFFFFF").convert("RGBA")
        svg = vtracer.convert_pixels(flat.tobytes(), *flat.size, config=vtracer.Config(palette=cols, **smooth))
    out = place.home / "source" / (Path(a.file).stem + "_trace.svg")
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists() and out.read_text(encoding="utf-8") != svg:
        out.replace(out.with_name(out.stem + "_old.svg"))
        print(f"The earlier trace is kept as {out.stem}_old.svg")
    out.write_text(svg, encoding="utf-8")
    kit.FOLDER[0] = place.concepts
    parts = kit.load(f"source/{out.name}")
    print(f'{out}: {len(parts)} shapes from back to front, for load("source/{out.name}")')
    for i, (s, c) in enumerate(parts[:12]):
        print(f"  [{i}] {c}  {s.w:.0f}x{s.h:.0f} at {s.bounds[0]:.0f},{s.bounds[1]:.0f}, {s.nodes} points")
    if len(parts) > 12:
        print(f"  and {len(parts) - 12} more; fewer --colors gives fewer shapes")
    print("A trace is a template: rebuild circles, straight lines and letters with the shapes of the kit, on top of it.")


def fonts(a):
    every = kit.FONTS["fonts"]
    chosen = every
    if a.names:
        names = [n.strip().lower() for n in a.names.split(",")]
        chosen = [f for n in names for f in every if f["name"].lower() == n]
        if len(chosen) < len(names):
            die("unknown font: " + ", ".join(n for n in names if n not in [f["name"].lower() for f in every]))
    elif a.type:
        chosen = [f for f in every if a.type.lower() in f["class"].lower()]
        if not chosen:
            die("no such class; there are " + ", ".join(dict.fromkeys(f["class"] for f in every)))
    if not a.text:
        last = None
        for f in chosen:
            if f["class"] != last:
                last = f["class"]
                print(f"\n{last}")
            print(f"  {f['name']}: {f['feel']}")
        return
    ok, cannot = [], []
    for f in chosen:
        try:
            ok.append((f["name"], kit.text(a.text, f["name"], a.weight)))
        except kit.LogoError:
            cannot.append(f["name"])
    if cannot:
        print("cannot write it: " + ", ".join(cannot))
    if not ok:
        die("no font here can write this text; the user can give a .ttf file")
    place = Place(a.dir or ".")
    place.work.mkdir(parents=True, exist_ok=True)
    for page in range(0, len(ok), 28):
        part = ok[page:page + 28]
        cols = 4 if len(part) > 6 else 2
        rows, w, h = -(-len(part) // cols), 1540 / cols, 140
        s, c = surface(1540, rows * h, 1, "#FFFFFF")
        for i, (name, shape) in enumerate(part):
            x, y = i % cols * w, i // cols * h
            paint(c, [(shape, "#111111")], x + 24, y + 34, w - 48, h - 54)
            label(c, name, x + 12, y + 20, 12)
            frame(c, x, y, w, h)
        out = place.work / (f"type_{page // 28 + 1}.jpg" if len(ok) > 28 else "type.jpg")
        picture(s).convert("RGB").save(out, quality=90)
        print(f"Look at {out}")


# ---------------------------------------------------------------- where it stands

def start(a):
    place = Place(a.dir)
    if place.brief.exists():
        die(f"{place.brief} exists already; `logo.py next --dir {a.dir}` tells where the work stands")
    for d in (place.concepts, place.home / "source"):
        d.mkdir(parents=True, exist_ok=True)
    place.brief.write_text(BRIEF.format(name=" ".join(a.name.split())), encoding="utf-8")
    print(f"{place.brief}: fill it in. Put what the user gave into {place.home / 'source'}/, as copies.")


def next_step(a):
    place = Place(a.dir).need()
    files, picked, final = place.files(), place.field("picked"), place.field("final")
    seen = place.work / "board.txt"
    fresh = seen.is_file() and seen.read_text() == state(files)
    if (place.home / "final" / "brand.md").is_file() and final not in ("", "none"):
        file = next((f for f in files if number_of(f) == final), None)
        old = (place.home / "final" / "source" / "stamp.txt").read_text().strip()
        same = file and hashlib.sha256(file.read_bytes() + (place.field("name")).encode()).hexdigest()[:16] == old
        print("Finished: the files are in final/." if same else f"The concept {final} changed after the final files were written: show proof {final} again, then export.")
    elif final not in ("", "none"):
        print(f"The user said yes to {final}: export {final}. (flows/logo.md, step 6)")
    elif picked not in ("", "none"):
        variants = [number_of(f) for f in files if len(number_of(f)) == 3 and number_of(f)[:2] in picked]
        print(f"The user picked {picked}. " + (f"Variants {', '.join(variants)} exist: make --only {picked[:2]}, proof, and wait for the user's choice." if variants
                                               else "Draw three variants of it, such as " + picked[:2] + "a, " + picked[:2] + "b, " + picked[:2] + "c.") + " (flows/logo.md, step 5)")
    elif files:
        print(f"{len(files)} concepts. " + ("The board is ready: if the user has seen it, wait for their choice and write it to `picked:`." if fresh
                                            else "Run make, look, improve, then show the user the board.") + " (flows/logo.md, step 4)")
    else:
        empty = "## Raw ideas" in place.brief.read_text(encoding="utf-8") and not re.search(r"## Raw ideas.*\n+[^#\s]", place.brief.read_text(encoding="utf-8"))
        print("The brief is not filled in yet. (flows/logo.md, step 2)" if empty else "The brief is there: draw the concepts. (flows/logo.md, step 4)")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add(name, run, *more, folder=True):
        p = sub.add_parser(name)
        p.add_argument("--dir", required=folder)
        for args, kw in more:
            p.add_argument(*args, **kw)
        p.set_defaults(run=run)

    arg = lambda *names, **kw: (names, kw)
    add("start", start, arg("--name", required=True))
    add("audit", audit, arg("files", nargs="+"))
    add("trace", trace, arg("file"), arg("--colors", type=int, default=1))
    add("fonts", fonts, arg("--text"), arg("--class", dest="type"), arg("--names"), arg("--weight", type=int, default=600), folder=False)
    add("make", make, arg("--only"))
    add("proof", proof, arg("number"))
    add("export", export, arg("number"))
    add("next", next_step)
    a = ap.parse_args()
    if a.dir:
        PLACE[0] = Place(a.dir)
    try:
        a.run(a)
    except kit.LogoError as e:
        die(str(e))


if __name__ == "__main__":
    main()
