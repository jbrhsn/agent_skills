"""Every edit step. Each takes the Photo and returns a new picture; the runner blends it in by mask and amount.

Amounts run from -100 to 100 or 0 to 100 unless the help says otherwise. `photo.py ops` prints the help from this file.
"""
import importlib.util
import inspect
from pathlib import Path

import cv2
import numpy as np

import masks as mk
from core import (HUES, MID, ASSETS, blur, contrast_curve, finish_range, from_oklab, guided, hex_rgb, hue_of, load, luma, perceptual, px, read_json, resize_long,
                  rgb_of, set_tone, smooth, spline, srgb_encode, srgb_decode, stop, to_oklab)

OPS = {}


def op(name, group, about, /, **params):
    def add(fn):
        defaults = {k.rstrip("_"): p.default for k, p in list(inspect.signature(fn).parameters.items())[1:]}
        OPS[name] = {"fn": fn, "group": group, "about": about, "params": {k.rstrip("_"): v for k, v in params.items()}, "names": {k.rstrip("_"): k for k in inspect.signature(fn).parameters}, "defaults": defaults}
        return fn
    return add


def find_file(photo, file):
    """A path in a recipe is seen from the recipe's folder, or else from the current one."""
    near = getattr(photo, "folder", Path.cwd()) / str(file)
    return near if near.is_file() else Path(file)


def run_step(photo, step):
    """Run one step from a recipe on the photo."""
    if not isinstance(step, dict) or "op" not in step:
        stop(f'each step is an object with an "op", such as {{"op": "exposure", "ev": 0.4}}; got {step!r}.')
    name = step["op"]
    if name not in OPS:
        near = [k for k in OPS if k[:3] == str(name)[:3]]
        stop(f"unknown op '{name}'.{' Did you mean ' + ' or '.join(near) + '?' if near else ''} Known: {', '.join(OPS)}.")
    if step.get("off"):
        return
    spec = OPS[name]
    args = {k: v for k, v in step.items() if k not in ("op", "mask", "amount", "off", "why")}
    wrong = set(args) - set(spec["defaults"])
    if wrong:
        stop(f"{name} does not know {', '.join(sorted(wrong))}. It takes {', '.join(spec['defaults']) or 'no settings'}, and every step takes mask, amount, off and why.")
    photo.asking = f"step {name}: "
    try:
        new = spec["fn"](photo, **{spec["names"][k]: v for k, v in args.items()})
    except (TypeError, ValueError, KeyError, IndexError, cv2.error) as e:
        stop(f"step {name} failed ({type(e).__name__}: {e}). Check its settings with: photo.py ops {name}")
    amount = float(step.get("amount", 1.0))
    if step.get("mask") is not None:
        m = photo.mask(step["mask"])[..., None] * amount
        new = photo.img + (new - photo.img) * m
    elif amount != 1.0:
        new = photo.img + (new - photo.img) * amount
    if name != "look" and np.array_equal(new, photo.img):
        photo.note(f"CHECK step {name} changed nothing: its settings are at zero, its mask is empty, or it found nothing to work on.")
    photo.img = np.nan_to_num(new, nan=0, posinf=4, neginf=0).astype(np.float32)


# ---------- light ----------

@op("exposure", "light", "More or less light, like opening the lens", ev="stops: 1 doubles the light, -1 halves it")
def exposure(p, ev=0.0):
    return p.img * 2.0 ** ev


@op("tone", "light", "Brightness by zone, without halos. The main tool for a balanced photo",
    highlights="bright parts; minus brings back skies and white clothes", shadows="dark parts; plus opens them", whites="the brightest end", blacks="the darkest end; minus gives depth",
    contrast="around middle grey", mids="middle greys alone")
def tone(p, highlights=0, shadows=0, whites=0, blacks=0, contrast=0, mids=0):
    img = p.img
    if highlights or shadows:
        v = perceptual(luma(img))
        base = np.maximum(guided(v, v, 0.03, 0.006), 0)
        ev = shadows / 100 * 1.7 * smooth(0.62, 0.05, base) * smooth(-0.02, 0.06, base) + highlights / 100 * 1.5 * smooth(0.42, 1.02, base)
        if highlights < 0:
            ev = ev + highlights / 100 * 0.6 * smooth(1.0, 1.6, base)
        img = img * np.power(2.0, ev)[..., None]
    if whites or blacks or contrast or mids:
        v = perceptual(luma(img))
        n = v
        if contrast:
            n = contrast_curve(n, contrast / 100 * 0.8)
        if mids:
            n = n + mids / 100 * 0.16 * np.exp(-(((n - MID) / 0.22) ** 2))
        if whites:
            n = n * (1 + whites / 100 * 0.22 * smooth(0.35, 1.0, n))
        if blacks > 0:
            n = n + blacks / 100 * 0.11 * np.power(np.clip(1 - n, 0, 1), 5)
        if blacks < 0:  # moves the black point, and never folds dark tones over
            d = -blacks / 100 * 0.15 * np.power(np.clip(1 - n, 0, 1), 2.2)
            n = np.square(np.maximum(n, 0)) / (np.maximum(n, 0) + d + 1e-6)
        img = set_tone(img, v, n)
    return img


@op("curve", "light", "A free tone curve. Lift the first point for faded blacks, lower the last for soft whites", points="[[in, out], ...] on a 0-1 scale where 0.46 is middle grey",
    channel="luma keeps colours; rgb adds colour with contrast, like film; r, g or b bends one colour")
def curve(p, points=((0, 0), (1, 1)), channel="luma"):
    f = spline(points)
    if channel == "luma":
        v = perceptual(luma(p.img))
        return set_tone(p.img, v, f(v))
    if channel not in ("rgb", "r", "g", "b"):
        stop("curve channel is luma, rgb, r, g or b.")
    out = p.img.copy()
    for i, c in enumerate("rgb"):
        if channel in ("rgb", c):
            out[..., i] = np.power(np.maximum(f(perceptual(p.img[..., i])), 0), 2.2)
    return out


