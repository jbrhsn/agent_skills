"""The presenter: cut out of the picture, put into a calmer room, and where the face is."""
import subprocess
import sys
import time

import numpy as np
from scipy import ndimage

from repo_env import die, find_model, model_spec

SIDES = {"fast": 512, "normal": 768, "fine": 1024}   # the model's own picture size; the size of the footage makes no difference to its speed
ROOMS = {
    # name: (blur in % of the height, brightness, colour left, warmth, what it is)
    "real": (0, 1.0, 1.0, 0.0, "the room as it was filmed"),
    "dim": (0.5, 0.36, 0.55, 0.06, "the real room, darker and calmer, as if only the speaker were lit"),
    "soft": (2.6, 0.42, 0.6, 0.06, "the real room far out of focus and darker"),
}


class Cutter:
    """BEN2 on the graphics chip if there is one. Gives the see-through value of every pixel, 0-1."""

    def __init__(self, root, size="normal"):
        import torch
        from safetensors.torch import load_file
        from ben2_net import BEN_Base
        folder = find_model(root, model_spec("ben2"))
        if not folder:
            die("the model that cuts out people is missing; run setup first")
        self.torch, self.side = torch, SIDES[size]
        self.kind = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
        net = BEN_Base()
        net.load_state_dict(load_file(str(folder / "model.safetensors")))
        self.net = net.eval().to(self.kind)
        self.mean = torch.tensor([0.485, 0.456, 0.406], device=self.kind).view(1, 3, 1, 1)
        self.std = torch.tensor([0.229, 0.224, 0.225], device=self.kind).view(1, 3, 1, 1)

    def __call__(self, frame):
        t, F = self.torch, self.torch.nn.functional
        h, w = frame.shape[:2]
        with t.inference_mode(), t.autocast(self.kind, t.float16 if self.kind != "cpu" else t.bfloat16, enabled=self.kind != "cpu"):
            x = t.from_numpy(frame.copy()).to(self.kind).permute(2, 0, 1)[None].float() / 255
            y = self.net((F.interpolate(x, (self.side, self.side), mode="bilinear", antialias=True) - self.mean) / self.std)
            a = F.interpolate(y.float(), (h, w), mode="bilinear")[0, 0].clamp(0, 1).cpu().numpy()
        return whole(a)


def whole(a):
    """Only what belongs to the largest shape, or reaches in from the frame's edge as a hand does."""
    small = a[::4, ::4] > 0.3
    names, n = ndimage.label(small)
    if n < 2:
        return a
    size = np.bincount(names.ravel())
    size[0] = 0
    body = int(size.argmax())
    edge = set(names[-1]) - {0}                      # hands come in from below
    keep = [i for i in range(1, n + 1) if i == body or (i in edge and size[i] > 0.004 * small.size)]
    mask = ndimage.binary_dilation(np.isin(names, keep), iterations=3)
    return a * np.kron(mask, np.ones((4, 4), bool))[:a.shape[0], :a.shape[1]]


