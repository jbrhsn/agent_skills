"""Finished pictures instead of a film: drawn by the storyboard and render flows, then measured where the letters really stand."""
import json
import re

import numpy as np
from PIL import Image
from scipy import ndimage

from repo_env import die, neighbour

NOISE = r"no voice and no music|stay readable|has nothing new|stands still|no change for|leaves the safe area|overlaps `[^`]+` while both|to check$|^Assets:|^Wrote "


def head_of(path):
    """The settings at the top of a storyboard."""
    m = re.match(r"---\n(.*?)\n---", path.read_text(encoding="utf-8"), re.S) if path.is_file() else None
    return dict(re.findall(r"^([\w-]+):\s*(.*?)\s*(?:#.*)?$", re.sub(r'"(#\w+)"', r"\1", m[1]).replace(": #", ": \0"), re.M)) if m else {}


def draw(board, make, noise=NOISE, rename=str):
    """One picture of each beat; `rename` rewords a message. Returns (the storyboard as data, its FIX and CHECK lines, the pictures)."""
    found, quiet = [], re.compile(noise)
    for cmd in (["storyboard.py", "build", "--dir", board], ["produce.py", "stills", "--dir", make]):
        r = neighbour(*cmd, quiet=True)
        said = [rename(x) for x in (r.stdout + r.stderr).splitlines() if x.strip() and not quiet.search(x)]
        if r.returncode:
            die("\n".join(said) or f"{cmd[1]} failed")
        found += [x for x in said if x.startswith(("FIX", "CHECK"))]
    data = json.loads((board / "_work" / "storyboard.json").read_text(encoding="utf-8"))
    return data, found, lambda b: Image.open(make / "_work" / "stills" / f"beat_{b['n']:02d}.png").convert("RGB")


def light(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def rgb(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def stands_out(colour, ground):
    """How strongly a colour stands out from the pixels behind it, as a ratio; the weakest places count."""
    a, b = light(colour), light(ground)
    return np.percentile((np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05), 15)


def meet(a, b):
    return min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0]) > 0 and min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1]) > 0


def words_at(im, box, colour):
    """Where the letters really stand in their box, and the ground around them, from the finished picture."""
    x, y, w, h = (round(v * s / 100) for v, s in zip(box, (im.width, im.height) * 2))
    part = np.asarray(im.crop((x, y, x + w, y + h)), int)
    ink = np.abs(part - np.array(colour)).max(-1) < 40
    if not ink.any():
        return None, None
    ys, xs = np.where(ink)
    near = ndimage.binary_dilation(ink, iterations=max(2, im.height // 150)) & ~ndimage.binary_dilation(ink, iterations=max(1, im.height // 700))
    place = [100 * (x + xs.min()) / im.width, 100 * (y + ys.min()) / im.height, 100 * (xs.max() - xs.min()) / im.width, 100 * (ys.max() - ys.min()) / im.height]
    return place, part[near] if near.any() else None