@op("light", "light", "Adds a lamp, a window or sun. Multiplies what is there, so dark cloth stays dark, as with real light",
    at="[x, y] centre, may lie outside the photo", size="radius as a fraction of the long edge", ev="strength in stops; minus makes shade", color="#hex, a colour name, or kelvin such as 3200 warm, 7500 cool",
    stretch="over 1 makes it wide, under 1 tall", angle="turns a stretched light, degrees", haze="0-100: glow in the air itself, for sun or neon")
def light(p, at=(0.3, 0.2), size=0.5, ev=0.8, color=None, stretch=1.0, angle=0, haze=0):
    h, w = p.shape
    x, y = mk.grid((h, w))
    a, r = np.radians(angle), max(h, w) * size
    dx, dy = x - at[0] * w, y - at[1] * h
    u, v = (dx * np.cos(a) + dy * np.sin(a)) / (r * stretch ** 0.5), (-dx * np.sin(a) + dy * np.cos(a)) / (r / stretch ** 0.5)
    fall = np.exp(-1.6 * (u * u + v * v))[..., None]
    c = rgb_of(color) if color is not None else np.ones(3, np.float32)
    out = p.img * (1 + (2.0 ** ev * c - 1) * fall) if ev >= 0 else p.img * np.power(2.0, ev * fall)
    if haze:
        out = out + c * fall ** 1.5 * (haze / 100 * 0.45) * np.clip(1.1 - luma(out)[..., None], 0, 1)
    return np.maximum(out, 0)


@op("relight", "light", "Turns the light on people to come from a side: a rounded shape is guessed from the subject and faces, then lit",
    source="left, right, top, or degrees: 0 is right, 90 is top, 180 is left", ev="stops between the lit and the shaded side, 0.3-1.5", height="0-90: low is raking and dramatic, high is frontal and soft",
    color="colour of the lit side, #hex, name or kelvin", shade="0-100: how much of the effect darkens, the rest brightens", body="false lights only the faces")
def relight(p, source="left", ev=0.7, height=35, color=None, shade=60, body=True):
    ang = np.radians({"left": 180, "right": 0, "top": 90}.get(source, source))
    h, w = p.shape
    if not p.faces and not body:
        p.note("CHECK relight found no face, so nothing changed. Use op light instead.")
        return p.img
    normal, strength = np.zeros((h, w, 2), np.float32), np.zeros((h, w), np.float32)
    x, y = mk.grid((h, w))
    if body:
        m = p.mask("subject")
        solid = (m > 0.5).astype(np.uint8)
        k = 400 / max(h, w)
        d = cv2.distanceTransform(cv2.resize(solid, None, fx=k, fy=k, interpolation=cv2.INTER_NEAREST), cv2.DIST_L2, 5)
        reach = max(float(np.percentile(d[d > 0], 97)) if (d > 0).any() else 1, 1)
        t = np.clip(d / reach, 0, 1)
        z = cv2.GaussianBlur(np.sqrt(1 - (1 - t) ** 2) * reach, (0, 0), max(2.0, reach * 0.16))
        gy, gx = np.gradient(z)
        normal = cv2.resize(np.dstack([-gx, gy]).astype(np.float32), (w, h), interpolation=cv2.INTER_LINEAR)
        strength = m
    for f in p.faces:
        (cx, cy), (bw, bh) = f["center"] * (w, h), f["box"][2:] * (w, h)
        rx, ry = bw * 0.72, bh * 0.68
        u, v = (x - cx) / rx, (y - cy) / ry
        r2 = u * u + v * v
        fade = smooth(1.25, 0.75, np.sqrt(r2))[..., None]
        z = np.sqrt(np.maximum(1 - r2 * 0.8, 0.12))
        n = np.dstack([u / z, -v / z]) * 0.8
        normal = normal * (1 - fade) + n * fade
        strength = np.maximum(strength, fade[..., 0])
    nz = 1 / np.sqrt(1 + (normal ** 2).sum(axis=2))
    el = np.radians(height)
    lit = (normal[..., 0] * np.cos(ang) * np.cos(el) + normal[..., 1] * np.sin(ang) * np.cos(el) + np.sin(el)) * nz
    lit = np.clip((lit - np.sin(el)) / max(np.cos(el), 0.2), -1, 1)
    lit = blur(lit.astype(np.float32), 0.004)
    gain = ev * strength * np.where(lit > 0, lit * (1 - shade / 100), lit * shade / 100)
    out = p.img * np.power(2.0, gain)[..., None]
    if color is not None:
        tint = (np.clip(lit, 0, 1) * strength * min(1.0, ev))[..., None] * 0.7
        out = out * (1 + (rgb_of(color) - 1) * tint)
    return np.maximum(out, 0)


# ---------- detail ----------

@op("clarity", "detail", "Contrast inside medium shapes. Plus for stone, food and cloth; minus for soft skin or dream light", value="-100 to 100", radius="size of the shapes, fraction of the long edge")
def clarity(p, value=0, radius=0.02):
    v = perceptual(luma(p.img))
    d = v - guided(v, v, radius, 0.012)
    return set_tone(p.img, v, v + value / 100 * 1.1 * d * smooth(0.0, 0.2, v) * smooth(1.15, 0.75, v))


@op("texture", "detail", "Contrast in fine structure such as hair, bark and fabric, without touching noise much", value="-100 to 100")
def texture(p, value=0):
    v = perceptual(luma(p.img))
    d = blur(v, 0.0006) - blur(v, 0.0035)
    d = np.sign(d) * np.maximum(np.abs(d) - 0.003, 0)
    return set_tone(p.img, v, v + value / 100 * 1.4 * np.clip(d, -0.12, 0.12) * smooth(0.0, 0.15, v))


