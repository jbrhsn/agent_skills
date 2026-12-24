"""Turns the storyboard's data into a HyperFrames page. Every place, time and move comes from the storyboard."""
import hashlib
import html
import json
import os
import re
import shutil
from pathlib import Path

import parts
from repo_env import die

HERE = Path(__file__).resolve().parent
CAMERA = {"main": "video_camera.mp4", "room": "video_room.mp4", "person": "video_person.webm", "empty": "video_empty.mp4"}  # from an earlier version: as long as the film, on its clock
PICTURES = 1  # part of every clip's key: raise it when runtime.js, film.css, film.py or parts.py draw something differently, and every clip is drawn again
SHAPES = r"path|line|circle|ellipse|rect|polyline|polygon"
missing = []  # (beat, what) that a picture still needs


def link(source, target):
    """The same file in a second place without copying it: footage is large. The page is only read, and removing it leaves the source alone."""
    try:
        os.link(source, target)
    except OSError:                                  # another disk, or a file system without links
        shutil.copy2(source, target)


def stamp(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else json.dumps(p, sort_keys=True, ensure_ascii=False).encode())
    return h.hexdigest()[:16]


class Film:
    """The storyboard with every time as a frame number."""

    def __init__(self, board, folder):
        data, words = board / "_work" / "storyboard.json", board / "_work" / "words.json"
        if not data.is_file():
            die(f"no {data}; build the storyboard first (storyboard flow, `storyboard.py build`)")
        d, plan = json.loads(data.read_text(encoding="utf-8")), board / "storyboard.md"
        # dates change with a copy or a Git checkout, so they are only asked where an older build left no hash
        if d["source"] != stamp(plan.read_bytes()) if "source" in d else data.stat().st_mtime < plan.stat().st_mtime - 2:
            die("storyboard.md was edited after its last build; run the storyboard flow's `build` first")
        if "fps" not in d:
            die("this storyboard was built by an older version; run the storyboard flow's `build` again")
        self.board, self.folder, self.assets, self.custom = board, folder, board / "assets", folder / "custom"
        self.title, self.fps, self.size, self.palette, self.fonts, self.music = (d[k] for k in ("title", "fps", "size", "palette", "fonts", "music"))
        self.sample, self.music_volume, self.music_level = d["sample"], d.get("musicVolume", 1), d.get("musicLevel")      # a factor on the usual level, or % of the file's own
        self.voice = None if d["voice"].strip().lower() == "none" else (board / d["voice"]).resolve()  # None: music and effects only
        self.spoken = json.loads(words.read_text(encoding="utf-8"))["words"] if self.voice else []
        self.beats = d["beats"]
        known = board / "_work" / "camera.json"
        self.footage = json.loads(known.read_text(encoding="utf-8")) if known.is_file() else {}
        self.stand_in = False  # `stills` may show single pictures of the presenter before the footage is prepared
        self.side, self.look, self.captions = min(self.size), d.get("look", "line"), []
        if d.get("captions"):
            first = lambda b: next((i for i, w in enumerate(self.spoken) if w["start"] >= b["start"] - 0.01), len(self.spoken))
            self.kinetic, self.moved = d.get("captionsStyle") == "kinetic", d.get("captionsTop") is not None
            self.captions_box = parts.captions_box(self.size, d.get("captionsStyle"), d.get("captionsTop"))
            if self.kinetic:                                  # "Pac" + "-Man": one word on screen
                whole = []
                for w in self.spoken:
                    if w.get("join") and whole:
                        whole[-1] = {**whole[-1], "text": whole[-1]["text"] + "-" + w["text"], "end": w["end"]}
                    else:
                        whole.append(w)
                self.spoken = whole
            self.captions = parts.caption_groups(self.spoken, {first(b) for b in self.beats}, self.captions_box[2])
            self.key_words = parts.key_words(self.spoken, d.get("captionsKey", [])) if self.kinetic else set()
            seen = [c for n, c in self.palette.items() if n not in ("ink", "ground", "paper", "quiet") and parts.ratio(c, self.palette["ground"]) >= 3]
            self.caption_wanted = self.palette.get(d.get("captionsColor")) or (seen or [self.palette["ink"]])[0]
            self.caption_colors = parts.caption_colors(self.palette, d.get("captionsColor"))
        for i, b in enumerate(self.beats):
            b["first"] = round(b["start"] * self.fps)
            b["last"] = round(b["end"] * self.fps)
        for a, b in zip(self.beats, self.beats[1:]):
            if abs(b["start"] - a["end"]) < 0.05:
                a["last"] = b["first"]
        for b in self.beats:
            b["still"] = min(b["last"] - 1, max(b["first"], round(b["poster"] * self.fps)))  # the edit flow makes its pictures for this frame
            b["hits"] = []  # (frame, sound)
            for e in b["events"]:
                e["frame"] = min(max(round(e["t"] * self.fps), b["first"]), b["last"] - 1)
                if e["sound"]:
                    fit = f"={e['move']['sec']:.3f}" if e["move"] else ""
                    b["hits"].append((e["frame"], re.sub(r"\bfit\b", "fit" + fit, e["sound"])))
        self.total = self.beats[-1]["last"]
        self.by_number = {b["n"]: b for b in self.beats}

    def neighbours(self, b):
        i = self.beats.index(b)
        return (self.beats[i - 1] if i else None), (self.beats[i + 1] if i + 1 < len(self.beats) else None)

    def captions_in(self, b):
        """The caption groups of a beat: [[word, frame it starts, frame it ends], ...] each; in the kinetic style a word that matters has a fourth entry."""
        out = []
        for k, g in enumerate(self.captions):
            words = [self.spoken[i] for i in g]
            if b["start"] - 0.01 <= words[0]["start"] < b["end"] - 0.01:
                after = self.spoken[self.captions[k + 1][0]]["start"] if k + 1 < len(self.captions) else 1e9
                ends = [w["start"] for w in words[1:]] + [min(after, words[-1]["end"] + 0.5, b["last"] / self.fps)]
                out.append([[w["text"], round(w["start"] * self.fps), round(e * self.fps)] + ["key"] * (i in self.key_words) for i, w, e in zip(g, words, ends)])
        return out

    def piece(self, b, content):
        """The file with this beat's picture of the presenter: {file, first, last}, or None if it is not made for the whole beat and its transition."""
        end = min(b["last"], round(self.footage.get("length", 1e9) * self.fps))
        return next((p for p in self.footage.get("pieces", []) if p["content"] == content and p["first"] <= b["first"] and p["last"] >= end and p["first"] <= b["first"] < p["last"]
                     and (self.assets / p["file"]).is_file()), None)

    def prepared(self, b, content):
        """Is this picture of the presenter made for the whole beat?"""
        if "pieces" in self.footage:
            return bool(self.piece(b, content))
        name, made = CAMERA[content], self.footage.get("made")
        if not (self.assets / name).is_file() or (made is not None and name not in made):
            return False
        stretches = self.footage.get({"room": "lined", "person": "person"}.get(content, ""))
        return stretches is None or any(s <= b["start"] + 0.1 and e >= b["end"] - 0.1 for s, e in stretches)

    def stand_ins(self, b):
        """Pictures of the presenter for this beat's still: {content: file}"""
        return {k: self.board / "_work" / "draft" / f"camera_{k}_{b['still']:06d}.png" for k in sorted({l["content"] for l in b["layers"] if l["kind"] == "camera"})}

    def own_files(self, n):
        return sorted(f for f in self.custom.glob(f"beat_{n:02d}*") if f.is_file())

    def picture_key(self, b):
        """Changes whenever something that can alter this beat's picture changes; moving the whole beat in time does not."""
        def part(x):
            layers = [{k: l.get(k) for k in ("name", "kind", "content", "box", "style", "dim", "shown", "mark")} for l in x["layers"]]
            events = [[e["frame"] - x["first"], e["layer"], e["move"]] for e in x["events"] if e["move"]]
            files = sorted({l["content"].strip("`") for l in x["layers"] if l["kind"] in ("image", "video")})
            shown = sorted({CAMERA[l["content"]] for l in x["layers"] if l["kind"] == "camera"})
            blobs = [(self.assets / f).read_bytes() if (self.assets / f).is_file() else b"none" for f in files]
            blobs += [f.read_bytes() for f in self.own_files(x["n"])]
            if shown and "pieces" in self.footage:  # a file is named after what it shows
                own = [[k, self.piece(x, k)] for k in sorted({l["content"] for l in x["layers"] if l["kind"] == "camera"})]
                blobs.append(json.dumps([[k, p and [p["file"], x["first"] - p["first"]]] for k, p in own]).encode())
            elif shown:  # large files: their stamp and the stretch that is used, not their bytes
                known = self.footage
                used = [[k, first - x["first"]] for first, last, k in known.get("parts", []) if first < x["last"] + 18 and last > x["first"]]
                blobs.append(json.dumps([[f, known.get("made", {}).get(f)] for f in shown] + (used or [x["first"]])).encode())
            words = [[w, round(t * self.fps) - x["first"]] for w, t in x["words"]] if self.own_files(x["n"]) else []
            return [stamp(*blobs) if blobs else "", layers, events, words, x["last"] - x["first"], x["back"], x.get("view"),
                    [[[w, s - x["first"], e - x["first"], *key] for w, s, e, *key in g] for g in self.captions_in(x)]]
        before, after = self.neighbours(b)
        return stamp([self.size, self.fps, self.look, self.captions and [self.caption_colors, self.caption_wanted] + ([self.captions_box[0][1]] if self.moved else []) + ["kinetic"] * bool(self.kinetic), self.palette, self.fonts, b["enter"], part(b),
                      part(before) if before and b["enter"] not in ("cut", "carry") else None,
                      after["enter"] if after and after["enter"] == "dip" else None],
                     PICTURES,
                     *[f.read_bytes() for f in sorted(self.custom.glob("style.css"))])


