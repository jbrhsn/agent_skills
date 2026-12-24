"""Thumbnails for a video: choose the face, cut it out, build the concepts, and look at them as small as viewers see them.

  thumb.py start --dir VIDEO [--title "..."] [--frame vertical]       the folder and a storyboard to fill in, in the film's colours
  thumb.py faces --dir VIDEO [--video FILE] [--from 50 --to 62]       sharp moments of the presenter, close up, with their times
  thumb.py cut   --dir VIDEO --at 58.4 --as img_me_smile.png          the person alone, large, with the light of a thumbnail
  thumb.py make  --dir VIDEO                                          the finished pictures, their checks, and preview.jpg
  thumb.py next  --dir VIDEO                                          where the thumbnails stand and what comes next
"""
import argparse
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

from frames import VIDEO as FILMS, font, grab, probe, sheet
from repo_env import die, ffmpeg_path, repo_root, video_facts
from stills import draw, head_of, meet, rgb, stands_out, words_at

FRAMES = {"landscape": (3840, 2160), "vertical": (2160, 3840)}
WORDS, SIZE, CONTRAST, LIMIT = 4, 9, 4.5, 2_000_000    # words in all, % of the height, luminance ratio, bytes YouTube takes from every account
BADGE = {"landscape": (85, 85), "vertical": (100, 78)}   # right of and below this YouTube lays the running time (or, on a Short, its buttons)


class Place:
    def __init__(self, video):
        self.video = Path(video).resolve()
        if not self.video.is_dir():
            die(f"there is no folder {self.video}")
        self.root, self.home = repo_root(), self.video / "thumbnail"
        self.board, self.make = self.home / "storyboard", self.home / "production"
        self.assets, self.work = self.board / "assets", self.home / "_work"
        self.ff = ffmpeg_path(self.root)

    def ready(self):
        if not (self.board / "storyboard.md").is_file():
            die(f"run `start --dir {self.video}` first")


def source(p, given):
    """The footage: what was named, or the cut film in full size, without its graphics."""
    if given:
        f = Path(given)
        f = f if f.is_file() else p.video / given
        if not f.is_file():
            die(f"there is no file {given}")
        return f
    cut = p.video / "edit" / "_work" / "cut.mp4"
    if cut.is_file():
        return cut
    raw = sorted(f for f in (p.video / "raw").glob("*") if f.suffix.lower() in FILMS) if (p.video / "raw").is_dir() else []
    die("name the footage with --video; take the camera's own file, not the finished film with its graphics" + (f". In raw/: {', '.join(f.name for f in raw)}" if raw else ""))


# ---------------------------------------------------------------- start

def start(p, a):
    file = p.board / "storyboard.md"
    if file.is_file():
        die(f"{file} is there already; edit it, or move it away to begin again")
    film = p.video / "storyboard" / "storyboard.md"
    known = {k: v.replace("\0", "#") for k, v in head_of(film).items()}
    kit = p.root / "assets" / "kits" / video_facts(p.video).get("kit", "") / "kit.json"
    if not known and kit.is_file():               # the channel's look, if the video has no storyboard
        known = json.loads(kit.read_text(encoding="utf-8"))["settings"]
    keep = {k: v for k, v in known.items() if k.startswith(("color-", "font-")) or k == "look"}
    keep = {"look": "line", "color-ground": "#101418", "color-ink": "#FFFFFF", "color-accent": "#FFC83D", **keep}
    w, h = FRAMES[a.frame]
    head = [f"title: {a.title or known.get('title') or p.video.name}", f"format: {w}x{h}", "fps: 30", "voiceover: none", "music: none", "captions: off",
            *(f'{k}: "{v}"' if v.startswith("#") else f"{k}: {v}" for k, v in keep.items())]
    p.assets.mkdir(parents=True, exist_ok=True)
    file.write_text("---\n" + "\n".join(head) + "\n---\n\n# Thumbnails\n\n## Look\n\nSilence is meant: these are still pictures, one beat for each concept.\n\n"
                    "## Assets\n\n| file | what | how |\n|---|---|---|\n", encoding="utf-8")
    print(f"Wrote {file}: add one beat for each concept above `## Assets` (references/thumbnail_concepts.md shows a whole one).")
    print("Colours and fonts: " + (f"from {film if film.is_file() else kit}" if len(keep) > 4 and known else "defaults, because there is no film storyboard; change them to the video's"))
    old = sorted(f.name for f in (p.video / "storyboard" / "assets").glob("img_*")) if film.is_file() else []
    if old:
        print(f"{len(old)} pictures of the film (img_*) lie in {p.video / 'storyboard' / 'assets'}; copy the ones a concept needs into {p.assets}")


