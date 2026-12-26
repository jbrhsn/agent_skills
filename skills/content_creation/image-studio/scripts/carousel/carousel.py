"""Carousels for LinkedIn and Instagram: slides.md holds the words and pictures, this script places, draws and checks them.

  carousel.py start --dir DIR --title "..." --for linkedin instagram [--look whiteboard | --kit NAME | --brand DIR] [--source FILE ...] [--handle @name]
  carousel.py make  --dir DIR          draw everything that changed, check it, write preview.jpg and, once a cover is chosen, the slides
  carousel.py clean --dir DIR          after the user's yes: remove everything that can be made again
  carousel.py next  --dir DIR          where the carousel stands and what comes next
"""
import argparse
import copy
import hashlib
import json
import math
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "shared"))
import brand as shared
from draw import draw, light, rgb, stands_out, words_at
from setup import die, repo_root, tools_dir

W, H = 1080, 1350
LOOKS = {                                                      # the colours of each look; its typefaces are in draw.py
    "whiteboard": {"ground": "#FDFDFB", "ink": "#22252B", "ai": "#C26A00", "alone": "#1F5FBF", "quiet": "#6F6C66", "paper": "#FFFFFF"},
    "paper": {"ground": "#E9DFC9", "ink": "#22252B", "ai": "#C26A00", "alone": "#1F5FBF", "quiet": "#6F6C66", "paper": "#FFFFFF", "sun": "#E9B44C"},
    "editorial": {"ground": "#F3EEE4", "ink": "#17140F", "ai": "#D9481C", "alone": "#1D4ED8", "quiet": "#6F695F", "paper": "#FFFFFF"},
}
BRAND = {"ground": "light.surface", "ink": "light.on-surface", "ai": "light.brand-shape", "alone": "secondary", "quiet": "light.muted", "sun": "tertiary"}    # colours of brand.json
LEFT = {"editorial", "line"}                                   # looks whose words start at the left edge; the others are centred
PLATFORMS = json.loads((Path(__file__).resolve().parent / "platforms.json").read_text(encoding="utf-8"))   # what each platform takes
COVER_WORDS, SLIDE_WORDS = 8, 35                                # words in a cover's headline, words on a slide
GRID = 100 * (1 - 0.75 * H / W) / 2                            # the strip on each side that the 3:4 profile grid cuts off, in %
# where a layer goes when its box is empty, and its style: (box, style); `pic` and `body` move when the other is missing
COVER = {"kick": ("8 8 84 6", "size=3.4; fill=quiet; weight=700"), "head": ("8 14 84 33", "size=9.4; fill=ink; font=display; weight=800"),
         "body": ("8 47 84 9", "size=3.8; fill=ink"), "pic": ("10 49 80 38", "")}
SLIDE = {"kick": ("8 8 84 6", "size=3.4; fill=quiet; weight=700"), "head": ("8 14 84 18", "size=6; fill=ink; font=display; weight=800"),
         "pic": ("10 33 80 39", ""), "body": ("8 74 84 15", "size=4.4; fill=ink")}
LETTER = {"whiteboard": (0.44, 0.44), "editorial": (0.52, 0.56), "paper": (0.64, 0.55)}      # width of the letters of headline and body as a share of their height
OTHER = (0.64, 0.6)
BODY = "8 34 84 52"                                            # where the text goes on a slide without a picture
KINDS = r"text|rect|circle|line|image|bars|trend|chat|arrow|figure"
NUMBERS = {w: i for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split())}
TENS = {w: 10 * i for i, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}


class Place:
    def __init__(self, folder):
        self.folder = Path(folder).resolve()
        self.root, self.home = repo_root(), self.folder / "carousel"
        self.slides, self.post, self.preview = self.home / "slides.md", self.home / "post.md", self.home / "preview.jpg"
        older = self.home / "storyboard" / "assets"            # where carousels made before December 2026 keep them
        self.pictures = older if older.is_dir() else self.home / "pictures"
        self.work = self.home / "_work"

    def out(self, head, platform):
        """Where the finished files go; carousels made before platforms had a name keep their slides beside slides.md."""
        return self.home / platform if head.get("for") else self.home


def tokens(w, h):
    """What a picture costs to look at."""
    return math.ceil(w / 28) * math.ceil(h / 28)


def head_of(text):
    """The settings between the two lines of ---."""
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    lines = [l.partition(":") for l in m[1].splitlines() if ":" in l] if m else []
    return {k.strip(): re.sub(r"\s#.*", "", re.sub(r'^\s*"([^"]*)".*', r"\1", v)).strip() for k, _, v in lines}


def rows_of(text):
    """The lines of the first table, without its head."""
    lines = [l.strip() for l in text.splitlines() if l.strip().startswith("|")]
    return [[c.strip() for c in l.strip("|").split("|")] for l in lines[2:]]


def platforms_of(head):
    """The platforms this carousel is for; one without the setting was made for Instagram."""
    return [x for x in re.split(r"[\s,]+", head.get("for", "instagram").lower()) if x]


def names_of(platforms):
    return " and ".join(PLATFORMS[x]["name"] for x in platforms)