# ---------- fonts ----------

def font_css(film, fonts_dir, out):
    """Copy the fonts the storyboard names into the page, so nothing is fetched while rendering."""
    css, stacks = [], {}
    slanted = any("*" in l["content"] for b in film.beats for l in b["layers"] if l["kind"] == "text")
    for role in ("display", "body"):
        name = film.fonts.get(role) or film.fonts.get("display") or "Inter"
        stacks[role] = f"'{name}', sans-serif"
        if any(f"'{name}'" in c for c in css):
            continue
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        own = sorted(film.assets.glob(f"font_{slug.replace('-', '_')}*"))
        packs = [p for p in (fonts_dir / "@fontsource-variable" / slug, fonts_dir / "@fontsource" / slug) if p.is_dir()]
        out.mkdir(parents=True, exist_ok=True)
        if own:
            for f in own:
                shutil.copy2(f, out / f.name)
                weight = re.search(r"_(\d{3})\.", f.name)
                css.append(f"@font-face{{font-family:'{name}';src:url(assets/fonts/{f.name});font-weight:{weight[1] if weight else '100 1000'}}}")
        elif packs:
            rules = (packs[0] / "index.css").read_text(encoding="utf-8")
            if slanted and (packs[0] / "wght-italic.css").is_file():
                rules += (packs[0] / "wght-italic.css").read_text(encoding="utf-8")
            for block in re.findall(r"@font-face\s*\{.*?\}", rules, re.S):
                file = re.search(r"url\(\./files/([^)]+\.woff2)\)", block)[1]
                shutil.copy2(packs[0] / "files" / file, out / file)
                block = re.sub(r"font-family:[^;]+;", f"font-family:'{name}';", block)
                css.append(re.sub(r"src:[^;]+;", f"src:url(assets/fonts/{file}) format('woff2');", block))
        else:
            have = sorted(p.name for d in ("@fontsource-variable", "@fontsource") for p in (fonts_dir / d).glob("*"))
            die(f"font `{name}` is not available. Use one of: {', '.join(have)}; or save the font file as "
                f"font_{slug.replace('-', '_')}.woff2 (add _400, _700 ... for single weights) in {film.assets}")
    return "\n".join(css), stacks