def face(a):
    """x y w h of the head in %, from the outline: from the top of the head to where the neck is narrowest."""
    solid = a > 0.5
    rows = np.flatnonzero(solid.sum(1) > 0.02 * a.shape[1])
    if not len(rows):
        return None
    top, h, w = rows[0], *a.shape
    middle = int(np.median(np.flatnonzero(solid[min(h - 1, top + h // 25)])))
    spans = []                                       # the unbroken stretch around the middle, row by row
    for row in solid[top:]:
        if not row[middle]:
            if spans:
                break
            continue                                 # loose hair above the head
        gone = np.flatnonzero(~row)
        l, r = gone[gone < middle].max(initial=-1) + 1, gone[gone > middle].min(initial=w)
        spans.append((l, r))
        broad = [q - p for p, q in spans[len(spans) // 5:]]
        if len(spans) > 0.9 * np.median(broad) and r - l > 1.3 * np.median(broad):      # the shoulders open
            break
    if not spans:
        return None
    spans = np.array(spans[:max(1, int(0.88 * len(spans)))])
    l, r = np.percentile(spans[:, 0], 10), np.percentile(spans[:, 1], 90)
    return [round(100 * float(v), 1) for v in (l / w, top / h, (r - l) / w, len(spans) / h)]


def steady(track):
    """The face track without single wrong finds: [[second, x, y, w, h]]."""
    if len(track) < 5:
        return track
    t = np.array(track)
    t[:, 1:] = ndimage.median_filter(t[:, 1:], size=(5, 1), mode="nearest")
    return [[round(float(v), 2) for v in row] for row in t]


def pure(frame, a):
    """The person's own colour at the edge, without the light wall that shone through."""
    from scipy.ndimage import uniform_filter
    edge = (a > 0.02) & (a < 0.97)
    if not edge.any():
        return frame
    ys, xs = np.where(edge)
    pad = 16
    y0, y1, x0, x1 = max(0, ys.min() - pad), ys.max() + pad, max(0, xs.min() - pad), xs.max() + pad
    part, sure = frame[y0:y1, x0:x1].astype(np.float32), (a[y0:y1, x0:x1] > 0.97).astype(np.float32)
    n = uniform_filter(sure, 15) + 1e-4
    inner = np.stack([uniform_filter(part[..., c] * sure, 15) / n for c in range(3)], axis=-1)
    k = (edge[y0:y1, x0:x1] & (n > 0.02))[..., None] * (1 - a[y0:y1, x0:x1, None]) ** 0.5
    out = frame.copy()
    out[y0:y1, x0:x1] = (part * (1 - k) + inner * k).clip(0, 255).astype(np.uint8)
    return out


def tight(a):
    """A little inside the edge, where the wall no longer shines through."""
    return np.clip((a - 0.12) / 0.8, 0, 1)


def curve(light=1.0, contrast=1.0, middle=0.45):
    x = np.linspace(0, 1, 256)
    y = np.clip(x * light, 0, 1)
    s = middle + (y - middle) * contrast
    soft = np.where(s > 0.85, 0.85 + 0.15 * np.tanh((s - 0.85) / 0.15), s)      # highlights bend instead of clipping
    return np.clip(soft, 0, 1).astype(np.float32)


def tone(frame, light=1.0, contrast=1.0, colour=1.0, warm=0.0):
    x = curve(light, contrast)[frame]
    if colour != 1:
        grey = (x @ np.array([0.2126, 0.7152, 0.0722], np.float32))[..., None]
        x = grey + (x - grey) * colour
    if warm:
        x = x * np.array([1 + warm, 1, 1 - warm * 1.2], np.float32)
    return (x.clip(0, 1) * 255).astype(np.uint8)


def guess(room, hole, soft=30):
    """What was never seen is filled with a calm run of the colours around it; what was seen fades into it."""
    k = 8
    pad = np.pad(np.where(hole[..., None], 0, room), ((0, -hole.shape[0] % k), (0, -hole.shape[1] % k), (0, 0)), mode="edge")
    known = np.pad(~hole, ((0, -hole.shape[0] % k), (0, -hole.shape[1] % k)), mode="edge").astype(np.float32)
    cells = lambda x: x.reshape(x.shape[0] // k, k, x.shape[1] // k, k, -1).mean((1, 3))
    part, share = cells(pad), cells(known)
    fixed = share > 0.5
    small = part / np.maximum(share, 1e-6)
    fixed = fixed[..., 0]
    near = ndimage.distance_transform_edt(~fixed, return_distances=False, return_indices=True)
    small = small[near[0], near[1]]
    start = small.copy()
    for _ in range(1500):                            # colours spread until they are even
        small = ndimage.uniform_filter(small, (3, 3, 1), mode="nearest")
        small[fixed] = start[fixed]
    fill = np.stack([ndimage.zoom(small[..., c], k, order=1, mode="nearest", grid_mode=True)[:hole.shape[0], :hole.shape[1]] for c in range(3)], axis=-1)
    mix = np.clip(ndimage.distance_transform_edt(~hole) / soft, 0, 1)[..., None]
    return np.where(hole[..., None], 0, room) * mix + fill * (1 - mix)


def plate(frames, alphas):
    """The empty room: at every point the middle of the moments when nobody was in front of it. None if the camera moves."""
    x, seen = np.stack(frames).astype(np.float32), np.stack(alphas) < 0.02
    seen &= ~np.stack([ndimage.binary_dilation(a[::2, ::2] > 0.02, iterations=6).repeat(2, 0).repeat(2, 1)[:a.shape[0], :a.shape[1]] for a in alphas])
    x[~seen] = np.nan
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        room = np.nanmedian(x, axis=0)
        moved = np.nanmedian(np.abs(x - room))
    hole = np.isnan(room[..., 0])
    if hole.any():
        room = guess(room, hole)
    return room.clip(0, 255).astype(np.uint8), float(moved)


def dress(room, kind):
    """The room in one of the looks, a colour such as #0677B9, or a picture of the right size."""
    if isinstance(kind, np.ndarray):
        return kind
    if kind.startswith("#"):
        out = np.empty_like(room)
        out[:] = [int(kind[i:i + 2], 16) for i in (1, 3, 5)]
        return out
    blur, light, colour, warm, _ = ROOMS[kind]
    out = room
    if blur:
        s = blur / 100 * room.shape[0]
        out = np.stack([ndimage.gaussian_filter(room[..., c].astype(np.float32), s) for c in range(3)], axis=-1).clip(0, 255).astype(np.uint8)
    out = tone(out, light, 1.0, colour, warm)
    if kind != "real":                               # darker towards the edges
        h, w = out.shape[:2]
        y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]
        out = (out * (1 - 0.35 * np.clip((x ** 2 + y ** 2) / 2, 0, 1))[..., None]).astype(np.uint8)
    return out


def lay(person, a, room):
    a = a[..., None].astype(np.float32)
    return (person * a + room * (1 - a)).clip(0, 255).astype(np.uint8)


def read(ff, path, size, first=0, count=None, fps=30, step=1):
    W, H = size
    cmd = [str(ff), "-v", "error", "-ss", f"{max(0, (first - 0.25) / fps):.5f}", "-i", str(path)]
    if step > 1:
        cmd += ["-vf", f"select=not(mod(n\\,{step}))", "-fps_mode", "passthrough"]
    if count:
        cmd += ["-frames:v", str(count)]
    p = subprocess.Popen([*cmd, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    try:
        while True:
            raw = p.stdout.read(W * H * 3)
            if len(raw) < W * H * 3:
                break
            yield np.frombuffer(raw, np.uint8).reshape(H, W, 3)
    finally:
        p.stdout.close()
        p.wait()


def writer(ff, out, size, fps, alpha=False):
    W, H = size
    # -g 1: ffmpeg can enter a see-through VP9 file only at a keyframe, and would show a frozen person until the next one
    kind = (["-pix_fmt", "yuva420p", "-c:v", "libvpx-vp9", "-crf", "22", "-b:v", "0", "-row-mt", "1", "-deadline", "realtime", "-cpu-used", "6", "-auto-alt-ref", "0", "-g", "1"] if alpha else
            ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-g", str(fps), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"])
    return subprocess.Popen([str(ff), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba" if alpha else "rgb24", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", *kind, str(out)], stdin=subprocess.PIPE)


class Pace:
    """Says every half minute how far a long job is."""

    def __init__(self, total, what):
        self.total, self.what, self.start, self.last, self.n = total, what, time.time(), time.time(), 0

    def __call__(self):
        self.n += 1
        if time.time() - self.last > 30:
            self.last = time.time()
            left = (self.last - self.start) / self.n * (self.total - self.n)
            print(f"{self.what}: {self.n} of {self.total}, about {left / 60:.1f} minutes left", flush=True)
            sys.stdout.flush()
