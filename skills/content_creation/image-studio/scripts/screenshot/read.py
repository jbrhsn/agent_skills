"""Reads a screenshot on this computer: words with their places, and the control behind a word.

Nothing leaves the computer. The reader is RapidOCR (Apache-2.0) with models that come in the package.
"""
import difflib
import hashlib
import json
import os
import re
import tempfile
import unicodedata
from pathlib import Path

# The library under the reader sends usage data to its maker unless this is set before it loads.
os.environ["ORT_DISABLE_TELEMETRY"] = "1"

_engine = None
_memory = {}


class NoReader(Exception):
    """The text reader is not installed."""


def engine():
    global _engine
    if _engine is None:
        try:
            import logging
            from rapidocr import RapidOCR
        except ImportError as error:
            raise NoReader(str(error)) from None
        logging.getLogger("RapidOCR").setLevel(logging.CRITICAL)
        _engine = RapidOCR(params={"Global.use_cls": False, "Global.log_level": "critical",
                                   "Global.max_side_len": 4000})
        logging.getLogger("RapidOCR").setLevel(logging.CRITICAL)
    return _engine


def open_rgb(path):
    """The picture as plain RGB, turned the way a viewer shows it, transparent parts on white."""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(path))
    if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
        im = im.convert("RGBA")
        ground = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(ground, im)
    return im.convert("RGB")


def _run(im, zoom):
    import numpy as np
    big = im if zoom == 1 else im.resize((round(im.width * zoom), round(im.height * zoom)), 3)
    found = engine()(np.asarray(big)[:, :, ::-1], return_word_box=True, return_single_char_box=True)
    lines = []
    if found.txts is None:
        return lines
    for text, quad, chars, score in zip(found.txts, found.boxes, found.word_results, found.scores):
        xs, ys = [float(p[0]) / zoom for p in quad], [float(p[1]) / zoom for p in quad]
        x, y, right, bottom = min(xs), min(ys), max(xs), max(ys)
        places = [(float(c[2][0][0]) / zoom, float(c[2][2][0]) / zoom) for c in chars]
        visible = [i for i, c in enumerate(text) if not c.isspace()]
        if len(places) != len(visible):       # cannot happen often: share the width out evenly
            step = (right - x) / max(1, len(text))
            places = [(x + i * step, x + (i + 1) * step) for i in visible]
        spans = [None] * len(text)
        for i, place in zip(visible, places):
            spans[i] = place
        lines.append({"text": text, "box": [x, y, right - x, bottom - y],
                      "spans": spans, "score": float(score)})
    return lines


def read(path, zoom=1):
    """All text lines: text, box [x, y, w, h], and for every letter its left and right edge."""
    data = Path(path).read_bytes()
    key = hashlib.sha256(data).hexdigest()[:24] + f"-{zoom}"
    if key in _memory:
        return _memory[key]
    shelf = Path(tempfile.gettempdir()) / f"screenshot-code-studio-{os.getuid() if hasattr(os, 'getuid') else 'me'}"
    kept = shelf / f"{key}.json"
    if kept.is_file():
        try:
            _memory[key] = json.loads(kept.read_text(encoding="utf-8"))
            return _memory[key]
        except ValueError:
            pass
    im = open_rgb(path)
    if max(im.size) * zoom > 4000:
        zoom = max(1, 4000 / max(im.size))
    lines = _run(im, zoom)
    lines.sort(key=lambda l: (round(l["box"][1] / 8), l["box"][0]))
    _memory[key] = lines
    # The words are only kept on disk when they hold nothing private.
    from hide import scan_lines
    if not scan_lines(lines):
        try:
            shelf.mkdir(mode=0o700, exist_ok=True)
            kept.write_text(json.dumps(lines), encoding="utf-8")
        except OSError:
            pass
    return lines


def span_box(line, start, end, pad=0.0):
    """The box around the letters start..end of a line."""
    x, y, w, h = line["box"]
    places = [p for p in line["spans"][start:end] if p]
    if not places:
        return [x, y, w, h]
    left, right = min(p[0] for p in places), max(p[1] for p in places)
    letter = (right - left) / max(1, len(places))
    left, right = left - pad * letter, right + pad * letter
    if not line["text"][:start].strip():
        left = min(left, x)
    if not line["text"][end:].strip():
        right = max(right, x + w)
    return [left, y, right - left, h]


def plain(text):
    text = unicodedata.normalize("NFKC", text).casefold()
    return re.sub(r"[\s\u2018\u2019\u201c\u201d'\"`.,:;…]+", "", text)