# ---------- layers ----------

def inline_svg(path, prefix):
    """SVG put straight into the page, so its lines can draw themselves and custom code can reach its parts."""
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S).strip()
    if "<style" in s or "<script" in s or "viewBox" not in s[:s.find(">")]:
        return None  # its rules would leak into the page
    for name in set(re.findall(r'\bid="([^"]+)"', s)):
        s = s.replace(f'id="{name}"', f'id="{prefix}{name}"').replace(f"url(#{name})", f"url(#{prefix}{name})").replace(f'href="#{name}"', f'href="#{prefix}{name}"')
    head, rest = s.split(">", 1)
    return re.sub(r'\s(width|height)="[^"]*"', "", head) + ' width="100%" height="100%">' + rest


def slant(text):
    """*word* is set in italics, in the accent colour."""
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(text))


def masked(line):
    """Each word behind its own edge, to rise from; an emphasis may span several words."""
    out, on = [], False
    for w in line.split():
        on = on or w.startswith("*")
        t = html.escape(w.replace("*", ""))
        out.append(f'<span class="m"><span class="w">{f"<em>{t}</em>" if on else t}</span></span>')
        if re.search(r"\*\W*$", w) and (len(w) > 1):
            on = False
    return " ".join(out)


def words_html(text, how):
    if how == "count-up":
        m = re.search(r"\d[\d,]*(?:\.\d+)?", text)
        if m:
            parts = [html.escape(t) for t in (text[:m.start()], text[m.end():])]
            text = f'{parts[0]}<span class="n" data-goal="{m[0].replace(",", "")}" data-as="{m[0]}">{m[0]}</span>{parts[1]}'
            return text.replace("&lt;br&gt;", "<br>")
    lines = []
    for line in text.split("<br>"):
        if how == "words-in":
            line = " ".join(f'<span class="w">{html.escape(w)}</span>' for w in line.split())
        elif how == "mask":
            line = masked(line)
        elif how == "type-in":
            line = " ".join('<span class="word">' + "".join(f'<span class="c">{html.escape(c)}</span>' for c in w) + "</span>" for w in line.split())
        else:
            line = slant(line)
        lines.append(line)
    return "<br>".join(lines)


