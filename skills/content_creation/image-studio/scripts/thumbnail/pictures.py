"""Pictures: finds faces, cuts the subject out of its background, and searches free photos."""
import html
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np
from PIL import Image, ImageOps
from scipy import ndimage

from setup import die, model_dir


# ---------- faces: YuNet (MIT) through onnxruntime ----------

class Faces:
    SIDE = 640

    def __init__(self):
        import onnxruntime as ort
        o = ort.SessionOptions()
        o.intra_op_num_threads = 4
        self.net = ort.InferenceSession(str(model_dir("yunet") / "face_detection_yunet_2023mar.onnx"), o, providers=["CPUExecutionProvider"])

    def __call__(self, im, least=0.7):
        """[{box: [x, y, w, h], score, points: right eye, left eye, nose, mouth corners}] in pixels of the picture, largest first."""
        k = self.SIDE / max(im.size)
        a = np.asarray(im.convert("RGB").resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.BILINEAR))
        square = np.zeros((self.SIDE, self.SIDE, 3), np.float32)
        square[:a.shape[0], :a.shape[1]] = a[:, :, ::-1]
        names = [f"{p}_{s}" for p in ("cls", "obj", "bbox", "kps") for s in (8, 16, 32)]
        got, found = dict(zip(names, self.net.run(names, {"input": square.transpose(2, 0, 1)[None]}))), []
        for s in (8, 16, 32):
            score = np.sqrt(np.clip(got[f"cls_{s}"][0, :, 0], 0, 1) * np.clip(got[f"obj_{s}"][0, :, 0], 0, 1))
            for i in np.flatnonzero(score > least):
                row, col = divmod(int(i), self.SIDE // s)
                dx, dy, dw, dh = got[f"bbox_{s}"][0, i]
                w, h = np.exp(dw) * s, np.exp(dh) * s
                found.append((float(score[i]), [(col + dx) * s - w / 2, (row + dy) * s - h / 2, w, h], got[f"kps_{s}"][0, i].reshape(5, 2) * s + [col * s, row * s]))
        keep = []
        for score, b, p in sorted(found, key=lambda f: -f[0]):
            if all(self.shared(b, o["b"]) < 0.3 for o in keep):
                keep.append({"b": b, "box": [float(v / k) for v in b], "score": score, "points": p / k})
        return sorted(keep, key=lambda f: -f["box"][3])

    @staticmethod
    def shared(a, b):
        both = max(0, min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])) * max(0, min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]))
        return both / (a[2] * a[3] + b[2] * b[3] - both)


def on_grey(im):
    if im.mode not in ("RGBA", "LA", "P"):
        return im.convert("RGB")
    im = im.convert("RGBA")
    return Image.alpha_composite(Image.new("RGBA", im.size, "#808080"), im).convert("RGB")


def opened(file):
    try:
        im = Image.open(file)
        return ImageOps.exif_transpose(im) or im
    except OSError:
        die(f"{file} is not a picture this can read. JPG, PNG and WebP work; ask for one of them (a HEIC from an iPhone can be exported as JPG)")


# ---------- cutting out: BEN2 (MIT) ----------