def read(p):
    """(settings, covers {letter: slide}, slides [slide]); a slide is {name, title, where, rows}."""
    if not p.slides.is_file():
        die(f"run `start --dir {p.folder}` first")
    text, bad = p.slides.read_text(encoding="utf-8"), []
    head = head_of(text)
    if not head:
        die(f"{p.slides} has no settings between two lines of ---")
    covers, slides = {}, []
    for m in re.finditer(r"^## +(.+?) *$\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        c, s = re.fullmatch(r"Cover ([A-Z]): *(.+)", m[1]), re.fullmatch(r"Slide (\d+)(?: \((\w+)\))?: *(.+)", m[1], re.I)
        if not c and not s:
            bad.append(f"'## {m[1]}' is neither '## Cover A: what it shows' nor '## Slide 2: what it says' (or '## Slide 8 (linkedin): ...' for a slide that is different there)")
            continue
        one = {"name": f"Cover {c[1]}" if c else f"Slide {s[1]}" + (f" ({s[2].lower()})" if s[2] else ""), "title": c[2] if c else s[3], "number": int(s[1]) if s else 1, "only": s[2].lower() if s and s[2] else "", "rows": rows_of(m[2]), "cover": bool(c)}
        if c:
            covers[c[1]] = one
        else:
            slides.append(one)
        for r in one["rows"]:
            if len(r) != 5:
                bad.append(f"{one['name']}: the row `{' | '.join(r)}` has {len(r)} cells instead of 5: layer, kind, content, box, style")
        one["rows"] = [r for r in one["rows"] if len(r) == 5]
        names = [r[0] for r in one["rows"]]
        bad += [f"{one['name']}: two layers are called `{n}`" for n in dict.fromkeys(names) if names.count(n) > 1]
        if not one["rows"]:
            bad.append(f"{one['name']} has no table")
    own = [s for s in slides if s["only"]]
    slides = [s for s in slides if not s["only"]]
    wrong = [x for x in platforms_of(head) if x not in PLATFORMS]
    if wrong or not platforms_of(head):
        bad.append(f"for: {head.get('for')} is not known; use {', '.join(PLATFORMS)}, one or more")
    for s in own:
        if s["only"] not in platforms_of(head):
            bad.append(f"{s['name']}: this carousel is for {', '.join(platforms_of(head))}")
        elif s["number"] not in range(2, len(slides) + 2):
            bad.append(f"{s['name']} replaces slide {s['number']} on that platform, but there is no '## Slide {s['number']}: ...'")
    if [s["name"] for s in slides] != [f"Slide {i}" for i in range(2, len(slides) + 2)]:
        bad.append("slides are numbered '## Slide 2: ...', '## Slide 3: ...' and so on; the cover is slide 1. Found: " + ", ".join(s["name"] for s in slides))
    bad += [f"the settings have no {k}" for k in ("color-ground", "color-ink") if k not in head]
    bad += [f"{k}: {v} is not a colour such as \"#1A2B3C\"" for k, v in head.items() if k.startswith("color-") and not re.fullmatch(r"#[0-9a-fA-F]{6}", v)]
    if not head.get("cover"):
        bad.append("the settings have no `cover:`; write `cover: none` until the user has chosen, then `cover: A`")
    if head.get("cover") == "none":
        del head["cover"]
    if head.get("cover") and head["cover"] not in covers:
        bad.append(f"cover: {head['cover']} is chosen, but there is only " + (", ".join(covers) or "none"))
    if not covers:
        bad.append("there is no '## Cover A: ...'")
    if bad:
        die("slides.md:\n" + "\n".join(f"FIX    {b}" for b in bad))
    head["own"] = own
    return head, covers, slides


# ---------------------------------------------------------------- start

def kit_of(p, name):
    folder = p.root / "assets" / "kits" / name
    if not (folder / "kit.json").is_file():
        die(f"there is no kit `{name}`; there are: {', '.join(sorted(f.parent.name for f in folder.parent.glob('*/kit.json'))) or 'none'}")
    return folder, json.loads((folder / "kit.json").read_text(encoding="utf-8"))["settings"]


def start(p, a):
    if p.slides.is_file():
        die(f"{p.slides} is there already; edit it, or use another folder")
    try:
        css = shared.find(p.folder, a.brand) if a.brand or not (a.kit or a.look) else None
        colours, faces = shared.values(css) if css else ({}, {})
    except shared.NoBrand as e:
        die(str(e))
    if bool(a.kit) + bool(a.look) + bool(css) != 1:
        die(f"say how it looks, in one way: --look {', '.join(LOOKS)}, or --kit NAME, or --brand DIR" + ("" if css else " (there is no brand/ folder in this project)"))
    media, known = None, {"look": a.look, **{f"color-{k}": v for k, v in LOOKS.get(a.look, {}).items()}}
    if css:
        known = {"look": "line", **{f"color-{k}": colours[v] for k, v in BRAND.items() if colours.get(v)}}
    if a.kit:
        folder, known = kit_of(p, a.kit)
        media = folder / "media"
    sources = []
    for s in a.source or []:
        f = next((f for f in (Path(s), p.folder / s) if f.is_file()), None) or die(f"there is no file {s}")
        sources.append(str(f.resolve().relative_to(p.folder)) if f.resolve().is_relative_to(p.folder) else str(f.resolve()))
    keep = {k: v for k, v in known.items() if k.startswith(("color-", "font-")) or k == "look"}
    keep.setdefault("look", "line")
    keep.setdefault("color-quiet", keep.get("color-soft") or keep["color-ink"])
    head = {"title": " ".join(a.title.split()), "for": ", ".join(dict.fromkeys(a.platforms)), "source": ", ".join(sources) or "none", "handle": a.handle or "none", "cover": "none", **keep}
    p.pictures.mkdir(parents=True, exist_ok=True)
    for k, name in faces.items():
        if shared.bring_font(css, name, p.pictures) or (tools_dir() / "fontsource" / re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")).is_dir():
            head[f"font-{k}"] = name
        else:
            print(f"NOTE  the brand's typeface {name} has no file in {css.parent / 'fonts'}; the usual one is used. Tell the user.")
    if css:
        shared.tell(css, print)
    ground = media and media / "img_ground.png"
    if ground and ground.is_file():                          # the ground of the channel, behind every slide
        shutil.copy2(ground, p.pictures / ground.name)
        head["backdrop"] = ground.name
    p.slides.write_text("---\n" + "\n".join(f'{k}: "{v}"' if v.startswith("#") else f"{k}: {v}" for k, v in head.items()) + "\n---\n", encoding="utf-8")
    print(f"Wrote {p.slides} with colours and fonts of {f"the kit {a.kit}" if a.kit else "the brand" if css else f"the look {a.look}"}.\nColours: {', '.join(k[6:] for k in keep if k.startswith('color-'))}")
    if media and (n := len(list(media.glob("img_*")))):
        print(f"{n} pictures (img_*) lie in {media}; copy those you need into {p.pictures}")
    if not sources:
        print("NOTE  no --source: numbers on the slides cannot be checked. If the user gave a text, name it in `source:`")
    print("NEXT  read references/carousel_writing.md, then write three covers and the words of all slides into slides.md, and run `make`")


# ---------------------------------------------------------------- slides.md -> layers with a place and a style

def height_of(text, size, wide, letter):
    """How high words of this size stand, in % of the height, in a box this wide; None if a word is wider than the box."""
    room, lines = wide / 100 * W / (size / 100 * H * letter), 0
    for part in re.sub(r"\*", "", text).split("<br>"):
        used, lines = 0, lines + 1
        for word in part.split():
            if len(word) > room:
                return None
            if used and used + 1 + len(word) > room:
                lines, used = lines + 1, 0
            used += len(word) + bool(used)
    return lines * size * 1.17


def text_sizes(covers, slides, look):
    """The largest size at which the words fit: each cover its own, all slides together one, so that nothing jumps while swiping."""
    heads, bodies = LETTER.get(look, OTHER)

    def largest(name, group, size, least, letter):
        for x in group:
            row = next((r for r in x["rows"] if r[0] == name), None)
            if row and "size=" not in row[4]:
                box = [float(v) for v in (row[3] or x["places"][name][0]).split()]
                while size > least and (height_of(row[2], size, box[2], letter) or 999) > box[3]:
                    size = round(size - 0.2, 1)
        for x in group:
            x[name] = size
    for c in covers:
        largest("head", [c], 9.6, 6, heads)
        largest("body", [c], 4.2, 3.4, bodies)
    largest("head", slides, 6.2, 4.4, heads)
    with_pic = [any(r[0] == "pic" for r in s["rows"]) for s in slides]
    below = round(slides[0]["head"] - 0.6, 1) if slides else 0           # the text stays smaller than the headline
    largest("body", [s for s, p in zip(slides, with_pic) if p], min(4.4, below), 3.4, bodies)
    largest("body", [s for s, p in zip(slides, with_pic) if not p], min(5.4, below), 3.4, bodies)


def readable(colour, ink, ground, least=6):
    """The colour, moved towards the ink until small letters in it can be read."""
    c, to = np.array(rgb(colour), float), np.array(rgb(ink), float)
    for _ in range(20):
        a, b = light(c), light(rgb(ground))
        if (max(a, b) + 0.05) / (min(a, b) + 0.05) >= least:
            break
        c += (to - c) * 0.12
    return "#" + "".join(f"{round(v):02X}" for v in c)


def style_of(default, own):
    """`size=6; fill=ink` with the slide's own settings laid over it."""
    parts = lambda s: dict(x.strip().split("=", 1) for x in s.split(";") if x.strip())
    return "; ".join(f"{k}={v}" for k, v in {**parts(default), **parts(own)}.items())


def places_of(slide):
    names = [r[0] for r in slide["rows"]]
    if slide["cover"]:
        return {**COVER, **({"pic": ("10 57 80 31", "")} if "body" in names else {})}
    if "pic" not in names:
        return {**SLIDE, "body": (BODY, SLIDE["body"][1])}
    return SLIDE if "body" in names else {**SLIDE, "pic": ("10 33 80 54", "")}


def layers_of(slide, look, palette):
    places = slide["places"]
    signal = "accent=mark; " if "mark" in palette else ""        # the colour of *marked* words
    out = []
    for name, kind, content, box, style in slide["rows"]:
        if (name == "pic" or content.startswith("img_")) and not kind and not re.search(r"\.(svg|png|jpe?g)$", content):
            die(f"FIX    {slide['name']}, `{name}`: `{content}` is neither a picture file, such as img_pile.svg, nor has it a kind, such as figure or bars")
        kind = kind or ("image" if re.search(r"\.(svg|png|jpe?g)$", content) else "text")
        for x in filter(None, (x.strip() for x in style.split(";"))):
            if not re.fullmatch(r"[a-z]+=[^=,]+", x):
                die(f"FIX    {slide['name']}, `{name}`: the style `{style}` must look like `size=4; fill=ink`, with ; between the parts")
        if not re.fullmatch(KINDS, kind):
            die(f"FIX    {slide['name']}, `{name}`: a still slide has no `{kind}`; use {KINDS.replace('|', ', ')}")
        where, default = places.get(name, ("", "size=3.8; fill=ink" if kind == "text" else ""))
        if not (box or where):
            die(f"FIX    {slide['name']}, `{name}` needs a box; only {', '.join(places)} have a place of their own")
        if kind == "text":
            if name in ("head", "body"):
                default = re.sub(r"size=[\d.]+", f"size={slide[name]}", default)
            if name in ("head", "body") and not box:           # words begin at the top of their place, however many lines they have
                x, y, w, h = map(float, where.split())
                high = height_of(content, float(style_of(default, style).split("size=")[1].split(";")[0]), w, LETTER.get(look, OTHER)[name == "body"])
                if high and (name == "head" and not slide["cover"] or name == "body"):
                    where = f"{x:g} {y:g} {w:g} {min(h, high + 0.6):.1f}"
            default = f"align={'left' if look in LEFT else 'center'}; " + signal + default
        elif name == "pic" and kind in ("bars", "trend", "chat"):
            default = "size=4"
        out.append([name, kind, content, box or where, style_of(default, style)])
    return out


def lift_key(l):
    return f"{l[2]}|{l[4]}"


def lifts_of(p):
    """How far each headline had to move so that its first line stands where all the others do; measured, because fonts differ."""
    file = p.work / "lifts.json"
    return json.loads(file.read_text(encoding="utf-8")) if file.is_file() else {}


def furniture(slide, n, total, handle, palette):
    """The same small things at the bottom of every slide: whose it is, where one is, and on the cover an arrow."""
    out, small = [], "size=2.8; fill=quiet; weight=700"
    if handle not in ("", "none"):
        out.append(["foot-handle", "text", handle, "8 91 55 5", small + "; align=left"])
    if slide["cover"]:
        out.append(["foot-arrow", "arrow", "swipe on", "80 92 12 3", "dir=right; stroke=ink"])
    elif total:
        out.append(["foot-count", "text", f"{n}/{total}", "72 91 20 5", small + "; align=right"])
    return out


def lay_out(p, head, shown, total):
    """Gives every slide its `layers`, and `rows` to draw: these with the ground behind and the small things in front. Returns the settings to draw with."""
    lifts = lifts_of(p)
    settings = {k: v for k, v in head.items() if k.startswith(("color-", "font-")) or k == "look"}
    if "color-quiet" in settings:
        settings["color-quiet"] = readable(settings["color-quiet"], settings["color-ink"], settings["color-ground"])
    signal = settings.get("color-accent") or settings.get("color-ai")
    if signal:
        settings.setdefault("color-mark", readable(signal, settings["color-ink"], settings["color-ground"], 4))
    palette = {k[6:]: v for k, v in settings.items() if k.startswith("color-")}
    for _, s in shown:
        s["places"] = places_of(s)
    text_sizes([s for _, s in shown if s["cover"]], [s for _, s in shown if not s["cover"]], head.get("look", "line"))
    ground = []
    if (name := head.get("backdrop", "none")) != "none":
        if not (p.pictures / name).is_file() or not name.endswith((".png", ".jpg")):
            die(f"FIX    backdrop: {name} must be a .png or .jpg in {p.pictures}, or `none`")
        p.work.mkdir(parents=True, exist_ok=True)
        ImageOps.fit(Image.open(p.pictures / name).convert("RGB"), (W, H), Image.LANCZOS).save(p.work / "ground.png")
        ground = [["backdrop", "image", str(p.work / "ground.png"), "0 0 100 100", ""]]
    lost = []
    for n, s in shown:
        s["layers"] = layers_of(s, head.get("look", "line"), palette)
        s["free"] = not s["cover"] and any(r[0] == "head" and not r[3] for r in s["rows"])            # its headline may be moved
        for l in s["layers"]:
            if s["free"] and l[0] == "head":
                x, y, w, h = map(float, l[3].split())
                l[3] = f"{x:g} {y + lifts.get(lift_key(l), 0):.1f} {w:g} {h:g}"
            if l[1] == "image" and not (p.pictures / l[2]).is_file():
                lost.append(f"FIX    {s['name']}: the picture {l[2]} is not in {p.pictures}")
        s["drawn"] = ground + s["layers"] + furniture(s, n, total, head.get(f"handle-{s['only']}") or head.get("handle", ""), palette)
    if lost:
        die("\n".join(lost) + "\nDraw it there, or take the row out until it exists. Nothing was drawn; any slides in the folder are from an earlier run.")
    return settings


# ---------------------------------------------------------------- checks

def plain(text):
    return re.sub(r"\s+", " ", re.sub(r"<br>|[*]", " ", text)).strip()


def uncounted(kick, most):
    """A small line without the number that only counts: "App 2: Neem Note". "Week 4" is a claim and stays."""
    m = re.match(r"(?!(?:hour|week|month|year|season)s?\b)[^\W\d]+ (\d+)(?=:|$)", plain(kick), re.I)
    return plain(kick)[m.end():] if m and int(m[1]) <= most else kick


def numbers(text):
    """The numbers in a text, as {digits: as it is written}, also those in words. Small ones in words ("three apps") only count."""
    found = {re.sub(r"\.0+$|,", "", n): n for n in re.findall(r"\d[\d,]*(?:\.\d+)?", text)}
    for tens, unit, word in re.findall(rf"\b(?:({'|'.join(TENS)})(?:[ -]({'|'.join(list(NUMBERS)[1:10])}))?|({'|'.join(list(NUMBERS)[11:])}))\b", text.lower()):
        found[str(TENS.get(tens, 0) + NUMBERS.get(unit, 0) if tens else NUMBERS[word])] = f"{tens} {unit}".strip() or word
    return found


def box_colour(im, box):
    """The usual colour inside a box: the ground, since letters cover less than half of it."""
    x, y, w, h = (v / 100 * s for v, s in zip(box, (W, H) * 2))
    return np.median(np.asarray(im.crop((round(x), round(y), round(x + w), round(y + h)))).reshape(-1, 3), axis=0)


def judge(slide, layers, palette, im, platforms, chosen):
    out = []
    say = lambda what: out.append(f"CHECK {slide['name']}: {what}")
    words = {r[0]: plain(r[2]) for r in slide["layers"] if r[1] == "text"}
    count = sum(len(w.split()) for w in words.values())
    if slide["cover"]:
        n = len(words.get("head", "").split())
        if not n:
            say("a cover needs a `head`, the line that makes people swipe")
        if n > COVER_WORDS:
            say(f"the headline has {n} words; at most {COVER_WORDS} are read while scrolling")
        if count > COVER_WORDS + 10:
            say(f"{count} words in all; a cover is one line and one picture")
    elif count > SLIDE_WORDS:
        say(f"{count} words; above {SLIDE_WORDS} it becomes a page to read. Split it or cut it")
    if any(r[2].count("*") > 2 for r in slide["layers"] if r[0] == "head"):
        say("the headline marks two places with *...*; one is enough")
    for l in layers:
        if l["kind"] != "text" or l["name"].startswith("foot-"):
            continue
        colour = palette.get(l["style"].get("fill", "ink"), palette["ink"])
        place, ground = words_at(im, l["box"], rgb(colour))
        if not place:
            say(f"`{l['name']}` cannot be seen; something covers it, or its colour is that of the ground")
            continue
        if ground is not None and (ratio := stands_out(rgb(colour), ground)) < (3 if float(l["style"].get("size", 4)) >= 4 else 4.5):
            say(f"`{l['name']}` stands out only {ratio:.1f} to 1 from what is behind it; use another `fill`, or move it")
        elif max(stands_out(rgb(colour), np.array([c])) for c in (rgb(palette["ground"]), box_colour(im, l["box"]))) < 2:
            say(f"`{l['name']}` has nearly the colour of the ground and cannot be read; use another `fill`")      # letters and ground cannot be told apart by their pixels
        if slide["cover"] and any(PLATFORMS[x].get("profile_grid") for x in platforms) and (place[0] < GRID + 1 or place[0] + place[2] > 99 - GRID):
            say(f"`{l['name']}` reaches into the strip that the profile grid cuts off; keep it between x {GRID + 1:.0f} and {99 - GRID:.0f}")
    seen = np.abs(np.asarray(im, int)[:, :, :] - np.median(np.asarray(im, int)[::9, ::9].reshape(-1, 3), axis=0)).max(-1) > 40
    lines = np.where(seen[: round(0.9 * H)].mean(1) > 0.004)[0]
    gaps = np.diff(np.r_[round(0.08 * H), lines, round(0.9 * H)])
    waiting = not chosen and not slide["cover"] and not any(r[1] != "text" for r in slide["layers"])      # its picture comes after the user has chosen a cover
    if len(lines) and gaps.max() > 0.33 * H and not waiting:
        say(f"a third of the slide is empty ({100 * gaps.max() / H:.0f}% of the height in one piece); make the words or the picture larger, or add the picture. Fine on one of the two or three slides meant to be words only")
    return out


def judge_all(p, head, covers, slides):
    out = []
    say = lambda what: out.append(f"CHECK {what}")
    chosen = [covers[head["cover"]]] if head.get("cover") else []
    if not chosen and len(covers) != 3:
        say(f"{len(covers)} covers; the user chooses between three, with different ideas. Fewer only if they asked for fewer")
    total = 1 + len(slides)
    platforms = platforms_of(head)
    over = [x for x in platforms if total > PLATFORMS[x]["most"]]
    if over or total < 3:
        out.append(f"FIX   {total} slide{'s' * (total > 1)} with the cover; " + (f"{names_of(over[:1])} takes up to {PLATFORMS[over[0]]['most']}" if over else "a carousel needs at least 3"))
    elif total > min(PLATFORMS[x]["usual"] for x in platforms):
        say(f"{total} slides with the cover; seven to ten are usual. Is every one worth a swipe?")
    text = lambda s, name: next((plain(r[2]).lower() for r in s["rows"] if r[0] == name), "")
    heads = [(s["name"], text(s, "head")) for s in chosen + slides if text(s, "head")]
    for i, (n, h) in enumerate(heads):
        twin = next((m for m, g in heads[:i] if g == h), None)
        if twin:
            out.append(f"FIX   {n} has the headline of {twin}")
    tops = [(s["name"], ["own"] + l[3].split()[:2] if not s["free"] else ["auto"]) for s in slides for l in s["layers"] if l[0] == "head"]
    usual = max([t for _, t in tops], key=[t for _, t in tops].count, default=None)
    odd = [n for n, t in tops if t != usual]
    if odd and len(odd) < len(tops):
        say(f"the headline of {', '.join(odd)} starts in another place than on the other slides; it jumps while swiping")
    if not (slides and any(r[1] not in ("", "text") or re.search(r"\.(svg|png)$", r[2]) for s in slides for r in s["rows"])) and chosen:
        say("no slide has a picture; draw one wherever something can be shown instead of said")
    sources = [f for f in re.split(r"\s*,\s*", head.get("source", "none")) if f not in ("", "none")]
    if sources:
        lost = [f for f in sources if not (p.folder / f).is_file()]
        if lost:
            die(f"source: there is no file {lost[0]}")
        known = " ".join((p.folder / f).read_text(encoding="utf-8", errors="replace") for f in sources)
        known = {**numbers(known), **{str(v): w for w, v in {**NUMBERS, **TENS}.items() if re.search(rf"\b{w}\b", known, re.I)}}
        if any(re.search(r"\b(none|zero)\b", (p.folder / f).read_text(encoding="utf-8", errors="replace"), re.I) for f in sources):
            known.setdefault("0", "none")
        everything = [(s["name"], ". ".join(uncounted(r[2], total) if r[0] == "kick" else r[2] for r in s["rows"] if not re.search(r"\.(svg|png|jpe?g)$", r[2]))) for s in [*(chosen or covers.values()), *slides, *head["own"]]]
        if p.post.is_file():
            everything.append(("post.md", re.sub(r"^\s*\d+\. ", "", p.post.read_text(encoding="utf-8"), flags=re.M)))
        for name, said in everything:
            said = re.sub(r"\b(step|tip|mistake|rule|part|slide|day|no\.?) (\d+|[a-z]+)\b(?!%)|^\d+\.? ", " ", said, flags=re.I)       # counting is not a claim
            counted = numbers(said if name == "post.md" else text(covers[name[-1]], "head") if name.startswith("Cover") else "")      # "5 mistakes" counts the slides
            made = sorted(as_ for n, as_ in numbers(said).items() if n not in known and n != "1" and not (n in counted and n.isdigit() and int(n) in range(len(slides) - 2, len(slides) + 2)))
            if made:
                say(f"{name} says {', '.join(made)}, which the source does not. Take it out, or have the user confirm it")
    return out


def judge_post(p, head, total):
    if not p.post.is_file():
        return []
    text, out = p.post.read_text(encoding="utf-8"), []
    parts = {m[1].strip().lower(): m[2].strip() for m in re.finditer(r"^## +(.+?) *$\n(.*?)(?=^## |\Z)", text, re.M | re.S)}
    platforms = platforms_of(head)
    if "caption" in parts and "instagram" in platforms:        # the name it had when there was one platform
        parts.setdefault("instagram caption", parts["caption"])
    named = lambda x: x.capitalize().replace("Linkedin", "LinkedIn")
    for x in platforms:
        own = PLATFORMS[x]
        said = parts.get(own["text"], "")
        if not said:
            out.append(f"FIX   post.md has no '## {named(own['text'])}'")
        if len(said) > own["text_most"]:
            out.append(f"FIX   post.md: '{named(own['text'])}' has {len(said):,} characters; {own['name']} takes {own['text_most']:,}")
        first = said.split("\n")[0]
        if len(first) > own["first_line"]:
            out.append(f"CHECK post.md: the first line for {own['name']} has {len(first)} characters; after about {own['first_line']} it is hidden behind \"more\"")
        if "title" in own:
            title = parts.get(own["title"], "")
            if not title or "\n" in title:
                out.append(f"FIX   post.md needs '## {named(own['title'])}' with one line, the name of the document")
            elif len(title) > own["title_most"]:
                out.append(f"CHECK post.md: '{named(own['title'])}' has {len(title)} characters; above about {own['title_most']} it may be cut")
        tags = re.findall(r"(?<!\w)#\w+", said)
        if len(tags) > 5:
            out.append(f"CHECK post.md: {len(tags)} hashtags for {own['name']}; three to five fitting ones do more than many")
    texts = [parts[PLATFORMS[x]["text"]] for x in platforms if parts.get(PLATFORMS[x]["text"])]
    if len(texts) > 1 and len({re.sub(r"#\w+|\s+", " ", x).strip() for x in texts}) == 1:
        out.append("CHECK post.md: both platforms have the same text; write each for its own readers")
    if not parts.get("alt text"):
        out.append("FIX   post.md has no '## Alt text'")
    lines = re.findall(r"^\d+\. +\S.*$", parts.get("alt text", ""), re.M)
    if parts.get("alt text") and len(lines) != total:
        out.append(f"FIX   post.md: {len(lines)} descriptions under Alt text for {total} slides; one numbered line for each")
    if re.search(r"\b(TODO|TBD)\b", text + p.slides.read_text(encoding="utf-8")):
        out.append("FIX   there is still a TODO in post.md or slides.md")
    return out


# ---------------------------------------------------------------- make

def preview(p, covers, slides, chosen, grid_too):
    """Covers to choose from beside their size in the profile grid, then all slides in order; at most 1,540 px."""
    wide, gap, page = 1500, 12, []
    if not chosen:
        w, small = 330, 130
        page.append([(n, im.resize((w, w * H // W), Image.LANCZOS), im.crop((round(GRID / 100 * W), 0, round((1 - GRID / 100) * W), H)).resize((small, small * 4 // 3), Image.LANCZOS) if grid_too else None) for n, im in covers])
    all_ = slides if not chosen else covers + slides
    per = 5 if len(all_) > 4 else max(3, len(all_))
    w = (wide - gap * (per + 1)) // per
    page += [[(n, im.resize((w, w * H // W), Image.LANCZOS), None) for n, im in all_[i:i + per]] for i in range(0, len(all_), per)]
    high = sum(r[0][1].height + 30 + gap for r in page) + gap
    out, y = Image.new("RGB", (wide, high), "#8A8A8A"), gap
    pen = ImageDraw.Draw(out)
    for r in page:
        x = gap
        for name, im, grid in r:
            pen.text((x + 2, y), name, fill="white", font=ImageFont.load_default(18))
            out.paste(im, (x, y + 26))
            x += im.width + gap
            if grid:
                pen.text((x, y + 4), "in the profile", fill="white", font=ImageFont.load_default(13))
                out.paste(grid, (x, y + 26))
                x += grid.width + gap * 2
        y += r[0][1].height + 30 + gap
    scale = min(1, 1540 / max(out.size))
    if scale < 1:
        out = out.resize((round(out.width * scale), round(out.height * scale)), Image.LANCZOS)
    out.save(p.preview, quality=90)
    return tokens(*out.size)


def straighten(p, shown, palette, pictures):
    """Let every headline begin at the same height as the highest one. True if something has to be drawn again."""
    tops, lifts = [], lifts_of(p)
    for (_, s), im in zip(shown, pictures):
        l = next((l for l in s["layers"] if s["free"] and l[0] == "head"), None)
        if l:
            ink = palette.get(dict(x.split("=") for x in l[4].split("; ")).get("fill", "ink"), palette["ink"])
            place, _ = words_at(im, [float(v) for v in l[3].split()], rgb(ink))
            if place:
                tops.append((lift_key(l), place[1] - lifts.get(lift_key(l), 0)))
    if not tops:
        return False
    want = min(t for _, t in tops)
    new = {k: round(want - t, 1) if t - want > 0.4 else 0 for k, t in tops}        # less is only the shape of the first letters
    if all(abs(new[k] - lifts.get(k, 0)) < 0.3 for k in new):
        return False
    p.work.mkdir(parents=True, exist_ok=True)
    (p.work / "lifts.json").write_text(json.dumps({**lifts, **new}, ensure_ascii=False), encoding="utf-8")
    return True


def reword(line):
    for own, said in (("foot-count", "page number"), ("foot-handle", "account name"), ("foot-arrow", "arrow of the cover")):
        line = line.replace(f"`{own}`", f"the {said}")
    return line


def files_of(p, head, total):
    """Every finished file this carousel should have."""
    return [f for x in platforms_of(head) for f in ([p.out(head, x) / PLATFORMS[x]["pdf"]] if "pdf" in PLATFORMS[x] else [p.out(head, x) / f"slide_{n:02d}.jpg" for n in range(1, total + 1)])]


def state_of(p):
    """Changes whenever something the slides are made from changes, whatever the dates of the files say."""
    h = hashlib.sha1(p.slides.read_bytes())
    for f in sorted(p.pictures.glob("*")):
        if f.is_file():
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()


def make(p, a):
    head, covers, slides = read(p)
    chosen, total, platforms = head.get("cover"), 1 + len(slides), platforms_of(head)
    shown = [(1, covers[chosen])] if chosen else [(1, c) for c in covers.values()]
    shown += [(i, s) for i, s in enumerate(slides, 2)]
    for x in platforms:                                        # slides that look different on one platform: other words, or another name at the bottom
        own = {s["number"]: s for s in head["own"] if s["only"] == x}
        if head.get(f"handle-{x}"):
            own = {**{n: {**copy.deepcopy(s), "only": x, "name": f"{s['name']} ({x})", "copy": True} for n, s in shown if not s["only"]}, **own}
        shown += [(n, s) for n, s in sorted(own.items(), key=lambda o: o[0])]
    for again in (True, False):
        settings = lay_out(p, head, shown, total)
        layers, found, pictures = draw([(s["name"], s["drawn"]) for _, s in shown], (W, H), settings, p.pictures, p.work)
        palette = {k[6:]: v for k, v in settings.items() if k.startswith("color-")}
        if not again or not straighten(p, shown, palette, pictures):
            break
    notes = [reword(x) for x in found]
    done = []
    for (n, s), own, im in zip(shown, layers, pictures):
        done.append((n, s, im))
        notes += judge(s, own, palette, im, [s["only"]] if s["only"] else platforms, chosen)
    notes += judge_all(p, head, covers, slides) + judge_post(p, head, total)
    seen = [(s, im) for _, s, im in done if not s.get("copy")]      # a copy differs only in the name at the bottom
    cost = preview(p, [(f"{s['name']}: {s['title']}"[:34], im) for s, im in seen if s["cover"]], [(s["name"], im) for s, im in seen if not s["cover"]], chosen, any(PLATFORMS[x].get("profile_grid") for x in platforms))
    notes, broken = list(dict.fromkeys(notes)), any(n.startswith("FIX") for n in notes)
    old = " Those in the folder are from an earlier run." if any(x.is_file() for x in files_of(p, head, total)) else ""
    if not chosen and old:
        print("No cover is chosen, so no slides were written." + old)
    if chosen and broken:
        print("The finished slides were not written, because of the FIX lines." + old)
    elif chosen:
        for x in platforms:
            out = p.out(head, x)
            out.mkdir(parents=True, exist_ok=True)
            own = {n: im for n, s, im in done if not s["only"]} | {n: im for n, s, im in done if s["only"] == x}
            if "pdf" in PLATFORMS[x]:
                file, pages = out / PLATFORMS[x]["pdf"], [own[n].convert("RGB") for n in sorted(own)]
                pages[0].save(file, save_all=True, append_images=pages[1:], resolution=144, quality=95, subsampling=0, title=head.get("title", ""))
                print(f"{file}, {total} pages of {W}x{H}, {file.stat().st_size / 1e6:.1f} MB")
                if file.stat().st_size > PLATFORMS[x]["pdf_most_mb"] * 1e6:
                    notes.append(f"FIX   {file.name} is larger than the {PLATFORMS[x]['pdf_most_mb']} MB {PLATFORMS[x]['name']} takes; use smaller pictures")
                    broken = True
                continue
            for n, im in own.items():
                im.save(out / f"slide_{n:02d}.jpg", quality=95, subsampling=0, optimize=True)
            for f in out.glob("slide_*.jpg"):                   # slides that were taken out of slides.md
                if (m := re.fullmatch(r"slide_(\d+)\.jpg", f.name)) and int(m[1]) > total:
                    f.unlink()
            print(f"{out}/slide_01.jpg to slide_{total:02d}.jpg, {W}x{H}")
    (p.work / "drawn.txt").write_text(state_of(p), encoding="utf-8")
    print("\n".join(notes) if notes else "All checks passed.")
    print(f"LOOK  {p.home / 'preview.jpg'} (about {cost} tokens)")
    print("NEXT  " + ("solve the FIX lines, then `make` again" if broken else ("correct each CHECK or have a reason to leave it; then " if notes else "") +
                      ( "the user chooses a cover and corrects the words; then `cover: A` instead of `cover: none`" if not chosen
                      else "write post.md (references/carousel_writing.md)" if not p.post.is_file() else "the user approves the slides or names those to change; after their yes, `clean`")))
    sys.exit(broken)


def next_step(p, a):
    if not p.slides.is_file():
        print(f"{p.folder}\n\nNEXT  step 2: the source and the look, then `start`")
        return
    head, covers, slides = read(p)
    files = [f for f in files_of(p, head, 1 + len(slides)) if f.is_file()]
    mark = p.work / "drawn.txt"
    drawn = p.preview.is_file() and mark.is_file() and mark.read_text(encoding="utf-8") == state_of(p)
    pictures = sum(any(r[2].endswith((".svg", ".png")) or r[1] not in ("", "text") for r in s["rows"]) for s in slides)
    print(f"{p.home}\n- {len(covers)} covers, " + (f"{head['cover']} was chosen" if head.get("cover") else "none chosen yet") + f"; {len(slides)} slides after it, {pictures} with a picture"
          f"\n- for {names_of(platforms_of(head))}: {len(files)} finished files, post.md {'is there' if p.post.is_file() else 'is missing'}")
    if files and p.post.is_file() and not p.work.is_dir():
        print("\nNEXT  nothing: approved and cleaned up. For a change edit slides.md, then `make`")
        return
    print("\nNEXT  " + ("`make`" if not drawn else "give the user preview.jpg; they choose a cover and correct the words" if not head.get("cover") else
                         "step 4: draw the pictures, then `make`" if not pictures else "step 5: post.md, then `make`" if not p.post.is_file() else "the user approves preview.jpg, or names slides to change; after their yes, `clean`"))


def clean(p, a):
    head, _, slides = read(p)
    lacking = [str(f.relative_to(p.home)) for f in files_of(p, head, 1 + len(slides)) if not f.is_file()] + ["post.md"] * (not p.post.is_file())
    if lacking or not head.get("cover"):
        die("this carousel is not finished, so nothing was removed: " + (", ".join(lacking) + " missing" if lacking else "no cover is chosen"))
    mark = p.work / "drawn.txt"
    if p.work.is_dir() and (not mark.is_file() or mark.read_text(encoding="utf-8") != state_of(p)):
        die("slides.md or a picture changed after the slides were drawn, so nothing was removed; run `make`, and show the user the result")
    gone = [x.name for x in (p.work, p.preview) if x.exists()]
    shutil.rmtree(p.work, ignore_errors=True)
    p.preview.unlink(missing_ok=True)
    print(f"Removed {', '.join(gone) or 'nothing'}. Kept: the finished files, slides.md, post.md, {p.pictures.name}/")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "make", "clean", "next"):
        q = sub.add_parser(name)
        q.add_argument("--dir", required=True, help="any folder, such as that of the article or the video; the carousel goes into carousel/ in it")
        if name == "start":
            q.add_argument("--title", required=True)
            q.add_argument("--look", choices=LOOKS)
            q.add_argument("--kit")
            q.add_argument("--brand", help="folder with brand.css; brand/ of the project is found by itself when neither --look nor --kit is given; none switches it off")
            q.add_argument("--for", nargs="+", required=True, choices=PLATFORMS, dest="platforms", help="where it will be posted")
            q.add_argument("--source", nargs="+", help="the texts the slides are made from")
            q.add_argument("--handle", help="the account or name at the bottom of each slide, such as @name")
    a = ap.parse_args()
    {"start": start, "make": make, "clean": clean, "next": next_step}[a.cmd](Place(a.dir), a)


if __name__ == "__main__":
    main()
