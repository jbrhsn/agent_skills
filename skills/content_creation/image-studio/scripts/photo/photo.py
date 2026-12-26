#!/usr/bin/env python3
"""Edit a photo with a recipe, from a raw file to files ready to post. Nothing is generated and the original is never touched.

  photo.py look PHOTO                      measure it, write a first recipe and one picture to look at
  photo.py looks RECIPE [NAME ...]         the ready-made styles side by side on this photo
  photo.py proof RECIPE                    before and after, with warnings
  photo.py zoom RECIPE [--at X,Y]          full size, before and after; the face, if there is one
  photo.py mask RECIPE MASK                show which part a mask covers, such as subject or '{"sky": true}'
  photo.py compare RECIPE RECIPE ...       several versions side by side
  photo.py export RECIPE --for instagram,story
  photo.py apply RECIPE PHOTO ...          the same style on more photos, each with its own fixes
  photo.py ops [NAME ...]                  every edit step, or the settings of some
  photo.py formats                         the export sizes
  photo.py next [FOLDER]                   where things stand and what comes next
  photo.py clean RECIPE ...                only after the user's yes: remove previews and stored masks (--drop OTHER_RECIPE: a version not chosen)
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import cv2
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    sys.exit("STOP: the image libraries are not here. Run setup.py, then start this with the Python it prints.")

import analyse
import masks as mk
import ops
from core import ASSETS, Photo, finish_range, hex_rgb, luma, blur, perceptual, read_json, resize_long, save, stop, to_8bit

cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
PROOF = 1400
WORK = "_work"              # previews and stored masks, beside the recipe; clean removes it
RECIPE_KEYS = {"approved", "photo", "geometry", "fix", "style", "crop", "finish", "about"}


# ---------- recipes ----------

def is_recipe(path):
    return Path(path).suffix.lower() == ".json"


def folder_for(photo):
    photo = Path(photo)
    return photo.parent / "edits" / photo.stem


def open_recipe(path):
    path = Path(path)
    if not is_recipe(path):
        r = folder_for(path) / "recipe.json"
        if not r.is_file():
            stop(f"{path.name} has no recipe yet. Run: photo.py look {path}")
        path = r
    r = read_json(path)
    if not isinstance(r, dict) or "photo" not in r:
        stop(f'{path} needs a "photo".')
    if set(r) - RECIPE_KEYS:
        stop(f"a recipe has {', '.join(sorted(RECIPE_KEYS))}, not {', '.join(sorted(set(r) - RECIPE_KEYS))}. Edit steps go into fix or style.")
    for part in ("fix", "style"):
        if not isinstance(r.get(part, []), list):
            stop(f'"{part}" is a list of steps.')
    r["_path"] = path
    p = Path(r["photo"])
    r["_photo"] = p if p.is_absolute() else (path.parent / p).resolve()
    return r


def write_recipe(path, r):
    """One step per line, so a small edit of the file stays small."""
    def steps(items):
        return "[" + ("\n    " + ",\n    ".join(json.dumps(s, ensure_ascii=False) for s in items) + "\n  " if items else "") + "]"
    parts = []
    for k in ("photo", "about", "geometry", "fix", "style", "crop", "finish", "approved"):
        if k in r:
            parts.append(f'  "{k}": ' + (steps(r[k]) if k in ("fix", "style") else json.dumps(r[k], ensure_ascii=False)))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("{\n" + ",\n".join(parts) + "\n}\n", encoding="utf-8")


def relative(photo, folder):
    try:
        return Path("../" * len(folder.resolve().relative_to(photo.resolve().parent).parts) + photo.name).as_posix()
    except ValueError:
        return str(photo.resolve())


def develop(r, edge, parts=("fix", "style")):
    """Load the photo and run the recipe on it."""
    photo = Photo(r["_photo"], edge, r.get("geometry"), r["_path"].parent / WORK / "cache")
    photo.folder = r["_path"].parent
    for part in parts:
        for step in r.get(part, []):
            ops.run_step(photo, step)
    return photo


# ---------- pictures to look at ----------

def font(size):
    return ImageFont.load_default(size)


def label(img8, text, size=20):
    im = Image.fromarray(img8)
    d = ImageDraw.Draw(im)
    box = d.textbbox((0, 0), text, font=font(size))
    d.rectangle((0, 0, box[2] + 14, box[3] + 10), fill=(0, 0, 0))
    d.text((7, 4), text, fill=(255, 255, 255), font=font(size))
    return np.asarray(im)


def show(path, img8, note):
    path = path.parent / WORK / path.name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not (path.parent / ".gitignore").exists():
        (path.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    Image.fromarray(img8).save(path, quality=88)
    print(f"LOOK AT {path}  ({img8.shape[1]}x{img8.shape[0]}, {note})")


def beside(a, b, gap=8):
    """Two pictures of one size: next to each other if upright, stacked if wide."""
    tall = a.shape[0] >= a.shape[1] * 0.95
    space = np.full((a.shape[0], gap, 3) if tall else (gap, a.shape[1], 3), 255, np.uint8)
    return np.hstack([a, space, b]) if tall else np.vstack([a, space, b])


def sheet(tiles, columns):
    h, w = max(t.shape[0] for t in tiles), max(t.shape[1] for t in tiles)
    rows = []
    for i in range(0, len(tiles), columns):
        row = [np.pad(t, ((0, h - t.shape[0]), (0, w - t.shape[1]), (0, 0)), constant_values=255) for t in tiles[i:i + columns]]
        row += [np.full((h, w, 3), 255, np.uint8)] * (columns - len(row))
        rows.append(np.hstack([np.pad(t, ((0, 6), (0, 6), (0, 0)), constant_values=255) for t in row]))
    return np.vstack(rows)


def view(photo_img, finish=None):
    out = finish_range(photo_img)
    return ops.finish(out, {k: v for k, v in finish.items() if k != "border"}) if finish else out


def look_picture(photo, seen):
    """The photo with a grid for coordinates; below it the histogram, the lost parts and a full-size detail."""
    h, w = photo.shape
    im = Image.fromarray(to_8bit(seen, False))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(1, 10):
        d.line((w * i / 10, 0, w * i / 10, h), fill=(255, 255, 255, 80))
        d.line((0, h * i / 10, w, h * i / 10), fill=(255, 255, 255, 80))
        d.text((w * i / 10 + 3, 2), f".{i}", fill=(255, 255, 0, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        d.text((3, h * i / 10 + 1), f".{i}", fill=(255, 255, 0, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    for i, f in enumerate(photo.faces):
        x, y, bw, bh = f["box"] * (w, h, w, h)
        d.rectangle((x, y, x + bw, y + bh), outline=(0, 255, 160, 255), width=2)
        d.text((x + 4, y + bh + 2), f"face {i}", fill=(0, 255, 160, 255), font=font(15), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    ph, pw = 210, w // 3
    hist = np.full((ph, pw, 3), 24, np.uint8)
    v = to_8bit(seen, False)
    for c in range(3):
        n = np.histogram(v[..., c], 128, (0, 256))[0].astype(np.float32)
        n = np.interp(np.linspace(0, 127, pw), np.arange(128), n)
        n = np.minimum(n / max(np.percentile(n, 98), 1), 1) * (ph - 26)
        for x in range(pw):
            hist[ph - int(n[x]):, x, c] = 200
    lost = np.repeat((luma(seen)[..., None] ** 0.45 * 110).astype(np.uint8), 3, axis=2)
    lost[seen.max(axis=2) > 0.995] = (255, 60, 60)
    lost[perceptual(luma(seen)) < 0.035] = (70, 120, 255)
    k = min(pw / w, ph / h)
    lost = cv2.resize(lost, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
    lost = np.pad(lost, ((0, ph - lost.shape[0]), (0, pw - lost.shape[1]), (0, 0)), constant_values=24)
    big = photo.big
    bh, bw = big.shape[:2]
    c = photo.faces[0]["center"] if photo.faces else (0.5, 0.5)
    x, y = int(np.clip(c[0] * bw - pw / 2, 0, max(bw - pw, 0))), int(np.clip(c[1] * bh - ph / 2, 0, max(bh - ph, 0)))
    part = to_8bit(finish_range(big[y:y + ph, x:x + pw]), False)
    part = np.pad(part, ((0, ph - part.shape[0]), (0, w - 2 * pw - part.shape[1] if w - 2 * pw > part.shape[1] else 0), (0, 0)), constant_values=24)[:, :w - 2 * pw]
    strip = np.hstack([label(hist, "histogram", 14), label(lost, "red burnt, blue black", 14), label(part, "detail", 14)])
    return np.vstack([np.asarray(im.convert("RGB")), strip])


# ---------- commands ----------

def cmd_look(a):
    path = Path(a.photo)
    if is_recipe(path):
        path = open_recipe(path)["_photo"]
    folder = folder_for(path)
    big = Photo(path, 3000, None, folder / WORK / "cache")
    photo = Photo.__new__(Photo)
    photo.__dict__.update(big.__dict__)
    photo.big = big.base
    photo.source = photo.img = photo.base = resize_long(big.base, 1100)
    photo._masks = {}
    i = photo.info
    m, grain = analyse.measure(photo), analyse.noise(big.base)
    geometry, fix, (angle, sure) = analyse.first_fixes(photo, m, grain)
    extra = [i.get("camera"), f"ISO {i['iso']}" if i.get("iso") else None]
    print(f"PHOTO   {path.name}, {i['size'][0]}x{i['size'][1]}, {'raw' if i['raw'] else 'finished image file'}" + "".join(f", {x}" for x in extra if x))
    if i["raw"]:
        print(f"RAW     {i['developed']}")
    print("\n".join(analyse.describe(photo, m, grain)))
    if "rotate" in geometry:
        print(f"TILT    straightened by {geometry['rotate']} degrees; check a horizon or wall")
    elif sure > 0.3 and abs(angle) > 0.4:
        print(f"TILT    perhaps {angle:.1f} degrees; not applied, because the lines do not agree")
    recipe = folder / f"{a.name}.json"
    r = {"photo": relative(path, folder), "geometry": geometry, "fix": fix, "style": [], "crop": {}, "finish": {}}
    if recipe.exists():
        print(f"KEPT    {recipe} is already there and was not changed. For a second version add --name NAME")
    else:
        write_recipe(recipe, r)
        print(f"RECIPE  {recipe}")
        print("FIXES   " + ("; ".join(" ".join([s["op"]] + [f"{k} {v}" for k, v in s.items() if k not in ("op", "why", "off")]) + f" ({'switched OFF, ' if s.get('off') else ''}{s['why']})" for s in fix) or "none needed"))
    show(folder / "look.jpg", look_picture(photo, finish_range(photo.base)), "the photo before any fix, with coordinates")


def rendered(r, edge=PROOF):
    photo = develop(r, edge)
    return photo, view(photo.img, r.get("finish"))


def cmd_proof(a):
    r = open_recipe(a.recipe)
    edge = PROOF if a.size is None else a.size
    photo = develop(r, edge)
    after = view(photo.img, r.get("finish"))
    before = finish_range(photo.base)
    m0 = analyse.measure(photo, photo.base)
    m1 = analyse.measure(photo, photo.img)
    print(f"LIGHT   middle {m0['p'][50]:.2f} -> {m1['p'][50]:.2f}, darkest {m0['p'][1]:.2f} -> {m1['p'][1]:.2f}, brightest {m0['p'][99]:.2f} -> {m1['p'][99]:.2f}; colour {m0['chroma']:.3f} -> {m1['chroma']:.3f}")
    if "face" in m1:
        print(f"FACE    brightness {m0['face']:.2f} -> {m1['face']:.2f}")
    print("\n".join(analyse.check(photo, m0, m1, after)) or "OK      no damage measured in light, colour and skin; the taste is for your eyes")
    if any(not s.get("off") and (s.get("mask") is not None and not (isinstance(s["mask"], dict) and set(s["mask"]) <= {"radial", "linear", "feather", "invert"}) or s["op"] in ("bokeh", "backdrop")) for part in ("fix", "style") for s in r.get(part, [])):
        print("EDGES   not measured. Masks lose thin things: zoom --at the feet, the hair, a leash, a cable, a handle, and compare both sides")
    tall = after.shape[0] >= after.shape[1] * 0.95
    k = 1500 / (after.shape[1] * 2) if tall else 1500 / (after.shape[0] * 2)
    k = min(k, 1100 / after.shape[1] if not tall else 1000 / after.shape[0], 1)
    small = [cv2.resize(x, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) for x in (before, after)]
    show(r["_path"].with_name(r["_path"].stem + "_proof.jpg"), beside(label(to_8bit(small[0]), "before"), label(to_8bit(small[1]), "after")), "before and after")


def cmd_zoom(a):
    r = open_recipe(a.recipe)
    photo = develop(r, 3600)
    h, w = photo.shape
    s = 640
    if a.at:
        try:
            c = [float(v) for v in a.at.split(",")]
        except ValueError:
            c = []
        if len(c) == 4:                  # x0,y0,x1,y1
            s = int(np.clip(max((c[2] - c[0]) * w, (c[3] - c[1]) * h), 200, 2200))
            c = [(c[0] + c[2]) / 2, (c[1] + c[3]) / 2]
        elif len(c) != 2:
            stop("--at takes a point, such as 0.42,0.3, or a box x0,y0,x1,y1, such as 0.3,0.6,0.5,0.9")
    elif photo.faces:
        f = photo.faces[min(a.face, len(photo.faces) - 1)]
        c = f["center"]
        s = int(np.clip(f["size"] * max(h, w) * 1.25, 400, 1600))
    else:
        c = (0.5, 0.5)
    s = min(s, h, w)
    x, y = int(np.clip(c[0] * w - s / 2, 0, w - s)), int(np.clip(c[1] * h - s / 2, 0, h - s))
    box = np.s_[y:y + s, x:x + s]
    a8, b8 = to_8bit(finish_range(photo.base)[box]), to_8bit(view(photo.img, r.get("finish"))[box])
    if s > 740:
        a8, b8 = (cv2.resize(v, (740, 740), interpolation=cv2.INTER_AREA) for v in (a8, b8))
    show(r["_path"].with_name(r["_path"].stem + "_zoom.jpg"), np.hstack([label(a8, "before"), np.full((a8.shape[0], 8, 3), 255, np.uint8), label(b8, "after")]), f"detail at {c[0]:.2f},{c[1]:.2f}")
    print("\n".join(photo.notes))


def parse_mask(text):
    if text.strip().startswith("{"):
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            stop(f"the mask is not valid JSON: {e.msg}")
    return text


def cmd_mask(a):
    r = open_recipe(a.recipe)
    photo = develop(r, 1000)
    m = photo.mask(parse_mask(a.mask))
    seen = finish_range(photo.img)
    grey = np.repeat(luma(seen)[..., None], 3, axis=2) * 0.6
    red = np.array([1.0, 0.05, 0.05], np.float32)
    over = grey * (1 - m[..., None]) + (seen * 0.65 + red * 0.35 * (0.3 + luma(seen)[..., None])) * m[..., None]
    print(f"MASK    covers {m.mean() * 100:.1f} % of the photo, {(m > 0.5).mean() * 100:.1f} % at more than half strength")
    print("\n".join(photo.notes))
    show(r["_path"].with_name("mask.jpg"), to_8bit(over), "red and in colour: inside the mask; grey: outside")


def looks_list():
    return {f.stem: read_json(f) for f in sorted((ASSETS / "looks").glob("*.json"))}


def cmd_looks(a):
    known = looks_list()
    if a.recipe is None:
        for n, d in known.items():
            print(f"{n:14}{d['about']} Best for {d['for']}.")
        return
    names = a.names or list(known)
    for n in names:
        ops.read_look(n)
    r = open_recipe(a.recipe)
    edge = 460 if len(names) > 6 else 700
    photo = develop(r, 900, ("fix",))
    start, tiles = photo.img, []
    for n in ["fixes only", *names]:
        photo.img = start
        if n != "fixes only":
            ops.run_step(photo, {"op": "look", "name": n, "strength": a.strength})
        f = {} if n == "fixes only" else ops.read_look(n).get("finish", {})
        tiles.append(label(to_8bit(resize_long(view(photo.img, f), edge)), Path(n).stem, 18))
    wide = tiles[0].shape[1] > tiles[0].shape[0]
    columns = min(len(tiles), (3 if wide else 4) if len(tiles) > 6 else (2 if wide else 3))
    pic = sheet(tiles, columns)
    k = min(1, 1500 / max(pic.shape[:2]))
    show(r["_path"].with_name("looks.jpg"), cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), "the styles on this photo")
    print('Use one in "style" as {"op": "look", "name": "NAME", "strength": 0.7}, or copy its steps and change them. Its grain and vignette go into "finish".')


def cmd_compare(a):
    tiles = []
    for f in a.recipes if a.exports else []:       # the finished files, in the order of the post
        r = open_recipe(f)
        done = [x for x in (made(r) or approved(r) or {"files": []})["files"] if re.search(rf"_{re.escape(a.exports)}\.\w+$", x)]
        if not done:
            stop(f"{f} has no export for {a.exports}. First: photo.py export {f} --for {a.exports}")
        pic = cv2.imread(str(r["_path"].parent / done[0]))[:, :, ::-1]
        k = 740 / max(pic.shape[:2])
        tiles.append(label(cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), f"{len(tiles) + 1}  {r['_photo'].stem}" + ("" if r["_path"].stem == "recipe" else f"  {r['_path'].stem}")))
        print(f"{len(tiles)}  {r['_path'].parent / done[0]}")
    for f in [] if a.exports else a.recipes:
        r = open_recipe(f)
        _, seen = rendered(r, 1000)
        tiles.append(label(to_8bit(resize_long(seen, 740)), r["_path"].stem))
    pic = sheet(tiles, 2 if len(tiles) in (2, 4) else 3)
    k = min(1, 1500 / max(pic.shape[:2]))
    show(open_recipe(a.recipes[0])["_path"].with_name("compare.jpg"), cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), "versions")


def interest(photo):
    """The point the crop should keep, and where in the frame it should sit."""
    if photo.faces:
        big = [f for f in photo.faces if f["size"] > 0.4 * photo.faces[0]["size"]]
        x0, x1 = min(f["box"][0] for f in big), max(f["box"][0] + f["box"][2] for f in big)
        y = float(np.mean([(f["points"]["eye1"][1] + f["points"]["eye2"][1]) / 2 for f in big]))
        look = 0.0
        if len(big) == 1:  # leave room where the person looks
            look = float(np.clip((big[0]["points"]["nose"][0] - big[0]["center"][0]) / max(big[0]["box"][2], 1e-3), -0.4, 0.4)) * 0.3
        return ((x0 + x1) / 2, y), (0.5 - look, 0.38)
    if mk.model_file():
        m = photo.mask("subject")
        if 0.01 < m.mean() < 0.75:
            ys, xs = np.where(m > 0.5)
            if len(ys):
                h, w = photo.shape
                return ((np.percentile(xs, 3) + np.percentile(xs, 97)) / 2 / w, (np.percentile(ys, 3) + np.percentile(ys, 97)) / 2 / h), (0.5, 0.52)
    return (0.5, 0.5), (0.5, 0.5)


def crop_box(photo, ratio, spec):
    """The crop as fractions x0, y0, x1, y1 for a width to height ratio."""
    h, w = photo.shape
    if set(spec) - {"center", "zoom", "box", "fit", "color"}:
        stop("a crop takes center, zoom, box, fit or color.")
    if spec.get("box"):
        x0, y0, x1, y1 = spec["box"]
        cw, ch = (x1 - x0) * w, (y1 - y0) * h
        cw, ch = (cw, cw / ratio) if cw / ch > ratio else (ch * ratio, ch)
        point, place = ((x0 + x1) / 2, (y0 + y1) / 2), (0.5, 0.5)
        k = min(1, w / cw, h / ch)
        cw, ch = cw * k, ch * k
    else:
        cw, ch = (w, w / ratio) if w / h < ratio else (h * ratio, h)
        z = max(1.0, float(spec.get("zoom", 1)))
        cw, ch = cw / z, ch / z
        point, place = (spec["center"], (0.5, 0.5)) if spec.get("center") else interest(photo)
    x = float(np.clip(point[0] * w - place[0] * cw, 0, w - cw))
    y = float(np.clip(point[1] * h - place[1] * ch, 0, h - ch))
    return x / w, y / h, (x + cw) / w, (y + ch) / h


def cut(img, box, size):
    h, w = img.shape[:2]
    x0, y0, x1, y1 = box[0] * w, box[1] * h, box[2] * w, box[3] * h
    part = img[int(round(y0)):max(int(round(y0)) + 1, int(round(y1))), int(round(x0)):max(int(round(x0)) + 1, int(round(x1)))]
    k = size[0] / part.shape[1]
    return np.clip(cv2.resize(part, tuple(size), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC), 0, None), k


def cmd_export(a):
    formats = read_json(ASSETS / "formats.json")
    names = [n.strip() for n in getattr(a, "for").split(",") if n.strip()]
    for n in names:
        if n not in formats and not _custom_size(n):
            stop(f"unknown format '{n}'. Known: {', '.join(formats)}, or a size such as 1200x1500 (pixels, width first) or 15x10cm (a print).")
    r = open_recipe(a.recipe)
    crops = r.get("crop") or {}
    plan = Photo(r["_photo"], 900, r.get("geometry"), r["_path"].parent / WORK / "cache")
    jobs, edge = [], 1600
    for n in names:
        f = formats.get(n) or {"size": _custom_size(n)}
        spec = {**crops.get("all", {}), **crops.get(n, {})}
        if "long_edge" in f:
            jobs.append((n, None, f["long_edge"], spec))
            edge = max(edge, f["long_edge"])
            continue
        w, h = f["size"]
        if spec.get("fit") == "pad":
            box, need = (0, 0, 1, 1), max(w, h)
        else:
            box = crop_box(plan, w / h, spec)
            need = w / (box[2] - box[0]) * max(1, plan.shape[0] / plan.shape[1])
        jobs.append((n, box, (w, h), spec))
        edge = max(edge, int(need * 1.2))
    edge = min(edge, 6000)
    photo = develop(r, edge)
    done, tiles, notes = finish_range(photo.img), [], []
    look_finish = r.get("finish") or {}
    folder = r["_path"].parent
    prefix = r["_photo"].stem + ("" if r["_path"].stem == "recipe" else f"_{r['_path'].stem}")
    for n, box, size, spec in jobs:
        if box is None:
            out = resize_long(done, size)
        elif spec.get("fit") == "pad":
            out = pad(done, size, spec.get("color", "blur"))
        else:
            out, k = cut(done, box, size)
            if k > 1.25:
                notes.append(f"CHECK {n} was enlarged {k:.1f} times and will look soft. Zoom out, or use a larger original.")
            for i, f in enumerate(plan.faces[:6]):
                b = f["box"]
                inside = max(0, min(b[0] + b[2], box[2]) - max(b[0], box[0])) * max(0, min(b[1] + b[3], box[3]) - max(b[1], box[1])) / max(b[2] * b[3], 1e-6)
                if 0.02 < inside < 0.93 and not (b[0] < 0 or b[1] < 0 or b[0] + b[2] > 1 or b[1] + b[3] > 1):
                    notes.append(f"CHECK {n} cuts through face {i}. Set crop.{n} center or box, or \"fit\": \"pad\".")
        out = ops.finish(np.asarray(out, np.float32), look_finish)
        target = save(out, folder / f"{prefix}_{n}.{a.type}", a.quality)
        where = "" if box is None or spec.get("fit") == "pad" else f", crop {', '.join(f'{v:.2f}' for v in box)}"
        print(f"WROTE   {target}  {out.shape[1]}x{out.shape[0]}, {target.stat().st_size // 1024} KB{where}")
        tile = to_8bit(resize_long(out, 640))
        if n == "avatar":                 # what is outside the circle is not seen
            yy, xx = np.mgrid[:tile.shape[0], :tile.shape[1]]
            tile = np.where((np.hypot(xx - tile.shape[1] / 2, yy - tile.shape[0] / 2) > min(tile.shape[:2]) / 2)[..., None], tile // 4 + 170, tile).astype(np.uint8)
        tiles.append(label(tile, n))
    print("\n".join(notes + photo.notes))
    pic = sheet(tiles, min(4, len(tiles)))
    k = min(1, 1500 / max(pic.shape[:2]))
    record(r, [folder / f"{prefix}_{n}.{a.type}" for n, *_ in jobs])
    show(folder / ("exports.jpg" if r["_path"].stem == "recipe" else f"exports-{r['_path'].stem}.jpg"), cv2.resize(pic, None, fx=k, fy=k, interpolation=cv2.INTER_AREA), "all exports, to check the crops")
    print(f"NEXT    look at it, show the user the exported files, and wait for their yes. Only after it: photo.py clean {r['_path']}")


def _custom_size(name):
    """1200x1500 in pixels, or a print such as 15x10cm at 300 dots per inch."""
    if m := re.fullmatch(r"(\d{1,2}(?:\.\d)?)x(\d{1,2}(?:\.\d)?)cm", name):
        size = [round(float(v) / 2.54 * 300) for v in m.groups()]
        return size if all(100 <= v <= 6000 for v in size) else stop(f"'{name}' is too large or too small. Prints go up to 50 cm; for a poster export full.")
    m = re.fullmatch(r"(\d{2,5})x(\d{2,5})", name)
    return [int(m[1]), int(m[2])] if m else None


def pad(img, size, color):
    """The whole photo inside the frame, on a colour or on a soft blur of itself."""
    w, h = size
    k = min(w / img.shape[1], h / img.shape[0])
    inner = cv2.resize(img, (round(img.shape[1] * k), round(img.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
    if color == "blur":
        big = max(w / img.shape[1], h / img.shape[0]) * 1.1
        s = cv2.resize(img, (int(np.ceil(img.shape[1] * big)), int(np.ceil(img.shape[0] * big))), interpolation=cv2.INTER_AREA)
        y, x = (s.shape[0] - h) // 2, (s.shape[1] - w) // 2
        out = blur(s[y:y + h, x:x + w].copy(), 0.035) * 0.55
    else:
        out = np.broadcast_to(hex_rgb(color), (h, w, 3)).astype(np.float32).copy()
    y, x = (h - inner.shape[0]) // 2, (w - inner.shape[1]) // 2
    out[y:y + inner.shape[0], x:x + inner.shape[1]] = inner
    return out


def cmd_apply(a):
    r = open_recipe(a.recipe)
    for f in a.photos:
        f = Path(f)
        folder = folder_for(f)
        target = folder / f"{a.name}.json"
        if target.resolve() == r["_path"].resolve():
            continue
        if target.exists():
            there = read_json(target)
            if there.get("style") or there.get("finish"):
                print(f"KEPT    {target} has a style already and was not changed. Use --name for a second version.")
            else:
                write_recipe(target, {**there, "style": r.get("style", []), "finish": r.get("finish", {})})
                print(f"RECIPE  {target}: its own fixes stay, the style and finish are new")
            continue
        photo = Photo(f, 2000, None, folder / WORK / "cache")
        grain = analyse.noise(photo.base)
        photo.source = photo.img = photo.base = resize_long(photo.base, 1100)
        geometry, fix, _ = analyse.first_fixes(photo, analyse.measure(photo), grain)
        write_recipe(target, {"photo": relative(f, folder), "geometry": geometry, "fix": fix, "style": r.get("style", []), "crop": {}, "finish": r.get("finish", {})})
        print(f"RECIPE  {target}")
    print("Now: photo.py compare with these recipes, to see whether they belong together. Even them out in fix, not in style.")


# ---------- what comes next, and the clean-up ----------

def digest(r):
    """One value for the recipe and its photo; the photo is read, not dated, because a copy changes dates."""
    h = hashlib.sha256(json.dumps({k: v for k, v in r.items() if k[0] != "_" and k not in ("approved", "about")}, sort_keys=True).encode())
    if r["_photo"].is_file():
        with open(r["_photo"], "rb") as f:
            while chunk := f.read(1 << 20):
                h.update(chunk)
    return h.hexdigest()[:16]


def approved(r):
    """The approved files of this recipe. A copy of an approved recipe carries the note along, but the files belong to the first one."""
    a = r.get("approved")
    if not a:
        return None
    stem = r["_path"].stem
    if a.get("recipe"):
        return a if a["recipe"] == stem else None
    return a if stem == "recipe" or all(f.startswith(f"{r['_photo'].stem}_{stem}_") for f in a["files"]) else None


def made_file(r):
    return r["_path"].parent / WORK / f"made-{r['_path'].stem}.json"


def made(r):
    f = made_file(r)
    return json.loads(f.read_text(encoding="utf-8")) if f.is_file() else None


def record(r, files):
    was, now = made(r) or approved(r) or {"files": []}, digest(r)
    names = [f.name for f in files]
    rest = [f for f in was["files"] + was.get("old", []) if f not in names and (r["_path"].parent / f).is_file()]
    same = was.get("from") == now
    made_file(r).parent.mkdir(parents=True, exist_ok=True)
    made_file(r).write_text(json.dumps({"from": now, "files": names + (rest if same else []), "old": [] if same else rest}), encoding="utf-8")


def state(r):
    was = made(r)
    if not was:
        was = approved(r)
        if was and was["from"] == digest(r):
            return "finished, cleaned up", "nothing. For a change edit the recipe, then proof and export", True
        return ("changed after it was approved" if was else "not exported yet"), "proof, then export", False
    lost = [f for f in was["files"] if not (r["_path"].parent / f).is_file()]
    if was["from"] != digest(r):
        return "changed after the last export", "proof, then export again", False
    if lost:
        return "missing: " + ", ".join(lost), "export again", False
    if was["old"]:
        return "from an earlier version: " + ", ".join(was["old"]), "export these formats again, or remove them with clean --drop FILE", False
    return "exported, not yet approved", f"show the user {', '.join(was['files'])}, and wait for their yes. Only then: photo.py clean {r['_path']}", False


def cmd_next(a):
    place = Path(a.place)
    if is_recipe(place):
        found = [place]
    else:
        folders = [place, *place.glob("edits/*"), *place.glob("*/edits/*"), *(place.glob("*") if place.name == "edits" else [])]
        found = sorted({f for d in folders if d.is_dir() and "edits" in d.resolve().parts for f in d.glob("*.json")})
    if not found:
        print("No recipe here yet.\nNEXT  photo.py look PHOTO")
    for f in found[:20]:
        r = open_recipe(f)
        line, todo, _ = state(r)
        if f.name == "recipe.json" and line == "not exported yet" and not r.get("style") and any(o != f and o.parent == f.parent for o in found):
            line, todo = "the untouched start of the other versions", f"nothing; it goes with the clean-up: photo.py clean CHOSEN.json --drop {f.name}"
        print(f"{f}: {line}\nNEXT  {todo}")


def cmd_clean(a):
    """Only after the user's yes: previews and stored masks go; the exports, the recipe and the original stay."""
    if not a.recipes and not a.drop:
        stop("name the recipe the user approved: photo.py clean RECIPE. They want none of them: photo.py clean --drop RECIPE")
    keep, why, doomed = [open_recipe(f) for f in a.recipes], [], []
    mine = {r["_path"].resolve() for r in keep}
    for r in keep:
        line, _, done = state(r)
        was = made(r) or approved(r) or {"files": [], "old": []}
        stale = [f for f in was.get("old", []) if (r["_path"].parent / f).resolve() not in {Path(d).resolve() for d in a.drop}]
        if not done and not (line == "exported, not yet approved" or line.startswith("from an earlier version") and not stale):
            why.append(f"{r['_path']}: {line}")
    for f in map(Path, a.drop):
        if is_recipe(f):
            if f.resolve() in mine:
                stop(f"{f} is both approved and dropped. Name it once.")
            r = open_recipe(f)
            was = made(r) or {"files": [], "old": []}
            doomed += [f, *(f.parent / x for x in was["files"] + was["old"])]
        elif any(f.resolve() == (r["_path"].parent / x).resolve() for r in keep for x in (made(r) or {}).get("old", [])):
            doomed.append(f)
        else:
            why.append(f"{f}: photo.py did not make it, so it does not remove it")
    if why:
        stop("nothing was removed.\n  " + "\n  ".join(why))
    kept, r_files = [], {}
    for r in keep:
        was = made(r) or approved(r)
        r_files[r["_path"]] = was["files"]
        clean_ = {k: v for k, v in r.items() if k[0] != "_"}
        write_recipe(r["_path"], {**clean_, "approved": {"recipe": r["_path"].stem, "from": was["from"], "files": was["files"]}})
        kept += [*was["files"], r["_path"].name]
    safe = {(r["_path"].parent / x).resolve() for r in keep for x in r_files[r["_path"]]}
    places = {r["_path"].parent for r in keep} | {f.parent for f in doomed}
    for d in places:                               # also what was approved with a recipe that is not named now
        for f in d.glob("*.json"):
            if f.resolve() not in mine and f not in doomed and is_recipe(f):
                safe |= {(d / x).resolve() for x in (approved(open_recipe(f)) or {"files": []})["files"]}
    doomed = [f for f in doomed if f.resolve() not in safe]      # what the user approved is never removed
    for f in doomed:
        f.unlink(missing_ok=True)
    for d in places:
        others = [f for f in d.glob("*.json") if f.resolve() not in mine]
        for f in sorted((d / WORK).glob("*")) if (d / WORK).is_dir() else []:
            if others and f.name in ("cache", ".gitignore", *(f"made-{o.stem}.json" for o in others)):
                continue                  # another version in this folder is still being worked on
            shutil.rmtree(f) if f.is_dir() else f.unlink()
        if (d / WORK).is_dir() and not any((d / WORK).iterdir()):
            (d / WORK).rmdir()
        for o in others:
            print(f"STILL HERE  {o}: another version. If the user does not want it: photo.py clean {' '.join(a.recipes + ['--drop', str(o)])}")
    print(f"Removed the previews and stored masks{', and ' + ', '.join(f.name for f in doomed) if doomed else ''}. Kept: {', '.join([*kept, 'the original'])}")


