"""From a wide picture to an upright one: which part of the source fills the frame, shot by shot, as ffmpeg filters.

A view is what the user of the script writes in a table cell:
  auto                    faces: the one who speaks, large; no face: the whole picture
  face, face B, face 1.15 the only or biggest face; the second from the left; closer
  point 60 40, point 60 40 1.3   fill the frame round this point (% of the source)
  whole                   the whole source picture across the frame, over a blurred copy of itself
  part 10 20 40 50        only this part of the source (x y width height in %), as large as it fits
  stack: V / V            two of the above, one over the other
"""
import re

import numpy as np

from frames import changes, find_cuts
from repo_env import die

FIT = (20, 59)          # `whole` and `part` stand between these heights (% of the frame): the headline above, the captions below
CLOSER = 1.12           # the size changes this much where a cut would otherwise be a jump


def read_view(text, where):
    """{'kind', ...} from a cell, or stops with what is wrong."""
    s = " ".join(text.lower().strip().strip("`").split())
    if s.startswith("stack"):
        halves = [read_view(p, where) for p in s.partition(":")[2].split("/")]
        if len(halves) != 2 or any(h["kind"] in ("auto", "stack") for h in halves):
            die(f"{where}: write `stack: face / whole`, two views with a / between them, neither of them `auto`")
        return {"kind": "stack", "halves": halves}
    if s in ("", "auto", "-"):
        return {"kind": "auto"}
    if s == "whole":
        return {"kind": "part", "box": [0, 0, 100, 100]}
    if m := re.fullmatch(r"face(?: ([a-f]))?(?: ([\d.]+))?", s):
        return {"kind": "face", "who": m[1], "zoom": float(m[2]) if m[2] else None}
    if m := re.fullmatch(r"(point|part)((?: [\d.]+)+)", s):
        n = [float(v) for v in m[2].split()]
        if m[1] == "part" and len(n) == 4 and n[2] > 0 and n[3] > 0 and n[0] + n[2] <= 100.01 and n[1] + n[3] <= 100.01:
            return {"kind": "part", "box": n}
        if m[1] == "point" and len(n) in (2, 3) and max(n[:2]) <= 100:
            return {"kind": "point", "x": n[0], "y": n[1], "zoom": n[2] if len(n) > 2 else 1.0}
    die(f"{where}: cannot use view `{text}`; use auto, face, face B, face 1.15, point X Y [zoom], whole, part X Y W H (in %, X + W and Y + H at most 100), or stack: V / V")


