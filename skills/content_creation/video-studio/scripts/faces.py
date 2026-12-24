"""Where the faces are in a passage of a video, and whose mouth is moving. YuNet (MIT) through onnxruntime, on the CPU."""
import subprocess

import numpy as np

from repo_env import die, find_model, model_spec

SIDE = 640              # the model looks at a square of this size
BIG = 13                # a face at least this high, in % of the picture, is a person the shot is about


class Finder:
    def __init__(self, root):
        import onnxruntime as ort
        folder = find_model(root, model_spec("yunet"))
        if not folder:
            die("the face model is missing; run setup first")
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 4
        self.net = ort.InferenceSession(str(folder / "face_detection_yunet_2023mar.onnx"), opts, providers=["CPUExecutionProvider"])

    def __call__(self, im, least=0.7):
        """[[x, y, w, h, mouth x, mouth y, mouth width]] in pixels of the picture, from left to right."""
        h, w = im.shape[:2]
        square = np.zeros((SIDE, SIDE, 3), np.float32)
        square[:h, :w] = im[:, :, ::-1]
        names = [f"{k}_{s}" for k in ("cls", "obj", "bbox", "kps") for s in (8, 16, 32)]
        got = dict(zip(names, self.net.run(names, {"input": square.transpose(2, 0, 1)[None]})))
        found = []
        for s in (8, 16, 32):
            score = np.sqrt(np.clip(got[f"cls_{s}"][0, :, 0], 0, 1) * np.clip(got[f"obj_{s}"][0, :, 0], 0, 1))
            for i in np.flatnonzero(score > least):
                row, col = divmod(int(i), SIDE // s)
                dx, dy, dw, dh = got[f"bbox_{s}"][0, i]
                bw, bh = np.exp(dw) * s, np.exp(dh) * s
                k = got[f"kps_{s}"][0, i].reshape(5, 2) * s + [col * s, row * s]
                found.append((float(score[i]), [(col + dx) * s - bw / 2, (row + dy) * s - bh / 2, bw, bh, *k[3:].mean(0), abs(k[4, 0] - k[3, 0])]))
        keep = []
        for _, f in sorted(found, reverse=True):
            if all(self.shared(f, o) < 0.3 for o in keep):
                keep.append([float(v) for v in f])
        return sorted(keep)

    @staticmethod
    def shared(a, b):
        wide = min(a[0] + a[2], b[0] + b[2]) - max(a[0], b[0])
        high = min(a[1] + a[3], b[1] + b[3]) - max(a[1], b[1])
        both = max(0, wide) * max(0, high)
        return both / (a[2] * a[3] + b[2] * b[3] - both)


def frames(ff, path, meta, start=0.0, length=None, rate=8.0):
    """Pictures of a passage as arrays, at most 640 pixels a side: yields (second, picture)."""
    k = SIDE / max(meta["w"], meta["h"])
    w, h = round(meta["w"] * k / 2) * 2, round(meta["h"] * k / 2) * 2
    cmd = [str(ff), "-v", "error", "-ss", f"{start:.3f}", "-i", str(path), *(["-t", f"{length:.3f}"] if length else []), "-an",
           "-vf", f"fps={rate}:start_time=0,scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p, i = subprocess.Popen(cmd, stdout=subprocess.PIPE), 0
    while len(raw := p.stdout.read(w * h * 3)) == w * h * 3:
        yield start + i / rate, np.frombuffer(raw, np.uint8).reshape(h, w, 3)
        i += 1
    p.stdout.close()
    p.wait()


def patch(im, x, y, w, h, size=(12, 20)):
    """A small grey picture of a part, for comparing it with the same part a moment later."""
    ys = np.clip(np.linspace(y, y + h, size[0]), 0, im.shape[0] - 1).astype(int)
    xs = np.clip(np.linspace(x, x + w, size[1]), 0, im.shape[1] - 1).astype(int)
    g = im[ys][:, xs].mean(2)
    return (g - g.mean()) / (g.std() + 8)


def track(find, ff, path, meta, start, length, rate=8.0):
    """[[second, [[x, y, w, h, moving], ...]]]: faces in % of the picture from left to right. moving: how much the mouth changes beyond the rest of the face."""
    out, before = [], []
    for t, im in frames(ff, path, meta, start, length, rate):
        h, w = im.shape[:2]
        now = []
        for x, y, fw, fh, mx, my, mw in find(im):
            mouth, eyes = patch(im, mx - mw, my - fh * .1, 2 * mw, fh * .28), patch(im, x + fw * .1, y + fh * .15, fw * .8, fh * .35)
            old = min((o for o in before if abs(o[0] - x) < fw / 2 and abs(o[1] - y) < fh / 2), key=lambda o: abs(o[0] - x), default=None)
            moving = float(np.abs(mouth - old[2]).mean() - 0.6 * np.abs(eyes - old[3]).mean()) if old else 0.0
            now.append((x, y, mouth, eyes, [round(100 * x / w, 1), round(100 * y / h, 1), round(100 * fw / w, 1), round(100 * fh / h, 1), round(max(0.0, moving), 3)]))
        before = now
        out.append([round(t, 3), [n[4] for n in now]])
    return out


def people(samples, least=BIG):
    """The people of one shot, from left to right: [{x, y, w, h (medians, %), share (of the time seen), moving, path [[second, centre x, centre y]]}]"""
    groups = []
    for t, found in samples:
        for f in found:
            if f[3] < least:
                continue
            cx, cy = f[0] + f[2] / 2, f[1] + f[3] / 2
            g = min((g for g in groups if g[-1][0] < t and abs(g[-1][1] - cx) < max(8, 0.9 * f[2])), key=lambda g: abs(g[-1][1] - cx), default=None)
            if g is None:
                groups.append(g := [])
            g.append((t, cx, cy, *f))
    out = []
    for g in groups:
        if len(g) >= max(1, 0.35 * len(samples)):
            a = np.array(g)
            x, y, w, h = (float(np.median(a[:, i])) for i in range(3, 7))
            out.append({"x": x, "y": y, "w": w, "h": h, "share": len(g) / len(samples), "moving": float(a[:, 7].mean()), "path": [[p[0], p[1], p[2]] for p in g]})
    return sorted(out, key=lambda p: p["x"])
