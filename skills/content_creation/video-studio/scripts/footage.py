"""What each raw file is, matching a separate sound recording to its picture, and cutting pictures and sound together."""
import subprocess
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from frames import changes, probe, small_frames
from repo_env import die

RATE = 48000
SOUND = {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg", ".aif", ".aiff"}
STILL = {".png", ".jpg", ".jpeg", ".webp", ".heic", ".svg"}
TEXT = {".md", ".txt", ".srt", ".docx", ".pdf"}


def run(ff, *a, **kw):
    r = subprocess.run([str(ff), "-v", "error", *map(str, a)], capture_output=True, **kw)
    if r.returncode:
        die(f"ffmpeg stopped: {r.stderr.decode(errors='replace')[-400:]}")
    return r.stdout


def sound(ff, path, rate=RATE):
    # first_pts=0 keeps the gap when the sound starts later than the picture, as on many phones
    return np.frombuffer(run(ff, "-i", path, "-vn", "-af", f"aresample={rate}:async=1:first_pts=0", "-ac", "1", "-f", "f32le", "-"), np.float32).copy()


def border(frames):
    """x y w h in % without the empty edge round a recorded window."""
    top = frames.reshape(len(frames), *frames.shape[1:]).max(axis=(0, 3)).astype(float)
    rows, cols = np.where((top > 40).mean(axis=1) > 0.3)[0], np.where((top > 40).mean(axis=0) > 0.3)[0]
    if len(rows) < 4 or len(cols) < 4:
        return [0, 0, 100, 100]
    h, w = top.shape
    return [round(100 * v, 1) for v in (cols[0] / w, rows[0] / h, (cols[-1] + 1 - cols[0]) / w, (rows[-1] + 1 - rows[0]) / h)]


def measure(ff, path):
    m = probe(ff, path)
    frames, rate = small_frames(ff, path, m)
    diff = changes(frames)
    still = float((diff[1:] < 0.15).mean()) if len(diff) > 1 else 1.0
    m.update(still=round(still, 2), move=round(float(diff.mean()), 2))
    m["kind"] = "screen" if still > 0.35 else "talking" if m["audio"] else "extra"
    m["area"] = border(frames) if m["kind"] == "screen" else [0, 0, 100, 100]
    acts, now = [], None               # stretches in which something happens, for screen recordings
    for i, d in enumerate([*diff, 0, 0, 0, 0, 0, 0]):
        t = i / rate
        if d > 0.15:
            now = [now[0] if now else t, t]
        elif now and t - now[1] > 0.5:
            acts.append((round(max(0, now[0] - 0.1), 1), round(now[1] + 0.1, 1)))
            now = None
    m["acts"] = acts
    return m


def match(a, b, rate=8000):
    """Where recording b starts on the clock of a, in seconds, and how sure that is (above 8 is sure)."""
    env = lambda x: np.diff(np.log1p(50 * np.sqrt((x[:len(x) // 80 * 80].reshape(-1, 80) ** 2).mean(1))))
    x, y = env(a), env(b)
    x, y = (x - x.mean()) / (x.std() + 1e-9), (y - y.mean()) / (y.std() + 1e-9)
    n = 2 ** int(np.ceil(np.log2(len(x) + len(y))))
    c = np.fft.irfft(np.fft.rfft(x, n) * np.conj(np.fft.rfft(y, n)), n)
    i = int(np.argmax(c))
    return (i if i < len(x) else i - n) * 80 / rate, float((c[i] - c.mean()) / (c.std() + 1e-9))


def cover(meta, size, focus, zoom):
    """The part of the picture that fills the frame, and how much it is enlarged."""
    W, H = size
    k = max(W / meta["w"], H / meta["h"]) * zoom
    w, h = min(meta["w"], W / k), min(meta["h"], H / k)
    even = lambda v: int(v // 2 * 2)
    x, y = (meta["w"] - w) * focus[0] / 100, (meta["h"] - h) * focus[1] / 100
    return f"crop={even(w)}:{even(h)}:{even(x)}:{even(y)},scale={W}:{H}:flags=lanczos,setsar=1", k


def coding(path):
    """How an MP4's picture is encoded: size, profile, colours. Files with the same answer can follow each other in one film."""
    data = path.read_bytes()
    i = data.rfind(b"avcC")
    return data[i:i - 4 + int.from_bytes(data[i - 4:i], "big")] if i > 3 else path.name.encode()


def cut_picture(ff, jobs, size, fps, out, work, quick=False, keep=None):
    """jobs: [{path, meta, start, frames, focus, zoom}], or `vf` with ffmpeg filters of its own in place of focus and zoom. Every part is cut from the original and has an exact number of frames.
    quick: for looking at only, with the same frames.
    keep: (folder, a name for each job): parts stay there, so that a changed cut encodes only the parts that changed."""
    if keep:
        keep[0].mkdir(exist_ok=True)
        parts = [keep[0] / f"{k}.mp4" for k in keep[1]]
    else:
        parts = [work / f"{out.stem}_{i:03d}.mp4" for i in range(len(jobs))]
    code = ["-c:v", "libx264", "-preset", "veryfast" if quick else "fast", "-crf", "23" if quick else "14", "-g", fps, "-pix_fmt", "yuv420p"]

    def one(i):
        j = jobs[i]
        if keep and parts[i].is_file():
            return
        tmp = parts[i].with_suffix(".part.mp4")
        vf = j.get("vf") or cover(j["meta"], size, j["focus"], j["zoom"])[0]
        run(ff, "-y", "-ss", f"{j['start']:.4f}", "-i", j["path"], "-an", "-vf", f"fps={fps}:start_time=0,{vf},tpad=stop_mode=clone:stop=8,format=yuv420p", "-frames:v", j["frames"],
            *code, "-bf", "0", "-video_track_timescale", "90000", "-threads", "4", tmp)
        tmp.replace(parts[i])
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, {p: i for i, p in enumerate(parts)}.values()))
    listing = work / f"{out.stem}_parts.txt"
    listing.write_text("".join(f"file '{p.relative_to(work).as_posix()}'\n" for p in parts), encoding="utf-8")
    alike = len({coding(p) for p in set(parts)}) == 1             # then they can be joined as they are, without a second encoding
    how = ["-c", "copy"] if alike else ["-vf", f"setpts=N/{fps}/TB", "-r", fps, *code]
    run(ff, "-y", "-f", "concat", "-i", listing, *how, out)
    listing.unlink()
    for p in set(keep[0].iterdir()) - set(parts) if keep else parts:
        p.unlink()


def cut_sound(wavs, jobs, fps):
    """The same parts from the sound, joined with fades too short to hear."""
    out = []
    for j in jobs:
        n, a = round(j["frames"] / fps * RATE), round((j["start"] - j["shift"]) * RATE)
        w = wavs[j["voice"]]
        x = np.zeros(n, np.float32)
        lo, hi = max(0, a), min(len(w), a + n)
        if hi > lo:
            x[lo - a:hi - a] = w[lo:hi]
        k = min(int(0.008 * RATE), n // 2)
        ramp = np.linspace(0, 1, k, dtype=np.float32)
        x[:k] *= ramp
        x[-k:] *= ramp[::-1]
        out.append(x)
    return np.concatenate(out)


def frame_count(ff, path):
    import re
    text = subprocess.run([str(ff), "-hide_banner", "-i", str(path), "-map", "0:v:0", "-c", "copy", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    return int(re.findall(r"frame=\s*(\d+)", text)[-1])