def cmd_ops(a):
    if any(n in ("vignette", "grain", "border", "sharpen", "finish") for n in a.names):
        stop('vignette, grain, border and sharpen are no steps. They stand in "finish" of the recipe: "finish": {"vignette": 10, "grain": 12}. List: photo.py ops')
    for n in a.names:
        if n not in ops.OPS:
            stop(f"unknown op '{n}'. Known: {', '.join(ops.OPS)}.")
    group = None
    for n, o in ops.OPS.items():
        if a.names and n not in a.names:
            continue
        if not a.names:
            if o["group"] != group:
                group = o["group"]
                print(f"\n{group.upper()}")
            print(f"  {n:14}{o['about']}. [{', '.join(o['params'])}]")
            continue
        print(f"{n}: {o['about']}.")
        for k, v in o["params"].items():
            print(f"  {k:12}{v} (default {json.dumps(o['defaults'][k])})")
    if a.names:
        print("Every step also takes mask, amount (0-1, how much of the step is used), off and why.")
    else:
        print("\nMASKS, as a name or an object; several keys in one object narrow it down")
        for k, v in mk.KEYS.items():
            print(f"  {k:14}{v}")
        print('\nFINISH, on every export after the crop: vignette, vignette_center, vignette_size, grain, grain_size, border (% of the short edge), border_color, sharpen (default 35)')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("look"); c.add_argument("photo"); c.add_argument("--name", default="recipe")
    c = sub.add_parser("looks"); c.add_argument("recipe", nargs="?"); c.add_argument("names", nargs="*"); c.add_argument("--strength", type=float, default=1.0)
    c = sub.add_parser("proof"); c.add_argument("recipe"); c.add_argument("--size", type=int)
    c = sub.add_parser("zoom"); c.add_argument("recipe"); c.add_argument("--at"); c.add_argument("--face", type=int, default=0)
    c = sub.add_parser("mask"); c.add_argument("recipe"); c.add_argument("mask")
    c = sub.add_parser("compare"); c.add_argument("recipes", nargs="+"); c.add_argument("--exports", metavar="FORMAT", help="the finished files of a set side by side, in the order you name them, such as --exports instagram")
    c = sub.add_parser("export"); c.add_argument("recipe"); c.add_argument("--for", default="instagram"); c.add_argument("--type", choices=["jpg", "png", "webp", "tif"], default="jpg"); c.add_argument("--quality", type=int, default=93)
    c = sub.add_parser("apply"); c.add_argument("recipe"); c.add_argument("photos", nargs="+"); c.add_argument("--name", default="recipe")
    c = sub.add_parser("ops"); c.add_argument("names", nargs="*")
    sub.add_parser("formats")
    c = sub.add_parser("next"); c.add_argument("place", nargs="?", default=".", help="a recipe, or the folder of the photos")
    c = sub.add_parser("clean"); c.add_argument("recipes", nargs="*", help="the recipes whose pictures the user approved"); c.add_argument("--drop", nargs="+", default=[], help="versions the user did not choose, with their exports")
    a = ap.parse_args()
    if a.cmd == "formats":
        for n, f in read_json(ASSETS / "formats.json").items():
            size = "x".join(map(str, f["size"])) if "size" in f else f"long edge {f['long_edge']}"
            print(f"{n:16}{size:16}{f['note']}")
        print("Or any size, such as 1200x1500.")
        return
    globals()[f"cmd_{a.cmd}"](a)


if __name__ == "__main__":
    main()
