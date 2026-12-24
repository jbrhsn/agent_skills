"""Pictures out of videos: measuring them small, and showing many in one collage."""
import math
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from repo_env import die
from rhythm import clock

VIDEO = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi"}
PATCH = 28                 # an image costs one token per 28 x 28 pixels
MAX_SIDE, MAX_TOKENS = 1540, 1560   # above this, models with standard vision shrink the picture


def tokens(w, h):
    return math.ceil(w / PATCH) * math.ceil(h / PATCH)


def probe(ff, path):
    text = subprocess.run([str(ff), "-hide_banner", "-i", str(path)], capture_output=True, text=True, errors="replace").stderr
    length = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
    size = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", text)
    if not length or not size:
        die(f"{path} is not a video ffmpeg can read")
    w, h = int(size[1]), int(size[2])
    turned = re.search(r"rotation of (-?[\d.]+)", text)
    if turned and round(abs(float(turned[1]))) % 180 == 90:
        w, h = h, w
    fps = re.search(r"([\d.]+) fps", text)
    return {"length": int(length[1]) * 3600 + int(length[2]) * 60 + float(length[3]), "w": w, "h": h,
            "fps": float(fps[1]) if fps else 30.0, "audio": "Audio:" in text}


def small_frames(ff, path, meta):
    """The whole film as tiny pictures, enough to measure change: (frames, rate)."""
    rate = min(10.0, 6000 / meta["length"])
    k = 96 / max(meta["w"], meta["h"])
    w, h = max(2, round(meta["w"] * k)), max(2, round(meta["h"] * k))
    r = subprocess.run([str(ff), "-v", "error", "-i", str(path), "-an", "-vf", f"fps={rate},scale={w}:{h}:flags=area",
                        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True)
    f = np.frombuffer(r.stdout, np.uint8)
    if len(f) < w * h * 3:
        die(f"no pictures could be read from {path}: {r.stderr.decode(errors='replace')[:300]}")
    return f[:len(f) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3), rate


def grab(ff, path, t, width=None, crop=None):
    """One frame at full size, or scaled to a width. crop is x, y, w, h in % of the frame."""
    vf = []
    if crop:
        x, y, w, h = (c / 100 for c in crop)
        vf.append(f"crop=iw*{w}:ih*{h}:iw*{x}:ih*{y}")
    if width:
        vf.append(f"scale={width}:-2:flags=lanczos")
    r = subprocess.run([str(ff), "-v", "error", "-ss", f"{max(t, 0):.3f}", "-i", str(path), "-frames:v", "1",
                        *(["-vf", ",".join(vf)] if vf else []), "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    return Image.open(BytesIO(r.stdout)).convert("RGB") if r.stdout else None


def grab_all(ff, path, times, **kw):
    with ThreadPoolExecutor(4) as pool:
        got = list(pool.map(lambda t: grab(ff, path, t, **kw), times))
    return [(t, im) for t, im in zip(times, got) if im]


def changes(frames):
    """How much each frame differs from the one before, 0-255."""
    out = np.zeros(len(frames))
    for i in range(1, len(frames)):
        out[i] = np.abs(frames[i].astype(np.int16) - frames[i - 1]).mean()
    return out


def find_cuts(frames, diff):
    """A cut changes far more than its neighbours do, in most of the used picture. Fast motion raises the neighbours too."""
    cuts = []
    for i in range(1, len(diff)):
        near = np.r_[diff[max(1, i - 4):i], diff[i + 1:i + 5]]
        if diff[i] < 1.5 or diff[i] < 3 * (np.median(near) if len(near) else 0) + 2:
            continue
        a, b = frames[i - 1].astype(np.int16), frames[i].astype(np.int16)
        # Compare only what stands out from the ground, or a drawing on white paper never seems to change.
        used = np.zeros(a.shape[:2], bool)
        for f in (a, b):
            used |= np.abs(f - np.median(f.reshape(-1, 3), axis=0)).max(axis=2) > 24
        if used.mean() > 0.002 and (np.abs(a - b).max(axis=2) > 24)[used].mean() > 0.6 and (not cuts or i - cuts[-1] > 2):
            cuts.append(i)
    return cuts


def font(size):
    return ImageFont.load_default(size)


def grid(n, shape, side=MAX_SIDE, budget=MAX_TOKENS, head=16):
    """Columns and cell width that show n pictures as large as the budget allows. shape is height / width."""
    best = (0, 1, 60)
    for cols in range(1, n + 1):
        rows = math.ceil(n / cols)
        for w in range(side // cols - 4, 60, -2):
            total_w, total_h = cols * (w + 4), rows * (round(w * shape) + head + 4)
            if total_w <= side and total_h <= side and tokens(total_w, total_h) <= budget:
                if w > best[0]:
                    best = (w, cols, head)
                break
    return best[1], best[0]


def sheet(shots, file, side=MAX_SIDE, budget=MAX_TOKENS, labels=None):
    """Pictures side by side with their time above each. Returns what looking at it costs."""
    if not shots:
        return None
    shape = shots[0][1].height / shots[0][1].width
    cols, w = grid(len(shots), shape, side, budget)
    h, head = round(w * shape), 16
    rows = math.ceil(len(shots) / cols)
    page = Image.new("RGB", (cols * (w + 4), rows * (h + head + 4)), "#2B4C7E")   # a colour no film ground is likely to have
    pen = ImageDraw.Draw(page)
    for i, (t, im) in enumerate(shots):
        x, y = i % cols * (w + 4) + 2, i // cols * (h + head + 4) + 2
        pen.text((x + 2, y), labels[i] if labels else clock(t), fill="white", font=font(13))
        page.paste(im.resize((w, h), Image.LANCZOS), (x, y + head))
    page.save(file, quality=88)
    return {"file": file, "n": len(shots), "tokens": tokens(*page.size), "from": shots[0][0], "to": shots[-1][0], "cell": w}


def ruler(im, crop):
    """A picture with a scale in % of the whole frame along the top and left."""
    pad = 30
    out = Image.new("RGB", (im.width + pad, im.height + pad), "#2B4C7E")
    out.paste(im, (pad, pad))
    pen, (x0, y0, w, h) = ImageDraw.Draw(out), crop or [0, 0, 100, 100]
    for along, size, first, span in (("x", im.width, x0, w), ("y", im.height, y0, h)):
        step = 10 if span > 45 else 5 if span > 18 else 2
        for v in range(math.ceil(first / step) * step, int(first + span) + 1, step):
            p = pad + (v - first) / span * size
            if along == "x":
                pen.line([p, pad - 7, p, pad], fill="white")
                pen.text((min(p - 7, out.width - 26), 4), str(v), fill="white", font=font(13))
            else:
                pen.line([pad - 7, p, pad, p], fill="white")
                pen.text((2, min(p - 8, out.height - 16)), str(v), fill="white", font=font(13))
    return out
