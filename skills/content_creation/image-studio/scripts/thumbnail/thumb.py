"""YouTube thumbnails. All work lies in DIR/thumbnail/; `next` says where it stands.

  thumb.py start --dir DIR --title "..." [--source FILE ...] [--frame vertical] [--kit NAME | --like DIR]
  thumb.py study --dir DIR "search words" ["other words"] [--channel @name]     outliers beside ordinary videos of the same channel
  thumb.py watch --dir DIR --video FILE [--transcript FILE | --language NAME]   its words, and its different pictures in one sheet
  thumb.py look  --dir DIR --at "1:02 1:30-1:40" | --faces                      a closer sheet of these moments, or the best faces
  thumb.py pic   --dir DIR (--from FILE | --at 1:02.5) --as img_name.png [--cut | --cut-all] [--crop "x y w h"] [--light 1.3]
  thumb.py find  --dir DIR "words" ["other words"] | --get ID --as img_name.jpg [--cut]         free photos (public domain, CC0, CC BY)
  thumb.py make  --dir DIR [--only a2 a3]                                       draws, checks, preview.jpg
  thumb.py export --dir DIR --pick a2 [--test b c]                              only after the user's yes: the final files, then cleans up
  thumb.py next  --dir DIR
"""
import argparse
import hashlib
import html
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent

try:
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("ERROR: run this with the repo's own Python, assets/tools/venv/bin/python. If that is not there, run setup.py first")

sys.path.insert(1, str(HERE.parent / "shared"))
import brand as shared
import draw
from setup import die, repo_root, tools_dir

WIDE = 1540                                                          # the largest sheet, in pixels
BRIEF = """# Thumbnail brief

title: {title}
name: {name}
frame: {frame}
length: {length}
video: {video}
ground: {ground}
ink: {ink}
accent: {accent}
alarm: {alarm}
display: {display}
body: {body}
picked: none

## Viewer

TODO who scrolls past this, and what they already know or feel about the subject

## Promise

TODO the one thing they get, in a sentence a friend would say

## Proof

TODO what in the source keeps that promise, with its time or place; the same for every number that may be shown

## Ideas

TODO at least ten, one line each: The viewer sees [one subject] in [an unexpected state] and wants to know [one question].

## Assumptions and what the user wants
"""


class Place:
    def __init__(self, folder):
        self.home = Path(folder).resolve() / "thumbnail"
        self.brief, self.concepts, self.pictures, self.source, self.work = (self.home / n for n in ("brief.md", "concepts", "pictures", "source", "_work"))
        self.known_file, self.credits_file, self.made_file = self.pictures / "pictures.json", self.pictures / "credits.json", self.work / "made.json"

    def need(self):
        if not self.brief.is_file():
            die(f"there is no thumbnail in {self.home.parent} yet; begin with `start`")
        for d in (self.concepts, self.pictures, self.source, self.work):
            d.mkdir(parents=True, exist_ok=True)
        return self

    def head(self):
        text = self.brief.read_text(encoding="utf-8").split("\n## ")[0]
        head = {k: v.strip() for k, v in re.findall(r"^([a-z]+):[ \t]*(.*)$", text, re.M)}
        if (head.get("frame") or "wide") not in draw.FRAMES:
            die(f"FIX    brief.md: frame is `{head['frame']}`; use wide or vertical")
        return head

    def write(self, key, value):
        text = self.brief.read_text(encoding="utf-8")
        new = re.sub(rf"^{key}:.*$", lambda _: f"{key}: {value}", text, count=1, flags=re.M)
        self.brief.write_text(new if new != text or f"\n{key}:" in text else text.replace("\n\n", f"\n\n{key}: {value}\n", 1), encoding="utf-8")

    def json(self, file):
        return json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}

    def text(self):
        return "\n".join(f.read_text(encoding="utf-8", errors="replace") for f in sorted(self.source.glob("*")) if f.suffix.lower() in (".txt", ".md", ".srt", ".vtt"))

    def files(self):
        """{letter: file}, such as a: a_wrong_total.html, a2: a2_closer.html"""
        out = {}
        for f in sorted(self.concepts.glob("*.html")):
            m = re.match(r"([a-z]\d?)_", f.name)
            if not m:
                die(f"FIX    concepts/{f.name}: begin the name with its letter, such as a_wrong_total.html, or a2_closer.html for a variant")
            if m[1] in out:
                die(f"FIX    concepts/{f.name} and {out[m[1]].name} have the same letter")
            out[m[1]] = f
        return out


def font(size, name="Inter[opsz,wght].ttf", weight=700):
    f = ImageFont.truetype(str(tools_dir() / "fonts" / name), size)
    try:
        f.set_variation_by_axes([14, weight] if "opsz" in name else [weight])
    except OSError:
        pass
    return f


def cropped(text, f, width):
    text = re.sub(r"[^\u0000-\u036f\u0370-\u052f\u2000-\u206f\u20a0-\u20bf]+", "", text).strip() or "(title not in Latin letters)"      # Pillow cannot write Indian or Asian scripts
    if f.getlength(text) <= width:
        return text
    while text and f.getlength(text + "…") > width:
        text = text[:-1]
    return text.rstrip() + "…"


def filled(im, size):
    """The picture, cut to fill a size."""
    k = max(size[0] / im.width, size[1] / im.height)
    im = im.resize((max(size[0], round(im.width * k)), max(size[1], round(im.height * k))), Image.LANCZOS)
    x, y = (im.width - size[0]) // 2, (im.height - size[1]) // 2
    return im.crop((x, y, x + size[0], y + size[1]))