# ---------------------------------------------------------------- the face

def sharp(im):
    """How crisp a picture is where it is not noise: the strength of its edges after a slight blur."""
    g = ndimage.gaussian_filter(np.asarray(im.convert("L"), np.float32), 1)
    return float(ndimage.laplace(g).var())


def crispest(p, film, at, reach=0.07, fps=30):
    """The sharpest frame around a moment; a hand or a head in motion is soft in one frame and clear in the next."""
    times = [at + i / fps for i in range(round(-reach * fps), round(reach * fps) + 1) if at + i / fps >= 0]
    shots = [(t, im) for t in times if (im := grab(p.ff, film, t))]
    if not shots:
        die(f"there is no picture at {at:g}s of {film.name}")
    return max(shots, key=lambda s: sharp(s[1].crop((s[1].width // 5, 0, s[1].width * 4 // 5, s[1].height * 3 // 4))))


def cutter(p, size="normal"):
    import person
    return person, person.Cutter(p.root, size)


def faces(p, a):
    p.ready()
    film = source(p, a.video)
    long = probe(p.ff, film)["length"]
    first, last = max(0, a.start), min(long - 0.1, a.end or long)
    if last <= first:
        die(f"{film.name} is {long:.1f}s long; --from and --to must lie in it")
    n = 24
    step = (last - first) / n
    person, cut = cutter(p, "fast")
    shots = []
    for i in range(n):
        spots = [first + (i + k) * step for k in (0.2, 0.5, 0.8)]
        got = [(t, im) for t in spots if (im := grab(p.ff, film, t, width=960))]
        for t, im in sorted(got, key=lambda s: -sharp(s[1]))[:1]:
            box = person.face(cut(np.asarray(im)))
            if not box:
                continue
            x, y, w, h = (v / 100 for v in box)
            mid, tall = (x + w / 2) * im.width, 1.35 * h * im.height
            left, top = mid - tall / 2, (y + h / 2) * im.height - tall / 2
            shots.append((t, im.crop([round(v) for v in (left, top, left + tall, top + tall)])))
    if not shots:
        die("no person was found; give another --video, or make a thumbnail without a face")
    p.work.mkdir(parents=True, exist_ok=True)
    out = p.work / "faces.jpg"
    s = sheet(shots, out, labels=[f"{t:.1f}s" for t, _ in shots])
    print(f"{out}: {len(shots)} moments of {film.name} (about {s['tokens']} tokens). Times are those of this file, for `cut --at`.")
    print("Closer to a good one: `faces --from T-1 --to T+1`.")


def cut_out(p, a):
    p.ready()
    if not re.fullmatch(r"img_[a-z0-9_]+\.png", a.name):
        die("--as must look like img_me_smile.png")
    out, film = p.assets / a.name, source(p, a.video)
    if out.is_file() and not a.again:
        die(f"{out} is there already; choose another name, or add --again to replace it")
    person, cut = cutter(p, "fine")
    t, im = crispest(p, film, a.at)
    f = np.asarray(im)
    al = cut(f)
    box = person.face(al)
    if not box:
        die(f"no person was found at {a.at:g}s")
    me, al = person.tone(person.pure(f, al), a.light, 1.08, a.colour), person.tight(al)
    ys, xs = np.where(al > 0.02)
    pad = round(0.05 * im.height)
    x0, x1, y0, y1 = max(0, xs.min() - pad), min(im.width, xs.max() + pad), max(0, ys.min() - pad), ys.max() + 1
    big = max(1, round(1.9 * 2160 / im.height))                                      # large enough to fill a 4K frame
    pic = Image.fromarray(np.dstack([me, (al * 255).astype(np.uint8)])[y0:y1, x0:x1])
    pic = pic.resize((pic.width * big, pic.height * big), Image.LANCZOS)
    rgb = pic.convert("RGB").filter(ImageFilter.UnsharpMask(2.2 * big, 70, 2))
    rgb.putalpha(pic.getchannel("A"))
    if a.rim:
        alpha = np.asarray(rgb.getchannel("A"), np.float32) / 255
        glow = np.clip(ndimage.gaussian_filter(alpha, 11 * big) * 0.75 + ndimage.gaussian_filter(alpha, 2.5 * big) * 0.5, 0, 0.85)
        back = Image.new("RGBA", rgb.size, a.rim)
        back.putalpha(Image.fromarray((glow * 255).astype(np.uint8)))
        back.alpha_composite(rgb)
        rgb = back
    rgb.save(out)
    W, H = x1 - x0, y1 - y0
    fx, fy, fw, fh = ((box[0] / 100 * im.width - x0) / W, (box[1] / 100 * im.height - y0) / H, box[2] / 100 * im.width / W, box[3] / 100 * im.height / H)
    note = p.work / "faces.json"
    p.work.mkdir(parents=True, exist_ok=True)
    known = json.loads(note.read_text()) if note.is_file() else {}
    known[a.name] = {"face": [round(v, 4) for v in (fx, fy, fw, fh)], "shape": W / H, "edges": [bool(x0 == 0 and al[:, 0].max() > 0.5), bool(x1 == im.width and al[:, -1].max() > 0.5)]}
    note.write_text(json.dumps(known, indent=1))
    fw_, fh_ = map(int, head_of(p.board / "storyboard.md")["format"].split("x"))
    wide = lambda h: W / H * h * fh_ / fw_
    print(f"{out}: the sharpest moment near {a.at:g}s is {t:.2f}s")
    mid = fx + fw / 2
    for side, at in (("right", 76), ("left", 24)) if fw_ > fh_ else (("middle", 50),):
        h, top = (96, 5) if fw_ > fh_ else (60, 40)
        w = wide(h)
        left = at - mid * w
        print(f"Standing {side}: box `{left:.0f} {top} {w:.0f} {h}`; the head then covers x {left + fx * w:.0f}-{left + (fx + fw) * w:.0f}, y {top + fy * h:.0f}-{top + (fy + fh) * h:.0f}, and the shoulders below it reach from x {max(0, left):.0f} to {min(100, left + w):.0f}")
    print("Other sizes that keep its shape, width x height: " + ", ".join(f"{wide(h):.1f} x {h}" for h in (80, 95, 110, 125)) + ". Let y + height be 100 or more, so the body leaves through the bottom edge.")
    print(f"The face fills {100 * fh:.0f}% of the picture's height, from {100 * fy:.0f}% down, and its middle is at {100 * (fx + fw / 2):.0f}% of the width.")
    for side, touched in zip(("left", "right"), known[a.name]["edges"]):
        if touched:
            print(f"NOTE  the {side} shoulder was cut by the camera's frame: put that side at the {side} edge of the thumbnail or behind something.")


# ---------------------------------------------------------------- make

def judge(p, data, b, im):
    notes, frame = [], "landscape" if im.width > im.height else "vertical"
    say = lambda text: notes.append(f"CHECK {b['title']}: {text}")
    texts = [l for l in b["layers"] if l["kind"] == "text"]
    said = re.findall(r"[^\W_]+(?:['’.,][^\W_]+)*", " ".join(re.sub(r"<br>|\*", " ", l["content"]) for l in texts))
    if len(said) > WORDS:
        say(f"{len(said)} words ({' '.join(said)}); at most {WORDS} can be read while scrolling")
    title = set(re.findall(r"\w+", data["title"].lower()))
    if said and sum(w.lower() in title for w in said) > len(said) / 2:
        say(f'"{" ".join(said)}" repeats the title "{data["title"]}"; the text should add to it')
    known = json.loads((p.work / "faces.json").read_text()) if (p.work / "faces.json").is_file() else {}
    heads = []
    for l in b["layers"]:
        k = known.get(l["content"])
        if not k:
            continue
        x, y, w, h = l["box"]
        shape = w * im.width / (h * im.height)                                          # a picture keeps its shape and sits in the middle of its box
        if shape > k["shape"]:
            x, w = x + w / 2 * (1 - k["shape"] / shape), w * k["shape"] / shape
        else:
            y, h = y + h / 2 * (1 - shape / k["shape"]), h * shape / k["shape"]
        fx, fy, fw, fh = k["face"]
        heads.append([x + fx * w, y + fy * h, fw * w, fh * h])
        if y + h < 99.5:
            say(f"`{l['name']}` ends at {y + h:.0f}% of the height; the body must reach the bottom edge or it floats")
        if heads[-1][1] < 0:
            say(f"the top of the head of `{l['name']}` is cut off")
        if heads[-1][3] < 35 and frame == "landscape":
            say(f"the face of `{l['name']}` is {heads[-1][3]:.0f}% of the height; below about 35% its expression is lost on a phone")
        for side, touched, off in zip(("left", "right"), k["edges"], (x > 0.5, x + w < 99.5)):
            if touched and off:
                say(f"the {side} shoulder of `{l['name']}` ends in a straight line inside the picture; move it to the {side} edge")
    bx, by = BADGE[frame]
    for l in texts:
        size = float(l["style"].get("size", 5))
        if size < SIZE:
            say(f"`{l['name']}` has size {size:g}; below {SIZE} it cannot be read on a phone")
        fill = l["style"].get("fill", "ink")
        colour = data["palette"].get(fill, data["palette"]["ink"])
        place, ground = words_at(im, l["box"], rgb(colour))
        if not place:
            say(f"`{l['name']}` cannot be seen in the picture; something covers it, or its colour is that of the ground")
            continue
        if place[0] + place[2] > bx and place[1] + place[3] > by or frame == "vertical" and place[1] + place[3] > by:
            say(f"`{l['name']}` reaches under " + ("the running time at the bottom right" if frame == "landscape" else "the app's buttons at the bottom"))
        if any(meet(place, h) for h in heads):
            say(f"`{l['name']}` lies on the face")
        if ground is not None:
            ratio = stands_out(rgb(colour), ground)
            if ratio < CONTRAST:
                say(f"`{l['name']}` stands out only {ratio:.1f} to 1 from what is behind it; {CONTRAST} is the least")
    return notes


def save(im, file):
    for q in range(95, 60, -4):
        im.save(file, quality=q, subsampling=0 if q > 84 else 2, optimize=True)
        if file.stat().st_size < LIMIT:
            return
    die(f"{file.name} does not get under 2 MB; a very noisy picture is the usual reason")


def preview(p, title, shots, long):
    """Each concept large, and as small as in the suggestions, on YouTube's dark and light page with title and running time."""
    tall = shots[0][1].height > shots[0][1].width
    big = (300, 533) if tall else (720, 405)
    small = [(100, 178), (60, 107)] if tall else [(336, 189), (168, 94)]
    row, wide = big[1] + 34, 1500
    page = Image.new("RGB", (wide, row * len(shots)), "#777777")
    pen = ImageDraw.Draw(page)
    for i, (name, im) in enumerate(shots):
        y = i * row
        pen.text((8, y + 6), name, fill="white", font=font(18))
        page.paste(im.resize(big, Image.LANCZOS), (8, y + 30))
        for k, (ground, ink) in enumerate((("#0F0F0F", "#F1F1F1"), ("#FFFFFF", "#0F0F0F"))):
            x = big[0] + 24 + k * 372
            pen.rectangle((x, y + 30, x + 360, y + 30 + big[1]), fill=ground)
            top = y + 40
            for w, h in small:
                page.paste(im.resize((w, h), Image.LANCZOS), (x + 12, top))
                if not tall:
                    pen.rectangle((x + 12 + w - 34, top + h - 19, x + 12 + w - 4, top + h - 4), fill="#000000")
                    pen.text((x + 12 + w - 31, top + h - 18), long, fill="white", font=font(11))
                pen.text((x + 12, top + h + 4), title[:44] + ("…" if len(title) > 44 else ""), fill=ink, font=font(14))
                top += h + 34
    p.work.mkdir(parents=True, exist_ok=True)
    page.save(p.home / "preview.jpg", quality=90)


def make(p, a):
    p.ready()
    data, found, picture = draw(p.board, p.make)
    shots, notes, w, h = [], found, *data["size"]
    if (w, h) not in FRAMES.values():
        die(f"format is {w}x{h}; a thumbnail is 3840x2160, for a Short 2160x3840")
    for b in data["beats"]:
        im = picture(b)
        file = p.home / f"thumbnail_{chr(96 + b['n'])}.jpg"
        save(im, file)
        notes += judge(p, data, b, im)
        shots.append((f"{chr(64 + b['n'])}: {b['title']}", im))
        print(f"{file}  {im.width}x{im.height}, {file.stat().st_size / 1e6:.1f} MB")
    if len(shots) < a.options:
        notes.append(f"CHECK there {'is' if len(shots) == 1 else 'are'} {len(shots)} of {a.options} options; the user always chooses between three. If they asked for fewer: `make --options {len(shots)}`")
    film = next((f for f in (p.video / "production" / "final.mp4", p.video / "production" / "draft.mp4") if f.is_file()), None)
    sec = round(probe(p.ff, film)["length"]) if film else 0
    preview(p, data["title"], shots, f"{sec // 60}:{sec % 60:02d}")
    print("\n".join(notes) if notes else "All checks passed.")
    print(f"Look at {p.home / 'preview.jpg'}: large, and as small as in YouTube's lists.")


def next_step(p, a):
    file, seo = p.board / "storyboard.md", p.video / "youtube_seo.md"
    beats = re.findall(r"^## Beat \d+: (.*)$", file.read_text(encoding="utf-8"), re.M) if file.is_file() else []
    done = [f for f in sorted(p.home.glob("thumbnail_?.jpg"))] if beats else []
    old = done and min(f.stat().st_mtime for f in done) < max(f.stat().st_mtime for f in [file, *p.assets.glob("*")])
    print(f"{p.video}\n- concepts: " + (", ".join(beats) or ("in youtube_seo.md, not laid out yet" if seo.is_file() else "none yet")))
    faces_ = len(list(p.assets.glob("img_me*.png")))
    print(f"- {len(done)} thumbnails made" + (", but storyboard.md or a picture has a later date" if old else "") + f", {faces_} cut-outs of the presenter")
    print("\nNEXT  " + ("step 2: choose three concepts, then `start`" if not file.is_file() else "step 3: the face, then one beat for each concept in storyboard.md" if not beats else
                         "step 4: `make`" if len(done) < len(beats) or old else "step 4: the user chooses on preview.jpg; collect all changes, then `make` once more"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "faces", "cut", "make", "next"):
        q = sub.add_parser(name)
        q.add_argument("--dir", required=True, help="the video's folder")
        if name == "start":
            q.add_argument("--title")
            q.add_argument("--frame", choices=FRAMES, default="landscape")
        if name in ("faces", "cut"):
            q.add_argument("--video")
        if name == "faces":
            q.add_argument("--from", dest="start", type=float, default=0)
            q.add_argument("--to", dest="end", type=float)
        if name == "make":
            q.add_argument("--options", type=int, default=3, help="how many the user asked for, if not three")
        if name == "cut":
            q.add_argument("--at", type=float, required=True)
            q.add_argument("--as", dest="name", required=True)
            q.add_argument("--light", type=float, default=1.12)
            q.add_argument("--colour", type=float, default=1.06)
            q.add_argument("--rim", help='a glow around the person, for example "#4F7DFF"')
            q.add_argument("--again", action="store_true")
    a = ap.parse_args()
    {"start": start, "faces": faces, "cut": cut_out, "make": make, "next": next_step}[a.cmd](Place(a.dir), a)


if __name__ == "__main__":
    main()