@op("dehaze", "detail", "Plus cuts mist and flare, minus adds soft mist", value="-100 to 100")
def dehaze(p, value=0):
    img = np.maximum(p.img, 0)
    small = np.clip(resize_long(img, 600), 0, 1.5)
    k = np.ones((9, 9), np.uint8)
    dark = cv2.erode(small.min(axis=2), k)
    air = np.maximum(np.median(small.reshape(-1, 3)[dark.ravel() >= np.percentile(dark, 99.5)], axis=0), 0.15)
    if value < 0:
        far = blur(cv2.resize(cv2.erode((small / air).min(axis=2), k), p.shape[::-1]), 0.01)
        m = (-value / 100 * np.clip(0.18 + 0.5 * far, 0, 0.7))[..., None]
        return img * (1 - m) + air * 0.85 * m
    t = 1 - value / 100 * 0.85 * np.clip(cv2.erode((small / air).min(axis=2), k), 0, 1)
    t = cv2.resize(t.astype(np.float32), p.shape[::-1], interpolation=cv2.INTER_LINEAR)
    t = np.clip(guided(perceptual(luma(np.clip(img, 0, 1))), t, 0.03, 1e-3), 0.25, 1)[..., None]
    out = np.maximum((img - air) / t + air, img * 0.15)
    before, after = perceptual(luma(img)), perceptual(luma(out))
    drop = float(np.mean(before) - np.mean(after))
    return set_tone(out, after, after + drop * 0.7 * smooth(0, 0.35, after) * smooth(1.05, 0.6, after))


@op("denoise", "detail", "Removes grain from high ISO. Do it before clarity and sharpening", luma_="0-100: brightness grain; over 50 looks waxy", chroma="0-100: coloured specks, safe to use strongly")
def denoise(p, luma_=20, chroma=50):
    lab = to_oklab(np.maximum(p.img, 0))
    L = lab[..., 0].copy()
    if chroma:
        for i in (1, 2):
            lab[..., i] = lab[..., i] * (1 - chroma / 100) + guided(L, cv2.medianBlur(lab[..., i], 5), 0.004, 2e-4) * chroma / 100
    if luma_:
        top = max(1.0, float(L.max()))
        n16 = (np.clip(L / top, 0, 1) * 65535).astype(np.uint16)
        clean = cv2.fastNlMeansDenoising(n16, [float(900 + luma_ * 45)], templateWindowSize=5, searchWindowSize=15, normType=cv2.NORM_L1).astype(np.float32) / 65535 * top
        lab[..., 0] = L + (clean - L) * min(1.0, luma_ / 100 * 1.3)
    return from_oklab(lab)


@op("sharpen", "detail", "Crisp edges, held back in smooth areas. Exports are sharpened for the screen anyway, so use this only for a soft photo", value="0-100", radius="fraction of the long edge")
def sharpen(p, value=30, radius=0.0005):
    v = perceptual(luma(p.img))
    d = v - blur(v, max(radius, 0.8 / max(p.shape)))
    k = np.ones((3, 3), np.uint8)
    lo, hi = cv2.erode(v, k), cv2.dilate(v, k)
    edges = smooth(0.01, 0.06, blur(hi - lo, 0.0008))
    return set_tone(p.img, v, np.clip(v + value / 100 * 2.2 * d * edges, lo - 0.015, hi + 0.015))


@op("defringe", "detail", "Removes purple or green lines along hard edges", value="0-100")
def defringe(p, value=70):
    lab = to_oklab(np.maximum(p.img, 0))
    L = lab[..., 0]
    k = np.ones((3, 3), np.uint8)
    n = max(1, px(p.img, 0.0015))
    near = cv2.dilate(smooth(0.12, 0.3, cv2.dilate(L, k) - cv2.erode(L, k)).astype(np.float32), k, iterations=n)
    H = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    fringe = np.maximum(smooth(270, 290, H) * smooth(350, 335, H), smooth(125, 140, H) * smooth(185, 170, H))
    lab[..., 1:] *= (1 - value / 100 * blur(near * fringe, 0.0005))[..., None]
    return from_oklab(lab)


@op("heal", "detail", "Repairs small spots with nearby texture: dust, a pimple, a stain, a bit of litter. Not for large objects",
    spots="[[x, y, r], ...], r as a fraction of the long edge, a little larger than the spot", auto="0-100: finds red blemishes on skin by itself and leaves moles and freckles")
def heal(p, spots=(), auto=0):
    img = p.img.copy()
    h, w = p.shape
    todo = [(s[0] * w, s[1] * h, max(2.0, s[2] * max(h, w))) for s in spots]
    if auto:
        for cx, cy, r in _blemishes(p, auto):
            _patch(img, cx, cy, r, 0.035)
    for cx, cy, r in todo:
        _patch(img, cx, cy, r)
    return img


def _blemishes(p, strength):
    skin = p.mask("skin")
    lab = to_oklab(np.maximum(p.img, 0))
    h, w = p.shape
    out = []
    for f in p.faces[:6]:
        s = f["size"] * max(h, w)
        if s < 120:
            continue
        bump = cv2.GaussianBlur(lab[..., 1], (0, 0), s * 0.008) - cv2.GaussianBlur(lab[..., 1], (0, 0), s * 0.03)
        inside = (mk.face_mask(p, p.faces.index(f), 1.05) > 0.4) & (skin > 0.6)
        if inside.sum() < 500:
            continue
        n = max(3, int(s * 0.05)) | 1  # stay clear of brows, lashes, beard and nostrils
        dark = (lab[..., 0] < np.median(lab[..., 0][inside]) - 0.13).astype(np.uint8)
        inside &= cv2.dilate(cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n))) == 0
        if inside.sum() < 500:
            continue
        limit = max(0.006, float(np.std(bump[inside])) * (5.0 - strength / 100 * 2.5))
        n, _, st, mid = cv2.connectedComponentsWithStats(((bump > limit) & inside).astype(np.uint8))
        for i in range(1, n):
            size = max(st[i][2], st[i][3])
            if s * 0.006 < size < s * 0.06 and st[i][4] > 0.35 * st[i][2] * st[i][3]:
                out.append((float(mid[i][0]), float(mid[i][1]), size * 0.95))
    return out[:40]


