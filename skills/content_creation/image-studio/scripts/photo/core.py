"""Colour maths, files and the Photo object that every edit works on.

The picture is float32 RGB in linear light, with sRGB primaries. 1.0 is white; a raw file keeps values above 1.0, so highlights can still come back.
Lengths are given as a fraction of the long edge, so a small proof and the full-size file look the same.
"""
import hashlib
import io
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageCms, ImageOps

ASSETS = Path(__file__).resolve().parents[2] / "assets/photo"
RAW = {".3fr", ".arw", ".cr2", ".cr3", ".crw", ".dcr", ".dng", ".erf", ".iiq", ".kdc", ".mef", ".mos", ".mrw", ".nef", ".nrw", ".orf", ".pef", ".raf", ".raw", ".rw2", ".rwl", ".sr2", ".srf", ".srw", ".x3f"}
MID = 0.18 ** (1 / 2.2)  # middle grey on the perceptual scale
Image.MAX_IMAGE_PIXELS = 400_000_000


def stop(message):
    sys.exit(f"STOP: {message}")


# ---------- colour ----------

def smooth(lo, hi, x):
    """0 below lo, 1 above hi, a soft S between. With lo > hi it falls instead."""
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def luma(rgb):
    return rgb[..., 0] * 0.2126 + rgb[..., 1] * 0.7152 + rgb[..., 2] * 0.0722


def perceptual(y):
    """Linear light to a scale where equal steps look equal."""
    return np.power(np.maximum(y, 0), 1 / 2.2)


def set_tone(rgb, old, new):
    """Change brightness from old to new (both perceptual) and keep hue and saturation. Near black it adds, because a ratio would explode there."""
    old = np.maximum(old, 0)
    ratio = np.power(np.maximum(new, 0) / np.maximum(old, 0.02), 2.2)
    lift = np.where(old < 0.02, np.power(np.maximum(new, 0), 2.2) - luma(rgb) * ratio, 0)
    return rgb * ratio[..., None] + lift[..., None]


def srgb_encode(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-8), 1 / 2.4) - 0.055).astype(np.float32)


def srgb_decode(x):
    return np.where(x <= 0.04045, x / 12.92, np.power((np.maximum(x, 0) + 0.055) / 1.055, 2.4)).astype(np.float32)


M1 = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]], np.float32)
M2 = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]], np.float32)
M1i, M2i = np.linalg.inv(M1).astype(np.float32), np.linalg.inv(M2).astype(np.float32)


def to_oklab(rgb):
    """L 0-1, a green to red, b blue to yellow. A move here changes what the eye sees by the same amount everywhere."""
    return np.cbrt(rgb @ M1.T) @ M2.T


def from_oklab(lab):
    return ((lab @ M2i.T) ** 3) @ M1i.T


HUES = {"red": 27, "orange": 58, "yellow": 100, "green": 142, "aqua": 195, "teal": 200, "blue": 255, "purple": 305, "magenta": 345, "pink": 0, "warm": 65, "cool": 245, "gold": 80, "cyan": 210}


def hue_of(value):
    """A colour name, the hue of a hex colour, or degrees on the OKLab wheel."""
    if isinstance(value, str):
        if value.startswith("#"):
            _, a, b = to_oklab(np.asarray(hex_rgb(value), np.float32).reshape(1, 3))[0]
            return float(np.degrees(np.arctan2(b, a)) % 360)
        if value not in HUES:
            stop(f"unknown colour name '{value}'. Use one of {', '.join(HUES)}, a hex colour, or degrees 0-360.")
        return float(HUES[value])
    return float(value)