def early(t):
    """A millisecond before the frame: rounded up, a film would start one frame late and flash what lies behind it."""
    return max(0, t - 0.001)


def track(b, l):
    """Films that play at the same time need a track each; neighbouring beats overlap during a transition."""
    return 1000 + b["n"] % 2 * 100 + [x["name"] for x in b["layers"]].index(l["name"])


def layer_html(film, b, l, used):
    (W, H), side = film.size, film.side
    st, kind = l["style"], l["kind"]
    color = lambda n: film.palette.get(n, "transparent")
    moves = [e["move"] for e in b["events"] if e["layer"] == l["name"] and e["move"]]
    names = [m["name"] for m in moves]
    css, inner, tag = [], "", "div"
    border = f"border:{0.004 * side:.2f}px solid {color(st['stroke'])}" if st.get("stroke", "none") != "none" else ""
    line = next((m.get("line") or "ink" for m in moves if m["name"] == "strike"), None)
    strike = f'<i class="strike" style="background:{color(line)};height:{0.008 * side:.1f}px"></i>' if line else ""
    if kind == "text":
        strike = strike.replace(f"height:{0.008 * side:.1f}px", f"height:min({0.008 * side:.1f}px,.1em)")      # a thick line would hide small words
        how = next((n for n in names if n in ("words-in", "type-in", "count-up")), "mask" if {"lift-in", "speak-in", "lift-out"} & set(names) else None)
        texts = [l["content"]] + [m["text"] for m in moves if m["name"] == "text-to"]
        side = {"left": "flex-start", "right": "flex-end"}.get(st.get("align"), "center")
        css = [f"font-size:{st['size'] * H / 100:.2f}px", f"color:{color(st['fill'])}", f"font-weight:{st.get('weight', 600):g}",
               f"font-family:var(--font-{st.get('font', 'body')})", f"justify-items:{side}", f"text-align:{st.get('align', 'center')}", border]
        if st.get("accent"):
            css.append(f"--accent:{color(st['accent'])}")
        bar = next((m["line"] for m in moves if m["name"] == "highlight"), l.get("mark"))
        strike += f'<i class="bar-behind" style="background:{color(bar)}{";transform:none" if l.get("mark") else ""}"></i>' if bar else ""
        inner = "".join(f'<span class="v">{words_html(t, how if not i else None)}{strike}</span>' for i, t in enumerate(texts))
        strike = ""
    elif kind in ("rect", "circle", "line"):
        if "draw-in" in names and st.get("stroke", "none") != "none":
            w, h, t = l["box"][2] * W / 100, l["box"][3] * H / 100, 0.004 * side
            shape = (f'<ellipse cx="{w / 2}" cy="{h / 2}" rx="{(w - t) / 2}" ry="{(h - t) / 2}"' if kind == "circle" else
                     f'<rect x="{t / 2}" y="{t / 2}" width="{w - t}" height="{h - t}" rx="{st.get("radius", 0) * H / 100}"')
            inner = f'<svg viewBox="0 0 {w} {h}" width="100%" height="100%">{shape} fill="{color(st.get("fill"))}" stroke="{color(st["stroke"])}" stroke-width="{t}"/></svg>'
        else:
            css = [f"background-color:{color(st.get('fill'))}", f"border-radius:{'50%' if kind == 'circle' else format(st.get('radius', 0) * H / 100, '.2f') + 'px'}", border]
    elif kind in ("image", "video"):
        name = l["content"].strip("`")
        path = film.assets / name
        if not path.is_file():
            missing.append((b["n"], f"{name} is not in {film.assets}"))
            inner = f'<span class="gap">{html.escape(name)}</span>'
        else:
            inner = inline_svg(path, f"b{b['n']}-{l['name']}-") if path.suffix == ".svg" else None
            if inner is None:
                used.add(name)
                start = f' data-start="{early(b["first"] / film.fps):.4f}" data-duration="{(b["last"] - b["first"]) / film.fps + 0.6:.4f}" data-track-index="{b["n"]}" muted playsinline'
                if kind == "video" and (st.get("from") or sum(x["kind"] in ("video", "camera") for x in b["layers"]) > 1):
                    start = start.replace(f'data-track-index="{b["n"]}"', f'data-track-index="{track(b, l)}" data-media-start="{st.get("from", 0):g}"')
                inner = f'<video id="b{b["n"]}-{l["name"]}-v" src="assets/{name}"{start}></video>' if kind == "video" else f'<img src="assets/{name}" alt="">'
    elif kind in parts.KINDS:
        css = []
        inner = parts.draw(kind, l["content"], st, l["box"][2] * W / 100, l["box"][3] * H / 100, film.size, film.palette, film.look)
    elif kind == "drawing":
        path = film.custom / f"beat_{b['n']:02d}_{l['name']}.html"
        if path.is_file():
            inner = path.read_text(encoding="utf-8")
        else:
            missing.append((b["n"], f"drawing `{l['name']}` ({l['content']}): write {path}"))
            inner = f'<span class="gap">{html.escape(l["content"])}</span>'
    else:  # camera
        name, at = CAMERA[l["content"]], b["first"] / film.fps
        css = [f"border-radius:{st.get('radius', 0) * H / 100:.2f}px", border]
        still = film.stand_ins(b)[l["content"]]
        ready = film.prepared(b, l["content"]) and not (film.stand_in and still.is_file())
        mine = film.piece(b, l["content"]) if ready else None
        if not ready and not (film.stand_in and still.is_file()):
            missing.append((b["n"], f"the presenter's footage ({l['content']}) is not made for this beat; run the edit flow's `prepare`, with --beats for a sample"))
            inner = '<span class="gap">Presenter</span>'
        else:
            name = mine["file"] if mine else name
            used.add(name if ready else still)
            cx, cy, cw, ch = st.get("crop") or [0, 0, 100, 100]
            place = f"left:{-100 * cx / cw:.3f}%;top:{-100 * cy / ch:.3f}%;width:{10000 / cw:.3f}%;height:{10000 / ch:.3f}%"
            long = min((b["last"] - b["first"]) / film.fps + 0.6, film.total / film.fps - at)
            begin = early(at)
            if mine:
                long, begin = (mine["last"] - b["first"]) / film.fps, early((b["first"] - mine["first"]) / film.fps)
            inner = f'<video id="b{b["n"]}-{l["name"]}-v" src="assets/{Path(name).name}" style="{place}" data-start="{early(at):.4f}" data-media-start="{begin:.4f}" data-duration="{long:.4f}" data-track-index="{track(b, l)}" muted playsinline></video>'
            if not ready:
                inner = f'<img src="assets/{still.name}" style="{place}" alt="">'
    x, y, w, h = l["box"]
    place = f"left:{x * W / 100:.2f}px;top:{y * H / 100:.2f}px;width:{w * W / 100:.2f}px;height:{h * H / 100:.2f}px"
    dim = ' style="opacity:.3"' if l.get("dim") else ""
    if film.look == "paper" and kind == "image":  # cut by hand, laid down by hand; the same every time
        css.append(f"transform:rotate({int(stamp(l['name'], l['content'])[:4], 16) / 65535 * 3 - 1.5:.2f}deg)")
    return (f'<div class="layer" id="b{b["n"]}-{html.escape(l["name"])}" style="{place}"><div class="enter"><div class="leave"><div class="act"{dim}>'
            f'<{tag} class="{kind}" style="{";".join(c for c in css if c)}">{inner}</{tag}>{strike}</div></div></div></div>')