def _patch(img, cx, cy, r, limit=None):
    """Borrow the nearby disc whose rim fits best and blend its texture onto the colour that surrounds the spot."""
    h, w = img.shape[:2]
    R = int(np.ceil(r * 1.6)) + 2
    x, y = int(round(cx)), int(round(cy))
    x, y = min(max(x, R), w - R - 1), min(max(y, R), h - R - 1)
    if R * 2 + 1 > min(h, w) or R < 2:
        return
    yy, xx = np.mgrid[-R:R + 1, -R:R + 1]
    d = np.sqrt((xx - (cx - x)) ** 2 + (yy - (cy - y)) ** 2)
    rim, target = (d > r) & (d <= r * 1.6 + 1), img[y - R:y + R + 1, x - R:x + R + 1]
    tv = perceptual(np.maximum(target, 0))
    best, score = None, 1e9
    for k in (2.3, 3.1, 4.2):
        for a in np.arange(0, 2 * np.pi, np.pi / 8):
            sx, sy = int(x + np.cos(a) * r * k), int(y + np.sin(a) * r * k)
            if not (R <= sx < w - R and R <= sy < h - R):
                continue
            s = perceptual(np.maximum(img[sy - R:sy + R + 1, sx - R:sx + R + 1], 0))
            shift = tv[rim].mean(axis=0) - s[rim].mean(axis=0)
            e = float(np.mean((s[rim] + shift - tv[rim]) ** 2)) + 0.25 * float(np.mean(shift ** 2)) + 0.5 * abs(float(s[d <= r].std()) - float(tv[rim].std())) ** 2 + float(np.mean((s[d <= r].mean(axis=0) + shift - tv[rim].mean(axis=0)) ** 2))
            if e < score:
                best, score = s, e
    if best is None or (limit and score > limit ** 2):  # better a spot than a wrong patch
        return
    # Spread the difference at the rim smoothly over the inside, so light falls across the patch as it does around it.
    diff = np.where(rim[..., None], tv - best, 0).astype(np.float32)
    weight = rim.astype(np.float32)
    sig = max(1.0, r * 0.7)
    fill = cv2.GaussianBlur(diff, (0, 0), sig) / np.maximum(cv2.GaussianBlur(weight, (0, 0), sig), 1e-3)[..., None]
    a = smooth(r * 1.25, r * 0.8, d)[..., None]
    img[y - R:y + R + 1, x - R:x + R + 1] = np.power(np.maximum(tv * (1 - a) + (best + fill) * a, 0), 2.2)


# ---------- colour ----------

@op("white_balance", "colour", "Takes out a colour cast, or adds warmth on purpose", temp="-100 blue to 100 warm", tint="-100 green to 100 magenta",
    gray="[x, y] of something that is grey or white in real life; wins over temp and tint", auto="0-100: neutralises by the least colourful parts; ruins sunsets and candlelight above 50")
def white_balance(p, temp=0, tint=0, gray=None, auto=0):
    g = np.array([2 ** (0.45 * temp / 100), 2 ** (-0.28 * tint / 100), 2 ** (-0.6 * temp / 100)], np.float32)
    if gray:
        h, w = p.shape
        r, x, y = px(p.img, 0.004, 2), int(gray[0] * w), int(gray[1] * h)
        c = np.median(p.img[max(0, y - r):y + r, max(0, x - r):x + r].reshape(-1, 3), axis=0)
        if c.min() < 0.004 or c.max() > 1.2:
            p.note("CHECK the gray point is almost black or burnt out, so its colour means little. Pick a mid-bright one.")
        g = luma(c) / np.maximum(c, 1e-3)
    elif auto:
        c = cast(p.img)
        g = g * (luma(c) / np.maximum(c, 1e-3)) ** (auto / 100)
    g = g / luma(g)
    return p.img * g.astype(np.float32)


def cast(img):
    """The colour that grey things seem to have here."""
    s = resize_long(img, 500).reshape(-1, 3)
    y = perceptual(luma(s))
    s = s[(y > 0.15) & (y < 0.97)]
    if len(s) < 200:
        return np.ones(3, np.float32)
    n = s / np.maximum(luma(s), 1e-3)[:, None]
    C = np.hypot(*to_oklab(n)[:, 1:].T)
    return np.median(n[C <= np.percentile(C, 30)], axis=0)


@op("color", "colour", "Overall strength of colour", vibrance="lifts the weak colours first and goes easy on skin; the safe one", saturation="all colours alike; -100 is grey")
def color(p, vibrance=0, saturation=0):
    lab = to_oklab(np.maximum(p.img, 0))
    C, H = np.hypot(lab[..., 1], lab[..., 2]), np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    skin = smooth(38, 14, np.abs(H - 55))
    k = (1 + saturation / 100) * (1 + vibrance / 100 * 0.9 * smooth(0.22, 0.02, C) * (1 - 0.6 * skin))
    lab[..., 1:] *= np.maximum(k, 0)[..., None]
    return from_oklab(lab)


BANDS = ["red", "orange", "yellow", "green", "aqua", "blue", "purple", "magenta"]