def sheet(items, file, columns, shape=16 / 9, gap=6, line=15, ground="#1b1d22"):
    """items: (picture or None, [lines of text]) in one picture. Returns its size."""
    w = (WIDE - gap * (columns + 1)) // columns
    h, deep = round(w / shape), max(len(t) for _, t in items) * (line + 2) + 4
    rows = -(-len(items) // columns)
    out = Image.new("RGB", (gap + columns * (w + gap), gap + rows * (h + deep + gap)), ground)
    d, f = ImageDraw.Draw(out), font(line - 2)
    for i, (im, text) in enumerate(items):
        x, y = gap + i % columns * (w + gap), gap + i // columns * (h + deep + gap)
        if im:
            out.paste(filled(im, (w, h)), (x, y))
        for n, t in enumerate(text):
            d.text((x + 2, y + h + 2 + n * (line + 2)), cropped(t, f, w - 4), font=f, fill="#ffe14a" if n == 0 else "#d8dbe2")
    file.parent.mkdir(parents=True, exist_ok=True)
    out.save(file, quality=84)
    return out.size


# ---------- beginning ----------

def start(a):
    p = Place(a.dir)
    if p.brief.is_file():
        die(f"{p.brief} is there already; go on with `next`, or give another folder")
    sources = [Path(s) for s in a.source]
    for s in sources:
        if not s.is_file():
            die(f"{s} is not there")
        if s.suffix.lower() not in (".txt", ".md", ".srt", ".vtt"):
            die(f"--source takes text (.txt, .md, .srt, .vtt), not {s.name}. A video goes to `watch`, a picture to `pic`; from a .docx or .pdf save the text first")
    look = {**draw.COLOURS, "display": "Montserrat", "body": "Inter"}
    note = ""
    if a.kit:
        folder = repo_root() / "assets" / "kits" / a.kit
        if not (folder / "kit.json").is_file():
            have = [d.name for d in (repo_root() / "assets" / "kits").glob("*") if (d / "kit.json").is_file()]
            die(f"there is no kit {a.kit}; there is {', '.join(have) or 'none'}")
        s = json.loads((folder / "kit.json").read_text(encoding="utf-8"))["settings"]
        names = {f["name"] for f in draw.font_spec()["fonts"]}
        look.update({k: s[f"color-{k}"] for k in draw.COLOURS if s.get(f"color-{k}")}, **{k: s[f"font-{k}"] for k in ("display", "body") if s.get(f"font-{k}") in names})
        note = f"\nThe kit's pictures lie in {folder / 'media'}; bring one in with `pic --from`."
    try:
        css = shared.find(a.dir, a.brand) if a.brand or not (a.kit or a.like) else None
        colours, faces = shared.values(css) if css else ({}, {})
    except shared.NoBrand as e:
        die(str(e))
    if css:
        have = {f["name"] for f in draw.font_spec()["fonts"]}
        look.update({k: colours[v] for k, v in (("ground", "dark.surface"), ("ink", "dark.on-surface"), ("accent", "dark.brand-text")) if colours.get(v)}, **{k: v for k, v in faces.items() if v in have})
        shared.tell(css, print)
        note += "".join(f"\nNOTE  the brand's typeface {v} is not among those of thumbnails; {look[k]} stands for it." for k, v in faces.items() if v not in have)
    if a.like:
        look.update({k: v for k, v in Place(a.like).need().head().items() if k in look and v})
    p.home.mkdir(parents=True, exist_ok=True)
    p.brief.write_text(BRIEF.format(title=a.title or "", name=a.name or "", frame=a.frame, length=a.length or "", video="", **look), encoding="utf-8")
    p.need()
    for s in sources:
        shutil.copy2(s, p.source / s.name)
    print(f"{p.brief} is there: fill in the five parts. Your concepts go into {p.concepts}{note}")


def one_study(p, a):
    import study
    if not a.words and not a.channel:
        die("give search words as a viewer would type them, two or three searches, and --channel with the user's own channel if they have one")
    pairs, failed = study.study(a.words, p.head().get("title", ""), small=a.small) if a.words else ([], [])
    own = study.channel(a.channel) if a.channel else []
    items, lines = [], []
    with ThreadPoolExecutor(12) as pool:
        got = list(pool.map(lambda v: study.thumb(v) if v else None, [v for pair in pairs for v in pair]))
        mine = sorted(own[:12], key=lambda v: -v["x"])
        got_own = list(pool.map(study.thumb, mine))
    for n, (hit, usual) in enumerate(pairs):
        items += [(got[2 * n], [f"{n + 1}   {hit['x']:.0f}x   {study.short(hit['views'])}   {hit['channel']}", hit["title"]]),
                  (got[2 * n + 1], ["ordinary", usual["title"] if usual else ""])]
        lines.append(f"{n + 1:2} {hit['x']:5.0f}x {study.short(hit['views']):>6}  {hit['channel'][:22]:22}  {hit['title']}")
    keep = p.work / "neighbours"
    if pairs:
        size = sheet(items, p.work / "study.jpg", 6)
        keep.mkdir(parents=True, exist_ok=True)
        for old in keep.glob("*"):
            old.unlink()
        for n, (hit, _) in enumerate(pairs):
            if got[2 * n]:
                got[2 * n].save(keep / f"{n + 1}.png")
                (keep / f"{n + 1}.txt").write_text(hit["title"] + "\n" + hit["channel"], encoding="utf-8")
        first = {}
        for n, (hit, _) in sorted(enumerate(pairs), key=lambda q: q[1][0]["rank"]):      # what the search put first is nearest to the subject
            if got[2 * n]:
                first.setdefault(hit["channel"], n + 1)
        (keep / "beside.json").write_text(json.dumps(list(first.values())[:3]))
        print(f"{p.work / 'study.jpg'} ({size[0]}x{size[1]}): {len(pairs)} videos that did at least 3 times what their channel usually does, each beside an ordinary one of the same channel\n" + "\n".join(lines))
    elif a.words:
        print("CHECK no outliers were found; try plainer or wider search words" + (", or leave out --small" if a.small else "") + ("" if not failed else ". Failed: " + "; ".join(failed)))
    if mine:
        size = sheet([(im, [f"{v['x']:.1f}x   {study.short(v['views'])}", v["title"]]) for im, v in zip(got_own, mine)], p.work / "own_channel.jpg", 6)
        print(f"{p.work / 'own_channel.jpg'} ({size[0]}x{size[1]}): the newest videos of {a.channel}, best first; usual views {study.short(own[0]['usual'])}")
    elif a.channel:
        print(f"CHECK the videos of {a.channel} could not be read; it may be new, or the name is different")


# ---------- the video ----------

def video_of(p):
    v = p.head().get("video")
    if not v or not Path(v).is_file():
        die("no video is known, or it has moved; run `watch --video FILE` first")
    return Path(v)


def watch(p, a):
    import footage
    video = Path(a.video).resolve()
    if not video.is_file():
        die(f"{a.video} is not there")
    info, text = footage.probe(video), p.source / "transcript.txt"
    given = Path(a.transcript) if a.transcript else None
    if given and not given.is_file():
        die(f"{given} is not there")
    mark = hashlib.sha1(f"{video.stat().st_size} {info} {a.language}".encode()).hexdigest()
    stamp, have = p.work / "heard.txt", text.is_file()
    fresh = have and not given and (not stamp.is_file() or stamp.read_text() == mark)
    p.write("video", str(video))
    p.write("length", footage.clock(info[0]))
    print(f"{video.name}: {footage.clock(info[0])}, {info[1]}x{info[2]}", flush=True)
    if info[0] > 900 and not given and not fresh:
        print("Listening to a long video takes some minutes; the pictures come first", flush=True)
    with ThreadPoolExecutor(2) as pool:
        words = None if given or fresh else pool.submit(footage.listen, video, a.language and a.language.capitalize())
        frames = footage.grab_all(video, footage.different(video, info, 30), 360)
        shape = info[1] / info[2]
        size = sheet([(im, [footage.clock(t)]) for t, im in frames], p.work / "overview.jpg", 6 if shape > 1 else 10, shape)
        print(f"{p.work / 'overview.jpg'} ({size[0]}x{size[1]}): its {len(frames)} most different pictures", flush=True)
        heard = words.result() if words else None
    if given:
        shutil.copy2(given, text)
    elif not fresh:
        if not heard[0]:
            print("CHECK " + (f"the speech sounds like {heard[2]}, which the small listener here cannot follow (it knows {', '.join(footage.CODES)}). Ask the user for the script or the subtitles, "
                              "which YouTube Studio writes, and run `watch` again with --transcript FILE. Until then go by the title and what is written in the pictures"
                              if heard[2] else "no speech was understood; judge by the pictures, and ask the user what the video is about"))
            return
        print(f"Spoken language: {heard[2]}")
        text.write_text("\n\n".join(f"[{footage.clock(t)}] {s}" for t, s in heard[0]) + "\n", encoding="utf-8")
        stamp.write_text(mark)
        if heard[1]:
            print("CHECK not clearly understood at " + ", ".join(footage.clock(t) for t in heard[1][:12]))
    print(f"{text}: {len(text.read_text(encoding='utf-8', errors='replace').split())} words. Read it whole; names and numbers can be misheard")


def look(p, a):
    import footage
    video = video_of(p)
    info = footage.probe(video)
    shape = info[1] / info[2]
    if a.faces:
        from pictures import Faces
        found = footage.best_faces(video, info, Faces(), 24)
        if not found:
            die("no face is large enough in this video. For a person in the thumbnail ask the user for a photo")
        items = []
        for (t, (x, y, w, h)), (_, im) in zip(found, footage.grab_all(video, [f[0] for f in found], min(1280, info[1]))):
            H = min(im.height, 2.1 * h * im.height)
            W = min(im.width, H * 4 / 3)
            cx, cy = (x + w / 2) * im.width, (y + h / 2) * im.height
            left, top = min(max(0, cx - W / 2), im.width - W), min(max(0, cy - H / 2), im.height - H)
            items.append((im.crop((round(left), round(top), round(left + W), round(top + H))), [f"{footage.clock(t)}  ({t:.1f})   face {h * info[2]:.0f} px"]))
        size = sheet(items, p.work / "faces.jpg", 8, 4 / 3)
        print(f"{p.work / 'faces.jpg'} ({size[0]}x{size[1]}): {len(items)} faces. Choose open eyes and an expression that fits; a face under 200 px will look soft when it is large")
        return
    if not a.at:
        die('say which moments: --at "1:02 1:30-1:40", or --faces')
    times, spans = [], []
    for part in a.at.replace(",", " ").split():
        ends = [footage.seconds(x) for x in part.split("-")]
        if len(ends) == 1:
            times.append(ends[0])
        elif len(ends) == 2 and ends[1] > ends[0]:
            spans.append(ends)
        else:
            die(f"`{part}` is not a stretch of time; write 1:30-1:40")
    if any(t > info[0] for t in times + [s[1] for s in spans]):
        die(f"the video ends at {footage.clock(info[0])}")
    if len(times) > 24 or len(spans) > 12:
        die("too many moments for one sheet; choose the best")
    each = max(2, (24 - len(times)) // len(spans)) if spans else 0
    times += [s[0] + (i + .5) * (s[1] - s[0]) / each for s in spans for i in range(each)]
    got = footage.grab_all(video, sorted(times), 480)
    if len(got) <= 2:                                                # large, with a ruler for --crop
        got = [(t, ruled(footage.grab(video, t, 760))) for t, _ in got]
    size = sheet([(im, [f"{footage.clock(t)}  ({t:.1f})"]) for t, im in got], p.work / "closer.jpg", 2 if len(got) <= 2 else min(len(got), 4 if len(got) <= 12 and shape > 1 else 6 if shape > 1 else 8), shape)
    print(f"{p.work / 'closer.jpg'} ({size[0]}x{size[1]}): {len(got)} pictures; the number in brackets goes to `pic --at`")


def ruled(im):
    """Thin lines every 10% of the picture, numbered."""
    im, f = im.copy(), font(13)
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(1, 10):
        x, y = im.width * k // 10, im.height * k // 10
        d.line((x, 0, x, im.height), fill=(255, 225, 74, 110))
        d.line((0, y, im.width, y), fill=(255, 225, 74, 110))
        for at in ((x + 2, 1), (2, y + 1)):
            d.text(at, str(k * 10), font=f, fill="#ffe14a", stroke_width=2, stroke_fill="#000")
    return im


def flat_sides(im):
    """The sides on which a cut-out does not end by itself but was cut off by the edge of the photo."""
    if im.mode != "RGBA":
        return []
    a = np.asarray(im.getchannel("A")) > 128
    lines = {"left": a[:, 5:9], "right": a[:, -9:-5], "bottom": a[-9:-5].T}
    return [side for side, x in lines.items() if x.all(axis=1).mean() > .22]


def save_picture(p, im, name, where, credit=None):
    if not re.fullmatch(r"(img|logo)_[a-z0-9_]+\.(png|jpg)", name):
        die(f"name it img_ or logo_ and lower case words, ending in .png or .jpg; not `{name}`")
    target = p.pictures / name
    if target.exists():
        die(f"{target} is there already; choose another name")
    if im.mode == "RGBA" and name.endswith(".jpg"):
        die("a cut-out needs a name that ends in .png")
    from pictures import Faces, on_grey
    faces = [f for f in Faces()(on_grey(im), .75) if f["box"][3] > .12 * im.height]
    (im if name.endswith(".png") else im.convert("RGB")).save(target, **({} if name.endswith(".png") else {"quality": 95}))
    known = p.json(p.known_file)
    known[name] = {"size": im.size, "face": [round(v) for v in faces[0]["box"]] if faces else None, "flat": flat_sides(im), "solid": im.mode != "RGBA" or np.asarray(im.getchannel("A")).min() > 250, "from": where}
    p.known_file.write_text(json.dumps(known, indent=1, ensure_ascii=False, default=bool), encoding="utf-8")
    if credit:
        p.credits_file.write_text(json.dumps({**p.json(p.credits_file), name: credit}, indent=1, ensure_ascii=False), encoding="utf-8")
    text = f"{target}: {im.width}x{im.height}"
    if faces:
        x, y, w, h = known[name]["face"]
        text += f"; a face {h} px high. Place it with face=\"centre-x centre-y height\"; at height 300 the whole picture is {round(300 / h * im.width)}x{round(300 / h * im.height)}"
        skin = np.asarray(on_grey(im).crop((x + w // 5, y + h // 4, x + w - w // 5, y + h - h // 6)).convert("L"), float)
        if np.median(skin) < 85:
            text += f"\nCHECK the face is dark ({np.median(skin):.0f} of 255). If the light was simply poor, bring it in again under another name with --light {min(1.9, 125 / np.median(skin)):.1f}; a naturally dark skin stays as it is"
        if h < 200:
            text += f"\nCHECK the face has only {h} px; larger than about {round(h * 1.3)} on the stage it looks soft. A photo from the user would be better"
    elif im.width < 640:
        text += "\nCHECK this is small; show it small, or ask for a larger one"
    print(text)


def leftovers(im):
    """What a crop took along from around the picture: a strip at a side, or corners of another colour."""
    g, out = np.asarray(im.convert("RGB"), float), []
    for side, x in (("left", g), ("right", g[:, ::-1]), ("top", g.swapaxes(0, 1)), ("bottom", g[::-1].swapaxes(0, 1))):
        deep = max(3, round(x.shape[1] * .07))
        step = (np.abs(np.diff(x[:, :deep + 1], axis=1)).max(-1) > 24).mean(0)      # a straight line along nearly the whole side
        if (at := np.flatnonzero(step > .7)).size:
            out.append(f"{side} {(at[-1] + 2) / x.shape[1]:.0%}")
    h, w = g.shape[:2]
    k, m = max(2, round(min(h, w) * .012)), round(min(h, w) * .12)
    odd = 0
    for y in (g, g[::-1]):
        for x in (y, y[:, ::-1]):
            tip = x[:k, :k].mean((0, 1))
            odd += x[:k, :k].std((0, 1)).max() < 22 and min(np.abs(tip - x[:k, m:m + k].mean((0, 1))).max(), np.abs(tip - x[m:m + k, :k].mean((0, 1))).max(), np.abs(tip - x[m:m + k, m:m + k].mean((0, 1))).max()) > 45
    return out, odd >= 2


def cut(im, a):
    if a.crop:
        v = [float(x) for x in re.findall(r"[\d.]+", a.crop)]
        if len(v) != 4 or v[0] + v[2] > 100.5 or v[1] + v[3] > 100.5 or min(v[2:]) <= 0:
            die('--crop takes "x y width height" in % of the picture, such as "10 0 60 100"')
        im = im.crop((round(v[0] * im.width / 100), round(v[1] * im.height / 100), round((v[0] + v[2]) * im.width / 100), round((v[1] + v[3]) * im.height / 100)))
        if not (a.cut or a.cut_all):
            strips, corners = leftovers(im)
            if strips:
                print(f"CHECK a strip of something else came along at the edge: {', '.join(strips)} of this crop. Bring it in again under another name with a crop that much tighter there")
            if corners:
                print("CHECK its corners show what lay behind it: it was a card with round corners. Crop tighter, or show it inside <div class=\"card\" at=\"..\"> which rounds them off")
    if a.light != 1:
        if not .6 <= a.light <= 2:
            die("--light takes 0.6 to 2; 1.3 is a little brighter")
        x = np.linspace(0, 1, 256)
        curve = (255 * (1 - (1 - x) ** a.light if a.light > 1 else x * a.light)).round().astype(np.uint8)      # the lights are not burnt out
        im = Image.fromarray(np.dstack([curve[np.asarray(im.convert("RGB"))], *([np.asarray(im.getchannel("A"))] if im.mode == "RGBA" else [])]))
    if a.cut or a.cut_all:
        from pictures import cut_out
        im = cut_out(im, a.cut_all)
    return im


def pic(p, a):
    if bool(a.at) == bool(a.file):
        die("say where the picture comes from: --from FILE, or --at 1:02.5 for a moment of the video")
    if not a.name:
        die("give it a name: --as img_me_calm.png")
    if a.at:
        import footage
        video = video_of(p)
        t, im = footage.crispest(video, footage.seconds(a.at), footage.probe(video)[3])
        where = f"video {t:.2f}"
    else:
        src = Path(a.file)
        if not src.is_file():
            die(f"{src} is not there")
        if src.suffix.lower() == ".svg":
            target = p.pictures / a.name
            if not a.name.endswith(".svg") or target.exists():
                die("give the SVG a free name that ends in .svg")
            if re.search(rb"<script|\son\w+\s*=|(href|url\()[\"'(\s=]*https?:", src.read_bytes(), re.I):
                die("this SVG holds a script or wants something from the internet; use a PNG of it")
            shutil.copy2(src, target)
            print(f"{target}: place it with at=\"x y w h\"")
            return
        from pictures import opened
        im, where = opened(src), f"file {src.name}"
    save_picture(p, cut(im, a), a.name, where)


def find(p, a):
    import pictures
    if a.get:
        im, credit = pictures.fetch(a.get)
        if not a.name:
            die("give it a name: --as img_hourglass.jpg")
        save_picture(p, cut(im, a), a.name, "web", credit)
        print("Licence CC BY; `export` prints the credit for the description" if credit["credit"] else "Public domain or CC0, no credit needed")
        return
    if not 1 <= len(a.words) <= 3:
        die('give one to three searches, each in quotes: find "hourglass" "empty chair"')
    with ThreadPoolExecutor(3) as pool:
        found = list(pool.map(pictures.search, a.words))
    got = [x for f in found for x in (f or [])[:21 // len(a.words)]]
    for w, f in zip(a.words, found):
        if f is None:
            print(f'the photo sites are too busy to search for "{w}" now, and a minute or two of waiting rarely helps. Go on without them: with a picture found before (its id still works), one from the user, a frame of the video, or a drawing')
        elif not f:
            print(f'nothing free and large enough for "{w}"; use one or two plain words, draw it, or ask the user for a photo')
    if not got:
        return
    size = sheet([(im, [str(n)]) for n, (_, im) in enumerate(got, 1)], p.work / "found.jpg", 7, 4 / 3)
    print(f"{p.work / 'found.jpg'} ({size[0]}x{size[1]}); bring one in with find --get ID --as img_name.jpg")
    for n, (r, _) in enumerate(got, 1):
        print(f"{n:2} {r['id']}  {r['license']}  {r['width']}x{r['height']}  {r['title'][:60]}")


# ---------- drawing ----------

def body_of(file):
    text = file.read_text(encoding="utf-8")
    if re.search(r"""(src|href)\s*=\s*["']\s*(https?:)?//|url\(\s*["']?\s*(https?:)?//""", text):
        die(f"FIX    concepts/{file.name}: it wants something from the internet; bring the picture in with `pic` or `find`")
    if re.search(r"<\s*(html|body|script)\b", text, re.I):
        die(f"FIX    concepts/{file.name}: write only what stands on the stage, without <html>, <body> or <script>")
    return text


def stamp(p, file, head):
    """Changes when anything that is seen changes."""
    text = body_of(file)
    h = hashlib.sha256((text + json.dumps({k: head.get(k) for k in (*draw.COLOURS, "display", "body", "frame")})).encode())
    for name in sorted(set(re.findall(r"[\w-]+\.(?:png|jpg|jpeg|svg|webp)", text))):
        if (p.pictures / name).is_file():
            h.update((p.pictures / name).read_bytes())
    return h.hexdigest()[:16]


FORMATS = "face reaction how-to tier-list versus hot-take before-after unboxing mystery day steps showcase quote diagram poster chat free".split()
MANNEQUIN = re.compile(r"<\s*mannequin\b", re.I)
STAND_IN = re.compile(r"<\w[^<>]*\sstand-in(?=[\s=>/])", re.I)              # a drawing in the place of the user's own work


def format_of(file):
    m = re.search(r"<!--[^>]*?\bformat:\s*([\w-]+)", file.read_text(encoding="utf-8"))
    return m[1].lower() if m else ""


def idea_of(file):
    m = re.search(r"<!--\s*idea:\s*(.*?)-->", file.read_text(encoding="utf-8"), re.S)
    return " ".join(m[1].split()) if m else ""


def preview(p, shots, head):
    """All concepts large; then as they stand among other videos, on YouTube's dark page and its white one. Chrome draws it, because it can write every script."""
    n, gap, tall, esc = len(shots), 20, (head.get("frame") or "wide") == "vertical", html.escape
    title, length = head.get("title") or "The title is still missing", "" if tall else head.get("length") or "10:00"
    shape, columns = (9 / 16 if tall else 16 / 9), n if tall else min(n, 3)
    w = min(300 if tall else 760, (WIDE - gap * (columns + 1)) // columns)
    small = {}
    for name, im in shots.items():
        small[name] = p.work / f"{name}_small.png"
        im.resize((w, round(w / shape)), Image.LANCZOS).save(small[name])
    near = [(f, *(f.with_suffix(".txt").read_text(encoding="utf-8").split("\n") + [""])[:2]) for f in [p.work / "neighbours" / f"{n}.png" for n in p.json(p.work / "neighbours" / "beside.json") or []] if f.is_file()]
    own = [(f, title, "") for f in small.values()]
    feed = [x for pair in zip(own, near + [None] * n) for x in pair if x][:6] if not tall and n <= 3 else own
    fw, sw = 130 if tall else (WIDE - gap * 7) // 6, 60 if tall else 168
    box = lambda f, w, k, own: (f'<div class="pic" style="width:{w}px;height:{round(w / shape)}px"><img src="{f.as_uri()}">' + (f'<b style="font-size:{k}px">{esc(length)}</b>' if own and length else "") + "</div>")
    grey = lambda f: f'<div class="grey">{box(f, sw, 11, True)}</div>' if n <= 3 else ""
    page = "".join(f'<div>{box(f, w, round(w * .032), True)}<h1>{name.upper()}</h1></div>' for name, f in small.items())
    row = "".join(f'<div style="width:{fw}px">{box(f, fw, 11, not who)}<h2>{esc(t)}</h2><p>{esc(who or "your video")}</p></div>' for f, t, who in feed)
    side = "".join(f'<div class="side">{box(f, sw, 11, True)}{grey(f)}<h2>{esc(t)}</h2></div>' for f, t, _ in own)
    top, dark, white = -(-n // columns) * (round(w / shape) + 34 + gap) + gap, round(fw / shape) + 78, max(round(sw / shape), 56) + 36
    size = draw.compose(f"""<style>body{{width:{WIDE}px;background:#0f0f0f;font-family:Inter,'Anek Malayalam','Anek Devanagari','Anek Tamil',sans-serif}}
section{{display:flex;gap:{gap}px;padding:0 {gap}px;overflow:hidden}} .large{{flex-wrap:wrap;height:{top}px;padding-top:{gap}px;align-content:flex-start}} .pic{{position:relative;overflow:hidden;border-radius:8px;flex:none}}
.pic img{{width:100%;height:100%;object-fit:cover}} .pic b{{position:absolute;right:.6em;bottom:.6em;padding:.25em .4em;border-radius:.3em;background:#0f0f0fdd;color:#fff;line-height:1}}
h1{{font-size:22px;line-height:34px;font-weight:900;color:#ffe14a}} h2{{font-size:13px;line-height:17px;font-weight:600;color:#f1f1f1;margin-top:6px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}}
p{{font-size:11px;color:#aaa;margin-top:3px}} .feed{{height:{dark}px;padding-top:8px}} .white{{background:#fff;height:{white}px;padding-top:18px}} .side{{display:flex;gap:10px;flex:1}} .grey{{filter:grayscale(1)}} .side h2{{color:#0f0f0f;margin:0;-webkit-line-clamp:3}}</style>
<section class="large">{page}</section><section class="feed">{row}</section><section class="white">{side}</section>""", (WIDE, top + dark + white), p.work / "preview")
    Image.open(p.work / "preview.png").convert("RGB").save(p.home / "preview.jpg", quality=90)
    return size


def alike(a, b):
    small = lambda im: np.asarray(im.resize((24, 14), Image.BOX), float)
    return np.abs(small(a) - small(b)).mean()


def make(p, a):
    files, head = p.files(), p.head()
    if a.only:
        if missing := [n for n in a.only if n not in files]:
            die(f"there is no concept {', '.join(missing)}; there is {', '.join(files) or 'none'}")
        files = {n: files[n] for n in a.only}
    if not files:
        die(f"there are no concepts yet; write the first as {p.concepts / 'a_name.html'}")
    if len(files) > 6:
        die("more than six at once are too many to compare; name some with --only")
    if a.beside:
        have = p.work / "neighbours"
        if missing := [n for n in a.beside if not (have / f"{n}.png").is_file()]:
            die(f"the study has no video {', '.join(map(str, missing))}; take three of the numbers on _work/study.jpg")
        (have / "beside.json").write_text(json.dumps(a.beside[:3]))
    from pictures import Faces
    known, source, find_faces, made = p.json(p.known_file), p.text(), Faces(), p.json(p.made_file)
    bodies, shots, lines = {n: body_of(f) for n, f in files.items()}, {}, []
    with ThreadPoolExecutor(3) as pool:
        got = dict(zip(files, pool.map(lambda n: draw.photograph(n, bodies[n], head, p.pictures, known, p.work), files)))
    if not head.get("title"):
        lines.append("CHECK the brief has no title; words and picture cannot be judged without it")
    if "TODO" in p.brief.read_text(encoding="utf-8"):
        lines.append("CHECK there is still a TODO in brief.md")
    unchosen = [head.get(k) for k in ("ground", "accent")] == [draw.COLOURS[k] for k in ("ground", "accent")]
    for n, (both, found) in got.items():
        shots[n] = both[0]
        faces = [f["box"] for f in find_faces(both[1]) if f["box"][3] > .06 * both[1].height]
        said = draw.judge(found, both, head, source, faces)
        if unchosen and "--ground" not in bodies[n]:
            said.append("FIX   ground and accent are still the stand-in colours of an empty brief, which nobody chose. Write the channel's into brief.md, or a set from the table in references/thumbnail_drawing.md whose ground is rare on the study sheet")
        if not idea_of(files[n]):
            said.append("CHECK its first line does not say the idea: <!-- idea: what is seen, and which question it raises -->")
        if format_of(files[n]) not in FORMATS:
            said.append(f"CHECK its first line does not name its format: <!-- idea: ... | format: versus -->, one of {', '.join(FORMATS)}")
        if MANNEQUIN.search(bodies[n]):
            said.append('CHECK a mannequin stands where a person belongs. Ask for the photo, `pic --cut` it, and write <img src="img_me.png" face="..."> with the same three numbers; without a photo show a thing instead')
        if STAND_IN.search(bodies[n]):
            said.append("CHECK a `stand-in` holds the place of the user's own work. Say so beside the option, ask for the real picture, and put it there")
        lines += [f"{l[:5]} {n}: {l[6:]}" for l in said]
        made[n] = {"stamp": stamp(p, files[n], head), "broken": any(l.startswith("FIX") for l in said)}
    names = list(shots)
    for i, x in enumerate(names):
        for y in names[i + 1:]:
            if x[0] != y[0] and format_of(files[x]) == format_of(files[y]) not in ("", "free"):
                lines.append(f"CHECK {x} and {y} are both of the format {format_of(files[x])}; three options of three formats teach and offer more")
            if x[0] != y[0] and alike(shots[x], shots[y]) < 14:
                lines.append(f"CHECK {x} and {y} look nearly the same from afar; choose another idea or another layout for one of them")
    size = preview(p, shots, head)
    p.made_file.write_text(json.dumps(made), encoding="utf-8")
    print("\n".join(sorted(lines, key=lambda l: not l.startswith("FIX"))) or "No complaints from the measuring; now look.")
    print(f"{p.home / 'preview.jpg'} ({size[0]}x{size[1]}): {', '.join(names)}")
    print("NEXT  " + ("solve the FIX lines and `make` again" if any(l.startswith("FIX") for l in lines) else "look at preview.jpg, the smallest pictures first; improve and `make` again until you would click; then show it to the user and wait"))


def export(p, a):
    files, head, made = p.files(), p.head(), p.json(p.made_file)
    wanted = list(dict.fromkeys([a.pick, *a.test]))
    if len(wanted) > 3:
        die("YouTube tests at most three against each other")
    for n in wanted:
        if n not in files:
            die(f"there is no concept {n}; there is {', '.join(files)}")
        if n not in made or made[n]["stamp"] != stamp(p, files[n], head):
            die(f"{n} was changed after it was last drawn, or never drawn: `make --only {n}`, show it to the user, and export after their yes")
        if MANNEQUIN.search(body_of(files[n])) and not a.keep_mannequin:
            die(f"{n} still shows the mannequin, which only holds the place of a person. Put in the photo (pic --cut, then <img src=.. face=..> with the same numbers) or a thing, `make`, and show it again. Only if the user wants the wooden figure itself: --keep-mannequin")
        if STAND_IN.search(body_of(files[n])):
            die(f"{n} still shows a `stand-in` for the user's own work; an invented result must not go out. Put in the real picture, `make`, and show it again")
        if made[n]["broken"]:
            die(f"{n} still has FIX lines; solve them, `make`, and show it again")
    known, new = p.json(p.known_file), p.work / "final"
    shutil.rmtree(new, ignore_errors=True)
    new.mkdir()
    W, H = draw.FRAMES[head.get("frame") or "wide"]
    for i, n in enumerate(wanted):
        (im,), _ = draw.photograph(n + "_final", body_of(files[n]), head, p.pictures, known, p.work, 3, measure=False)
        if im.size != (W * 3, H * 3):
            die(f"the picture came out as {im.width}x{im.height}, not {W * 3}x{H * 3}; run it again")
        im.save(new / ("thumbnail.jpg" if i == 0 else f"thumbnail_test_{n}.jpg"), quality=93, subsampling=0, optimize=True)
    for f in sorted(new.iterdir()):
        old = p.home / f.name
        if old.is_file() and old.read_bytes() != f.read_bytes():
            k = 1
            while (kept := p.home / f"{old.stem}_old_{k}.jpg").exists():
                k += 1
            old.rename(kept)
            print(f"The earlier {f.name} is now {kept.name}")
        print(f"{old}: {W * 3}x{H * 3}, {f.stat().st_size / 1e6:.1f} MB")
        f.replace(old)
    p.write("picked", " ".join(wanted))
    used = "".join(body_of(f) for f in files.values())
    credits, spare = p.json(p.credits_file), [n for n, k in known.items() if n not in used and k["from"].startswith(("video", "web"))]
    for n in spare:                                                  # can be taken from the video or the web again
        (p.pictures / n).unlink(missing_ok=True)
        known.pop(n)
        credits.pop(n, None)
    if spare:
        p.known_file.write_text(json.dumps(known, indent=1, ensure_ascii=False), encoding="utf-8")
        if p.credits_file.is_file():
            p.credits_file.write_text(json.dumps(credits, indent=1, ensure_ascii=False), encoding="utf-8")
    shutil.rmtree(p.work)
    (p.home / "preview.jpg").unlink(missing_ok=True)
    print(f"Removed: _work/, preview.jpg{', ' + str(len(spare)) + ' unused pictures' if spare else ''}. Kept: brief, concepts, pictures, source")
    shown = "".join(body_of(files[n]) for n in wanted)
    for n, c in credits.items():
        if n in shown and c.get("credit"):
            print(f"CREDIT for the video description: {c['credit']}")


def next_step(p, a):
    head, files, made = p.head(), p.files(), p.json(p.made_file)
    final, picked = p.home / "thumbnail.jpg", head.get("picked") or "none"
    fresh = files and all(n in made and made[n]["stamp"] == stamp(p, f, head) for n, f in files.items())
    video = head.get("video")
    if final.is_file() and picked != "none" and not made:
        others = f", for the A/B test also {', '.join(picked.split()[1:])}" if len(picked.split()) > 1 else ""
        free = next(f"{picked[0]}{n}" for n in range(2, 99) if f"{picked[0]}{n}" not in files)
        print(f"Finished: {final} is concept {picked.split()[0]}{others}. For a change copy its file to a new letter such as {free}_name.html, change that, `make --only`, and show it. (SKILL.md, 'Changes later')")
        if not any(p.work.iterdir()):
            p.work.rmdir()
    elif files:
        drawn = [n for n in files if n in made and made[n]["stamp"] == stamp(p, files[n], head)]
        print(f"Concepts: {', '.join(files)}. " + ("All are made and up to date. If the user has seen preview.jpg, wait for their choice; if not, look at it, improve, show it. (flows/thumbnail.md, step 5)" if fresh
              else f"Up to date: {', '.join(drawn) or 'none'}. Run `make`. (flows/thumbnail.md, step 5)"))
    elif video and not (p.source / "transcript.txt").is_file():
        print("A video is named, but its words are not there: `watch`, or ask the user what it is about. (flows/thumbnail.md, step 2)")
    elif "TODO" in p.brief.read_text(encoding="utf-8"):
        print("The brief is not filled in yet. " + ("" if (p.work / "study.jpg").is_file() else "`study` was not run either. ") + "(flows/thumbnail.md, steps 2 to 4)")
    else:
        print("The brief is there: ask the user for what is missing, then draw three concepts. (flows/thumbnail.md, steps 4 and 5)")
    pics = sorted(f.name for f in p.pictures.glob("*") if f.suffix != ".json")
    if pics:
        print("pictures/: " + ", ".join(pics))


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="do", required=True)
    def command(name):
        c = sub.add_parser(name)
        c.add_argument("--dir", required=True, help="the folder of the video or project")
        return c
    c = command("start")
    c.add_argument("--title", default="")
    c.add_argument("--source", nargs="+", default=[])
    c.add_argument("--frame", choices=list(draw.FRAMES), default="wide")
    c.add_argument("--name", help="the tool, game or product that viewers search for, if there is one")
    c.add_argument("--length", help="running time, such as 12:40")
    c.add_argument("--kit")
    c.add_argument("--brand", help="folder with brand.css; brand/ of the project is found by itself when neither --kit nor --like is given; none switches it off")
    c.add_argument("--like", help="the folder of an earlier thumbnail whose colours and typefaces are wanted")
    c = command("study")
    c.add_argument("words", nargs="*")
    c.add_argument("--channel")
    c.add_argument("--small", action="store_true", help="only channels whose videos usually have under 5,000 views")
    c = command("watch")
    c.add_argument("--video", required=True)
    c.add_argument("--language", help="only if it is recognised wrongly")
    c.add_argument("--transcript")
    c = command("look")
    c.add_argument("--at")
    c.add_argument("--faces", action="store_true")
    for name in ("pic", "find"):
        c = command(name)
        c.add_argument("--as", dest="name")
        c.add_argument("--cut", action="store_true")
        c.add_argument("--cut-all", action="store_true")
        c.add_argument("--crop")
        c.add_argument("--light", type=float, default=1)
        if name == "pic":
            c.add_argument("--from", dest="file")
            c.add_argument("--at")
        else:
            c.add_argument("words", nargs="*")
            c.add_argument("--get")
    c = command("make")
    c.add_argument("--only", nargs="+")
    c.add_argument("--beside", nargs="+", type=int, help="numbers on study.jpg: the three videos shown beside yours in the preview")
    c = command("export")
    c.add_argument("--pick", required=True)
    c.add_argument("--test", nargs="+", default=[])
    c.add_argument("--keep-mannequin", action="store_true", help="only if the user wants the wooden figure in the final picture")
    command("next")
    a = ap.parse_args()
    if a.do == "start":
        return start(a)
    p = Place(a.dir).need()
    {"study": one_study, "watch": watch, "look": look, "pic": pic, "find": find, "make": make, "export": export, "next": next_step}[a.do](p, a)


if __name__ == "__main__":
    main()