def is_camera(e):
    return bool(e["move"]) and e["move"]["name"] == "view-to"


def turns(b):
    """Does the camera leave the whole picture in this beat?"""
    return b.get("view", [0, 0, 100, 100]) != [0, 0, 100, 100] or any(is_camera(e) for e in b["events"])


def event(e, l):
    """A move with what the page needs to play it."""
    out = {**e["move"], "frame": e["frame"]}
    if out["name"] == "pose-to":
        out["joints"] = parts.joints(*parts.figure_words(out["pose"]))
    if out["name"] == "walk-to":
        mirror = {"armL": "armR", "foreL": "foreR", "legL": "legR", "shinL": "shinR"}
        one = parts.joints("walk", "calm")
        two = dict(one)
        turn = lambda k: one[k][one[k].index(" rotate"):]
        for a, b in mirror.items():
            two[a], two[b] = one[a].split(" rotate")[0] + turn(b), one[b].split(" rotate")[0] + turn(a)
        out["swing"] = [{k: v for k, v in x.items() if k not in ("mouth", "browL", "browR", "head")} for x in (one, two)]
    return out


def captions_html(film, beats):
    if not film.captions:
        return "", []
    (x, y, w, h), size, _ = film.captions_box
    plate, words, mark = film.caption_colors
    if film.kinetic:         # over footage: light words with a dark edge
        words, plate = sorted((film.palette["ink"], film.palette["ground"]), key=parts.light, reverse=True)
    elif film.look != "line":  # written straight on the board or the page; on a strip of paper
        plate, words = "transparent", film.palette["ink"]
    groups = [g for b in beats for g in film.captions_in(b)]
    W, H = film.size
    inner = "\n".join('<div class="caption"><p>' + " ".join(f"<span{' class=key' if key else ''}>{html.escape(t)}</span>" for t, _, _, *key in g) + "</p></div>" for g in groups)
    return (f'<div id="captions"{" class=kinetic" if film.kinetic else ""} style="left:{x * W / 100:.1f}px;top:{y * H / 100:.1f}px;width:{w * W / 100:.1f}px;height:{h * H / 100:.1f}px;font-size:{size * H / 100:.1f}px;'
            f'--plate:{plate};--words:{words}{f";--mark:{film.caption_wanted}" if film.kinetic else ""}">{inner}</div>'), [[[s, e] for _, s, e, *_ in g] for g in groups]