def band_weights(lab):
    H = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360
    at = [HUES[b] for b in BANDS]
    out = {}
    for i, b in enumerate(BANDS):
        left, right = (at[i] - at[i - 1]) % 360, (at[(i + 1) % len(at)] - at[i]) % 360
        d = (H - at[i] + 180) % 360 - 180
        t = np.where(d < 0, 1 + d / left, 1 - d / right)
        out[b] = smooth(0, 1, t)
    return out, smooth(0.008, 0.035, np.hypot(lab[..., 1], lab[..., 2]))


@op("hsl", "colour", "Changes one colour family: [hue, saturation, lightness], each -100 to 100. Hue + moves along red, orange, yellow, green, aqua, blue, purple. Skin lives in orange",
    red="[h, s, l]", orange="[h, s, l]", yellow="[h, s, l]", green="[h, s, l]", aqua="[h, s, l]", blue="[h, s, l]", purple="[h, s, l]", magenta="[h, s, l]")
def hsl(p, red=None, orange=None, yellow=None, green=None, aqua=None, blue=None, purple=None, magenta=None):
    given = dict(zip(BANDS, (red, orange, yellow, green, aqua, blue, purple, magenta)))
    lab = to_oklab(np.maximum(p.img, 0))
    w, gate = band_weights(lab)
    turn, sat, lift = (np.zeros(p.shape, np.float32) for _ in range(3))
    for b, v in given.items():
        if v:
            turn += w[b] * v[0] * 0.35
            sat += w[b] * v[1] / 100
            lift += w[b] * v[2] / 100 * 0.3
    a = np.radians(turn * gate)
    c, s = np.cos(a), np.sin(a)
    k = np.maximum(1 + sat, 0)
    A, B = lab[..., 1] * k, lab[..., 2] * k
    L = lab[..., 0] * (1 + blur((lift * gate).astype(np.float32), 0.001))
    return from_oklab(np.dstack([L, A * c - B * s, A * s + B * c]).astype(np.float32))


@op("grade", "colour", "Tints shadows, middle and highlights, the heart of a film look. Each is [colour, strength] or [colour, strength, brightness]",
    shadows="such as ['teal', 30]", mids="such as ['orange', 10]", highlights="such as ['gold', 20]", balance="-100 gives the shadow tint more room, 100 the highlight tint", protect_skin="0-100: keeps shadow and middle tints off skin, which matters most for deep skin")
def grade(p, shadows=None, mids=None, highlights=None, balance=0, protect_skin=70):
    lab = to_oklab(np.maximum(p.img, 0))
    L = lab[..., 0]
    b = balance / 100 * 0.2
    zones = ((shadows, smooth(0.62 - b, 0.15 - b, L)), (mids, np.exp(-(((L - 0.55 + b) / 0.2) ** 2))), (highlights, smooth(0.5 - b, 0.95 - b, L)))
    ends = np.minimum(smooth(0, 0.18, L) * 0.75 + 0.25, smooth(1.06, 0.93, L))
    keep = 1 - p.mask("skin") * protect_skin / 100 if p.faces and protect_skin and (shadows or mids) else 1
    for v, w in zones:
        if not v:
            continue
        if v is not highlights:
            w = w * keep
        h, k = np.radians(hue_of(v[0])), v[1] / 100 * 0.085
        lab[..., 1] += w * ends * k * np.cos(h)
        lab[..., 2] += w * ends * k * np.sin(h)
        if len(v) > 2:
            lab[..., 0] = lab[..., 0] + w * v[2] / 100 * 0.15 * ends
    return from_oklab(lab)


@op("bw", "colour", "Black and white. Each colour sets how bright its grey turns out: plus orange lights up skin, minus blue darkens the sky",
    red="-100 to 100", orange="-100 to 100", yellow="-100 to 100", green="-100 to 100", aqua="-100 to 100", blue="-100 to 100", purple="-100 to 100", magenta="-100 to 100")
def bw(p, red=0, orange=0, yellow=0, green=0, aqua=0, blue=0, purple=0, magenta=0):
    given = dict(zip(BANDS, (red, orange, yellow, green, aqua, blue, purple, magenta)))
    lab = to_oklab(np.maximum(p.img, 0))
    w, _ = band_weights(lab)
    C = np.hypot(lab[..., 1], lab[..., 2])
    ev = sum(w[b] * v / 100 for b, v in given.items() if v) * smooth(0.01, 0.12, C) * 1.5 if any(given.values()) else np.zeros(p.shape, np.float32)
    y = luma(p.img) * np.power(2.0, blur(ev.astype(np.float32), 0.0015))
    return np.repeat(np.maximum(y, 0)[..., None], 3, axis=2)


@op("match", "colour", "Takes tone and colour from another photo, for a set that belongs together or a look the user likes", to="path of the reference photo, seen from the recipe", tone="0-100", color_="0-100")
def match(p, to="", tone=50, color_=70):
    ref = to_oklab(np.clip(load(find_file(p, to), 700)[0], 0, 1)).reshape(-1, 3)
    lab = to_oklab(finish_range(np.maximum(p.img, 0)))
    L = guided(lab[..., 0], lab[..., 0], 0.004, 2e-3)  # move areas, not grain
    q = np.linspace(0.5, 99.5, 24)
    a, b = np.percentile(L[::3, ::3], q), np.percentile(ref[:, 0], q)
    a = np.maximum.accumulate(a + np.arange(24) * 1e-5)
    moved = np.interp(L, a, b)
    new = lab.copy()
    for centre in (0.2, 0.5, 0.8):
        w, wr = np.exp(-(((L - centre) / 0.2) ** 2)), np.exp(-(((ref[:, 0] - centre) / 0.2) ** 2))
        if w[::3, ::3].sum() < 200 or wr.sum() < 200:
            continue
        for i in (1, 2):
            m1, m2 = np.average(lab[::3, ::3, i], weights=w[::3, ::3]), np.average(ref[:, i], weights=wr)
            new[..., i] += w * (m2 - m1) * color_ / 100 * 0.8
    sat = np.clip(np.hypot(ref[:, 1], ref[:, 2]).mean() / max(float(np.hypot(lab[..., 1], lab[..., 2]).mean()), 1e-3), 0.6, 1.5)
    new[..., 1:] *= 1 + (sat - 1) * color_ / 100 * 0.6
    new[..., 0] = lab[..., 0] + (np.clip(moved - L, -0.25, 0.25)) * tone / 100
    return from_oklab(new.astype(np.float32))


