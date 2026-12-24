"""Ready-made parts for storyboard layers: charts, chat windows, arrows, a poseable stick figure, and caption timing.

The storyboard flow checks and sketches them, the render flow animates them; both use this file, so they agree.
Each function returns SVG drawn in the layer's own pixels. Parts that arrive one by one carry data-item="1", "2", ...
"""
import html
import math
import re

KINDS = {
    "bars": "bar chart, `Name = value colour; ...`, such as `Practice = +48% ai; Test = -17% alone`",
    "trend": "line chart, `Label = value; ...` from left to right",
    "chat": "chat window, `me: words; ai: words`; `me` is on the right",
    "arrow": "arrow across its box; `dir` says where it points, `bend` how much it curves",
    "figure": "stick figure: a pose and a face, such as `point happy`",
}
COUNTED = {"bars", "trend", "chat"}  # these have items that `add` can bring in
DIRS = {"right": (0, .5, 1, .5), "left": (1, .5, 0, .5), "down": (.5, 0, .5, 1), "up": (.5, 1, .5, 0),
        "down-right": (0, 0, 1, 1), "down-left": (1, 0, 0, 1), "up-right": (0, 1, 1, 0), "up-left": (1, 1, 0, 0)}

# Angles in degrees: 0 hangs straight down, minus swings to the right. Forearms and shins are relative to the limb above.
JOINTS = ("armL", "foreL", "armR", "foreR", "legL", "shinL", "legR", "shinR", "torso", "head", "drop")
POSES = {
    "stand": (14, 4, -14, -4, 9, -4, -9, 4, 0, 0, 0),
    "walk": (28, -20, -28, -20, 26, 12, -26, 10, 3, 0, 3),
    "wave": (14, 4, -112, -52, 9, -4, -9, 4, 0, 4, 0),
    "point": (16, 6, -92, 0, 9, -4, -9, 4, 0, 2, 0),
    "think": (38, -100, -34, -156, 9, -4, -9, 4, 0, 7, 0),
    "cheer": (114, 50, -114, -50, 15, -4, -15, 4, 0, 0, 0),
    "shrug": (32, 88, -32, -88, 9, -4, -9, 4, 0, 6, 0),
    "hold": (-22, -62, -36, -48, 9, -4, -9, 4, 0, 0, 0),
    "sit": (-24, -50, -34, -44, -80, 80, -88, 88, 0, 0, 54),
    "slump": (4, -6, -4, -8, 6, -2, -6, 2, 9, 20, 2),
}
FACES = {"calm": (4, 0), "happy": (9, 0), "sad": (-8, 14), "worried": (-5, 22), "cross": (-4, -20)}  # mouth curve, brow angle


def esc(s):
    return html.escape(s, quote=True)


def number(text):
    """'+48%' -> ('+', 48.0, '%', '48'); the last one is the number as it was written."""
    m = re.fullmatch(r"([^\d]*?)(\d[\d,]*(?:\.\d+)?)(\D*)", text.strip())
    return (m[1], float(m[2].replace(",", "")), m[3], m[2]) if m else None


def items(kind, content):
    """The parts of a chart or chat, or a ValueError that says how to write them."""
    out = []
    if kind == "chat":
        for s in re.split(r";\s*(?=(?:me|ai)\s*:)", content.strip()):
            m = re.fullmatch(r"(me|ai)\s*:\s*(.+)", s.strip().rstrip(";"), re.S)
            if not m:
                raise ValueError(f"cannot read `{s.strip()}`; write a chat as `me: words; ai: words`")
            out.append({"who": m[1], "text": m[2].strip().strip('"“”')})
        return out
    for s in filter(None, (x.strip() for x in content.split(";"))):
        m = re.fullmatch(r"(.+?)\s*=\s*(\S*\d\S*)(?:\s+([a-z][\w-]*))?", s)
        n = number(m[2]) if m else None
        if not n:
            raise ValueError(f"cannot read `{s}`; write it as `Name = value` or `Name = value colour`")
        out.append({"name": m[1], "value": -n[1] if re.search(r"[-−]", n[0]) else n[1], "text": n, "color": m[3]})
    if len(out) < (2 if kind == "trend" else 1):
        raise ValueError(f"a `{kind}` needs {'two points' if kind == 'trend' else 'one bar'} or more")
    return out