def _matches(lines, words, loose=True):
    """Every place where the words stand, best kind first: whole line, inside a line, nearly."""
    want = plain(words)
    found = []
    if not want:
        return found
    for number, line in enumerate(lines):
        text = line["text"]
        keep = [i for i, c in enumerate(text) if plain(c)]
        flat = "".join(plain(text[i]) for i in keep)
        where = [i for i in keep for _ in plain(text[i])]
        if flat == want:
            found.append((0, 1.0, number, where[0], where[-1] + 1))
            continue
        at, inside = flat.find(want), False
        while at >= 0:
            a, b = where[at], where[at + len(want) - 1] + 1
            clean = (a == 0 or not (text[a - 1].isalnum() and text[a].isalnum())) and \
                    (b >= len(text) or not (text[b].isalnum() and text[b - 1].isalnum()))
            found.append((1 if clean else 2, 1.0, number, a, b))
            inside = True
            at = flat.find(want, at + len(want))
        if inside or not loose or len(want) < 4:
            continue
        # The reader can take one letter for another: compare runs of whole words.
        pieces = [(m.start(), m.end()) for m in re.finditer(r"\S+", text)]
        best = None
        for i in range(len(pieces)):
            for j in range(i, min(len(pieces), i + len(words.split()) + 2)):
                a, b = pieces[i][0], pieces[j][1]
                score = difflib.SequenceMatcher(None, want, plain(text[a:b])).ratio()
                if score >= 0.8 and (best is None or score > best[1]):
                    best = (3, score, number, a, b)
        if best:
            found.append(best)
    if not found:
        return found
    top = min(f[0] for f in found)
    found = [f for f in found if f[0] == top]
    if top == 3:
        most = max(f[1] for f in found)
        found = [f for f in found if f[1] >= most - 0.02]
    return sorted(found, key=lambda f: f[2])


def find(lines, words):
    """Places for words. 'Save#2' is the second Save, 'Revoke near production' the one beside it.

    Returns a list of {text, box, sure}. More than one entry means: the caller must choose."""
    number = None
    asked = words.strip()
    hits = _matches(lines, asked, loose=False)
    if not hits:
        m = re.fullmatch(r"(.+?)\s*#(\d+)", asked)
        if m:
            asked, number = m.group(1), int(m.group(2))
            hits = _matches(lines, asked)
    beside = None
    if not hits:
        m = re.fullmatch(r"(.+?)\s+near\s+(.+)", asked, re.I)
        if m:
            asked, beside = m.group(1), m.group(2)
            hits = _matches(lines, asked)
            anchors = _matches(lines, beside)
            if not anchors:
                return []
            a = span_box(lines[anchors[0][2]], anchors[0][3], anchors[0][4])

            def far(hit):
                b = span_box(lines[hit[2]], hit[3], hit[4])
                dy = abs((a[1] + a[3] / 2) - (b[1] + b[3] / 2))
                dx = max(0, b[0] - a[0] - a[2], a[0] - b[0] - b[2])
                return dy * 6 + dx
            hits = sorted(hits, key=far)[:1]
    if not hits and number is None and beside is None:
        hits = _matches(lines, asked)
    out = [{"text": lines[n]["text"][a:b], "box": span_box(lines[n], a, b),
            "sure": kind < 2 or (kind == 2 and len(plain(asked)) > 3), "line": lines[n]["text"], "at": (n, a, b)}
           for kind, _, n, a, b in hits]
    if number is not None:
        return out[number - 1:number]
    return out