@op("lut", "colour", "Applies a .cube file the user owns", file="path of the .cube file, seen from the recipe")
def lut(p, file=""):
    size, rows, lo, hi = 0, [], [0, 0, 0], [1, 1, 1]
    try:
        text = find_file(p, file).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        stop(f"no such LUT file: {file}")
    for line in text.splitlines():
        t = line.split()
        if not t or t[0].startswith("#"):
            continue
        if t[0] == "LUT_3D_SIZE":
            size = int(t[1])
        elif t[0] == "DOMAIN_MIN":
            lo = [float(v) for v in t[1:4]]
        elif t[0] == "DOMAIN_MAX":
            hi = [float(v) for v in t[1:4]]
        elif len(t) == 3 and t[0][0] in "-.0123456789":
            rows.append([float(v) for v in t])
    if not size or len(rows) != size ** 3:
        stop(f"{file} is not a 3D .cube LUT.")
    table = np.array(rows, np.float32).reshape(size, size, size, 3)  # blue, green, red
    v = (srgb_encode(finish_range(p.img)) - np.array(lo, np.float32)) / (np.array(hi, np.float32) - np.array(lo, np.float32)) * (size - 1)
    i = np.clip(v.astype(np.int32), 0, size - 2)
    f = v - i
    out = np.zeros_like(p.img)
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                w = np.abs(1 - dr - f[..., 0]) * np.abs(1 - dg - f[..., 1]) * np.abs(1 - db - f[..., 2])
                out += table[i[..., 2] + db, i[..., 1] + dg, i[..., 0] + dr] * w[..., None]
    return srgb_decode(np.clip(out, 0, 1))


# ---------- people and subject ----------

@op("portrait", "people", "Retouches faces, scaled to their size. Pores, lines and features stay; it never makes skin lighter or faces thinner",
    smooth_="0-100: evens blotches; 25-45 is natural, over 60 is a beauty filter", even="0-100: evens patchy skin colour", shine="0-100: calms oily highlights", under_eyes="0-100: lifts dark rings",
    eyes="0-100: clearer eyes; over 50 looks unreal", teeth="0-100: less yellow", lips="0-100: a little more colour")
def portrait(p, smooth_=30, even=25, shine=25, under_eyes=25, eyes=20, teeth=20, lips=0):
    if not p.faces:
        p.note("CHECK portrait found no face, so nothing was retouched.")
        return p.img
    h, w = p.shape
    edge = max(h, w)
    skin = p.mask("skin")
    lab = to_oklab(np.maximum(p.img, 0))
    for i, f in enumerate(p.faces[:12]):
        s = f["size"] * edge
        if s < 40:
            continue
        # Work only around this face; the crop keeps large photos quick.
        cx, cy = f["center"] * (w, h)
        x0, x1 = int(max(0, cx - s * 1.5)), int(min(w, cx + s * 1.5))
        y0, y1 = int(max(0, cy - s * 1.1)), int(min(h, cy + s * 2.2))
        box = np.s_[y0:y1, x0:x1]
        m = skin[box] * mk.ellipse((y1 - y0, x1 - x0), cx - x0, cy - y0 + s * 0.4, s * 1.4, s * 1.7, 0, 0.5)
        part = lab[box].copy()
        L = part[..., 0]
        fine = cv2.GaussianBlur(L, (0, 0), max(0.7, s * 0.006))
        if smooth_:
            # Three layers: pores (kept), blotches (reduced), shape of the face (kept).
            shape = _inside_blur(fine, m, s * 0.035)
            blotch = fine - shape
            soft = blotch * smooth(0.10, 0.035, np.abs(blotch))  # strong lines and folds are features, not blotches
            L = L - soft * m * smooth_ / 100 * 0.95
        if even:
            for c in (1, 2):
                part[..., c] += (_inside_blur(part[..., c], m, s * 0.10) - cv2.GaussianBlur(part[..., c], (0, 0), max(0.7, s * 0.012))) * m * even / 100 * 0.8
        if shine:
            wide = _inside_blur(fine, m, s * 0.13)
            L = L - np.maximum(fine - wide - 0.02, 0) * m * shine / 100 * 0.75
        part[..., 0] = L
        lab[box] = part
        if under_eyes and not f["profile"]:
            _under_eyes(lab, f, skin, under_eyes, w, h)
    if eyes:
        m = p.mask("eyes")
        L = lab[..., 0]
        s = p.faces[0]["size"]
        crisp = L - blur(L, s * 0.03)
        # Lifts the iris and the white; lashes and pupil stay dark.
        lab[..., 0] = L + m * eyes / 100 * (0.55 * crisp + 0.10 * smooth(0.12, 0.4, L) * smooth(0.95, 0.7, L))
        white = m * smooth(0.45, 0.65, L) * smooth(0.07, 0.03, np.hypot(lab[..., 1], lab[..., 2]))
        lab[..., 1:] *= (1 - white * eyes / 100 * 0.5)[..., None]
    if teeth or lips:
        m = p.mask("mouth")
        L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
        base = float(np.median(L[m > 0.5])) if (m > 0.5).any() else 0.5
        white = m * smooth(base + 0.04, base + 0.16, L) * smooth(0.055, 0.03, a) * smooth(-0.01, 0.015, b)
        red = m * smooth(0.02, 0.05, a) * (1 - white)
        lab[..., 2] = b * (1 - white * teeth / 100 * 0.6)
        lab[..., 0] = L + white * teeth / 100 * 0.05
        lab[..., 1:] *= (1 + red * lips / 100 * 0.5)[..., None]
    return from_oklab(lab)


