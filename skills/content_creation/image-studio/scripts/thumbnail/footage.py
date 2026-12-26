"""A finished video: its words, its different pictures, its faces, and single sharp frames."""
import json
import multiprocessing
import os
import re
import subprocess
import warnings
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor

import numpy as np
from PIL import Image

from setup import die, ffmpeg, model_dir

RATE = 16000
CODES = {"Chinese": "zh", "English": "en", "Japanese": "ja", "Korean": "ko", "German": "de", "French": "fr",
         "Russian": "ru", "Portuguese": "pt", "Spanish": "es", "Italian": "it"}


def clock(t):
    h, m, s = int(t) // 3600, int(t) // 60 % 60, int(t) % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def seconds(text):
    if not re.fullmatch(r"(\d+:){0,2}\d+(\.\d+)?", text):
        die(f"`{text}` is not a time; write 62.5, 1:02.5 or 1:01:02")
    out = 0.0
    for part in text.split(":"):
        out = out * 60 + float(part)
    return out


def probe(video):
    """seconds, width, height, frames a second"""
    said = subprocess.run([str(ffmpeg()), "-hide_banner", "-i", str(video)], capture_output=True, text=True, encoding="utf-8", errors="replace").stderr
    long, size = re.search(r"Duration: (\d+):(\d+):([\d.]+)", said), re.search(r"Video: .*?\b(\d{2,5})x(\d{2,5})\b", said)
    if not long or not size:
        die(f"{video} is not a video with a picture that this can read")
    w, h = int(size[1]), int(size[2])
    if (turn := re.search(r"rotation of (-?[\d.]+)", said)) and round(abs(float(turn[1]))) % 180 == 90:      # a phone held upright
        w, h = h, w
    rate = re.search(r"([\d.]+) fps", said)
    return int(long[1]) * 3600 + int(long[2]) * 60 + float(long[3]), w, h, float(rate[1]) if rate else 30.0


# ---------- pictures ----------