def control(im, box):
    """The button, field or cell around a word, or None when the word stands free on the page."""
    import cv2
    import numpy as np
    W, H = im.size
    x, y, w, h = box
    reach_x, reach_y = int(max(h * 14, w * 1.5)), int(h * 5)
    left, top = max(0, int(x) - reach_x), max(0, int(y) - reach_y)
    right, bottom = min(W, int(x + w) + reach_x), min(H, int(y + h) + reach_y)
    part = np.asarray(im.crop((left, top, right, bottom)))[:, :, ::-1].copy()
    ph, pw = part.shape[:2]
    bx, by = x - left, y - top
    # The ground colour is the most common colour inside the word's own box.
    inner = part[max(0, int(by)):int(by + h) + 1, max(0, int(bx)):int(bx + w) + 1].reshape(-1, 3)
    if not len(inner):
        return None
    colours, counts = np.unique(inner // 4, axis=0, return_counts=True)
    ground = colours[counts.argmax()] * 4 + 2
    near = (np.abs(part.astype(int) - ground).max(axis=2) <= 9).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(near, connectivity=4)
    own = labels[max(0, int(by)):int(by + h) + 1, max(0, int(bx)):int(bx + w) + 1]
    own = own[own > 0]
    if not len(own):
        return None
    label = np.bincount(own).argmax()
    cx, cy, cw, ch, area = stats[label]
    touches = (cx <= 0 and left > 0) or (cy <= 0 and top > 0) or \
              (cx + cw >= pw and right < W) or (cy + ch >= ph and bottom < H)
    holds = cx <= bx + h * .35 and cx + cw >= bx + w - h * .35 and cy <= by + h * .35 and cy + ch >= by + h * .65
    if touches or not holds or ch > h * 4.2 or cw * ch > W * H * .2 or area < cw * ch * .45:
        return None
    if cw >= W * .97:
        return None
    return [float(left + cx - 1), float(top + cy - 1), float(cw + 2), float(ch + 2)]


def card(im, boxes, crop):
    """[x, y, w, h] of the card, tile or panel that holds all these words, when it is not much bigger than them."""
    import cv2
    import numpy as np
    x, y, w, h = boxes[0]
    pic = np.asarray(im)
    inner = pic[max(0, int(y)):int(y + h) + 1, max(0, int(x)):int(x + w) + 1].reshape(-1, 3)
    if not len(inner):
        return None
    colours, counts = np.unique(inner // 4, axis=0, return_counts=True)
    ground = colours[counts.argmax()] * 4 + 2
    near = (np.abs(pic.astype(int) - ground).max(axis=2) <= 4).astype(np.uint8)
    _, labels, stats, _ = cv2.connectedComponentsWithStats(near, connectivity=4)
    own = labels[max(0, int(y)):int(y + h) + 1, max(0, int(x)):int(x + w) + 1]
    own = own[own > 0]
    if not len(own):
        return None
    cx, cy, cw, ch, area = (int(v) for v in stats[np.bincount(own).argmax()])
    if cx <= 0 or cy <= 0 or cx + cw >= im.width or cy + ch >= im.height or area < cw * ch * .5 or ch < h * 3:
        return None
    if any(b[0] < cx or b[1] < cy or b[0] + b[2] > cx + cw or b[1] + b[3] > cy + ch for b in boxes):
        return None
    if cw * ch > crop[2] * crop[3] * 4.5 or cw * ch > im.width * im.height * .35:
        return None
    m = max(4, min(12, h * .4))
    return [max(0, cx - m), max(0, cy - m), min(im.width, cx + cw + m) - max(0, cx - m), min(im.height, cy + ch + m) - max(0, cy - m)]


def tight(im, box):
    """The box drawn in to the letters themselves: the reader's own boxes have loose edges."""
    import numpy as np
    x, y, w, h = box
    x0, y0 = max(0, int(x)), max(0, int(y))
    part = np.asarray(im.crop((x0, y0, min(im.width, int(x + w) + 1), min(im.height, int(y + h) + 1)))).astype(int)
    if part.size == 0:
        return box
    colours, counts = np.unique(part.reshape(-1, 3) // 8, axis=0, return_counts=True)
    ink = np.abs(part - (colours[counts.argmax()] * 8 + 4)).max(axis=2) > 45
    # A line or edge that runs along the whole side is not a letter.
    ink[:, ink.mean(axis=0) > .9] = False
    ink[ink.mean(axis=1) > .9, :] = False
    # The box can reach into the line above or below: keep the band of rows with the most ink.
    bands, start, gap = [], None, 0
    for i, full in enumerate([*ink.any(axis=1), False, False, False]):
        if full:
            start, gap = (i if start is None else start), 0
            last = i
        elif start is not None:
            gap += 1
            if gap > max(1, h * .06):
                bands.append((ink[start:last + 1].sum(), start, last))
                start, gap = None, 0
    if len(bands) > 1:
        _, first, last = max(bands)
        ink[:first] = False
        ink[last + 1:] = False
    rows, cols = np.flatnonzero(ink.any(axis=1)), np.flatnonzero(ink.any(axis=0))
    if not len(rows) or rows[-1] - rows[0] < h * .25:
        return box
    return [float(x0 + cols[0]), float(y0 + rows[0]), float(cols[-1] - cols[0] + 1), float(rows[-1] - rows[0] + 1)]


def place(im, lines, words, exact=False):
    """Words to a place on the picture: ('ok'|'unsure'|'many'|'none', box, note, all hits)."""
    hits = find(lines, words)
    if not hits:
        close = difflib.get_close_matches(words, [l["text"] for l in lines], n=3, cutoff=0.45)
        return "none", None, "closest: " + ", ".join(f'"{c}"' for c in close) if close else "nothing similar", []
    if len(hits) > 1:
        return "many", None, f"{len(hits)} places", hits
    hit = hits[0]
    grown = None if exact else control(im, hit["box"])
    x, y, w, h = hit["box"]
    if grown:                       # a panel with more lines in it is not one control
        for line in lines:
            lx, ly, lw, lh = line["box"]
            inside = grown[0] < lx + lw / 2 < grown[0] + grown[2] and grown[1] < ly + lh / 2 < grown[1] + grown[3]
            if inside and abs(ly + lh / 2 - y - h / 2) > h * .6:
                grown = None
                break
    x, y, w, h = tight(im, hit["box"])
    box = grown or [x - h * .4, y - h * .35, w + h * .8, h * 1.7]
    box = [max(0, box[0]), max(0, box[1]), min(im.width - max(0, box[0]), box[2]), min(im.height - max(0, box[1]), box[3])]
    return ("ok" if hit["sure"] else "unsure"), box, ("control" if grown else "words"), hits
