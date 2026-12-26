#!/usr/bin/env python3
"""screenshot-code-studio: clear pictures from screenshots, code, terminal output and tables.

  sc.py setup [--check] [--small]      what is installed; install into this project (ask first)
  sc.py look PICTURE                   size, words, private details, how to crop
  sc.py find PICTURE WORDS...          where words or a button are
  sc.py zoom PICTURE WORDS             a close-up file, to look at a detail yourself
  sc.py hide FILE [--also WORDS] [--box X Y W H] [--keep WORDS]     cover private details: FILE.safe.png
  sc.py new PAGE.html SOURCE [SOURCE] [--size 1080x1350]            a blank page with the source in it
  sc.py make PAGE.html [--steps]       build, check, export: PAGE.png (--steps: PAGE-1.png, PAGE-2.png ...)
  sc.py next [FOLDER]                  where things stand and what comes next
  sc.py clean PAGE.html                only after the user's yes: remove the working files
  sc.py fonts | doctor

Your files are never changed. Nothing is sent anywhere. Exit code: 0 clean, 1 faults found, 2 could not run.
"""
import argparse
import csv
import difflib
import html
import io
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ASSETS, SHARED = HERE.parents[1] / "assets" / HERE.name, HERE.parents[1] / "assets/shared"
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parent / "shared"))
import chrome  # noqa: E402
import job  # noqa: E402
import brand  # noqa: E402
from browser import Stop, crop_png, find_browser, run_browser, say  # noqa: E402

MARK = "<!-- built by screenshot-code-studio -->"
SIZES = {"portrait": (1080, 1350), "square": (1080, 1080), "story": (1080, 1920), "wide": (1920, 1080),
         "link": (1200, 630), "article": (1600, 900)}
PICTURES = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff"}
TABLES = {".csv", ".tsv", ".md"}


def tools_python():
    """The Python of this project that has the reader and the image library, or None."""
    names = ("Scripts/python.exe",) if os.name == "nt" else ("bin/python",)
    if os.environ.get("SC_VENV"):
        bases = [Path(os.environ["SC_VENV"])]
    else:
        here = Path.cwd().resolve()
        root = [Path(os.environ["SKILLS_REPO_ROOT"]).resolve()] if os.environ.get("SKILLS_REPO_ROOT") else []
        bases = [d / "assets/tools/screenshot-code-studio/venv" for d in dict.fromkeys([*root, here, *here.parents, *HERE.parents])]
    for b in bases:
        for n in names:
            if (b / n).exists():
                return b / n
    return None


def in_tools():
    """Start again inside the project's own Python when this one lacks the libraries."""
    try:
        import PIL, pygments  # noqa: F401, E401
        return
    except ImportError:
        pass
    py = tools_python()
    if py and Path(sys.executable).absolute() != py.absolute() and not os.environ.get("SC_INSIDE"):
        sys.exit(subprocess.run([str(py), *sys.argv], env={**os.environ, "SC_INSIDE": "1"}).returncode)


def reader():
    try:
        import read
        read.engine()
        return read
    except Exception as error:
        if isinstance(error, ImportError) or type(error).__name__ == "NoReader":
            raise Stop(f"the text reader does not work with {sys.executable} ({error}). Show the user what it needs with: sc.py setup --check") from None
        raise


# ---------- the page as a list of elements ----------
from html.parser import HTMLParser  # noqa: E402

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Page(HTMLParser):
    """Every element with its place in the text, so that parts can be put in without touching the rest."""

    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.text, self.items, self.stack = text, [], []
        self.starts = [0]
        for line in text.splitlines(keepends=True):
            self.starts.append(self.starts[-1] + len(line))
        self.feed(text)
        self.close()

    def spot(self):
        line, col = self.getpos()
        return self.starts[line - 1] + col

    def handle_starttag(self, tag, attrs):
        at, raw = self.spot(), self.get_starttag_text()
        item = {"tag": tag, "attrs": {k: (v or "") for k, v in attrs}, "at": at, "open": at + len(raw),
                "raw": raw, "up": self.stack[-1] if self.stack else None, "end": None}
        self.items.append(item)
        if tag not in VOID and not raw.endswith("/>"):
            self.stack.append(item)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]["tag"] == tag:
                for item in self.stack[i:]:
                    item["end"] = self.spot()
                del self.stack[i:]
                break


HOSTS = ("data-shot", "data-code", "data-terminal", "data-table")


def host_of(item):
    up = item["up"]
    while up:
        if any(h in up["attrs"] for h in HOSTS):
            return up
        up = up["up"]
    return None


def numbers(text, count=None):
    try:
        v = [float(x) for x in re.split(r"[\s,]+", text.strip())]
    except ValueError:
        return None
    return v if count is None or len(v) == count else None


def ranges(text, what, last):
    """'12-24, 30' -> [(12, 24), (30, 30)]"""
    out = []
    for part in re.split(r"\s*,\s*", text.strip()):
        m = re.fullmatch(r"(\d+)(?:\s*[-–]\s*(\d+|end))?", part)
        if not m:
            raise Stop(f'{what}: cannot read "{part}". Write lines like 12-24 or 12-24,30-34.')
        a = int(m[1])
        b = last if m[2] == "end" else int(m[2] or a)
        if a < 1 or b < a or a > last:
            raise Stop(f"{what}: {part} is not possible, the file has {last} lines.")
        out.append((a, min(b, last)))
    return out