def cuts_in(ff, path, meta, start, end):
    """Where the source changes to another shot, exact to the picture."""
    import subprocess
    k = 96 / max(meta["w"], meta["h"])
    w, h = max(2, round(meta["w"] * k)), max(2, round(meta["h"] * k))
    a = max(0.0, start - 0.5)
    raw = subprocess.run([str(ff), "-v", "error", "-ss", f"{a:.4f}", "-i", str(path), "-t", f"{end - a + 0.5:.4f}", "-an", "-vf", f"fps={meta['fps']}:start_time=0,scale={w}:{h}:flags=area",
                          "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], capture_output=True).stdout
    f = np.frombuffer(raw, np.uint8)
    f = f[:len(f) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3)
    return [round(a + i / meta["fps"], 4) for i in find_cuts(f, changes(f)) if start < a + i / meta["fps"] < end] if len(f) > 2 else []


def shots_of(cuts, samples, start, end, big, people):
    """[{from, to, people}] of a passage. A face that comes or goes without a cut, as in a slide that opens, also ends a shot."""
    edges = [start, *cuts, end]
    out = []
    for a, b in zip(edges, edges[1:]):
        mine = [s for s in samples if a - 0.001 <= s[0] < b]
        has = [any(f[3] >= big for f in s[1]) for s in mine]
        runs = []                                     # [first sample, has a face], short flickers belong to the run before
        for i, v in enumerate(has):
            if not runs or v != runs[-1][1]:
                stay = next((j for j in range(i, len(has)) if has[j] != v), len(has)) - i
                if not runs or stay * (mine[1][0] - mine[0][0] if len(mine) > 1 else 1) >= 0.6:
                    runs.append([i, v])
        starts = [a] + [mine[i][0] for i, _ in runs[1:]] + [b]
        for s, t in zip(starts, starts[1:]):
            if t - s > 0.001:
                out.append({"from": s, "to": t, "people": people([x for x in mine if s - 0.001 <= x[0] < t])})
    return out


def turns(samples, ps, start, end):
    """When another of several people begins to speak, by their mouths: [second]. A turn shorter than about a second is not followed."""
    if len(ps) < 2:
        return []
    at = np.arange(start, end, 0.25)
    lines = []
    for p in ps:
        mid = p["x"] + p["w"] / 2
        own = [(t, f[4]) for t, found in samples if start - 1 <= t <= end + 1 for f in found if abs(f[0] + f[2] / 2 - mid) < p["w"] * 0.7 and f[3] > p["h"] * 0.6]
        ts, vs = np.array([o[0] for o in own] or [-9.0]), np.array([o[1] for o in own] or [0.0])
        lines.append([float(vs[near].mean()) if (near := np.abs(ts - t) < 0.7).any() else 0.0 for t in at])
    lines, out, now, since = np.array(lines), [], None, None
    for i, t in enumerate(at):
        best = int(lines[:, i].argmax())
        if now is None:
            now = best
        elif best != now and lines[best, i] > 1.35 * lines[now, i] + 0.01:
            since = since if since is not None else i
            if t - at[since] >= 0.9:
                out.append(round(float(at[since]) + 0.4, 3))              # the average over time sees a change a little early
                now, since = best, None
        else:
            since = None
    return out


def even(v):
    return int(v // 2 * 2)


def window(meta, size, x, y, zoom, eyes=None):
    """The part of the source that fills a frame of this size round a point: x y w h in pixels. eyes: the point goes to this height of the frame."""
    W, H = size
    k = max(W / meta["w"], H / meta["h"]) * zoom
    w, h = min(meta["w"], W / k), min(meta["h"], H / k)
    left = min(max(0, meta["w"] * x / 100 - w / 2), meta["w"] - w)
    top = min(max(0, meta["h"] * y / 100 - h * (eyes if eyes is not None else 0.5)), meta["h"] - h)
    return left, top, w, h


def path_of(person, start, length, meta, wide):
    """The crop's left edge over time, if the person walks out of a fixed crop: an ffmpeg expression, else None."""
    p = np.array([q for q in person["path"] if start - 0.3 <= q[0] <= start + length + 0.3])
    if len(p) < 4 or np.ptp(np.percentile(p[:, 1], [5, 95])) * meta["w"] / 100 < 0.3 * wide:
        return None
    at = np.arange(start, start + length + 0.5, 0.5)
    soft = np.array([np.average(p[:, 1], weights=np.exp(-((p[:, 0] - t) / 0.6) ** 2) + 1e-9) for t in at])
    left = np.clip(soft / 100 * meta["w"] - wide / 2, 0, meta["w"] - wide)
    text = f"{left[-1]:.1f}"
    for i in range(len(at) - 2, -1, -1):             # straight lines between points half a second apart
        a, b = at[i] - start, at[i + 1] - start
        text = f"if(lt(t,{b:.2f}),{left[i]:.1f}+({left[i + 1] - left[i]:.1f})*(t-{a:.2f})/0.5,{text})"
    return text


def pick(shot, who, where):
    """The person a view is about."""
    ps = shot["people"]
    if not ps:
        die(f"{where}: no face is seen from {shot['from']:.1f}s to {shot['to']:.1f}s; use whole, part or point there, or auto")
    if who:
        i = "abcdef".index(who)
        if i >= len(ps):
            die(f"{where}: there is no face {who.upper()}; {len(ps)} seen, A is the one on the left")
        return ps[i]
    return max(ps, key=lambda p: p["w"] * p["h"])


def settle(view, shot, meta, size, closer, where):
    """A view and a shot -> what is really shown: fill (a window), part (a box) or stack. `closer`: the zoom a row gets if it names none."""
    kind = view["kind"]
    if kind == "auto":
        ps = shot["people"]
        if not ps:
            return {"kind": "part", "box": [0, 0, 100, 100]}
        w = window(meta, size, 50, 50, 1)[2] / meta["w"] * 100
        left, right = min(p["x"] for p in ps), max(p["x"] + p["w"] for p in ps)
        if len(ps) > 1 and right - left < 0.92 * w:                     # both fit
            return {"kind": "fill", "x": (left + right) / 2, "y": 50, "zoom": 1.0, "eyes": None}
        view = {"kind": "face", "who": "abcdef"[ps.index(max(ps, key=lambda p: (round(p["moving"], 2) if len(ps) > 1 else 0, p["w"] * p["h"])))], "zoom": None}
        kind = "face"
    if kind == "face":
        p = pick(shot, view["who"], where)
        return {"kind": "fill", "x": p["x"] + p["w"] / 2, "y": p["y"] + 0.42 * p["h"], "zoom": view["zoom"] or closer, "eyes": 0.36, "person": p}
    if kind == "point":
        return {"kind": "fill", "x": view["x"], "y": view["y"], "zoom": view["zoom"], "eyes": None}
    if kind == "stack":
        half = (size[0], size[1] // 2)
        return {"kind": "stack", "halves": [settle(h, shot, meta, half, 1.0, where) for h in view["halves"]]}
    return {"kind": "part", "box": view["box"]}


def fill(real, meta, size, start, length):
    x, y, w, h = window(meta, size, real["x"], real["y"], real["zoom"], real["eyes"])
    walk = path_of(real["person"], start, length, meta, w) if real.get("person") else None
    sharp = ",unsharp=5:5:0.5:5:5:0" if size[1] / h > 1.6 else ""
    return f"crop={even(w)}:{even(h)}:" + (f"'{walk}'" if walk else str(even(x))) + f":{even(y)},scale={size[0]}:{size[1]}:flags=lanczos{sharp},setsar=1"


def place(box, meta, size):
    """Where a part of the source stands in the frame, in pixels, and how much it is enlarged."""
    W, H = size
    w, h = box[2] / 100 * meta["w"], box[3] / 100 * meta["h"]
    room = (FIT[1] - FIT[0]) / 100 * H
    k = min(W / w, room / h)
    tw, th = even(w * k), even(h * k)
    return even((W - tw) / 2), even(FIT[0] / 100 * H + (room - th) / 2), tw, th, k


def filters(real, meta, size, start, length):
    """ffmpeg filters for one piece."""
    W, H = size
    if real["kind"] == "fill":
        return fill(real, meta, size, start, length)
    if real["kind"] == "stack":
        half = (W, H // 2)
        parts = []
        for h in real["halves"]:
            if h["kind"] == "part":                  # fills its half: nothing blurred in a small picture
                b = h["box"]
                w, hh = b[2] / 100 * meta["w"], b[3] / 100 * meta["h"]
                parts.append(f"crop={even(w)}:{even(hh)}:{even(b[0] / 100 * meta['w'])}:{even(b[1] / 100 * meta['h'])},scale={W}:{H // 2}:force_original_aspect_ratio=decrease:flags=lanczos,"
                             f"pad={W}:{H // 2}:(ow-iw)/2:(oh-ih)/2:color=0x0B0D12,setsar=1")
            else:
                parts.append(fill(h, meta, half, start, length))
        return f"split[u][v];[u]{parts[0]}[u1];[v]{parts[1]}[v1];[u1][v1]vstack"
    b = real["box"]
    x, y, w, h, _ = place(b, meta, size)
    crop = f"crop={even(b[2] / 100 * meta['w'])}:{even(b[3] / 100 * meta['h'])}:{even(b[0] / 100 * meta['w'])}:{even(b[1] / 100 * meta['h'])}"
    small = (even(W / 12), even(H / 12))
    return (f"{crop},split[u][v];[u]scale={small[0]}:{small[1]}:force_original_aspect_ratio=increase:flags=area,crop={small[0]}:{small[1]},gblur=sigma=5,eq=brightness=-0.16:saturation=0.8,"
            f"scale={W}:{H}:flags=bicubic,setsar=1[u1];[v]scale={w}:{h}:flags=lanczos,setsar=1[v1];[u1][v1]overlay={x}:{y}")


def enlarged(real, meta, size):
    if real["kind"] == "stack":
        return max(enlarged(h, meta, (size[0], size[1] // 2)) for h in real["halves"])
    if real["kind"] == "fill":
        return size[1] / window(meta, size, real["x"], real["y"], real["zoom"], real["eyes"])[3]
    return place(real["box"], meta, size)[4]


def seen_at(real, meta, size, face):
    """A face box (x y w h in % of the source) -> where it stands in the frame, in %, or None if it is not shown."""
    W, H = size
    if real["kind"] == "stack":
        out = [seen_at(h, meta, (W, H // 2), face) if h["kind"] == "fill" else None for h in real["halves"]]
        for i, o in enumerate(out):
            if o:
                return [o[0], o[1] / 2 + 50 * i, o[2], o[3] / 2]
        return None
    fx, fy, fw, fh = face[0] / 100 * meta["w"], face[1] / 100 * meta["h"], face[2] / 100 * meta["w"], face[3] / 100 * meta["h"]
    if real["kind"] == "fill":
        x, y, w, h = window(meta, size, real["x"], real["y"], real["zoom"], real["eyes"])
        box = [100 * (fx - x) / w, 100 * (fy - y) / h, 100 * fw / w, 100 * fh / h]
    else:
        b = real["box"]
        px, py, _, _, k = place(b, meta, size)
        box = [100 * (px + (fx - b[0] / 100 * meta["w"]) * k) / W, 100 * (py + (fy - b[1] / 100 * meta["h"]) * k) / H, 100 * fw * k / W, 100 * fh * k / H]
    return [round(v, 1) for v in box] if -box[2] < box[0] < 100 and -box[3] < box[1] < 100 else None


def alike(a, b):
    """Would a viewer take these two for the same framing?"""
    if a["kind"] != b["kind"]:
        return False
    if a["kind"] == "fill":
        return abs(a["x"] - b["x"]) < 5 and abs(a["y"] - b["y"]) < 6
    return a["kind"] == "part" and a["box"] == b["box"]


def name(real):
    """In words, for lists and the page."""
    if real["kind"] == "stack":
        return " over ".join(name(h) for h in real["halves"])
    if real["kind"] == "part":
        return "whole picture" if real["box"] == [0, 0, 100, 100] else "part of the picture"
    return ("face" if real.get("person") else "filled") + (f" {real['zoom']:g}x" if real["zoom"] != 1 else "")