def rgb_of(value):
    """'#ffcc88', a colour name, or a black-body temperature such as 3200 (candle and lamp light is low, shade is high), as linear RGB with luminance 1."""
    if isinstance(value, (int, float)):
        t = np.clip(value, 1500, 15000) / 100
        r = 255 if t <= 66 else 329.7 * (t - 60) ** -0.1332
        g = 99.47 * np.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -0.0755
        b = 255 if t >= 66 else (0 if t <= 19 else 138.52 * np.log(t - 10) - 305.04)
        c = srgb_decode(np.clip(np.array([r, g, b], np.float32) / 255, 0, 1)) / srgb_decode(np.array([1.0, 0.976, 0.992], np.float32))
    elif value.startswith("#"):
        c = hex_rgb(value)
    else:
        h = np.radians(hue_of(value))
        c = np.maximum(from_oklab(np.array([[0.75, 0.11 * np.cos(h), 0.11 * np.sin(h)]], np.float32))[0], 0)
    return (c / max(float(luma(c)), 1e-3)).astype(np.float32)


def hex_rgb(value):
    v = value.lstrip("#")
    try:
        return srgb_decode(np.array([int(v[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255)
    except ValueError:
        stop(f"'{value}' is not a colour like #ffcc88.")


# ---------- filters ----------

def px(img, fraction, least=1):
    return max(least, int(round(max(img.shape[:2]) * fraction)))


def blur(x, fraction):
    """Gaussian blur; the size is a fraction of the long edge. Big blurs run on a small copy, which looks the same and is fast."""
    sigma = max(x.shape[:2]) * fraction
    if sigma < 0.3:
        return x.copy()
    k = max(1, int(sigma / 6))
    if k == 1:
        return cv2.GaussianBlur(x, (0, 0), sigma)
    h, w = x.shape[:2]
    small = cv2.resize(x, (max(2, w // k), max(2, h // k)), interpolation=cv2.INTER_AREA)
    return cv2.resize(cv2.GaussianBlur(small, (0, 0), sigma / k), (w, h), interpolation=cv2.INTER_CUBIC)


def guided(guide, src, fraction, eps):
    """Smooth src but keep the edges of guide (one channel). This is what keeps tone moves free of halos."""
    h, w = guide.shape[:2]
    r = px(guide, fraction, 2)
    k = max(1, r // 6)
    size = (max(2, w // k), max(2, h // k))
    g = cv2.resize(guide, size, interpolation=cv2.INTER_AREA) if k > 1 else guide
    s = cv2.resize(src, size, interpolation=cv2.INTER_AREA) if k > 1 else src
    n = 2 * max(1, r // k) + 1

    def mean(x):
        return cv2.blur(x, (n, n), borderType=cv2.BORDER_REFLECT)
    mg, ms = mean(g), mean(s)
    a = (mean(g * s) - mg * ms) / (mean(g * g) - mg * mg + eps)
    b = ms - a * mg
    a, b = mean(a), mean(b)
    if k > 1:
        a, b = (cv2.resize(v, (w, h), interpolation=cv2.INTER_LINEAR) for v in (a, b))
    return a * guide + b


def spline(points):
    """A smooth curve through the points that never overshoots them. Returns a function."""
    p = np.array(sorted(points), np.float64)
    if len(p) < 2 or p.shape[1] != 2 or np.any(np.diff(p[:, 0]) <= 0):
        stop("a curve needs at least two [input, output] points with different inputs, such as [[0,0],[0.5,0.55],[1,1]].")
    x, y = p[:, 0], p[:, 1]
    d = np.diff(y) / np.diff(x)
    m = np.concatenate([[d[0]], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / np.where(d[:-1] + d[1:] == 0, 1, d[:-1] + d[1:]), 0), [d[-1]]])
    grid = np.linspace(x[0], x[-1], 2048)
    i = np.clip(np.searchsorted(x, grid, "right") - 1, 0, len(x) - 2)
    h = np.diff(x)[i]
    t = (grid - x[i]) / h
    table = (1 + 2 * t) * (1 - t) ** 2 * y[i] + t * (1 - t) ** 2 * h * m[i] + t * t * (3 - 2 * t) * y[i + 1] + t * t * (t - 1) * h * m[i + 1]

    def curve(v):
        out = np.interp(v, grid, table)
        return (out + np.maximum(v - x[-1], 0) * max(m[-1], 0)).astype(np.float32)
    return curve


# ---------- files ----------

def is_raw(path):
    return Path(path).suffix.lower() in RAW


def _exif(im):
    e = im.getexif()
    sub = e.get_ifd(0x8769)
    iso = sub.get(34855)
    return {"camera": " ".join(str(e.get(k, "")).strip() for k in (271, 272)).strip(), "iso": iso[0] if isinstance(iso, tuple) else iso,
            "f": sub.get(33437), "shutter": sub.get(33434), "mm": sub.get(37386)}


def load(path, long_edge=None):
    """Returns (linear float32 RGB, info). A raw file is matched to the brightness of the camera's own preview, then given a gentle camera-like contrast."""
    path = Path(path)
    if not path.is_file():
        stop(f"no such photo: {path}")
    try:
        if is_raw(path):
            img, info = _load_raw(path, long_edge)
        else:
            img, info = _load_image(path)
    except SystemExit:
        raise
    except Exception as e:
        stop(f"cannot read {path.name} ({type(e).__name__}: {e}). Ask the user for a JPEG, TIFF or DNG copy.")
    info["size"] = info.get("size") or (img.shape[1], img.shape[0])
    return resize_long(img, long_edge), info


def resize_long(img, long_edge):
    k = (long_edge or 1e9) / max(img.shape[:2])
    if k >= 1:
        return img
    return cv2.resize(img, (max(1, round(img.shape[1] * k)), max(1, round(img.shape[0] * k))), interpolation=cv2.INTER_AREA)


def _load_image(path):
    if path.suffix.lower() in (".heic", ".heif", ".hif", ".avif"):
        import pillow_heif
        pillow_heif.register_heif_opener()
    deep = cv2.imread(str(path), cv2.IMREAD_UNCHANGED | cv2.IMREAD_IGNORE_ORIENTATION) if path.suffix.lower() in (".tif", ".tiff", ".png") else None
    im = Image.open(path)
    info = {"raw": False, **_exif(im)}
    if deep is not None and deep.dtype == np.uint16 and deep.ndim == 3:
        rgb = srgb_decode(deep[..., 2::-1].astype(np.float32) / 65535)
        turn = im.getexif().get(274, 1)
        rgb = {3: lambda x: np.rot90(x, 2), 6: lambda x: np.rot90(x, 3), 8: lambda x: np.rot90(x, 1)}.get(turn, lambda x: x)(rgb)
        return np.ascontiguousarray(rgb), info
    icc = im.info.get("icc_profile")
    im = ImageOps.exif_transpose(im)
    if im.mode in ("RGBA", "LA", "PA") or "transparency" in im.info:
        im = im.convert("RGBA")
        white = Image.new("RGBA", im.size, "white")
        im = Image.alpha_composite(white, im)
    if icc and im.mode in ("RGB", "RGBA", "L", "CMYK"):
        try:
            im = ImageCms.profileToProfile(im.convert("RGB") if im.mode == "RGBA" else im, ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile("sRGB"), outputMode="RGB")
        except ImageCms.PyCMSError:
            pass
    return srgb_decode(np.asarray(im.convert("RGB"), np.float32) / 255), info


def _load_raw(path, long_edge):
    import rawpy
    with rawpy.imread(str(path)) as raw:
        s = raw.sizes
        info = {"raw": True}
        preview = None
        try:
            t = raw.extract_thumb()
            if t.format == rawpy.ThumbFormat.JPEG:
                p = Image.open(io.BytesIO(t.data))
                info.update(_exif(p))
                preview = srgb_decode(np.asarray(p.convert("RGB").resize((400, 300)), np.float32) / 255)
        except (rawpy.LibRawError, OSError):
            pass
        half = bool(long_edge) and long_edge <= max(s.width, s.height) / 2
        wb = raw.camera_whitebalance
        img = raw.postprocess(half_size=half, use_camera_wb=bool(wb and wb[0] > 0), use_auto_wb=not (wb and wb[0] > 0), no_auto_bright=True,
                              gamma=(1, 1), output_bps=16, highlight_mode=rawpy.HighlightMode.Blend).astype(np.float32) / 65535
        tall = s.flip in (5, 6)
        info["size"] = (s.height, s.width) if tall else (s.width, s.height)
    small = perceptual(luma(cv2.resize(img, (400, 300), interpolation=cv2.INTER_AREA)))
    if preview is not None:
        goal = float(np.median(perceptual(luma(preview))))
        info["developed"] = "brightness matched to the camera's own preview"
    else:
        goal = 0.42
        info["developed"] = "no preview inside the file, so brightness was set to a middle value"
    # The contrast step pivots on middle grey, so undo it for the goal before the gain is worked out.
    gain = float(np.clip((_uncontrast(goal, 0.22) / max(float(np.median(small)), 0.01)) ** 2.2, 0.5, 24))
    img *= gain
    y = perceptual(luma(img))
    img = set_tone(img, y, contrast_curve(y, 0.22))
    lab = to_oklab(img)
    lab[..., 1:] *= 1.12
    return from_oklab(lab), info


def contrast_curve(v, c, pivot=MID):
    """Steeper around the pivot, black stays black, and highlights run on past white, where the final shoulder catches them."""
    low = pivot * np.power(np.maximum(v, 0) / pivot, 1 + c)
    return np.where(v < pivot, low, pivot + (v - pivot) * (1 + 0.75 * c)).astype(np.float32)


def _uncontrast(v, c, pivot=MID):
    return pivot * (v / pivot) ** (1 / (1 + c)) if v < pivot else pivot + (v - pivot) / (1 + 0.75 * c)


def finish_range(img):
    """Roll values above white off softly, then bring colours a screen cannot show back in without shifting their hue."""
    top = perceptual(0.5 * luma(img) + 0.5 * img.max(axis=2))
    white = float(np.percentile(top[::4, ::4], 99.9))
    if white > 1.0:
        knee, white = 0.78, min(white, 2.2)
        s = (white - knee) / (1 - knee)
        t = np.clip((top - knee) / (white - knee), 0, 1)
        new = np.where(top > knee, knee + (1 - knee) * s * t / (1 + (s - 1) * t), top)
        img = img * np.power(new / np.maximum(top, 1e-4), 2.2)[..., None]
    y = np.clip(luma(img), 0, 1)[..., None]
    high, low = img.max(axis=2, keepdims=True), img.min(axis=2, keepdims=True)
    keep = np.minimum(np.where(high > 1, (1 - y) / np.maximum(high - y, 1e-6), 1), np.where(low < 0, y / np.maximum(y - low, 1e-6), 1))
    return np.clip(y + (img - y) * np.clip(keep, 0, 1), 0, 1).astype(np.float32)


def to_8bit(img, dither=True):
    v = srgb_encode(img) * 255
    if dither:  # hides the bands that 8 bits leave in skies and soft backgrounds
        v = v + np.random.default_rng(7).random(v.shape, np.float32) - 0.5
    return np.clip(np.rint(v), 0, 255).astype(np.uint8)


def save(img, path, quality=93):
    """Write a sRGB file. It carries no camera data, place or name."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    im = Image.fromarray(to_8bit(img))
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
    kind = path.suffix.lower()
    if kind in (".tif", ".tiff"):
        cv2.imwrite(str(path), (np.clip(srgb_encode(img), 0, 1)[..., ::-1] * 65535).round().astype(np.uint16))
    elif kind == ".png":
        im.save(path, icc_profile=icc)
    elif kind == ".webp":
        im.save(path, quality=quality, method=5, icc_profile=icc)
    else:
        im.save(path, quality=quality, subsampling=0, optimize=True, progressive=True, icc_profile=icc)
    return path


# ---------- the photo ----------

def transform(img, g):
    """Straighten, correct leaning lines and flip; then zoom in just enough that no empty corner shows."""
    if not g:
        return img
    known = {"rotate", "vertical", "horizontal", "flip", "turn"}
    if set(g) - known:
        stop(f"geometry knows {', '.join(sorted(known))}, not {', '.join(set(g) - known)}.")
    if g.get("turn"):
        img = np.ascontiguousarray(np.rot90(img, -int(round(g["turn"] / 90))))
    if g.get("flip"):
        img = np.ascontiguousarray(img[:, ::-1])
    if not any(g.get(k) for k in ("rotate", "vertical", "horizontal")):
        return img
    h, w = img.shape[:2]
    f = max(h, w)
    a = np.radians(g.get("rotate", 0))
    centre = np.array([[1, 0, -w / 2], [0, 1, -h / 2], [0, 0, 1]], np.float64)
    turn = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]])
    lean = np.array([[1, 0, 0], [0, 1, 0], [g.get("horizontal", 0) / 100 / f, g.get("vertical", 0) / 100 / f, 1]])
    base = lean @ turn @ centre
    corners = np.array([[0, 0, 1], [w, 0, 1], [w, h, 1], [0, h, 1]], np.float64).T
    lo, hi = 1.0, 4.0
    for _ in range(40):  # the smallest zoom whose corners all lie inside the source
        zoom = (lo + hi) / 2
        back = np.linalg.inv(np.array([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1]]) @ np.diag([zoom, zoom, 1]) @ base) @ corners
        p = back[:2] / back[2]
        inside = (p[0] >= -0.5).all() and (p[0] <= w + 0.5).all() and (p[1] >= -0.5).all() and (p[1] <= h + 0.5).all()
        lo, hi = (lo, zoom) if inside else (zoom, hi)
    full = np.array([[1, 0, w / 2], [0, 1, h / 2], [0, 0, 1]]) @ np.diag([hi, hi, 1]) @ base
    return cv2.warpPerspective(img, full, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


class Photo:
    """The picture while it is edited. img is the current state, base the state before the first step."""

    def __init__(self, path, long_edge=None, geometry=None, cache=None):
        self.path, self.geometry = Path(path), geometry or {}
        img, self.info = load(path, long_edge)
        self.source = img
        self.img = self.base = transform(img, self.geometry)
        self.cache = Path(cache) if cache else None
        self.notes, self._masks, self._faces = [], {}, None

    def note(self, text):
        if text not in self.notes:
            self.notes.append(text)

    @property
    def shape(self):
        return self.img.shape[:2]

    def mask(self, spec):
        import masks
        return masks.build(self, spec)

    @property
    def faces(self):
        if self._faces is None:
            import masks
            self._faces = masks.find_faces(self.base)
        return self._faces

    def cache_file(self, name):
        if not self.cache:
            return None
        st = self.path.stat()
        key = hashlib.sha1(f"{self.path.resolve()}{st.st_size}{st.st_mtime_ns}".encode()).hexdigest()[:10]
        self.cache.mkdir(parents=True, exist_ok=True)
        return self.cache / f"{name}_{key}.png"


def read_json(path):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except FileNotFoundError:
        stop(f"no such file: {path}")
    except json.JSONDecodeError as e:
        stop(f"{path} is not valid JSON, line {e.lineno}: {e.msg}.")


def tools_root():
    """Where setup.py put the tools; the environment that runs this lies in <root>/assets/tools/photo-studio/venv."""
    if os.environ.get("SKILLS_REPO_ROOT"):
        return Path(os.environ["SKILLS_REPO_ROOT"])
    return Path(sys.prefix).parents[3] if len(Path(sys.prefix).parents) > 3 else Path.cwd()