def figure_words(content):
    """'point happy' -> ('point', 'happy')"""
    words = content.lower().split()
    pose, face = (words + ["stand"])[0], (words[1] if len(words) > 1 else "calm")
    if pose not in POSES or face not in FACES or len(words) > 2:
        raise ValueError(f"unknown figure `{content}`; write a pose ({', '.join(POSES)}) and, if wanted, a face ({', '.join(FACES)})")
    return pose, face


def check(kind, content, style, palette):
    """Problems with a part, in words that say how to mend them."""
    try:
        if kind == "figure":
            figure_words(content)
        elif kind == "arrow":
            if style.get("dir", "right") not in DIRS:
                raise ValueError(f"unknown dir `{style['dir']}`; use {', '.join(DIRS)}")
        else:
            for x in items(kind, content):
                if x.get("color") and x["color"] not in palette:
                    raise ValueError(f"colour `{x['color']}` is not in the palette ({', '.join(palette)})")
    except ValueError as e:
        return str(e)


def light(color):
    v = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(a, b):
    x, y = sorted((light(a), light(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def readable(palette, back):
    """Ink or ground, whichever reads better on this colour."""
    return max((palette["ink"], palette["ground"], palette.get("paper", palette["ground"])), key=lambda c: ratio(c, back))


# ---------- drawing ----------

def draw(kind, content, style, w, h, frame, palette, look="line"):
    """SVG for one part. w, h: its box in px. frame: (width, height) of the film.
    On a whiteboard, bars are outlined and hatched and messages are written, as a hand would do it."""
    side, size = min(frame), style["size"] * frame[1] / 100
    color = lambda n: palette.get(n, palette["ink"])
    line = 0.004 * side
    body = {"bars": bars, "trend": trend, "chat": chat, "arrow": arrow, "figure": figure}[kind](content, style, w, h, size, line * (1.6 if look == "whiteboard" and kind != "figure" and kind != "arrow" else 1), color, palette, look == "whiteboard")
    return f'<svg class="part-{kind}" viewBox="0 0 {w:.2f} {h:.2f}" width="100%" height="100%" overflow="visible">{body}</svg>'


def label(x, y, size, text, fill, weight=700, font="body", anchor="middle", extra=""):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size:.1f}" text-anchor="{anchor}" fill="{fill}" stroke="none" '
            f'style="font-family:var(--font-{font});font-weight:{weight}"{extra}>{text}</text>')


def counted(n):
    before, value, after, written = n
    return f'{esc(before)}<tspan class="n" data-goal="{value:g}" data-as="{written}">{written}</tspan>{esc(after)}'


def side_gap(size):
    """Distance between the strokes that fill a bar."""
    return size * .6


def bars(content, style, w, h, size, line, color, palette, marker):
    rows = items("bars", content)
    big = size * 1.6
    up, down = max([0] + [r["value"] for r in rows]), -min([0] + [r["value"] for r in rows])
    if style.get("max"):  # the same scale as another chart
        up, down = max(up, style["max"]) if up else 0, down
    head, foot = (big * 1.25 if up else size * 1.6), (size * 1.6 + (big * 1.1 if down else 0))
    unit = (h - head - foot) / ((up + down) or 1)
    zero, slot = head + up * unit, w / len(rows)
    out = [f'<line class="base" x1="0" x2="{w:.1f}" y1="{zero:.1f}" y2="{zero:.1f}" stroke="{color("ink")}" stroke-width="{line:.1f}"/>']
    for i, r in enumerate(rows):
        tall, x, c = abs(r["value"]) * unit, slot * (i + .5), color(r["color"] or style["fill"])
        wide, plus = min(slot * .62, h * .5), r["value"] >= 0
        if marker:
            left, right, end = x - wide / 2, x + wide / 2, zero - tall if plus else zero + tall
            top, low, gap = min(end, zero), max(end, zero), side_gap(size)
            stops = [top + gap * k for k in range(1, int((low - top) / gap) + 1)]
            zigzag = "".join(f"{'M' if not k else 'L'}{left + line * 2:.1f} {y:.1f}L{right - line * 2:.1f} {max(top + line, y - gap * .8):.1f}" for k, y in enumerate(stops))
            shape = (f'<g fill="none" stroke="{c}" stroke-width="{line:.1f}" stroke-linecap="round" stroke-linejoin="round"><path class="mark" d="M{left:.1f} {zero:.1f}V{end:.1f}H{right:.1f}V{zero:.1f}"/>'
                     + (f'<path class="mark" d="{zigzag}"/>' if zigzag else "") + "</g>")
            out.append(f'<g data-item="{i + 1}">{shape}<g class="late">' + label(x, (end - big * .3) if plus else (end + big * .95), big, "".join(map(esc, (r["text"][0], r["text"][3], r["text"][2]))), c, 900, "display")
                       + label(x, zero + size * 1.25 if plus else zero - size * .5, size, esc(r["name"]), color("ink")) + "</g></g>")
            continue
        out.append(f'<g data-item="{i + 1}"><rect class="bar" x="{x - wide / 2:.1f}" y="{zero - tall if plus else zero:.1f}" width="{wide:.1f}" height="{tall:.1f}" '
                   f'fill="{c}" stroke="none" data-from="{"100" if plus else "0"}"/>'
                   + label(x, (zero - tall - big * .3) if plus else (zero + tall + big * .95), big, counted(r["text"]), c, 900, "display", extra=' class="value"')
                   + label(x, zero + size * 1.25 if plus else zero - size * .5, size, esc(r["name"]), color("ink")) + "</g>")
    return "".join(out)


def trend(content, style, w, h, size, line, color, palette, marker):
    rows, c = items("trend", content), color(style["fill"])
    top = max([r["value"] for r in rows] + [style.get("max") or 0])
    low = min(0, *(r["value"] for r in rows))
    wide = lambda r: max(len(r["name"]) * .3, sum(map(len, (r["text"][0], r["text"][3], r["text"][2]))) * .38) * size
    head, foot, edge = size * 2, size * 1.8, max(wide(rows[0]), wide(rows[-1]) + size) + size * .3
    at = [(edge + (w - 2 * edge) * i / (len(rows) - 1), head + (h - head - foot) * (top - r["value"]) / ((top - low) or 1)) for i, r in enumerate(rows)]
    zero = head + (h - head - foot) * top / ((top - low) or 1)
    out = [f'<line class="base" x1="0" x2="{w:.1f}" y1="{zero:.1f}" y2="{zero:.1f}" stroke="{color("ink")}" stroke-width="{line:.1f}"/>']
    for i, ((x, y), r) in enumerate(zip(at, rows)):
        step = f'<path class="step" d="M{at[i - 1][0]:.1f} {at[i - 1][1]:.1f}L{x:.1f} {y:.1f}" fill="none" stroke="{c}" stroke-width="{line * 2:.1f}" stroke-linecap="round"/>' if i else ""
        out.append(f'<g data-item="{i + 1}">{step}<g class="spot"><circle cx="{x:.1f}" cy="{y:.1f}" r="{line * 2.4:.1f}" fill="{c}"/>'
                   + label(x + (size * 1.1 if i and at[i - 1][1] < y else 0), y - size * .8, size * 1.2, "".join(map(esc, (r["text"][0], r["text"][3], r["text"][2]))), c, 800, "display")
                   + label(x, h - size * .35, size, esc(r["name"]), color("ink")) + "</g></g>")
    return "".join(out)


def chat(content, style, w, h, size, line, color, palette, marker):
    paper, ink, mine, theirs = palette.get("paper", palette["ground"]), color("ink"), palette["ground"], color(style["fill"])
    if mine.lower() == paper.lower():
        mine = palette.get("quiet-fill", "#ECECEA")
    bar, rows = size * 1.7, []
    for i, r in enumerate(items("chat", content)):
        me = r["who"] == "me"
        if marker:
            c = ink if me else theirs
            rows.append(f'<div data-item="{i + 1}" class="msg" style="align-self:{"flex-end" if me else "flex-start"};max-width:86%;color:{c};border:{line * .8:.1f}px solid {c};'
                        f'border-radius:{size * .9:.1f}px;border-bottom-{"right" if me else "left"}-radius:{size * .1:.1f}px;padding:{size * .3:.1f}px {size * .7:.1f}px;text-wrap:balance">{esc(r["text"])}</div>')
            continue
        back = mine if me else theirs
        rows.append(f'<div data-item="{i + 1}" class="msg" style="align-self:{"flex-end" if me else "flex-start"};max-width:82%;background:{back};color:{readable(palette, back)};'
                    f'border:{line * .6:.1f}px solid {ink if me else back};border-radius:{size * .6:.1f}px;padding:{size * .45:.1f}px {size * .75:.1f}px;text-wrap:balance;transform-origin:{"100%" if me else "0%"} 100%">{esc(r["text"])}</div>')
    dots = "".join(f'<circle cx="{size * (.9 + k * .75):.1f}" cy="{bar / 2:.1f}" r="{size * .2:.1f}" fill="{c}"/>' for k, c in enumerate((theirs, ink, ink)))
    return (f'<rect x="{line / 2:.1f}" y="{line / 2:.1f}" width="{w - line:.1f}" height="{h - line:.1f}" rx="{size * .7:.1f}" fill="{paper}" stroke="{ink}" stroke-width="{line:.1f}"/>'
            f'<line x1="0" x2="{w:.1f}" y1="{bar:.1f}" y2="{bar:.1f}" stroke="{ink}" stroke-width="{line:.1f}"/>{dots}'
            f'<foreignObject x="0" y="{bar:.1f}" width="{w:.1f}" height="{h - bar:.1f}"><div xmlns="http://www.w3.org/1999/xhtml" class="msgs" style="box-sizing:border-box;height:100%;display:flex;'
            f'flex-direction:column;gap:{size * .55:.1f}px;padding:{size * .8:.1f}px;font:700 {size:.1f}px/1.2 var(--font-body)">{"".join(rows)}</div></foreignObject>')


def arrow(content, style, w, h, size, line, color, palette, marker):
    c, t = color(style.get("stroke") or "ink"), line * 1.7
    a, head = DIRS[style.get("dir", "right")], max(t * 4.5, min(w, h) * .12)
    pad = t * 2
    x1, y1, x2, y2 = (pad + (w - 2 * pad) * a[0], pad + (h - 2 * pad) * a[1], pad + (w - 2 * pad) * a[2], pad + (h - 2 * pad) * a[3])
    long, bend = math.hypot(x2 - x1, y2 - y1), style.get("bend", 0) / 100
    mx, my = (x1 + x2) / 2 + (y2 - y1) / long * bend * long, (y1 + y2) / 2 - (x2 - x1) / long * bend * long
    turn = math.atan2(y2 - my, x2 - mx)
    tips = [(x2 - head * math.cos(turn + s), y2 - head * math.sin(turn + s)) for s in (.5, -.5)]
    return (f'<g fill="none" stroke="{c}" stroke-width="{t:.1f}" stroke-linecap="round" stroke-linejoin="round"><path d="M{x1:.1f} {y1:.1f}Q{mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"/>'
            f'<path d="M{tips[0][0]:.1f} {tips[0][1]:.1f}L{x2:.1f} {y2:.1f}L{tips[1][0]:.1f} {tips[1][1]:.1f}"/></g>')


SPOTS = {"torso": (0, 0), "head": (0, -93), "armL": (0, -84), "foreL": (0, 44), "armR": (0, -84), "foreR": (0, 44),
         "legL": (0, 0), "shinL": (0, 54), "legR": (0, 0), "shinR": (0, 54)}


def joints(pose, face):
    """What each joint's `transform` is in this pose, plus the mouth and brows; the film moves from one set to the next."""
    a = dict(zip(JOINTS, POSES[pose]))
    out = {k: f"translate({x} {y}) rotate({a[k]})" for k, (x, y) in SPOTS.items()}
    curve, brow = FACES[face]
    return {**out, "hip": f"translate(120 {200 + a['drop']}) rotate(0)", "mouth": f"M-10 {10 - curve / 3:.1f}Q1 {10 + curve:.1f} 12 {10 - curve / 3:.1f}",
            "browL": f"translate(-10 -16) rotate({-brow})", "browR": f"translate(12 -16) rotate({brow})"}


def figure(content, style, w, h, size, line, color, palette, marker):
    j = joints(*figure_words(content))
    fit = min(w / 240, h / 330)
    c, t = color(style.get("stroke") or "ink"), line * 2 / fit
    g = lambda name, inner: f'<g data-joint="{name}" transform="{j[name]}">{inner}</g>'
    limb = lambda upper, lower, a, b, end="": g(upper, f'<path d="M0 0V{a}"/>' + g(lower, f'<path d="M0 0V{b}{end}"/>'))
    head = g("head", f'<circle cy="-29" r="30" fill="{palette.get(style.get("fill"), palette.get("paper", palette["ground"]))}"/><g transform="translate(0 -29)" stroke-width="{t * .8:.2f}">'
             f'<path d="M-9 -4v5M12 -4v5"/><path data-joint="mouth" d="{j["mouth"]}"/><path data-joint="browL" transform="{j["browL"]}" d="M-5 0H5"/><path data-joint="browR" transform="{j["browR"]}" d="M-5 0H5"/></g>')
    body = (limb("legL", "shinL", 54, 54, "h12") + limb("legR", "shinR", 54, 54, "h12") +
            g("torso", limb("armL", "foreL", 44, 42) + '<path d="M0 0V-93"/>' + head + limb("armR", "foreR", 44, 42)))
    x, y = (w - 240 * fit) / 2, h - 330 * fit
    flip = "translate(240 0) scale(-1 1)" if style.get("face") == "left" else ""
    return (f'<g transform="translate({x:.2f} {y:.2f}) scale({fit:.4f})"><g transform="{flip}" fill="none" stroke="{c}" stroke-width="{t:.2f}" stroke-linecap="round" stroke-linejoin="round">'
            f'{g("hip", body)}</g></g>')


# ---------- captions ----------

def captions_on(setting, size):
    """`captions: on` or `off`; left out, a vertical film has them."""
    return {"on": True, "off": False}.get((setting or "").lower(), size[1] > size[0])


def captions_box(size, style=None, top=None):
    """Where captions stand (x y width height in %), their size in % of the height, and the most letters at once.
    style "kinetic": few large words over footage. top: another height for their upper edge, in % of the frame."""
    (x, y, w, h), text, most = _kinetic_box(size) if style == "kinetic" else _captions_box(size)
    return [x, y if top is None else top, w, h], text, most


def _kinetic_box(size):
    shape = size[0] / size[1]
    if shape < .8:
        return [15, 61, 70, 13], 4.6, 18
    if shape < 1.3:
        return [12, 72, 76, 20], 7, 22
    return [15, 76, 70, 18], 8, 30


def key_words(words, wanted):
    """Which of these words are part of a word or phrase in `wanted`: {index}. For captions that lift the words that matter."""
    plain, out = lambda s: "".join(c.lower() for c in s if c.isalnum()), set()
    said = [plain(w["text"]) for w in words]
    for phrase in wanted:
        want = plain(phrase)                                   # letters only, so "Pac-Man", "Pac Man" and "Pacman" are the same
        for i in range(len(said) if want else 0):
            got, k = said[i], i + 1
            while got and len(got) < len(want) and k < len(said):
                got, k = got + said[k], k + 1
            if got == want:
                out |= set(range(i, k))
    return out


def _captions_box(size):
    shape = size[0] / size[1]
    if shape < .8:
        return [12, 64, 76, 12], 3.6, 26
    if shape < 1.3:
        return [8, 82, 84, 14], 5.2, 34
    return [15, 84, 70, 12], 4.8, 54


LEANING = set("a an the of to in on at for and or but with by from as is was are were be been it its their his her your my our that this than".split())


def caption_groups(words, stops, most):
    """Words shown together: ends at a sentence, a pause, a beat, or when the caption is full. stops: indexes of the first word of each beat."""
    size = lambda g: sum(len(words[k]["text"]) + 1 for k in g) - 1

    def split(g):  # into even parts, best after a comma, never after a word that leans on the next one
        if size(g) <= most or len(g) < 2:
            return [g]
        def cost(i):
            last = words[g[i - 1]]["text"].lower()
            return abs(size(g[:i]) - size(g) / 2) - (8 if last[-1] in ",;:" else 0) + (6 if last in LEANING else 0)
        cut = min(range(1, len(g)), key=cost)
        return split(g[:cut]) + split(g[cut:])

    out, now = [], []
    for i, w in enumerate(words):
        now.append(i)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if not nxt or i + 1 in stops or re.search(r"[.!?]['\"”]?$", w["text"]) or nxt["start"] - w["end"] > .5:
            out += split(now)
            now = []
    return out


def caption_colors(palette, wanted=None):
    """Plate, words, and the word being spoken."""
    plate, words = palette["ink"], palette["ground"]
    if light(plate) > light(words):
        plate, words = words, plate
    rest = [c for n, c in palette.items() if n not in ("ink", "ground", "paper", "quiet") and ratio(c, plate) >= 3 and ratio(c, words) >= 1.4]
    vivid = lambda c: max(int(c[i:i + 2], 16) for i in (1, 3, 5)) - min(int(c[i:i + 2], 16) for i in (1, 3, 5))
    mark = palette.get(wanted) or (max(rest, key=vivid) if rest else words)
    toward = 255 if light(plate) < .2 else 0
    while ratio(mark, plate) < 5.5 and rest:  # the same colour, lighter or darker, until it reads easily
        mark = "#" + "".join(f"{round(int(mark[i:i + 2], 16) * .9 + toward * .1):02X}" for i in (1, 3, 5))
    return plate, words, mark