LOOK = {
    # Slightly uneven lines, as from a marker.
    "whiteboard": '<filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="4"/>'
                  '<feDisplacementMap in="SourceGraphic" scale="{a}" xChannelSelector="R" yChannelSelector="G"/></filter>',
    # A cut-out: uneven edge, a white border round pictures, a soft shadow.
    "paper": '<filter id="cut" x="-10%" y="-10%" width="120%" height="125%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="7" result="n"/>'
             '<feMorphology in="SourceAlpha" operator="dilate" radius="{b}"/><feDisplacementMap in2="n" scale="{c}" xChannelSelector="R" yChannelSelector="G" result="e"/>'
             '<feFlood flood-color="#FFFFFF"/><feComposite in2="e" operator="in" result="p"/><feMerge result="all"><feMergeNode in="p"/><feMergeNode in="SourceGraphic"/></feMerge>'
             '<feDropShadow in="all" dx="{d}" dy="{e}" stdDeviation="{e}" flood-color="#000" flood-opacity=".28"/></filter>'
             '<filter id="sheet" x="-5%" y="-5%" width="110%" height="115%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="3" result="n"/>'
             '<feDisplacementMap in="SourceGraphic" in2="n" scale="{c}" xChannelSelector="R" yChannelSelector="G"/><feDropShadow dx="{d}" dy="{e}" stdDeviation="{e}" flood-color="#000" flood-opacity=".28"/></filter>',
}


def look_defs(film):
    k = film.side / 1080
    sizes = {"a": 7 * k, "b": 6 * k, "c": 6 * k, "d": 2 * k, "e": 5 * k}
    inner = LOOK.get(film.look, "")
    for name, v in sizes.items():
        inner = inner.replace("{" + name + "}", f"{v:.2f}")
    return f'<svg width="0" height="0" style="position:absolute"><defs>{inner}</defs></svg>\n' if inner else ""