def cut_out(im, every=False):
    """RGBA: what stands in front, trimmed to its edges. Only the largest shape, unless `every`."""
    import torch
    from safetensors.torch import load_file
    from ben2_net import BEN_Base
    t, F = torch, torch.nn.functional
    kind = "cuda" if t.cuda.is_available() else "mps" if t.backends.mps.is_available() else "cpu"
    net = BEN_Base()
    net.load_state_dict(load_file(str(model_dir("ben2") / "model.safetensors")))
    net = net.eval().to(kind)
    a = np.asarray(im.convert("RGB")).copy()
    h, w = a.shape[:2]
    mean, std = (t.tensor(v, device=kind).view(1, 3, 1, 1) for v in ([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]))
    with t.inference_mode(), t.autocast(kind, t.float16 if kind != "cpu" else t.bfloat16, enabled=kind != "cpu"):
        x = t.from_numpy(a).to(kind).permute(2, 0, 1)[None].float() / 255
        y = net((F.interpolate(x, (1024, 1024), mode="bilinear", antialias=True) - mean) / std)
        m = F.interpolate(y.float(), (h, w), mode="bilinear")[0, 0].clamp(0, 1).cpu().numpy()
    if not every:
        names, n = ndimage.label(m > 0.3)
        if n > 1:
            size = np.bincount(names.ravel())
            size[0] = 0
            left = int((size > .2 * size.max()).sum()) - 1
            if left:
                print(f"CHECK only the largest thing was kept; {left} more of a similar size went away. If they belong to it (a pair, a set), use --cut-all in place of --cut")
            edge = set(names[-1]) - {0} if Faces()(im.convert("RGB")) else set()      # beside a person: hands that come in from below
            keep = [i for i in range(1, n + 1) if i == size.argmax() or i in edge and size[i] > 0.004 * m.size]
            m = m * ndimage.binary_dilation(np.isin(names, keep), iterations=6)
    ys, xs = np.where(m > 0.5)
    if not len(ys):
        die("nothing stands out from its background in this picture; choose another, or use it without --cut")
    if (m > 0.5).mean() > .93:
        print("CHECK hardly anything was cut away: the picture is filled by its subject or a table. Use another photo, one in which the thing stands free")
    solid = m > 0.5
    sides = [s for s, line in (("left", solid[:, 0]), ("top", solid[0]), ("right", solid[:, -1])) if line.mean() > .12]
    soft = ((m > .15) & (m < .85)).sum() / solid.sum()
    if len(sides) > 1 or soft > .12:
        print("CHECK " + (f"the cut-out runs into the {' and '.join(sides)} edge of the photo: " if len(sides) > 1 else "large parts are half see-through: ") + "some background probably came along. Open the file and look; if so, crop to the thing first (--crop), or take a photo in which it stands free")
    a = own_colour(a, m)
    m = np.clip((m - 0.1) / 0.82, 0, 1)                              # a little inside the edge, where the wall no longer shines through
    y0, y1, x0, x1 = max(0, ys.min() - 4), ys.max() + 5, max(0, xs.min() - 4), xs.max() + 5
    a = np.where(ndimage.binary_dilation(m > 0, iterations=4)[..., None], a, np.uint8([255, 0, 200]))      # what is gone must look gone, also in a viewer that ignores transparency
    return Image.fromarray(np.dstack([a, (m * 255).astype(np.uint8)])[y0:y1, x0:x1], "RGBA")


def own_colour(a, m):
    """The subject's own colour at its edge, without the light background that shone through."""
    edge, sure = (m > 0.02) & (m < 0.97), (m > 0.97).astype(np.float32)
    n = ndimage.uniform_filter(sure, 15) + 1e-4
    inner = np.stack([ndimage.uniform_filter(a[..., c] * sure, 15) / n for c in range(3)], axis=-1)
    k = (edge & (n > 0.02))[..., None] * (1 - m[..., None]) ** 0.5
    return (a * (1 - k) + inner * k).clip(0, 255).astype(np.uint8)


# ---------- free photos: Wikimedia Commons, then Openverse; only public domain, CC0 and CC BY ----------

COMMONS, OPENVERSE = "https://commons.wikimedia.org/w/api.php", "https://api.openverse.org/v1/images/"
AGENT = {"User-Agent": "thumbnail-skill/1.0"}


def web(url, limit=60_000_000):
    """The bytes of an address; None if the site wants no more questions."""
    if not url.startswith("https://"):
        die(f"refusing a link that is not https: {url}")
    for again in (2, 1, 0):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=40) as r:
                data = r.read(limit + 1)
            break
        except urllib.error.HTTPError as e:
            if e.code != 429:
                die(f"{url}: {e}. Choose another picture")
            if not again:
                return None
            time.sleep(3)
        except OSError as e:
            if not again:
                die(f"no answer from {url.split('/')[2]}: {e}. Run the same command again in a minute, or go on without it")
            time.sleep(1.5)
    return data if len(data) <= limit else die("the file is larger than 60 MB")


class Busy(Exception):
    """The site answers no more questions for now."""


