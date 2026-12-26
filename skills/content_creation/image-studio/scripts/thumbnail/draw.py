"""One concept as a picture: puts its HTML on a page with the kit, headless Chrome photographs it, and the finished pixels are measured."""
import html
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

from setup import chrome_path, die, font_spec, tools_dir

HERE = Path(__file__).resolve().parent
FRAMES = {"wide": (1280, 720), "vertical": (720, 1280)}
LEAST = 70                                   # px on the stage; at 168 px wide, the small list beside a video, that is 9 px
NUMBERS = {"none": "0", "nothing": "0", "zero": "0"} | {w: str(n) for n, w in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1)} | {w: str(n * 10) for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety hundred".split(), 2)}
COLOURS = {"ground": "#0B1020", "ink": "#FFFFFF", "accent": "#FFD60A", "alarm": "#FF4538", "good": "#2ECC71"}


def light(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def rgb(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def ratio(a, b):
    a, b = light(a), light(b)
    return (np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05)


def font_css():
    """Every installed typeface; the browser loads only those that are used."""
    css, folder = [], tools_dir() / "fonts"
    for font in font_spec()["fonts"]:
        for f in font["files"]:
            file, axes = folder / Path(f["path"]).name, re.findall(r"\[(.+)\]", f["path"])
            wide = "font-stretch:50% 200%;" if axes and "wdth" in axes[0] else ""
            css.append(f"@font-face{{font-family:'{font['name']}';src:url('{file.as_uri()}');font-weight:{f.get('weight') or ('100 1000' if axes else '100 900')};{wide}}}")
    return "\n".join(css)


def page(body, head, pictures, known, frame):
    colours = {k: head.get(k) or v for k, v in COLOURS.items()}
    names = {f["name"] for f in font_spec()["fonts"]}
    for k, v in colours.items():
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", v):
            die(f"FIX    brief.md: `{k}: {v}` must be a colour such as #FFD60A")
    fonts = {"display": head.get("display") or "Montserrat", "body": head.get("body") or "Inter"}
    for k, v in fonts.items():
        if v not in names:
            die(f"FIX    brief.md: the typeface `{v}` for {k} is not there. Use one of: {', '.join(sorted(names))}")
    on = "#101114" if ratio(rgb(colours["accent"]), [16, 17, 20]) > ratio(rgb(colours["accent"]), [255, 255, 255]) else "#FFFFFF"
    root = "".join(f"--{k}:{v};" for k, v in colours.items()) + f"--on-accent:{on};" + "".join(f"--{k}:'{v}','Inter',sans-serif;" for k, v in fonts.items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><base href="{pictures.as_uri()}/"><title>Concept</title><style>
{font_css()}
:root{{{root}}}
{(HERE / 'kit.css').read_text(encoding='utf-8')}</style></head><body><div id="stage" class="{frame}">{body}</div>
<script id="found" type="application/json"></script><script>const PICTURES = {json.dumps(known).replace('<', chr(92) + 'u003c')};
{(HERE / 'parts.js').read_text(encoding='utf-8')}{(HERE / 'page.js').read_text(encoding='utf-8')}</script></body></html>"""


def chrome(file, part, size, scale, *more):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        r = subprocess.run([str(chrome_path(tools_dir()) or die("headless Chrome is missing; run setup.py")), f"--user-data-dir={profile}", f"--window-size={size[0]},{size[1]}",
                            "--allow-file-access-from-files", "--host-resolver-rules=MAP * ~NOTFOUND", "--hide-scrollbars", "--force-color-profile=srgb",
                            f"--force-device-scale-factor={scale:g}", "--font-render-hinting=none", "--no-first-run", "--virtual-time-budget=10000", *more, f"{file.as_uri()}#{part}"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    if r.returncode:
        die("Chrome could not draw the page: " + r.stderr[-600:])
    return r.stdout


def photograph(name, body, head, pictures, known, work, scale=1.0, measure=True):
    """The finished picture; with `measure` also those without words and with the words in front, and what the page says about itself."""
    size = FRAMES[head.get("frame") or "wide"]
    file = work / f"{name}.html"
    file.write_text(page(body, head, pictures, known, head.get("frame") or "wide"), encoding="utf-8")
    shots = {"": work / f"{name}.png", **({k: work / f"{name}_{k}.png" for k in ("wordless", "ontop")} if measure else {})}
    for f in shots.values():
        f.unlink(missing_ok=True)
    with ThreadPoolExecutor(4) as pool:
        said = pool.submit(chrome, file, "measure", size, 1, "--dump-dom") if measure else None
        list(pool.map(lambda x: chrome(file, x[0], size, scale, f"--screenshot={x[1]}"), shots.items()))
    if not all(f.is_file() for f in shots.values()):
        die(f"Chrome did not finish {name}; run it again")
    found = None
    if measure:
        text = re.search(r'<script id="found"[^>]*>(\{.*?\})</script>', said.result(), re.S)
        found = json.loads(text[1]) if text else die(f"FIX    {name}: the page did not finish; look for a script or a broken tag in the concept")
    return [Image.open(f).convert("RGB") for f in shots.values()], found


def compose(body, size, stem):
    """A plain page as a picture, stem.png."""
    file = stem.with_suffix(".html")
    file.write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><style>{font_css()}\n*{{margin:0;padding:0;box-sizing:border-box}}</style></head><body>{body}</body></html>', encoding="utf-8")
    chrome(file, "", size, 1, f"--screenshot={stem.with_suffix('.png')}")
    return size


def over(a, b):
    """Which share of box b lies under box a."""
    wide = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
    high = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
    return max(0, wide) * max(0, high) / max(1, b[2] * b[3])


def plain(text):
    """The words, in lower case and without the marks around them; in any script."""
    return [w for w in (re.sub(r"^[^\w$€£₹]+|[^\w%]+$", "", w) if w.isascii() else w.strip(".,!?:;\"'“”‘’()") for w in html.unescape(text).lower().replace("’", "'").split()) if w]


def emptiest(im):
    """The largest empty rectangle, as a share of a landscape picture. The place of the running time counts as filled."""
    g = np.asarray(im.convert("RGB").resize((640, 360)), int)
    edge = np.zeros((360, 640), bool)
    edge[:, 1:] |= np.abs(np.diff(g, axis=1)).max(-1) > 14
    edge[1:] |= np.abs(np.diff(g, axis=0)).max(-1) > 14
    full, best, high = edge.reshape(18, 20, 32, 20).sum((1, 3)) > 4, 0, np.zeros(32, int)
    full[15:, 27:] = True
    for row in full:
        high = np.where(row, 0, high + 1)
        best = max(best, max(int(high[x:y].min()) * (y - x) for x in range(32) for y in range(x + 1, 33)))
    return best / 576


def judge(found, shots, head, source, faces):
    """FIX and CHECK lines about one concept. shots: as it is, without words, words in front; all at 1 px for 1 px of the stage."""
    frame = head.get("frame") or "wide"
    (W, H), out = FRAMES[frame], [("FIX", b) for b in found["bad"]]
    say = lambda level, text: out.append((level, text))
    corner = (1090, 620, 190, 100) if frame == "wide" else (0, 1010, 720, 270)
    where = "under the running time, bottom right" if frame == "wide" else "under the title and buttons that YouTube lays over a Short"
    faces = [*faces, *found.get("heads", [])]
    whole, bare, front = (np.asarray(s, int) for s in shots)
    for p in found["pictures"]:
        if not p["ok"]:
            say("FIX", f"the picture {p['name']} does not load; it must lie in pictures/")
        elif not p["vector"] and p["natural"] < p["shown"][2] * 0.8:
            say("CHECK", f"{p['name']} is only {p['natural']} px wide and is drawn {p['shown'][2]} px wide on a stage of {W}; it will look soft. Use a larger picture or show it smaller")
        px, py, pw, ph = p["box"]
        sides = {"left": px > 3, "right": px + pw < W - 3, "bottom": py + ph < H - 3}
        if p["mirror"]:
            sides["left"], sides["right"] = sides["right"], sides["left"]
        if cut := [e for e in p["flat"] if sides[e]]:
            say("CHECK", f"{p['name']} is cut off straight at the {' and '.join(cut)}, and that edge is in sight; move or enlarge it until the edge lies outside the picture or behind something")
        x, y, a, b = p["shown"]
        if p["solid"] and (edges := [e for e, seen in (("left", x > 3), ("top", y > 3), ("right", x + a < W - 3), ("bottom", y + b < H - 3)) if seen]):
            say("CHECK", f"{p['name']} is a whole photo that ends inside the picture ({', '.join(edges)}): a hard edge. Let it cover the stage, cut it out, or make it a panel in a `card`")
    for w in found["words"]:
        x, y, a, b = w["box"]
        quote = f"\"{w['text'][:40]}\""
        if x < -2 or y < -b * .12 or x + a > W + 2 or y + b > H + b * .12:
            say("FIX", f"{quote} runs out of the picture")
            continue
        if w["size"] < LEAST:
            say("CHECK", f"{quote} is {w['size']} px high; under {LEAST} nobody reads it in the small list. Larger, fewer words, or `texture` on it if it need not be read")
        if over(corner, (x, y + b * .15, a, b * .7)) > .04:
            say("CHECK", f"{quote} lies {where}")
        elif frame == "wide" and over((950, 560, 330, 160), (x, y + b * .15, a, b * .7)) > .02:   # in the list beside a video the time is as wide as a quarter of the picture
            say("CHECK", f"{quote} touches the running time where the picture is shown small; keep words out of the right quarter of the bottom fifth (x over 950, y over 560)")
        for f in faces:
            if over((x, y + b * .15, a, b * .7), f) > .1:
                spot = (slice(int(max(0, y, f[1])), int(min(y + b, f[1] + f[3]))), slice(int(max(0, x, f[0])), int(min(x + a, f[0] + f[2]))))
                ink = np.abs(front[spot] - bare[spot]).max(-1) > 40
                if (ink & (np.abs(front[spot] - whole[spot]).max(-1) > 40)).sum() > .6 * ink.sum():
                    continue                                          # the letters stand behind the head, as they should
                say("CHECK", f"{quote} covers a face")
        area = (slice(max(0, y), y + b), slice(max(0, x), x + a))
        full = np.abs(front[area] - bare[area]).max(-1) > 40
        lost = (full & (np.abs(front[area] - whole[area]).max(-1) > 40)).sum() / max(1, full.sum())
        if lost > .3:
            say("CHECK", f"{lost:.0%} of {quote} is hidden behind something; can it still be read at once?")
        c = re.findall(r"[\d.]+", w["colour"])
        if w["clip"] or len(c) > 3 and float(c[3]) < .5:
            continue                                                  # a gradient in the letters: only an eye can judge
        part = whole[max(0, y):y + b, max(0, x):x + a]
        ink = np.abs(part - np.array([float(v) for v in c[:3]])).max(-1) < 40
        ring = ndimage.binary_dilation(ink, iterations=5) & ~ndimage.binary_dilation(ink, iterations=1)
        if ink.any() and ring.any():
            r = np.percentile(ratio(part[ring], [float(v) for v in c[:3]]), 20)
            if r < 3:
                say("CHECK", f"{quote} is hard to see against what is behind it ({r:.1f} to 1, at least 3). Darker or lighter ground, `outline`, or a `mark`")
    for i, a in enumerate(found["words"]):
        for b in found["words"][i + 1:]:
            if over((a["box"][0], a["box"][1] + a["box"][3] * .18, a["box"][2], a["box"][3] * .64), (b["box"][0], b["box"][1] + b["box"][3] * .18, b["box"][2], b["box"][3] * .64)) > .05:
                say("CHECK", f"\"{a['text'][:30]}\" and \"{b['text'][:30]}\" lie on each other")
    for f in faces:
        if over(corner, f) > .15:
            say("CHECK", f"a face lies {where}")
    said = plain(" ".join(w["text"] for w in found["words"]))
    quoted = [q for q in re.findall(r"[“\"„«]([^”\"»]+)[”\"»]", re.sub(r"\s+", " ", " ".join(found["said"]))) if len(plain(q)) > 2]
    if len(said) > (11 if quoted or found["chat"] else 6):
        say("CHECK", f"{len(said)} words; more than six (with a sentence in quotation marks or a <chat>: eleven, all words counted) are rarely read. What can the picture say instead?")
    spoken = " ".join(plain(re.sub(r"\d+:\d\d(?::\d\d)?(?:\.\d+)?", " ", source))) if source else ""
    for text in dict.fromkeys(found["laps"]):
        say("CHECK", f"a label or card lies over letters of \"{text[:40]}\"; move it clear of them")
    if not found["drawn"]:
        say("CHECK", "there is nothing but words. What thing, person or scene of the video can be seen?")
    if frame == "wide" and (share := emptiest(shots[0])) >= .2:
        say("CHECK", f"one empty area takes {share:.0%} of the picture. Room for the words is no reason: make the main thing and the words larger until they fill it, and run it again")
    for q in found["chat"]:
        if source and not all(f" {' '.join(plain(part))} " in f" {spoken} " for part in re.split(r"…|\.\.\.", q) if plain(part)):
            say("CHECK", f"the bubble \"{q[:50]}\" is not in these words in the source. A chat shows what was really written: take the exact words, or fewer of them with …")
    for name, share in found["small"]:
        say("CHECK", f"{name} fills only {share:.0%} of its panel; a tighter `viewBox` around the drawing makes it larger")
    for q in quoted:
        if source and not all(f" {' '.join(plain(part))} " in f" {spoken} " for part in re.split(r"…|\.\.\.", q) if plain(part)):
            say("CHECK", f"\"{q[:50]}\" stands in quotation marks, but not in these words in the source. Quote exactly, mark what is left out with …, or take the marks away")
    title = set(plain(head.get("title", "")))
    small = {"the", "a", "an", "of", "to", "in", "on", "and", "is", "it", "i", "my", "your", "you", "for", "with", "this", "that"}
    small |= set(plain(head.get("name") or ""))                          # viewers look for the name; it may stand in both
    strong = [w for w in said if w not in small]
    if len(strong) >= 2 and sum(w in title for w in strong) >= .6 * len(strong):
        say("CHECK", "its words repeat the title, which stands right below it. Let them add something, or leave them out")
    if source:
        known = set(re.findall(r"\d+(?:[.,]\d+)*", source + " " + head.get("title", "")))
        known |= {k.replace(",", "") for k in known} | {NUMBERS[w] for w in re.findall(r"[a-z]+", source.lower()) if w in NUMBERS}
        for n in dict.fromkeys(re.findall(r"\d+(?:[.,]\d+)*", " ".join(w["text"] for w in found["words"]))):
            if n not in known and n.replace(",", "") not in known:
                say("CHECK", f"the number {n} does not stand in the source. Only numbers that the video shows")
    if not found["main"]:
        say("CHECK", "nothing is marked `main`. Which one thing is seen first? Write `main` on it")
    elif len(found["main"]) > 1:
        say("CHECK", "more than one thing is `main`; the eye needs one place to start")
    elif max(found["main"][0][2] / W, found["main"][0][3] / H) < .45:
        say("CHECK", "the main thing takes less than 45% of the width and of the height; make it larger")
    if found["things"] > 6:
        say("CHECK", f"{found['things']} separate things; take away what can go. Things that belong together go into one <div>")
    return [f"{level:5} {text}" for level, text in dict.fromkeys(out)]