def _inside_blur(x, m, sigma):
    """Blur that only looks at skin, so hair and background never bleed into it."""
    k = max(1, int(sigma / 5))
    size = (max(2, x.shape[1] // k), max(2, x.shape[0] // k))
    a, b = (cv2.resize(v, size, interpolation=cv2.INTER_AREA) for v in (x * m, m))
    out = cv2.GaussianBlur(a, (0, 0), sigma / k) / np.maximum(cv2.GaussianBlur(b, (0, 0), sigma / k), 1e-3)
    out = cv2.resize(out, x.shape[::-1], interpolation=cv2.INTER_LINEAR)
    return np.where(m > 0.02, out, x)


def _under_eyes(lab, f, skin, k, w, h):
    a, b = f["points"]["eye1"] * (w, h), f["points"]["eye2"] * (w, h)
    d = float(np.linalg.norm(a - b))
    down = np.array([-(b - a)[1], (b - a)[0]]) / max(d, 1)
    L = lab[..., 0]
    for e in (a, b):
        c, cheek = e + down * d * 0.27, e + down * d * 0.62
        m = mk.ellipse(L.shape, c[0], c[1], d * 0.27, d * 0.13, f["angle"], 0.8) * skin
        near = mk.ellipse(L.shape, cheek[0], cheek[1], d * 0.2, d * 0.13, f["angle"], 0.2) > 0.5
        if near.sum() < 10 or (m > 0.3).sum() < 10:
            continue
        gap = float(np.median(L[near])) - float(np.median(L[m > 0.3]))
        if gap > 0:
            L += m * min(gap, 0.12) * k / 100 * 0.8


@op("bokeh", "people", "Blurs the background like a wide lens, with bright discs. The subject keeps a clean edge", size="disc size, fraction of the long edge, 0.004-0.02", keep="mask to keep sharp",
    ground="[y0, y1]: blur grows from the feet at y1 up to y0, for full-length photos", glow="0-100: how much bright points bloom")
def bokeh(p, size=0.01, keep="subject", ground=None, glow=30):
    m = p.mask(keep)
    h, w = p.shape
    if not ground:
        rows = np.flatnonzero((m > 0.5).sum(axis=1) > w * 0.01)
        if len(rows) and 0.5 < rows[-1] / h < 0.985:
            foot = rows[-1] / h
            p.note(f"CHECK the subject ends at {foot:.2f} of the height, so it stands in the picture, and the ground at its feet is blurred as strongly as the far background. Set ground: [{max(0, foot - 0.35):.2f}, {foot:.2f}], or thin legs and feet can vanish; then zoom --at the feet.")
    r = px(p.img, size, 2)
    img = np.maximum(p.img, 0)
    light = img * (1 + glow / 100 * 6 * smooth(0.75, 1.0, img.max(axis=2, keepdims=True)))
    k = 1
    while r / k > 14:
        k *= 2
    rr = max(1, r // k)
    y, x = np.mgrid[-rr:rr + 1, -rr:rr + 1]
    disc = np.clip(rr + 0.5 - np.sqrt(x * x + y * y), 0, 1).astype(np.float32)
    disc /= disc.sum()
    back = (1 - cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=max(1, px(img, 0.001))))[..., None]
    size_ = (max(2, w // k), max(2, h // k))
    a, b = (cv2.resize(v, size_, interpolation=cv2.INTER_AREA) for v in (light * back, back[..., 0]))
    a, b = cv2.filter2D(a, -1, disc, borderType=cv2.BORDER_REFLECT), cv2.filter2D(b, -1, disc, borderType=cv2.BORDER_REFLECT)
    # Behind the subject no background was seen, so it is filled from farther and farther away.
    for s in (rr, rr * 3, rr * 9):
        ga, gb = cv2.GaussianBlur(a, (0, 0), s), cv2.GaussianBlur(b, (0, 0), s)
        lack = smooth(0.12, 0.0, b)
        a, b = a + ga * lack[..., None], b + gb * lack
    soft = cv2.resize(a / np.maximum(b, 1e-4)[..., None], (w, h), interpolation=cv2.INTER_LINEAR)
    far = np.ones((h, w), np.float32)
    if ground:
        far = smooth(ground[1], ground[0], np.repeat((np.arange(h, dtype=np.float32) / h)[:, None], w, axis=1))
    a = ((1 - m) * far)[..., None]
    return img * (1 - a) + np.minimum(soft, np.maximum(img.max(), 1)) * a


@op("backdrop", "people", "Puts the subject on a plain, graded or photo background", color="#hex", to="#hex at the bottom, for a gradient", image="path of a photo to stand behind, only one the user may use",
    shadow="0-100: soft shadow under the subject, for products", keep="mask to keep")
def backdrop(p, color="#f2f0ec", to=None, image=None, shadow=0, keep="subject"):
    m = p.mask(keep)
    h, w = p.shape
    if image:
        im = load(find_file(p, image))[0]
        k = max(w / im.shape[1], h / im.shape[0])
        im = cv2.resize(im, (int(np.ceil(im.shape[1] * k)), int(np.ceil(im.shape[0] * k))), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC)
        y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2
        back = im[y:y + h, x:x + w].copy()
    else:
        t = (np.arange(h, dtype=np.float32) / max(h - 1, 1))[:, None, None]
        a, b = to_oklab(hex_rgb(color)[None]), to_oklab(hex_rgb(to or color)[None])
        back = np.maximum(from_oklab(np.broadcast_to(a * (1 - t) + b * t, (h, w, 3)).astype(np.float32)), 0)
    if shadow:
        ys, xs = np.where(m > 0.5)
        if len(ys):
            foot, x0, x1 = np.percentile(ys, 99.5), np.percentile(xs, 4), np.percentile(xs, 96)
            s = mk.ellipse((h, w), (x0 + x1) / 2, foot, (x1 - x0) * 0.62, max((x1 - x0) * 0.09, 4), 0, 0.95)
            back = back * (1 - shadow / 100 * 0.75 * blur(s, 0.008))[..., None]
    # Take the old background's colour out of half-clear edge pixels, or a line would show.
    solid = (m > 0.97).astype(np.float32)[..., None]
    inner = blur(np.maximum(p.img, 0) * solid, 0.003) / np.maximum(blur(solid[..., 0], 0.003), 1e-3)[..., None]
    rim = (smooth(0.99, 0.6, m) * smooth(0.0, 0.02, blur(solid[..., 0], 0.003)))[..., None]
    front = p.img * (1 - rim) + inner * rim
    return back * (1 - m[..., None]) + front * m[..., None]


# ---------- effects ----------

@op("glow", "effect", "Light spills from bright parts, as with a mist filter or old film", value="0-100; 10-25 is felt, not seen", radius="fraction of the long edge", color="tint of the spill: 'red' or 'orange' gives film halation", start="0-1: brightness from which light spills")
def glow(p, value=20, radius=0.02, color=None, start=0.6):
    img = np.maximum(p.img, 0)
    src = img * smooth(start, min(start + 0.35, 1.2), perceptual(luma(img)))[..., None]
    spill = 0.6 * blur(src, radius) + 0.4 * blur(src, radius * 3)
    if color is not None:
        spill = luma(spill)[..., None] * rgb_of(color)
    k = value / 100 * 1.3
    return img + spill * k * np.clip(1.15 - luma(img)[..., None], 0, 1)


@op("look", "effect", "Runs a ready-made style from the looks folder or from a file", name="name from `photo.py looks`, or a path to a .json", strength="0-1.5")
def look(p, name="", strength=1.0):
    before, steps = p.img, read_look(name, p)["steps"]
    for step in steps:
        run_step(p, step)
    after, p.img = p.img, before
    if any(s.get("op") == "bw" for s in steps):  # a weaker black and white is softer, not half coloured
        before = np.repeat(luma(before)[..., None], 3, axis=2)
    return before + (after - before) * strength


def read_look(name, photo=None):
    f = ASSETS / "looks" / f"{name}.json"
    if not f.is_file():
        f = find_file(photo, name)
        if not f.is_file():
            stop(f"no look '{name}'. Known: {', '.join(sorted(x.stem for x in (ASSETS / 'looks').glob('*.json')))}.")
    data = read_json(f)
    return data if "steps" in data else stop(f"{f} has no steps.")


@op("python", "effect", "Runs your own edit(img, photo) from a .py file, for anything the other steps cannot do. See references/photo_custom.md", file="path, seen from the recipe", args="an object handed on to edit")
def python(p, file="", args=None):
    f = find_file(p, file)
    if not f.is_file():
        stop(f"no such file: {f}")
    spec = importlib.util.spec_from_file_location(f.stem, f)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = np.asarray(mod.edit(p.img.copy(), p, **(args or {})), np.float32)
    if out.shape != p.img.shape:
        stop(f"edit() in {f.name} returned shape {out.shape}; it must return {p.img.shape}.")
    return out


# ---------- finish: runs on each export, after the crop ----------

def finish(img, f):
    """Vignette, grain and border fit the final frame, so they come last."""
    known = {"vignette": 0, "vignette_center": [0.5, 0.5], "vignette_size": 0.75, "grain": 0, "grain_size": 1.0, "border": 0, "border_color": "#ffffff", "sharpen": 35}
    if set(f) - set(known):
        stop(f"finish knows {', '.join(known)}, not {', '.join(set(f) - set(known))}.")
    f = {**known, **f}
    h, w = img.shape[:2]
    if f["vignette"]:
        x, y = mk.grid((h, w))
        cx, cy = f["vignette_center"]
        d = np.sqrt(((x / w - cx) * 2) ** 2 + ((y / h - cy) * 2) ** 2) / 1.414
        img = img * np.power(2.0, -f["vignette"] / 100 * 1.8 * smooth(f["vignette_size"] - 0.5, f["vignette_size"] + 0.45, d))[..., None]
    if f["sharpen"]:
        v = perceptual(luma(img))
        d = v - cv2.GaussianBlur(v, (0, 0), 0.7)
        d = np.sign(d) * np.maximum(np.abs(d) - 0.002, 0)
        img = set_tone(img, v, np.clip(v + f["sharpen"] / 100 * 1.6 * np.clip(d, -0.08, 0.08), 0, 1))
    if f["grain"]:
        rng = np.random.default_rng(11)
        size = max(0.5, f["grain_size"] * max(h, w) / 1600)
        n = rng.standard_normal((h, w)).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), size * 0.6)
        n /= max(float(n.std()), 1e-6)
        v = perceptual(luma(img))
        amount = f["grain"] / 100 * 0.075 * (0.35 + 0.65 * np.exp(-(((v - 0.42) / 0.3) ** 2)))
        img = set_tone(img, v, np.clip(v + n * amount, 0, 1))
    if f["border"]:
        b = int(round(min(h, w) * f["border"] / 100))
        inner = cv2.resize(img, (w - 2 * b, int(round(h * (w - 2 * b) / w))), interpolation=cv2.INTER_AREA)
        out = np.broadcast_to(hex_rgb(f["border_color"]), (h, w, 3)).copy()
        y = (h - inner.shape[0]) // 2
        out[y:y + inner.shape[0], b:w - b] = inner
        img = out
    return np.clip(img, 0, 1)