def commons(**ask):
    """[{id, title, width, height, license, small, url, page, credit}] of the files with a licence that allows it."""
    q = {"action": "query", "format": "json", "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 330, "iiextmetadatafilter": "LicenseShortName|Artist|LicenseUrl", **ask}
    for again in (2, 1, 0):                                          # an overloaded Commons says so with status 200 and an "error"
        got = json.loads(web(f"{COMMONS}?{urllib.parse.urlencode(q)}") or '{"error": 1}')
        if "error" not in got:
            break
        if not again:
            raise Busy
        time.sleep(3)
    out = []
    for r in sorted(got.get("query", {}).get("pages", {}).values(), key=lambda r: r.get("index", 0)):
        i = (r.get("imageinfo") or [{}])[0]
        about = {k: html.unescape(re.sub(r"<[^>]+>", "", str(v.get("value", "")))).strip() for k, v in i.get("extmetadata", {}).items()}
        name = about.get("LicenseShortName", "")
        free = "PD" if re.match(r"(public domain|pd\b|cc0|no restrictions)", name, re.I) else "BY" if re.fullmatch(r"cc by [\d.]+( [a-z]{2})?", name, re.I) else None
        if not free or i.get("mime") not in ("image/jpeg", "image/png", "image/webp") or i.get("width", 0) < 900:
            continue
        title, who = re.sub(r"^File:|\.\w+$", "", r["title"]), " ".join(about.get("Artist", "").split())[:80] or "unknown"
        out.append({"id": f"c{r['pageid']}", "title": title, "width": i["width"], "height": i["height"], "license": free, "small": i.get("thumburl") or i["url"], "url": i["url"], "page": i["descriptionurl"],
                    "credit": f'"{title}" by {who}, {name}, via Wikimedia Commons, {i["descriptionurl"]}' if free == "BY" else None})
    return out


def categories(words):
    """Pictures from the categories of Commons with that name: lists that still answer when its search is overloaded."""
    def ask(**q):
        got = json.loads(web(f"{COMMONS}?{urllib.parse.urlencode({'action': 'query', 'format': 'json', **q})}") or "{}")
        return got.get("query", {})
    w, names = words.lower().split(), []
    for k, part in enumerate(dict.fromkeys([" ".join(w), " ".join(w[-2:]), w[-1]])):
        stem = re.sub(r"(ies|y|(?<![s])s)$", "", part) if len(part) > 4 else part
        found = [(c["*"], c.get("files", 0)) for c in ask(list="allcategories", acprefix=stem[:1].upper() + stem[1:], acprop="size", acmin=6, aclimit=100).get("allcategories", [])]
        exact = [c for c in found if re.fullmatch(re.escape(stem) + r"(s|es|y|ies)?( \(.*\))?", c[0].lower())]
        near = [c for c in found if re.match(re.escape(stem) + r"(s|es|y|ies)?\b", c[0].lower()) and len(c[0].split()) == len(part.split()) + 1] if not k else []
        names += [c[0] for c in [*exact, *sorted(near, key=lambda c: -c[1])[:2]] if c[0] not in names]
        if exact:
            break
    rows = {}
    for name in names[:2]:
        for r in commons(generator="categorymembers", gcmtitle=f"Category:{name}", gcmtype="file", gcmlimit=50):
            rows[r["id"]] = r
    return sorted(rows.values(), key=lambda r: -sum(x.rstrip("s") in r["title"].lower() for x in w))


def openverse(r):
    return {"id": r["id"], "title": r.get("title") or "", "width": r.get("width") or 0, "height": r.get("height") or 0, "license": {"cc0": "PD", "pdm": "PD", "by": "BY"}.get(r["license"]), "small": r["url"], "url": r["url"],
            "page": r["foreign_landing_url"], "credit": r.get("attribution") if r["license"] == "by" else None}


def search(words):
    """[(what is known about it, small picture)]; None if the sites were too busy to answer"""
    rows, busy = [], False
    try:
        rows = commons(generator="search", gsrnamespace=6, gsrlimit=40, gsrsearch=f"{words} filetype:bitmap")
    except Busy:
        try:
            rows = categories(words)
        except Busy:
            pass
        busy = not rows
    if len(rows) < 6:                                                # Openverse answers only some ten searches a day
        got = web(f"{OPENVERSE}?{urllib.parse.urlencode({'q': words, 'license': 'cc0,by', 'page_size': 20, 'mature': 'false'})}")
        busy = busy or got is None
        rows += [r for r in map(openverse, json.loads(got)["results"] if got else []) if r["license"] and r["width"] >= 900]

    if busy and not rows:
        return None

    def small(r):
        try:
            with urllib.request.urlopen(urllib.request.Request(r["small"], headers=AGENT), timeout=20) as f:
                return r, Image.open(BytesIO(f.read(20_000_000))).convert("RGB")
        except OSError:
            return None
    with ThreadPoolExecutor(5) as pool:
        return [x for x in pool.map(small, rows[:21]) if x]


def fetch(ident):
    """(picture, credit)"""
    if re.fullmatch(r"c\d+", ident):
        try:
            r = next(iter(commons(pageids=ident[1:])), None)
        except Busy:
            die("Wikimedia Commons is too busy to answer; run the same command again in a minute")
    elif re.fullmatch(r"[0-9a-f-]{36}", ident):
        got = web(f"{OPENVERSE}{ident}/") or die("Openverse wants no more questions today; choose a picture whose id begins with c")
        r = openverse(json.loads(got))
    else:
        die("use the id that `find` printed")
    if not r or not r["license"]:
        die("its licence is not one that is used here (public domain, CC0, CC BY); choose another")
    try:
        im = Image.open(BytesIO(web(r["url"]) or die("the site wants no more questions for now; wait a minute and run the same command again")))
        im.draft("RGB", (3000, 3000))
        im.load()
    except OSError:
        die("that file is not a picture this can read; choose another")
    im.thumbnail((3000, 3000), Image.LANCZOS)
    return im, {k: r[k] for k in ("title", "license", "page", "credit")}