# ---------- pictures ----------
def median(v):
    v = sorted(v)
    return v[len(v) // 2] if v else 0


def build_shot(item, src, faults, notes, ctx):
    from io import BytesIO
    from base64 import b64encode
    a = item["attrs"]
    path = ctx["local"](a["data-shot"], "data-shot")
    if not path:
        return ""
    if path.suffix.lower() not in PICTURES:
        faults.append(f"data-shot needs a picture; {path.name} is not one. Use data-code, data-terminal or data-table.")
        return ""
    import read
    try:
        im = read.open_rgb(path)
    except ImportError:
        raise Stop("Pillow is missing. Run: sc.py setup --check") from None
    lines = None
    try:
        lines = read.read(path)
    except read.NoReader:
        ctx["unread"].append(path.name)
    name = path.name
    # the part to show
    whole = False
    crop, ask, ends = [0, 0, im.width, im.height], a.get("data-crop", "").strip(), []
    if "||" in ask and lines is None:
        faults.append(f"{name}: data-crop with words needs the text reader. Write data-crop=\"x y width height\" in pixels.")
    elif "||" in ask:           # the two ends of a wide row: same rows, the middle left out
        pad = float(a.get("data-pad") or max(16, median([l["box"][3] for l in lines]) * .9))
        found = []
        for side in ask.split("||"):
            boxes = []
            for words in [w.strip() for w in side.split("|") if w.strip()]:
                state, box, note, hits = read.place(im, lines, words)
                if box is None:
                    faults.append(f'{name}: data-crop, "{words}": ' + explain(state, note, hits, words))
                else:
                    boxes.append(box)
            if boxes:
                found.append(boxes)
        if found:
            every = [b for s in found for b in s]
            y = max(0, min(b[1] for b in every) - pad)
            crop = [0, y, im.width, min(im.height, max(b[1] + b[3] for b in every) + pad) - y]
            for x0, x1 in sorted((max(0, round(min(b[0] for b in s) - pad)), min(im.width, round(max(b[0] + b[2] for b in s) + pad))) for s in found):
                if ends and x0 <= ends[-1][1] + 8:
                    ends[-1][1] = max(ends[-1][1], x1)
                else:
                    ends.append([x0, x1])
        if a.get("data-shape") or a.get("data-link"):
            faults.append(f'{name}: a crop with "||" cannot have data-shape or data-link. Leave that attribute out.')
    elif ask:
        v = numbers(ask, 4)
        if v:
            crop = v
        elif lines is None:
            faults.append(f"{name}: data-crop with words needs the text reader. Write data-crop=\"x y width height\" in pixels.")
        else:
            boxes = []
            for words in [w.strip() for w in ask.split("|") if w.strip()]:
                state, box, note, hits = read.place(im, lines, words)
                if box is None:
                    faults.append(f'{name}: data-crop, "{words}": ' + explain(state, note, hits, words))
                else:
                    boxes.append(box)
            if boxes:
                pad = float(a.get("data-pad") or max(24, median([l["box"][3] for l in lines]) * 1.4))
                x, y = min(b[0] for b in boxes) - pad, min(b[1] for b in boxes) - pad
                crop = [x, y, max(b[0] + b[2] for b in boxes) + pad - x, max(b[1] + b[3] for b in boxes) + pad - y]
                if not a.get("data-pad") and not a.get("data-pair"):
                    card = read.card(im, boxes, crop)       # never half a card and a piece of its neighbour
                    if card:
                        crop, whole = card, True
        shape = re.fullmatch(r"\s*([\d.]+)\s*[:/x]\s*([\d.]+)\s*", a.get("data-shape", ""))
        if shape and whole:
            notes.append(f"{name}: the crop shows the whole card around these words, so data-shape was not used.")
        elif shape and not ends:  # widen the crop to the wanted shape
            want = float(shape[1]) / float(shape[2])
            x, y, w, h = crop
            nw, nh = (max(w, h * want), max(h, w / want))
            crop = [x - (nw - w) / 2, y - (nh - h) / 2, min(nw, im.width), min(nh, im.height)]
            crop[0] = min(max(0, crop[0]), im.width - crop[2])
            crop[1] = min(max(0, crop[1]), im.height - crop[3])
    x0, y0 = max(0, round(crop[0])), max(0, round(crop[1]))
    x1, y1 = min(im.width, round(crop[0] + crop[2])), min(im.height, round(crop[1] + crop[3]))
    if x1 - x0 < 8 or y1 - y0 < 8:
        faults.append(f"{name}: data-crop leaves nothing. The picture is {im.width}x{im.height}.")
        x0, y0, x1, y1 = 0, 0, im.width, im.height
    spans = [tuple(e) for e in ends] or [(x0, x1)]
    x0, x1 = spans[0][0], spans[-1][1]
    slit = round(max(14, (y1 - y0) * .09)) if len(spans) > 1 else 0
    w, h = sum(q - p for p, q in spans) + slit * (len(spans) - 1), y1 - y0

    def across(x):              # x in the original to x in the shown picture; None when it was cut away
        at = 0
        for p, q in spans:
            if p <= x <= q:
                return at + x - p
            at += q - p + slit
        return None

    def shown(b):
        return any(b[0] < q and p < b[0] + b[2] for p, q in spans) and b[1] < y1 and y0 < b[1] + b[3]
    # private details in the part that is shown
    keep = ctx["keep"] + [k.strip() for k in a.get("data-keep", "").split(",") if k.strip()]
    if lines is not None:
        import hide
        for kind, b, hint in hide.private_boxes(path, keep):
            if shown(b):
                faults.append(f"{name} shows a private detail: {kind}, {hint}, at x {b[0]:.0f}, y {b[1]:.0f}. "
                              f'Run: sc.py hide {path.name}, then use {path.stem}.safe.png. If it may be public, add data-keep="...".')
        cutwords = []
        for l in lines:
            b = l["box"]
            inside = b[1] + b[3] * .5 > y0 and b[1] + b[3] * .5 < y1
            if inside and any(b[0] + b[3] * .5 < e < b[0] + b[2] - b[3] * .5 for s in spans for e in s):
                cutwords.append(l["text"])
            elif shown(b) and (b[1] + b[3] * .3 < y0 < b[1] + b[3] * .7 or b[1] + b[3] * .3 < y1 < b[1] + b[3] * .7):
                cutwords.append(l["text"])
        if cutwords:
            notes.append(f"{name}: the crop cuts through words: " + ", ".join(f'"{c[:24]}"' for c in cutwords[:4]) + ". Move the edge of data-crop a little, unless that is meant.")
        if ask and numbers(ask, 4):     # a crop in pixels that keeps the names of rows and loses what belongs to them
            rows = [l for l in lines if l["box"][0] >= x0 and l["box"][0] + l["box"][2] <= x1 and y0 < l["box"][1] + l["box"][3] / 2 < y1]
            lost = [(l, r) for l in rows for r in lines if r["box"][0] >= x1 and abs((r["box"][1] + r["box"][3] / 2) - (l["box"][1] + l["box"][3] / 2)) < l["box"][3] * .7]
            names = list(dict.fromkeys(l["text"] for l, _ in lost))
            if len(names) > 1:
                notes.append(f"{name}: the crop keeps {', '.join(chr(34) + n[:24] + chr(34) for n in names[:3])} but cuts off the right end of those rows, so they look empty. "
                             'Show only the row you talk about: data-crop="FIRST WORDS | LAST WORDS" of that row.')
        seen = [l["box"][3] * .68 for l in lines if across(l["box"][0] + l["box"][2] / 2) is not None and y0 < l["box"][1] + l["box"][3] / 2 < y1]
        item["add"]["data-letters"] = f"{median(seen):.1f}"
        ctx["source"].append("\n".join(l["text"] for l in lines))
    for mark in ctx["marks"](item):
        m, at, on = mark["attrs"], mark["attrs"].get("data-at"), mark["attrs"].get("data-on")
        if at:
            box = numbers(at, 4)
            if not box:
                faults.append(f'{name}: data-at="{at}" must be four numbers: x y width height, in pixels of the original picture.')
                continue
            note = "your numbers"
        elif lines is None:
            faults.append(f'{name}: "{on}" cannot be looked up without the text reader. Use data-at="x y width height" in pixels.')
            continue
        else:
            state, box, note, hits = read.place(im, lines, on, exact="exact" in m.get("data-mark", ""))
            if box is None:
                faults.append(f'{name}: mark on "{on}": ' + explain(state, note, hits, on))
                continue
            if state == "unsure":
                notes.append(f'{name}: "{on}" was not found exactly; the mark is on "{hits[0]["text"]}". Check that in the picture.')
        mid = across(box[0] + box[2] / 2)
        left = (mid - box[2] / 2 if mid is not None else box[0] - x0)
        mark["add"]["data-box"] = " ".join(f"{v:.5f}" for v in (left / w, (box[1] - y0) / h, box[2] / w, box[3] / h))
        mark["add"]["data-note"] = note
        cx, cy = box[0] + box[2] / 2, box[1] + box[3] / 2
        if mid is None or not y0 <= cy <= y1:
            faults.append(f'{name}: "{on or at}" is not in the part you show. Change data-crop.')
        elif on and re.search(r"#\d+$| near ", on):  # one of several alike: does the picture say which?
            row = sorted((l for l in lines if box[1] < l["box"][1] + l["box"][3] / 2 < box[1] + box[3]), key=lambda l: l["box"][0])
            if row and row[0]["box"][0] + row[0]["box"][2] < box[0] and across(row[0]["box"][0] + row[0]["box"][2] / 2) is None:
                who = row[0]["text"]
                faults.append(f'{name}: there are several like "{on}", and the picture does not show whose this is. Keep the name of its row: data-crop="{who} || {on}".')
    part = im.crop((x0, y0, x1, y1)) if len(spans) < 2 else torn(im, spans, y0, y1, slit)
    out = BytesIO()
    part.save(out, "PNG", optimize=True)
    if out.tell() > 3_000_000:
        out = BytesIO()
        part.save(out, "WEBP", quality=92, method=4)
    kind = "webp" if out.getvalue()[8:12] == b"WEBP" else "png"
    item["add"]["data-area"] = f"{x0} {y0} {w} {h}"
    alt = html.escape(a.get("data-alt") or f"Screenshot: {name}", quote=True)
    return f'<img class="sc-img" alt="{alt}" width="{w}" height="{h}" src="data:image/{kind};base64,{b64encode(out.getvalue()).decode()}">'


def torn(im, spans, y0, y1, slit):
    """The kept parts side by side, with torn edges and see-through space where something was left out."""
    from PIL import Image, ImageDraw
    h, k = y1 - y0, 3
    out = Image.new("RGBA", (sum(q - p for p, q in spans) + slit * (len(spans) - 1), h), (0, 0, 0, 0))
    mask, at, tooth = Image.new("L", (out.width * k, h * k), 0), 0, slit * .32
    draw, count = ImageDraw.Draw(mask), max(3, round(h / (slit * .9)))
    for i, (p, q) in enumerate(spans):
        first, last = i == 0, i == len(spans) - 1
        a, b = (0 if first else at - tooth), (at + q - p if last else at + q - p + tooth)
        full = im.crop((round(p - (at - a)), y0, round(q + (b - at - q + p)), y1)).convert("RGBA")
        out.paste(full, (round(a), 0))
        zig = [(j * h / count, tooth if j % 2 else -tooth) for j in range(count + 1)]
        right = [(b, 0), (b, h)] if last else [(at + q - p + z, y) for y, z in zig]
        left = [(0, h), (0, 0)] if first else [(at + z, y) for y, z in reversed(zig)]
        draw.polygon([(x * k, y * k) for x, y in right + left], fill=255)
        at += q - p + slit
    out.putalpha(mask.resize(out.size, Image.LANCZOS))
    return out


def explain(state, note, hits, words):
    if state == "many":
        spots = "; ".join(f"#{i} at x {h['box'][0]:.0f}, y {h['box'][1]:.0f} in \"{h['line'][:30]}\"" for i, h in enumerate(hits[:6], 1))
        return f'it stands there {len(hits)} times ({spots}). Write "{words}#1", or "{words} near OTHER WORDS".'
    return f"not found ({note}). Copy the words from the picture, or give data-at=\"x y width height\"."


# ---------- code, terminal ----------
def tint(code, path):
    """The code as lines of coloured pieces; eight kinds, coloured by the page."""
    from pygments import lex
    from pygments.lexers import TextLexer, get_lexer_for_filename, guess_lexer
    from pygments.token import Token as T
    from pygments.util import ClassNotFound
    try:
        lexer = get_lexer_for_filename(path.name, code, stripnl=False, ensurenl=False)
    except ClassNotFound:
        try:
            lexer = guess_lexer(code, stripnl=False, ensurenl=False) if code.startswith("#!") else TextLexer(stripnl=False, ensurenl=False)
        except ClassNotFound:
            lexer = TextLexer(stripnl=False, ensurenl=False)
    kinds = [(T.Comment, "com"), (T.String, "str"), (T.Number, "num"), (T.Keyword.Type, "type"), (T.Keyword, "key"), (T.Operator.Word, "key"),
             (T.Name.Function, "fn"), (T.Name.Class, "type"), (T.Name.Decorator, "fn"), (T.Name.Builtin, "type"), (T.Name.Tag, "key"),
             (T.Name.Attribute, "fn"), (T.Name.Exception, "type"), (T.Generic.Inserted, "str"), (T.Generic.Deleted, "key"), (T.Operator, "op"), (T.Punctuation, "op")]
    lines = [[]]
    for token, value in lex(code, lexer):
        kind = next((k for t, k in kinds if token in t), "")
        for i, piece in enumerate(value.split("\n")):
            if i:
                lines.append([])
            if piece:
                lines[-1].append((kind, piece))
    return lines


def pieces_html(pieces):
    return "".join(f'<span class="tok-{k}">{html.escape(t)}</span>' if k else html.escape(t) for k, t in pieces)


def cut_pieces(pieces, a, b):
    out, at = [], 0
    for k, t in pieces:
        s = t[max(0, a - at):max(0, b - at)]
        if s:
            out.append((k, s))
        at += len(t)
    return out


def wrap_points(text, width):
    """Where to break a long line: at a space or after a comma when there is one, never inside a word if possible."""
    cuts, start, indent = [], 0, len(text) - len(text.lstrip())
    room = width
    while len(text) - start > room:
        part = text[start:start + room]
        spots = [m.end() for m in re.finditer(r"[ ,;|&=]", part) if m.end() > room * .45]
        cut = start + (spots[-1] if spots else room)
        cuts.append(cut)
        start, room = cut, max(12, width - min(indent + 4, 12))
    return cuts, min(indent + 4, 12)


def row_html(n, pieces, wrap, numbers_on, cls="", sign=None):
    text = "".join(t for _, t in pieces)
    cuts, hang = wrap_points(text, wrap) if wrap and len(text) > wrap else ([], 0)
    ends, out, last = [*cuts, len(text)], [], 0
    for i, end in enumerate(ends):
        no = f'<span class="sc-no">{(n if i == 0 else "↪") if n else ""}</span>' if numbers_on else ""
        sg = f'<span class="sc-sign">{sign if i == 0 else " "}</span>' if sign is not None else ""
        lead = (" " * hang if numbers_on else " " * (hang - 2) + "↪ ") if i else ""
        body = pieces_html(cut_pieces(pieces, last, end))
        lead = f'<span class="sc-hang" aria-hidden="true">{lead}</span>' if lead else ""
        out.append(f'<div class="sc-ln{cls}"{f" data-n={chr(34)}{n}{chr(34)}" if n else ""}>{no}{sg}{lead}<span class="sc-tx">{body}</span></div>')
        last = end
    return "".join(out)


def gap_html(count, numbers_on):
    no = '<span class="sc-no"></span>' if numbers_on else ""
    return f'<div class="sc-ln sc-gap">{no}<span class="sc-gt">⋯ {count} line{"s" if count != 1 else ""} not shown</span></div>'


def read_text(path):
    data = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8", "cp1252"):
        try:
            return data.decode(enc).replace("\r\n", "\n").replace("\r", "\n").rstrip("\n")
        except UnicodeDecodeError:
            continue
    return data.decode("latin-1").rstrip("\n")


def guard_text(name, shown, faults, ctx, extra):
    import hide
    keep = ctx["keep"] + [k.strip() for k in extra.split(",") if k.strip()]
    for n, line in shown:
        for kind, a, b in hide.scan_text(line):
            if line[a:b] not in keep:
                p = Path(name)
                faults.append(f"{name} line {n} shows a private detail: {kind}, {hide.hint(line[a:b])}. Run: sc.py hide {name}, "
                              f'then use {p.stem}.safe{p.suffix}. If it may be public, add data-keep="...".')


def no_indent(rows):
    full = [t for t in rows if t.strip()]
    return min((len(t) - len(t.lstrip(" ")) for t in full), default=0)


def wrap_of(a, name):
    w = a.get("data-wrap", "").strip()
    if w and (not w.isdigit() or int(w) < 20):
        raise Stop(f'{name}: data-wrap="{w}" must be a number of letters, 20 or more.')
    return int(w) if w else 0


def build_code(item, src, faults, notes, ctx):
    a = item["attrs"]
    path = ctx["local"](a["data-code"], "data-code")
    if not path:
        return ""
    text = read_text(path)
    plain, name, wrap = text.split("\n"), path.name, wrap_of(a, path.name)
    tinted, show_no = tint(text.expandtabs(4), path), a.get("data-numbers", "on") != "off"
    plain = [p.expandtabs(4) for p in plain]
    if a.get("data-old"):
        return build_diff(item, path, plain, tinted, wrap, show_no, faults, notes, ctx)
    parts = ranges(a["data-lines"], name, len(plain)) if a.get("data-lines") else [(1, len(plain))]
    shown = [n for p in parts for n in range(p[0], p[1] + 1)]
    guard_text(name, [(n, plain[n - 1]) for n in shown], faults, ctx, a.get("data-keep", ""))
    cut = no_indent([plain[n - 1] for n in shown])
    out, last = [], None
    for x, y in parts:
        if last and x > last + 1:
            out.append(gap_html(x - last - 1, show_no))
        for n in range(x, y + 1):
            out.append(row_html(n, cut_pieces(tinted[n - 1], cut, 10 ** 6), wrap, show_no))
        last = y
    item["add"]["data-shown"] = "lines " + ", ".join(f"{x}-{y}" if x != y else str(x) for x, y in parts)
    if len(shown) > 24:
        notes.append(f"{name}: {len(shown)} lines are shown. Around 6 to 16 are read in a post; cut with data-lines, or make a series.")
    if not show_no and (parts[0][0] > 1 or parts[-1][1] < len(plain)):
        notes.append(f"{name}: only a part of the file is shown and the line numbers are off. Say so on the page, for example \"{name}, {item['add']['data-shown']}\".")
    ctx["source"].append(text)
    ctx.setdefault("files", {})[name.replace(".safe", "")] = plain
    return f'<div class="sc-code" style="--digits:{len(str(parts[-1][1]))}">{"".join(out)}</div>'


def changed_part(a, b):
    """The words of two lines that differ."""
    x, y = re.findall(r"\w+|\s+|[^\w\s]", a), re.findall(r"\w+|\s+|[^\w\s]", b)
    m = difflib.SequenceMatcher(None, x, y, autojunk=False)
    if m.ratio() < .4:
        return None, None
    spots = ([], [])
    for tag, i1, i2, j1, j2 in m.get_opcodes():
        if tag != "equal":
            for side, words, i, j in ((0, x, i1, i2), (1, y, j1, j2)):
                if i < j:
                    start = len("".join(words[:i]))
                    spots[side].append((start, start + len("".join(words[i:j]))))
    return spots


def with_changes(pieces, spots):
    if not spots:
        return pieces_html(pieces)
    out, at = [], 0
    for s, e in spots:
        out.append(pieces_html(cut_pieces(pieces, at, s)) + f'<b class="sc-chg">{pieces_html(cut_pieces(pieces, s, e))}</b>')
        at = e
    return "".join(out) + pieces_html(cut_pieces(pieces, at, 10 ** 6))


def build_diff(item, path, new, new_t, wrap, show_no, faults, notes, ctx):
    a = item["attrs"]
    old_path = ctx["local"](a["data-old"], "data-old")
    if not old_path:
        return ""
    old_text = read_text(old_path).expandtabs(4)
    old, old_t, keep = old_text.split("\n"), tint(old_text, path), int(a.get("data-context") or 2)
    rows = []                      # (kind, old number, new number, changed old, changed new)
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
        if tag == "equal":
            rows += [("same", i + 1, j + 1, None, None) for i, j in zip(range(i1, i2), range(j1, j2))]
            continue
        for k in range(max(i2 - i1, j2 - j1)):
            i, j = (i1 + k if i1 + k < i2 else None), (j1 + k if j1 + k < j2 else None)
            co, cn = changed_part(old[i], new[j]) if i is not None and j is not None else (None, None)
            rows.append(("change", None if i is None else i + 1, None if j is None else j + 1, co, cn))
    if all(r[0] == "same" for r in rows):
        faults.append(f"{old_path.name} and {path.name} are the same, so there is no change to show.")
    near = [any(rows[k][0] == "change" for k in range(max(0, i - keep), min(len(rows), i + keep + 1))) for i in range(len(rows))]
    if a.get("data-lines"):
        inside = {n for p in ranges(a["data-lines"], path.name, len(new)) for n in range(p[0], p[1] + 1)}
        near = [(r[2] in inside) if r[2] else near[i] for i, r in enumerate(rows)]
        lost = [r for r, n in zip(rows, near) if r[0] == "change" and not n]
        if lost:
            notes.append(f"{path.name}: {len(lost)} changed line(s) are outside data-lines and not shown. Say so on the page.")
    shown = [r for r, n in zip(rows, near) if n]
    guard_text(path.name, [(r[2], new[r[2] - 1]) for r in shown if r[2]], faults, ctx, a.get("data-keep", ""))
    guard_text(old_path.name, [(r[1], old[r[1] - 1]) for r in shown if r[1]], faults, ctx, a.get("data-keep", ""))
    cut = no_indent([new[r[2] - 1] for r in shown if r[2]] + [old[r[1] - 1] for r in shown if r[1]])
    digits = len(str(max(len(old), len(new))))

    def line(side, r):
        n, text_t, spots, kind = (r[1], old_t, r[3], "old") if side == "old" else (r[2], new_t, r[4], "new")
        if n is None:
            return '<div class="sc-ln sc-none"><span class="sc-tx"> </span></div>'
        same = r[0] == "same"
        body = with_changes(cut_pieces(text_t[n - 1], cut, 10 ** 6), None if same else [(max(0, s - cut), e - cut) for s, e in spots or [] if e > cut])
        no = f'<span class="sc-no">{n}</span>' if show_no else ""
        sign = f'<span class="sc-sign">{" " if same else "−" if side == "old" else "+"}</span>'
        return f'<div class="sc-ln{"" if same else " sc-del sc-old" if side == "old" else " sc-add"}" data-n="{n}">{no}{sign}<span class="sc-tx">{body}</span></div>'

    if wrap:
        notes.append(f"{path.name}: data-wrap has no effect on a comparison; take it out." + ("" if a.get("data-view", "one") == "one" else " When the lines are long, use data-view=\"one\"."))
    split = a.get("data-view", "one") == "split"
    item["add"]["data-shown"] = "lines " + ", ".join(str(r[2]) for r in shown if r[2])
    ctx["source"] += ["\n".join(old), "\n".join(new)]
    sides, run = {"old": [], "new": [], "one": []}, []

    def flush():
        sides["one"] += [line("old", r) for r in run if r[1]] + [line("new", r) for r in run if r[2]]
        run.clear()

    skipped = 0
    for r, n in zip(rows, near):
        if not n:
            skipped += 1
            continue
        if skipped:
            flush()
            if any(sides.values()):
                for s in sides.values():
                    s.append(gap_html(skipped, show_no))
        skipped = 0
        sides["old"].append(line("old", r))
        sides["new"].append(line("new", r))
        if r[0] == "same":
            flush()
            sides["one"].append(line("new", r))
        else:
            run.append(r)
    flush()
    if split:
        return (f'<div class="sc-code sc-split" style="--digits:{digits}"><div class="sc-side sc-old">{"".join(sides["old"])}</div>'
                f'<div class="sc-side sc-new">{"".join(sides["new"])}</div></div>')
    return f'<div class="sc-code" style="--digits:{digits}">{"".join(sides["one"])}</div>'


ANSI = {30: "black", 31: "red", 32: "green", 33: "yellow", 34: "blue", 35: "magenta", 36: "cyan", 37: "white"}


def ansi(line, state):
    out, at = [], 0
    for m in re.finditer(r"\x1b\[([\d;]*)m|\x1b\[[\d;?]*[A-Za-z]|\x1b\][^\x07]*\x07", line):
        if m.start() > at:
            out.append((" ".join(sorted(state)), line[at:m.start()]))
        at = m.end()
        if m[1] is None:
            continue
        for c in [int(v or 0) for v in m[1].split(";")]:
            if c == 0:
                state.clear()
            elif c == 1:
                state.add("bold")
            elif c == 2:
                state.add("faint")
            elif 30 <= c <= 37 or 90 <= c <= 97:
                state -= set(ANSI.values())
                state.add(ANSI[c - (60 if c >= 90 else 0)])
            elif c == 39:
                state -= set(ANSI.values())
    if at < len(line):
        out.append((" ".join(sorted(state)), line[at:]))
    return out


def build_terminal(item, src, faults, notes, ctx):
    a = item["attrs"]
    path = ctx["local"](a["data-terminal"], "data-terminal")
    if not path:
        return ""
    name, wrap, state = path.name, wrap_of(a, path.name), set()
    rows = [ansi(l.split("\r")[-1].expandtabs(8), state) for l in read_text(path).split("\n")]
    plain = ["".join(t for _, t in r) for r in rows]
    parts = ranges(a["data-lines"], name, len(rows)) if a.get("data-lines") else [(1, len(rows))]
    shown = [n for p in parts for n in range(p[0], p[1] + 1)]
    guard_text(name, [(n, plain[n - 1]) for n in shown], faults, ctx, a.get("data-keep", ""))
    show_no = a.get("data-numbers", "off") == "on"
    # Decorative rules such as ====== may be drawn shorter, so that they do not decide the size of the text.
    rule = re.compile(r"([=\-_─━*~#])\1{7,}")
    words = [len(plain[n - 1]) for n in shown if not rule.search(plain[n - 1])]
    room = min(wrap or 10 ** 6, max(words, default=80))
    short = 0
    for n in shown:
        spare = len(plain[n - 1].rstrip()) - room
        runs = [(i, m) for i, (_, t) in enumerate(rows[n - 1]) for m in rule.finditer(t)]
        if spare > 0 and runs:
            total = sum(len(m[0]) for _, m in runs)
            for i, m in reversed(runs):
                k, t = rows[n - 1][i]
                left = max(3, len(m[0]) - -(-spare * len(m[0]) // total))
                rows[n - 1][i] = (k, t[:m.start()] + m[1] * left + t[m.end():])
            short += 1
        # spaces that only push something to the right edge
        t = "".join(t for _, t in rows[n - 1])
        if len(t.rstrip()) > room and re.search(r" {12,}", t) and len(rows[n - 1]) == 1:
            over = len(t.rstrip()) - room
            rows[n - 1] = [(rows[n - 1][0][0], re.sub(r" {12,}", lambda m: " " * max(3, len(m[0]) - over), t, count=1))]
            short += 1
    if short:
        notes.append(f"{name}: {short} decorative line(s) such as ===== are drawn shorter so that the text can be larger. No word changed.")
    out, last = [], None
    for x, y in parts:
        if last and x > last + 1:
            out.append(gap_html(x - last - 1, show_no))
        for n in range(x, y + 1):
            cmd = " sc-cmd" if re.match(r"\s*(?:\([\w.-]+\)\s*)?(?:[\w.-]+@[\w.-]+[:\s][^\s$#]*\s?)?(?:[$%❯➜]|>>>|PS [^>]*>|[A-Z]:\\[^>]*>)\s?\S", plain[n - 1]) else ""
            body = [(k, t) for k, t in rows[n - 1]]
            h = row_html(n, [("", t) for _, t in body], wrap, show_no, cmd)
            if any(k for k, _ in body) and not (wrap and len(plain[n - 1]) > wrap):
                colour = "".join(f'<span class="{" ".join("ansi-" + c for c in k.split())}">{html.escape(t)}</span>' if k else html.escape(t) for k, t in body)
                h = re.sub(r'(<span class="sc-tx">).*?(</span></div>)$', lambda m: m[1] + colour + m[2], h, flags=re.S)
            out.append(h)
        last = y
    item["add"]["data-shown"] = "lines " + ", ".join(f"{x}-{y}" for x, y in parts)
    hidden = [n for n in range(1, len(rows) + 1) if n not in shown and plain[n - 1].strip()]
    if hidden and (parts[0][0] > 1 or parts[-1][1] < len(rows)) and not show_no:
        notes.append(f"{name}: output before or after the shown lines is left out. Say so on the page when it matters.")
    ctx["source"].append("\n".join(plain))
    ctx.setdefault("output", []).append((name, plain))
    return f'<div class="sc-code" style="--digits:{len(str(parts[-1][1]))}">{"".join(out)}</div>'


# ---------- tables ----------
def load_table(path):
    text = read_text(path)
    if path.suffix.lower() == ".md":
        rows = [[c.strip().strip("*`") for c in l.strip().strip("|").split("|")] for l in text.split("\n") if l.strip().startswith("|")]
        rows = [r for i, r in enumerate(rows) if not (i == 1 and all(re.fullmatch(r":?-+:?", c) for c in r))]
    else:
        try:
            dialect = csv.Sniffer().sniff(text[:4000], ",;\t|")
        except csv.Error:
            dialect = csv.excel_tab if path.suffix.lower() == ".tsv" else csv.excel
        rows = [r for r in csv.reader(io.StringIO(text), dialect) if any(c.strip() for c in r)]
    if len(rows) < 2:
        raise Stop(f"{path.name} has no table that I can read: a first row with names, then rows.")
    wide = len(rows[0])
    return [[c.strip() for c in (r + [""] * wide)[:wide]] for r in rows]


def value(text):
    t = re.sub(r"[\s,₹$€£%]", "", text)
    m = re.match(r"[-+−]?\d+(?:\.\d+)?", t)
    return float(m[0].replace("−", "-")) if m else None


def is_number(text):
    return bool(re.fullmatch(r"[-+−]?[₹$€£]?\s?[\d,]*\.?\d+\s?(?:%|[a-zA-Zµ×]{1,3})?", text.strip())) if text.strip() else None


def pick(names, asked, what, name):
    out = []
    for want in [w.strip() for w in asked.split(",") if w.strip()]:
        hit = [i for i, n in enumerate(names) if n.lower() == want.lower()] or [i for i, n in enumerate(names) if want.lower() in n.lower()]
        if len(hit) != 1:
            raise Stop(f'{name}: {what} "{want}" ' + ("fits several: " if hit else "is not there. Use: ") + ", ".join(names[i] for i in hit) + ("" if hit else ", ".join(names)))
        out.append(hit[0])
    return out


def build_table(item, src, faults, notes, ctx):
    a = item["attrs"]
    path = ctx["local"](a["data-table"], "data-table")
    if not path:
        return ""
    if path.suffix.lower() in (".xlsx", ".xls", ".ods"):
        faults.append(f"{path.name} is a spreadsheet file. Save the sheet as CSV first and use that.")
        return ""
    head, *rows = load_table(path)
    name, total = path.name, len(rows)
    cols = pick(head, a["data-cols"], "column", name) if a.get("data-cols") else list(range(len(head)))
    order = list(range(total))
    if a.get("data-sort"):
        m = re.fullmatch(r"(.+?)(?:\s+(up|down|asc|desc))?", a["data-sort"].strip(), re.I)
        c = pick(head, m[1], "column", name)[0]
        order.sort(key=lambda i: (value(rows[i][c]) is None, value(rows[i][c]) or 0, rows[i][c]), reverse=(m[2] or "down").lower() in ("down", "desc"))
    if a.get("data-rows"):
        r = a["data-rows"]
        if re.fullmatch(r"[\d\s,–-]+", r):
            order = [order[n - 1] for p in ranges(r, name, total) for n in range(p[0], p[1] + 1)]
        else:
            chosen = pick([x[0] for x in rows], r, "row", name)
            order = chosen if not a.get("data-sort") else [i for i in order if i in chosen]
    guard_text(name, [(i + 2, "  ".join(rows[i][c] for c in cols)) for i in order], faults, ctx, a.get("data-keep", ""))
    num = {c: all(is_number(r[c]) is not False for r in rows) and any(is_number(r[c]) for r in rows) for c in cols}
    bars = pick(head, a["data-bar"], "column", name) if a.get("data-bar") else []
    top = {c: max((abs(value(rows[i][c]) or 0) for i in range(total)), default=0) or 1 for c in bars}
    out = ['<table class="sc-table"><thead><tr>' + "".join(f'<th class="{"num" if num[c] else ""}">{html.escape(head[c])}</th>' for c in cols) + "</tr></thead><tbody>"]
    for i in order:
        cells = []
        for c in cols:
            v = html.escape(rows[i][c]) or "–"
            bar = f' style="--part:{abs(value(rows[i][c]) or 0) / top[c]:.4f}"' if c in bars else ""
            cells.append(f'<td class="{"num" if num[c] else ""}{" sc-barred" if bar else ""}"{bar}>{v}</td>')
        out.append(f'<tr data-n="{i + 1}">{"".join(cells)}</tr>')
    out.append("</tbody></table>")
    left, less = total - len(order), len(head) - len(cols)
    if left:
        more = a.get("data-more") or f"⋯ {left} more row{'s' if left != 1 else ''} not shown"
        out.append(f'<div class="sc-more">{html.escape(more)}</div>')
    if less:
        notes.append(f"{name}: columns not shown: {', '.join(head[c] for c in range(len(head)) if c not in cols)}.")
    item["add"]["data-shown"] = "rows " + ", ".join(rows[i][0] for i in order)
    ctx["source"].append("\n".join(" ".join(r) for r in [head, *rows]))
    ctx["numbers"] = True
    return "".join(out)


# ---------- the whole page ----------
def parse_size(text):
    text = (text or "").strip().lower()
    if text in SIZES:
        return SIZES[text]
    m = re.fullmatch(r"(\d{3,5})\s*[x×]\s*(\d{3,5})", text)
    if not m:
        raise Stop(f'cannot read the size "{text}". Use {", ".join(SIZES)}, or WIDTHxHEIGHT such as 1080x1350.')
    return int(m[1]), int(m[2])


def build(src, now=None):
    from assets import embed
    raw = src.read_text(encoding="utf-8")
    faults, notes = [], []
    if MARK in raw:
        raise Stop(f"{src.name} is a finished file. Run make on the source page instead.")
    page = Page(raw)
    root = next((i for i in page.items if i["tag"] == "html"), None)
    if not any(i["attrs"].get("id") == "canvas" for i in page.items):
        raise Stop('the page needs one element with id="canvas" around the design: <main id="canvas">...</main>')
    if not root or not root["attrs"].get("data-size"):
        raise Stop('the page has no size. Write <html lang="en" data-size="1080x1350">, or start with "sc.py new".')
    width, height = parse_size(root["attrs"]["data-size"])

    def local(ref, what):
        ref = html.unescape(ref.strip())
        if re.match(r"(https?:)?//", ref):
            faults.append(f"{what} points to the internet: {ref[:70]}. Save the file beside the page first.")
            return None
        p = Path(ref) if Path(ref).is_absolute() else src.parent / ref
        if not p.is_file():
            faults.append(f'{what}="{ref}" does not exist (looked in {p.parent}).')
            return None
        return p

    for i in page.items:
        i["add"] = {}
    marks = [i for i in page.items if "data-on" in i["attrs"] or "data-at" in i["attrs"]]
    ids = {i["attrs"]["id"]: i for i in page.items if i["attrs"].get("id")}
    owner = {}
    for m in marks:
        inside = m["attrs"].get("data-in", "").lstrip("#")
        h = ids.get(inside) if inside else host_of(m)
        label = m["attrs"].get("data-on") or m["attrs"].get("data-at")
        if h is None or not any(k in h["attrs"] for k in HOSTS):
            faults.append(f'the mark on "{label}" belongs to no picture. Put it inside the element with data-shot, data-code, data-terminal or data-table, or add data-in="#ID".')
            continue
        bad = set(re.split(r"[\s,]+", m["attrs"].get("data-mark", "box").strip())) - {"box", "arrow", "number", "spotlight", "underline", "fill", "bar", "loop", "label", "exact", "none", ""}
        if bad:
            faults.append(f'data-mark="{" ".join(bad)}" does not exist. Use: box, loop, arrow, number, underline, fill, bar, spotlight, none.')
        owner.setdefault(id(h), []).append(m)
    ctx = {"local": local, "marks": lambda h: owner.get(id(h), []), "unread": [], "source": [], "numbers": False,
           "keep": [k.strip() for k in root["attrs"].get("data-keep", "").split(",") if k.strip()]}
    edits, hosts = [], 0
    for i in page.items:
        for key, maker in (("data-shot", build_shot), ("data-code", build_code), ("data-terminal", build_terminal), ("data-table", build_table)):
            if key in i["attrs"]:
                hosts += 1
                if i["tag"] in ("table", "p", "img", "pre", "span", "code"):
                    faults.append(f'use <div {key}="..."> and not <{i["tag"]} {key}="...">.')
                    continue
                edits.append((i["open"], maker(i, src, faults, notes, ctx)))
        if i["tag"] == "pre" and "data-code" not in i["attrs"] and i["end"] and "\n" in raw[i["open"]:i["end"]].strip():
            faults.append("there is a hand-typed <pre> block. Save the code or output as a file and show it with data-code or data-terminal, so that it stays exact.")
    if not hosts:
        faults.append("the page shows no source. Add an element with data-shot, data-code, data-terminal or data-table.")
    for i in page.items:
        if i["add"]:
            edits.append((i["open"] - (2 if i["raw"].endswith("/>") else 1), "".join(f' {k}="{html.escape(v, quote=True)}"' for k, v in i["add"].items())))
    if now:
        edits.append((root["open"] - 1, f' data-now="{now}"'))
    out = raw
    for at, text in sorted(edits, key=lambda e: -e[0]):
        out = out[:at] + text + out[at:]
    own = " ".join(html.unescape(t) for t in re.findall(r">([^<]+)<", re.sub(r"(?s)<(style|script|title)\b.*?</\1>|<!--.*?-->", "", raw)))
    if re.search(r"lorem ipsum|\bTODO\b|\bTBD\b|WRITE THE", own):
        faults.append("placeholder text (lorem ipsum, TODO, WRITE THE ...) is still on the page.")
    guard_text("the page", [(1, own)], faults, {**ctx}, "") if own else None
    for i, f in enumerate(faults):
        if f.startswith("the page line 1"):
            faults[i] = f.split(". Run:")[0].replace(" line 1", "") + '. Take it out, or add data-keep="..." to <html> if it may be public.'
    source = "\n".join(ctx["source"])
    moved = moved_lines(ctx)
    if moved:
        notes.append(moved)
    if ctx["numbers"]:
        there = {n.replace(",", "").rstrip("0").rstrip(".") if "." in n else n.replace(",", "") for n in re.findall(r"\d[\d,]*(?:\.\d+)?", source)}
        mine = [n for n in dict.fromkeys(re.findall(r"\d[\d,]*(?:\.\d+)?", own)) if len(n) > 1]
        extra = [n for n in mine if (n.replace(",", "").rstrip("0").rstrip(".") if "." in n else n.replace(",", "")) not in there]
        if extra:
            notes.append("numbers in your words that do not stand in the source: " + ", ".join(extra[:10]) + ". Fine if you worked them out; check the sum.")
    if ctx["unread"]:
        notes.append("NOT CHECKED for private details, because the text reader is not installed: " + ", ".join(dict.fromkeys(ctx["unread"])) + ". Look for names, mails, numbers and keys yourself.")
    out = embed(out, src, width, height, faults, notes, own + source, MARK)
    tail = f"<script>window.scSource={json.dumps(source).replace('</', '<' + chr(92) + '/')}</script>"
    return before_end(out, f"<script>{(HERE / 'page.js').read_text(encoding='utf-8')}</script>"), tail, width, height, faults, notes


def moved_lines(ctx):
    """An error names line 27, and in the file given it is line 26: the file was changed after the run."""
    off = []
    for name, rows in ctx.get("output", []):
        for i, row in enumerate(rows[:-1]):
            m = re.search(r'File "[^"]*?([^/\\"]+)", line (\d+)', row)
            file = ctx.get("files", {}).get(m[1]) if m else None
            said = rows[i + 1].strip()
            if not file or not said:
                continue
            n = int(m[2])
            if n > len(file) or file[n - 1].strip() != said:
                now = [k for k, l in enumerate(file, 1) if l.strip() == said]
                off.append(f"line {n} of {m[1]} " + (f"is line {now[0]} in the file" if now else "does not stand in the file like this"))
    return "" if not off else ("the output does not fit the file you show: " + "; ".join(dict.fromkeys(off)) + ". The file was changed after the run. Do not show the two line numbers side by side; "
                               "tell the user, and ask for a fresh run or leave the numbers of the code off.")


def before_end(page, extra):
    i = page.lower().rfind("</body>")
    return page + extra if i < 0 else page[:i] + extra + page[i:]


def ours(path):
    return path.exists() and MARK in path.read_text(encoding="utf-8", errors="replace")[:20000]


def guard(path, allowed):
    if path.exists() and not allowed:
        raise Stop(f"{path.name} already exists and this tool did not make it. Rename your page, or move that file.")


# ---------- commands ----------
def private_note():
    say("Names, faces, addresses, balances and customer data are NOT found by the program. Look for them yourself.")


def cmd_look(a):
    read = reader()
    import hide
    p = Path(a.picture)
    if not p.is_file():
        raise Stop(f"{p} does not exist.")
    if p.suffix.lower() not in PICTURES:
        raise Stop(f"{p.name} is not a picture. Code, output and tables need no look: put them on a page with sc.py new.")
    im, lines = read.open_rgb(p), read.read(p)
    small = im.resize((1, 1), 4).getpixel((0, 0))
    say(f"{p.name}: {im.width}x{im.height}, {'dark' if sum(small) < 340 else 'light'}, {len(lines)} pieces of text")
    if lines:
        letters = median([l["box"][3] for l in lines]) * .68
        say(f"Its usual letters are about {letters:.0f} px. On a 1080 px wide canvas, show at most {1080 * letters / 24:.0f} px of its width to keep them readable.")
    found = hide.private_boxes(p, a.keep or [])
    say(f"\nPRIVATE {len(found)}" + (": hide them before anything else (sc.py hide " + p.name + ")" if found else ": nothing found by pattern"))
    for kind, b, hint in found:
        say(f"  {kind:15} {hint:24} x {b[0]:.0f}, y {b[1]:.0f}")
    private_note()
    say("\nWORDS (x, y, width, height)")
    boxes = [b for _, b, _ in found]
    for l in lines[:a.max]:
        b = l["box"]
        cx, cy = b[0] + b[2] / 2, b[1] + b[3] / 2
        secret = any(k[0] < b[0] + b[2] and b[0] < k[0] + k[2] and k[1] < cy < k[1] + k[3] for k in boxes)
        say(f"  {b[0]:5.0f} {b[1]:5.0f} {b[2]:5.0f} {b[3]:4.0f}  {'(private)' if secret else l['text']}")
    if len(lines) > a.max:
        say(f"  ... {len(lines) - a.max} more (--max {len(lines)})")
    return 0


def cmd_find(a):
    read = reader()
    p = Path(a.picture)
    im, lines, bad = read.open_rgb(p), read.read(p), 0
    for words in a.words:
        state, box, note, hits = read.place(im, lines, words)
        if box:
            say(f'{words}: {"found" if state == "ok" else "UNSURE, it reads " + repr(hits[0]["text"])}, {note}, x {box[0]:.0f}, y {box[1]:.0f}, {box[2]:.0f}x{box[3]:.0f}')
        else:
            say(f"{words}: {explain(state, note, hits, words)}")
        bad += state != "ok"
    return 1 if bad else 0


def cmd_zoom(a):
    p = Path(a.picture)
    import read
    im = read.open_rgb(p)
    words = " ".join(a.words)
    box = numbers(words, 4)
    if not box:
        state, box, note, hits = reader().place(im, read.read(p), words)
        if not box:
            raise Stop(f'"{words}": ' + explain(state, note, hits, words))
    x, y, w, h = box
    pad = max(w, h * 4) * .5
    part = im.crop((max(0, int(x - pad)), max(0, int(y - pad * .7)), min(im.width, int(x + w + pad)), min(im.height, int(y + h + pad * .7))))
    k = max(1, min(5, 1400 / part.width))
    out = job.folder(p) / f"zoom{len(list(job.folder(p).glob('zoom*.png'))) + 1}.png"
    part.resize((round(part.width * k), round(part.height * k)), 3).save(out)
    say(f"Wrote {out} ({k:.1f}x). Look at it.")
    return 0


def cmd_hide(a):
    p = Path(a.file)
    if not p.is_file():
        raise Stop(f"{p} does not exist.")
    import hide
    if ".safe" in p.suffixes:
        raise Stop(f"{p.name} is already a safe copy. Run hide on the original, with everything you want covered.")
    keep = a.keep or []
    if p.suffix.lower() not in PICTURES:
        given = p.read_text(encoding="utf-8")
        text, found = hide.hide_text(given, keep)
        for words in sorted(a.also or [], key=len, reverse=True):
            if words in given and words not in text:
                continue                    # a pattern has covered it already
            if words not in given:
                raise Stop(f'"{words}" is not in {p.name}. Nothing was written.')
            text = text.replace(words, hide.dots(len(words)))
            found.append((0, "your words", hide.hint(words)))
        out = p.with_name(p.stem + ".safe" + p.suffix)
        out.write_text(text, encoding="utf-8")
        for n, kind, hint in found:
            say(f"  covered: {kind}, {hint}" + (f", line {n}" if n else ""))
        say(f"Wrote {out}: {len(found)} private detail(s) are dots now. {p.name} is unchanged. Use the safe copy on the page.")
        return 0
    read = reader()
    im, lines = read.open_rgb(p), read.read(p)
    boxes = hide.private_boxes(p, keep)
    for words in a.also or []:
        hits = [h for zoom in (1, 2) for h in hide.word_boxes(im, read.read(p, zoom), words)]
        if not hits:
            raise Stop(f'--also "{words}": not found in the picture. Use --box X Y W H. Nothing was written.')
        boxes += hits
    boxes += [["your box", list(b), ""] for b in a.box or []]
    out = p.with_name(p.stem + ".safe.png")
    safe, done = hide.cover(im, [b for _, b in hide._join([(k, b) for k, b, _ in boxes])], a.colour)
    for turn in range(3):               # read the result again until nothing is left
        safe.save(out)
        left = hide.private_boxes(out, keep) + [h for words in a.also or [] for h in hide.word_boxes(safe, read.read(out), words)]
        if not left:
            break
        safe, more = hide.cover(safe, [[b[0] - 3, b[1] - 1, b[2] + 6, b[3] + 2] for _, b, _ in left], a.colour)
        boxes += left
    hints = {tuple(b): hint for _, b, hint in boxes}
    boxes = [[kind, b, next((h for k, h in hints.items() if abs(k[0] - b[0]) < 9 and abs(k[1] - b[1]) < 9), "")] for kind, b in hide._join([(k, b) for k, b, _ in boxes])]
    for kind, b, hint in boxes:
        say(f"  covered: {kind}, {hint} x {b[0]:.0f}, y {b[1]:.0f}")
    if left:
        say(f"ERROR: {len(left)} detail(s) can still be read. Cover them with --box X Y W H: " + "; ".join(f"{k} at {b[0]:.0f} {b[1]:.0f} {b[2]:.0f} {b[3]:.0f}" for k, b, _ in left))
        return 1
    say(f"Wrote {out}: {len(boxes)} place(s) covered with solid bars, read again and none of it can be read any more. {p.name} is unchanged.")
    say(f"Now open {out.name} and look at both ends of every bar, and for what no program knows: names in other places, faces, tabs, the address line.")
    private_note()
    say('More to cover? Run hide again on the original with --also "Name Surname" or --box X Y W H.')
    return 0


def cmd_new(a):
    dest = Path(a.page)
    if dest.suffix.lower() not in (".html", ".htm"):
        dest = dest.with_name(dest.name + ".html")
    if dest.exists():
        raise Stop(f"{dest} already exists. Choose another name; nothing was changed.")
    out = dest.with_suffix(".png")
    if out.exists():                                   # settings.html beside settings.png: make would have to write over the source
        raise Stop(f"{out} already exists, and the picture of this page would get the same name. Name the page after its point, such as {dest.stem}-marked.html.")
    w, h = parse_size(a.size)
    parts = []
    for i, s in enumerate(a.source):
        p = Path(s)
        if not p.is_file():
            raise Stop(f"{p} does not exist.")
        rel = os.path.relpath(p.resolve(), dest.resolve().parent).replace("\\", "/")
        kind = a.kind or ("shot" if p.suffix.lower() in PICTURES else "table" if p.suffix.lower() in TABLES else "terminal" if p.suffix.lower() in (".txt", ".log", ".out") else "code")
        parts.append(f'  <div class="source" id="{kind}{i + 1}" data-{kind}="{html.escape(rel, quote=True)}"></div>')
    dest.parent.mkdir(parents=True, exist_ok=True)
    import random
    layout, place, extra, order = random.choice(LAYOUTS["wide" if w > h * 1.3 else "tall"])
    if len(parts) > 1 and "[" in order:         # several sources stand below each other in their column
        parts = ['  <div class="sources">', *("  " + p for p in parts), "  </div>"]
        extra += ".sources { display:flex; flex-direction:column; gap:40px; max-height:100%; }\n"
    piece = {"T": "  <h1>WRITE THE POINT IN ONE SENTENCE</h1>", "W": '  <p class="more">ONE MORE SENTENCE, OR DELETE THIS</p>',
             "S": "\n".join(parts), "[": '  <div class="words">', "]": "  </div>"}
    if "[" in order:
        extra += ".words { display:grid; gap:32px; }\n"
    page = (ASSETS / "starter.html").read_text(encoding="utf-8")
    for k, v in (("SIZE", f"{w}x{h}"), ("PLACE", place), ("EXTRA", extra), ("BODY", "\n".join(piece[c] for c in order))):
        page = page.replace(f"__{k}__", v)
    css = brand.find(dest.parent, a.brand)
    if css:
        page = brand.link(page, css, dest.parent, say)
    dest.write_text(page, encoding="utf-8")
    say(f"Created {dest} ({w}x{h}).")
    for name, what in EXAMPLES:
        say(f"  {what:44}{ASSETS / 'examples' / name}.png")
    if css:
        say(f"The brand decides the look; draw ground, letters and mark from it.\nThen write the page and run: sc.py make {dest}")
        return 0
    say("\nA look to start from. It is drawn by chance, because the first idea is always the same one: cream paper, black Archivo, one red.")
    for what, choice in LOOKS:
        say(f"  {what:9}{random.choice(choice)}")
    say(f"  {'Layout':9}{layout} (already in the page)")
    say("Name the exact colour yourself, from the subject. Swap a part only when it fights the subject or the brand.\n")
    say("Open the example nearest to your job, .png and .html, for its level of finish. Do not copy its layout or colours.\n"
        f"Then write the page and run: sc.py make {dest}")
    return 0


EXAMPLES = [("one-button", "one place in a screenshot"), ("before-after", "a screen before and after"), ("why-it-works", "a few lines of code explained"),
            ("the-fix", "a code change"), ("read-the-error", "terminal output"), ("slow-query", "a table with one finding")]


LOOKS = [
    ("Ground", ["a strong middle colour, such as brick, teal, turmeric or cobalt", "a very dark colour with a clear hue, such as bottle green, oxblood or aubergine",
                "a cool pale tint, such as mint, ice blue or lilac grey", "pure white, with one very large coloured area", "a soft full colour, such as pink, sky or apricot",
                "two flat colours that meet at a hard edge; the source lies across it"]),
    ("Letters", ["Newsreader, large and light", "Big Shoulders, very large", "Bricolage Grotesque, heavy", "Bitter, bold", "Gloock, large",
                 "Hanken Grotesk, heavy and tight", "Archivo, wide (font-stretch:125%)"]),
]

# Name, rules of #canvas, more rules, order of the parts. No colours, no fonts, no sizes of letters: those are the look.
COLUMN = "display:flex; flex-direction:column; "
LAYOUTS = {
    "tall": [
        ("source from edge to edge in the middle", COLUMN + "justify-content:space-between; gap:48px; padding:72px 64px;", ".source { margin-inline:-64px; }\n", "TSW"),
        ("source at the top from edge to edge, title large below it", COLUMN + "gap:56px; padding:0 64px 72px;", ".source { margin-inline:-64px; }\nh1 { margin-top:auto; }\n", "STW"),
        ("title very large, source directly under it", COLUMN + "gap:56px; padding:72px 64px;", ".more { margin-top:auto; }\n", "TSW"),
        ("small text at the top, source large, title at the bottom", COLUMN + "justify-content:space-between; gap:44px; padding:60px 64px 72px;", "", "WST"),
    ],
    "wide": [
        ("words in a narrow column at the left, source large at the right", "display:grid; grid-template-columns:30% 1fr; grid-template-rows:minmax(0,1fr); gap:72px; align-items:center; padding:72px 0 72px 84px;", "", "[TW]S"),
        ("words in a narrow column at the right, source large at the left", "display:grid; grid-template-columns:1fr 30%; grid-template-rows:minmax(0,1fr); gap:72px; align-items:center; padding:72px 84px 72px 0;", "", "S[TW]"),
        ("title in one line, source below it as large as possible", COLUMN + "justify-content:space-between; gap:44px; padding:64px 84px;", "", "TSW"),
    ],
}


def cmd_make(a):
    src = Path(a.page).resolve()
    if not src.is_file():
        raise Stop(f"{a.page} does not exist. Start one with: sc.py new {a.page} SOURCE")
    mark = job.begin(src)
    page, tail, w, h, faults, notes = build(src)
    final, png = (src.with_name(src.stem + x) for x in (".final.html", ".png"))
    mine = ours(final)
    guard(final, mine)
    audit = tail + "".join(f"<script>{(HERE / f).read_text(encoding='utf-8')}</script>" for f in ("check.js", "audit.js"))
    probe = before_end(page, "<style>#canvas{margin:0!important}</style>" + audit)
    probe = job.trap(probe)
    exe = None if a.check_page else find_browser()
    if not exe:
        check = job.folder(src) / "check.html"
        final.write_text(page, encoding="utf-8")
        check.write_text(probe, encoding="utf-8")
        job.record(src, mark, None, [final])
        for x in faults:
            say("ERROR", x)
        for x in notes:
            say("NOTE", x)
        say(f"Wrote {final}\nWrote {check}")
        say("NOT CHECKED YET: nothing has been measured or seen." if a.check_page else
            "NOT CHECKED YET: no Chrome, Edge or Chromium found, so there is no PNG and nothing was measured. " + chrome.missing())
        say(f"With any browser tool: open the check page at {w}x{h} px, wait two seconds, read window.scReport "
            "(errors, notes, marks), and take the screenshot there. For a series call window.scStep(1), scStep(2) ... first.")
        return 1 if faults else 2 if not a.check_page else 0
    guard(png, mine)
    work = job.scratch(src)
    made = []
    try:
        tmp = work / "page.html"
        tmp.write_text(probe, encoding="utf-8")
        out, found = work / "out.txt", re.compile(rb"SCREPORT([A-Za-z0-9+/=]+)SCEND")
        run_browser(exe, work, [f"--window-size={w},{h + 200}", "--dump-dom"], tmp, lambda: found.search(out.read_bytes()))
        import base64
        rep = json.loads(base64.b64decode(found.search(out.read_bytes())[1]))
        faults += [x for x in job.script_faults(rep, probe) + rep["errors"] if x not in faults]
        notes += rep["notes"]
        final.write_text(page, encoding="utf-8")
        made.append(final)
        steps, scale = rep.get("steps", 1), a.scale
        jobs = [(png, None)] if not a.steps else [(src.with_name(f"{src.stem}-{i}.png"), i) for i in range(1, steps + 1)]
        if a.steps and steps < 2:
            faults.append('--steps: the page has only one step. Give elements data-step="2", data-step="3", or data-lit="3-4|7-9".')
        for target, n in jobs:
            guard(target, mine)
            view = page if not n else re.sub(r"<html\b", f'<html data-now="{n}"', page, count=1)
            tmp.write_text(before_end(view, "<style>#canvas{margin:0!important}</style>"), encoding="utf-8")
            shot = work / f"shot{n or 0}.png"
            run_browser(exe, work, [f"--window-size={max(w, 500)},{h + 200}", f"--force-device-scale-factor={scale}", f"--screenshot={shot}"], tmp,
                        lambda: shot.exists() and shot.read_bytes()[-8:-4] == b"IEND")
            target.write_bytes(crop_png(shot.read_bytes(), round(w * scale), round(h * scale)))
            made.append(target)
    finally:
        job.drop(work)
    say(f"{src.name}  {w}x{h}  {rep.get('words', 0)} words" + (f"  {rep['steps']} steps" if rep.get("steps", 1) > 1 else ""))
    for m in rep.get("marks", []):
        say("  mark: " + m)
    say(f"\nERRORS {len(faults)}: a reader would notice these. Fix them." if faults else "\nNo errors.")
    for i, x in enumerate(faults[:25], 1):
        say(f" {i}. {x}")
    if notes:
        say(f"\nNOTES {len(notes)}: your call. Keep what is deliberate.")
        for x in notes[:14]:
            say(f" - {x}")
    say("\n" + "\n".join("Wrote " + str(p) for p in made))
    say("\nNow look at every PNG. The report cannot see whether the picture makes its point, or whether a name or a face is showing.")
    job.record(src, mark, len(faults), made)
    job.after(src, "sc.py", faults, made, say)
    return 1 if faults else 0


def cmd_fonts(_):
    from assets import load_fonts
    for fam, info in load_fonts().items():
        f = info["faces"][0]
        say(f"{fam:20} weight {f['weight']:8} {'width ' + f['stretch'].replace(' ', '-') if f.get('stretch') else '':18} {info['note']}")
    say("\nUse the name in font-family; make puts the font in the file. Code uses Martian Mono at 75% width unless you style .sc-code.")
    return 0


def cmd_doctor(_):
    exe, py = find_browser(), tools_python()
    say(f"Python {platform.python_version()}: {'fine' if sys.version_info >= (3, 9) else 'too old, 3.9 or newer is needed'}")
    say(f"Browser: {exe}" if exe else "Browser: " + chrome.missing())
    say(f"Project tools: {py or 'not installed (sc.py setup --check)'}")
    try:
        reader()
        say("Text reader: works")
    except Stop as e:
        say(f"Text reader: {e}")
    return 0 if exe else 2


def cmd_next(a):
    return job.cmd_next(a.place, "sc.py", lambda src: [], say)


def cmd_clean(a):
    folders = {Path(f).resolve().parent for f in a.files}
    code = job.cmd_clean(a.files, "sc.py", lambda src: [], say, a.drop, a.as_is, a.everything)
    for d in folders:                   # close-ups made with zoom, which belong to a picture and not to a page
        for z in (d / job.WORK).glob("*") if (d / job.WORK).is_dir() else []:
            if z.is_dir() and not (z / "made.json").exists() and all(re.fullmatch(r"zoom\d+\.png", x.name) for x in z.iterdir()):
                job.drop(z)
        if (d / job.WORK).is_dir() and not [x for x in (d / job.WORK).iterdir() if x.name not in (".gitignore", ".DS_Store")]:
            job.drop(d / job.WORK)
    return code


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) > 1 and sys.argv[1] == "setup":
        import setup
        return setup.main(sys.argv[2:])
    in_tools()
    p = argparse.ArgumentParser(prog="sc.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("look")
    s.add_argument("picture")
    s.add_argument("--max", type=int, default=70)
    s.add_argument("--keep", action="append")
    s = sub.add_parser("find")
    s.add_argument("picture")
    s.add_argument("words", nargs="+")
    s = sub.add_parser("zoom")
    s.add_argument("picture")
    s.add_argument("words", nargs="+")
    s = sub.add_parser("hide")
    s.add_argument("file")
    s.add_argument("--also", action="append", help="more words to cover, such as a name")
    s.add_argument("--box", action="append", nargs=4, type=float, metavar=("X", "Y", "W", "H"))
    s.add_argument("--keep", action="append", help="a detail that may stay, such as a public support address")
    s.add_argument("--colour", "--color", help="colour of the bars, such as #333333")
    s = sub.add_parser("new")
    s.add_argument("--brand", help="folder with brand.css; without this, brand/ is found by itself; none switches it off")
    s.add_argument("page")
    s.add_argument("source", nargs="+")
    s.add_argument("--size", default="portrait", help=f"{', '.join(SIZES)}, or WIDTHxHEIGHT")
    s.add_argument("--kind", choices=["shot", "code", "terminal", "table"])
    s = sub.add_parser("make")
    s.add_argument("page")
    s.add_argument("--steps", action="store_true", help="one PNG for each step of a series")
    s.add_argument("--scale", type=float, default=2, help="PNG pixels per page pixel, default 2")
    s.add_argument("--check-page", action="store_true", help="write _work/PAGE/check.html for another browser tool; do not start Chrome")
    sub.add_parser("setup", help="what is installed; install into this project (ask first)")
    job.arguments(sub)
    sub.add_parser("fonts")
    sub.add_parser("doctor")
    a = p.parse_args()
    try:
        return {"look": cmd_look, "find": cmd_find, "zoom": cmd_zoom, "hide": cmd_hide, "new": cmd_new, "make": cmd_make,
                "fonts": cmd_fonts, "doctor": cmd_doctor, "next": cmd_next, "clean": cmd_clean}[a.cmd](a)
    except (Stop, brand.NoBrand) as e:
        say(f"STOPPED: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