def stream(video, info, side, most):
    """[(second, picture as an array)]: evenly spread, at most `most`. A long video gives only its key frames, which is much faster."""
    total, w, h, _ = info
    k = side / max(w, h)
    w, h = max(2, round(w * k / 2) * 2), max(2, round(h * k / 2) * 2)
    keys, rate = total > 900, min(4.0, most / total)
    cmd = [str(ffmpeg()), "-v", "error", *(["-skip_frame", "nokey"] if keys else []), "-i", str(video), "-an", "-vf", f"fps={rate:.5f}:start_time=0,scale={w}:{h}:flags=area",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    p, out = subprocess.Popen(cmd, stdout=subprocess.PIPE), []
    while len(raw := p.stdout.read(w * h * 3)) == w * h * 3:
        out.append((min(total - .1, (len(out) + .5) / rate), np.frombuffer(raw, np.uint8).reshape(h, w, 3)))
    p.wait()
    return out or die(f"no picture could be read from {video}")


def farthest(features, n, start=0):
    """Indexes of n items that differ from each other as much as possible."""
    x, chosen = np.asarray(features, np.float32), [start]
    near = np.linalg.norm(x - x[start], axis=1)
    while len(chosen) < min(n, len(x)) and near.max() > 1e-3:
        chosen.append(int(near.argmax()))
        near = np.minimum(near, np.linalg.norm(x - x[chosen[-1]], axis=1))
    return sorted(chosen)


def different(video, info, n):
    """The seconds of the n most different pictures."""
    seen = [(t, a) for t, a in stream(video, info, 160, 1200) if a.std() > 9] or die("the video is one flat colour")
    small = [np.asarray(Image.fromarray(a).resize((16, 9), Image.BOX), np.float32).ravel() for _, a in seen]
    x, t = np.stack(small), np.array([s for s, _ in seen])
    chosen, near = [0], np.full(len(t), np.inf)
    while len(chosen) < min(n, len(t)):                              # pictures close in time count as alike: an animation is not twelve pictures
        apart = np.abs(t - t[chosen[-1]])
        near = np.minimum(near, np.where(apart < info[0] / n / 4, 0, np.linalg.norm(x - x[chosen[-1]], axis=1) * np.minimum(1, .25 + apart * n / info[0])))
        if near.max() < 1e-3:
            break
        chosen.append(int(near.argmax()))
    return [float(t[i]) for i in sorted(chosen)]


def grab(video, t, width=None):
    """The picture at a second, as large as it is, or scaled to a width."""
    vf = ["-vf", f"scale={width}:-2"] if width else []
    r = subprocess.run([str(ffmpeg()), "-v", "error", "-ss", f"{max(0, t):.3f}", "-i", str(video), "-frames:v", "1", *vf, "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True)
    if not r.stdout:
        return None
    from io import BytesIO
    return Image.open(BytesIO(r.stdout)).convert("RGB")


def grab_all(video, times, width):
    with ThreadPoolExecutor(6) as pool:
        return [(t, im) for t, im in zip(times, pool.map(lambda t: grab(video, t, width), times)) if im]


def sharpness(im):
    g = np.asarray(im.convert("L"), np.float32)
    return float(np.abs(np.diff(g, axis=0)).mean() + np.abs(np.diff(g, axis=1)).mean())


def crispest(video, t, fps):
    """The sharpest frame within 0.1 s that still shows the same picture."""
    got = grab_all(video, [t + i / fps for i in range(-round(fps * .1), round(fps * .1) + 1)], None)
    middle = min(got, key=lambda g: abs(g[0] - t), default=None) or die(f"there is no picture at {clock(t)}")
    small = lambda im: np.asarray(im.resize((32, 18), Image.BOX), np.float32)
    same = [g for g in got if np.abs(small(g[1]) - small(middle[1])).mean() < 6]
    return max(same, key=lambda g: sharpness(g[1]))


def best_faces(video, info, find, n):
    """[(second, box)]: large, sharp faces that look to the front, with expressions as different as possible."""
    found = []
    for t, a in stream(video, info, 640, 700):
        im = Image.fromarray(a)
        for f in find(im, .82)[:1]:
            x, y, w, h = f["box"]
            if h < .09 * im.height:
                continue
            (rx, ry), (lx, ly), (nx, _) = f["points"][:3]
            front = 1 - min(1, abs((nx - rx) - (lx - nx)) / max(1, abs(lx - rx)))
            face = im.crop((round(x), round(y), round(x + w), round(y + h)))
            g = np.asarray(face.convert("L").resize((24, 28), Image.BILINEAR), np.float32)
            found.append((t, [x / im.width, y / im.height, w / im.width, h / im.height], front * sharpness(face.resize((96, 112))) * (h / im.height) ** .5, ((g - g.mean()) / (g.std() + 5)).ravel()))
    if not found:
        return []
    good = np.median([f[2] for f in found])
    found = [f for f in found if f[2] >= good * .9]
    return [found[i][:2] for i in farthest([f[3] for f in found], n, int(np.argmax([f[2] for f in found])))]


# ---------- words: Whisper base, on this computer's processor (on Apple's graphics chip it hangs) ----------

def ear(threads):
    os.environ["HF_HUB_OFFLINE"] = "1"
    warnings.filterwarnings("ignore")
    import torch
    from transformers import WhisperForConditionalGeneration, WhisperProcessor
    from transformers.utils import logging
    logging.set_verbosity_error()
    torch.set_num_threads(threads)
    folder = str(model_dir("whisper-base"))
    return torch, WhisperForConditionalGeneration.from_pretrained(folder).eval(), WhisperProcessor.from_pretrained(folder)


def spoken(wav):
    """(name of the language, how sure): heard at four places."""
    torch, model, reads = ear(4)
    parts = [wav[int(len(wav) * k):][:30 * RATE] for k in (.1, .35, .6, .8)]
    ids = model.generation_config.lang_to_id
    with torch.inference_mode():
        x = reads(parts, sampling_rate=RATE, return_tensors="pt").input_features
        said = model(input_features=x, decoder_input_ids=torch.full((len(parts), 1), model.config.decoder_start_token_id)).logits[:, 0]
    sure, best = said[:, list(ids.values())].softmax(-1).mean(0).max(0)
    from transformers.models.whisper.tokenization_whisper import LANGUAGES
    return LANGUAGES[list(ids)[int(best)][2:-2]].capitalize(), float(sure)


def stretch(job):
    """[(start, end, text, understood)] of some pieces of the sound, in a process of its own."""
    torch, model, reads = ear(job["threads"])
    out = []
    for k in range(0, len(job["pieces"]), 4):
        some = job["pieces"][k:k + 4]
        x = reads([w for _, w in some], sampling_rate=RATE, return_tensors="pt").input_features
        with torch.inference_mode():                                 # nobody says more than 220 tokens in 28 s: a longer answer is a loop
            ids = model.generate(x, language=job["code"], task="transcribe", return_timestamps=True, max_new_tokens=220)
        for (at, wav), got in zip(some, reads.batch_decode(ids, skip_special_tokens=True, output_offsets=True)):
            last = 0.0
            for o in got["offsets"]:
                a, b = o["timestamp"]
                last = float(b) if b is not None else len(wav) / RATE
                short = re.sub(r"(.{2,60}?)\1{3,}", r"\1", o["text"].strip() + " ").strip()      # "I'm sorry, " again and again
                out.append((at + float(a), at + last, short, len(short) > .6 * len(o["text"].strip())))
            if not got["offsets"] and re.search(r"\w", got["text"]):
                out.append((at, at + len(wav) / RATE, got["text"].strip()[:200], False))
    return out


def listen(video, language=None):
    """(paragraphs [(second, text)], seconds that were not understood, language). No paragraphs if there is no speech or the language is not one it can follow."""
    r = subprocess.run([str(ffmpeg()), "-v", "error", "-i", str(video), "-vn", "-af", f"aresample={RATE}:async=1:first_pts=0", "-ac", "1", "-f", "f32le", "-"], capture_output=True)
    wav = np.frombuffer(r.stdout, np.float32).copy()
    if len(wav) < RATE or np.abs(wav).max() < .003:
        return [], [], None
    said, sure = spoken(wav)
    if not language:
        language = said
        if sure < .5:
            return [], [], None
    elif said not in CODES and sure > .9:                            # forced into another language it invents fluent sentences
        return [], [], said
    if language not in CODES:
        return [], [], language
    edges, n = [0], RATE // 20
    while len(wav) - edges[-1] > 28 * RATE:                          # cut in a quiet place
        lo = edges[-1] + 18 * RATE
        x = wav[lo:edges[-1] + 28 * RATE]
        power = np.convolve((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1), np.ones(7), "valid")
        edges.append(lo + (int(power.argmin()) + 3) * n)
    pieces = [(a / RATE, wav[a:b]) for a, b in zip(edges, [*edges[1:], len(wav)]) if b - a > RATE / 3]
    cores = os.cpu_count() or 4
    side = max(1, min(cores // 3, -(-len(pieces) // 4)))
    each = -(-len(pieces) // side)
    jobs = [{"pieces": pieces[i:i + each], "code": CODES[language], "threads": max(1, cores // side)} for i in range(0, len(pieces), each)]
    with ProcessPoolExecutor(side, mp_context=multiprocessing.get_context("spawn")) as pool:
        lines = [l for part in pool.map(stretch, jobs) for l in part if re.search(r"\w", l[2])]
    out = []
    for a, b, text, _ in lines:
        if out and a - out[-1][1] < 1.5 and (len(out[-1][2].split()) < 40 or not re.search(r"[.!?]$", out[-1][2])):
            out[-1] = (out[-1][0], b, out[-1][2] + " " + text)
        else:
            out.append((a, b, text))
    return [(o[0], o[2]) for o in out], [l[0] for l in lines if not l[3]], language