def write_page(film, chosen, out, tools):
    """Write the page for some beats, with the ones before and after, on the clock of the whole film."""
    global missing
    missing.clear()
    want = set()
    for b in chosen:
        want |= {x["n"] for x in (b, *film.neighbours(b)) if x}
    beats = [b for b in film.beats if b["n"] in want]
    shutil.rmtree(out, ignore_errors=True)
    (out / "assets").mkdir(parents=True)
    fonts, stacks = font_css(film, tools / "node_modules", out / "assets" / "fonts")
    shutil.copy2(tools / "node_modules" / "gsap" / "dist" / "gsap.min.js", out / "assets" / "gsap.min.js")
    (out / "assets" / "runtime.js").write_text((HERE / "runtime.js").read_text(encoding="utf-8"), encoding="utf-8")
    used, scenes, hooks, styles = set(), [], [], []
    for z, b in enumerate(beats, 1):
        inside = "\n".join(layer_html(film, b, l, used) for l in b["layers"])
        if turns(b):
            inside = f'<div class="view">{inside}</div>'
        scenes.append(f'<section class="scene" id="b{b["n"]}" style="z-index:{z}{"" if b["first"] == 0 else ";visibility:hidden"}">'
                      f'<div class="inside" style="background:{film.palette[b["back"]]}">\n{inside}\n</div></section>')
        for f in film.own_files(b["n"]):
            if f.suffix == ".js":
                hooks.append(f"// {f.name}\nCUSTOM[{b['n']}] = {f.read_text(encoding='utf-8').strip().rstrip(';')};")
            elif f.suffix == ".css":
                styles.append(f"#b{b['n']} {{\n{f.read_text(encoding='utf-8')}\n}}")
    if (film.custom / "style.css").is_file():
        styles.insert(0, (film.custom / "style.css").read_text(encoding="utf-8"))
    for name in used:
        link(film.assets / name, out / "assets" / Path(name).name)
    if film.custom.is_dir():
        for f in film.custom.glob("img_*"):  # pictures only custom code uses
            shutil.copy2(f, out / "assets" / f.name)
    captions, spoken = captions_html(film, beats)
    data = {"look": film.look, "captions": spoken, **({"kinetic": True} if film.captions and film.kinetic else {}), "mark": (film.caption_wanted if film.look != "line" else film.caption_colors[2]) if film.captions else None, "W": film.size[0], "H": film.size[1], "fps": film.fps, "total": film.total, "colors": film.palette, "beats": [
        {"n": b["n"], "first": b["first"], "last": b["last"], "enter": b["enter"], "enterSec": b["enterSec"], "words": b["words"], "view": b.get("view") if turns(b) else None,
         "camera": [{**e["move"], "frame": e["frame"]} for e in b["events"] if is_camera(e)],
         "layers": [{"name": l["name"], "kind": l["kind"], "box": l["box"], "fill": l["style"].get("fill"), "dim": bool(l.get("dim")), "shown": l.get("shown"),
                     **({"joints": parts.joints(*parts.figure_words(l["content"]))} if l["kind"] == "figure" else {}),
                     "events": [event(e, l) for e in b["events"] if e["layer"] == l["name"] and e["move"] and not is_camera(e)]} for l in b["layers"]]}
        for b in beats]}
    variables = "".join(f"--color-{k}:{v};" for k, v in film.palette.items()) + "".join(f"--font-{k}:{v};" for k, v in stacks.items())
    page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(film.title)}</title>
<style>
{fonts}
:root{{{variables}}}
html,body{{margin:0;background:{film.palette['ground']}}}
#root{{position:relative;overflow:hidden;width:{film.size[0]}px;height:{film.size[1]}px;background:{film.palette['ground']}}}
{(HERE / 'film.css').read_text(encoding='utf-8')}
{chr(10).join(styles)}
</style></head><body>
{look_defs(film)}<div id="root" class="look-{film.look}" data-composition-id="main" data-start="0" data-duration="{film.total / film.fps:.6f}" data-fps="{film.fps:g}" data-width="{film.size[0]}" data-height="{film.size[1]}">
{chr(10).join(scenes)}
<div id="dip" style="background:{film.palette['ink']}"></div>
{captions}
</div>
<script src="assets/gsap.min.js"></script>
<script>const DATA = {json.dumps(data, ensure_ascii=False).replace('</', '<' + chr(92) + '/')};
const CUSTOM = window.CUSTOM = {{}};
{chr(10).join(hooks)}
</script>
<script src="assets/runtime.js"></script>
</body></html>
"""
    (out / "index.html").write_text(page, encoding="utf-8")
    return list(missing)
