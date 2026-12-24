"""Local Whisper through transformers: audio in, words with times out."""
import hashlib
import json
import multiprocessing
import os
import re
import subprocess
import warnings
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path

import numpy as np

from repo_env import die, ffmpeg_path, find_model, model_spec

RATE = 16000
CODES = {"Chinese": "zh", "English": "en", "Japanese": "ja", "Korean": "ko", "German": "de", "French": "fr",
         "Russian": "ru", "Portuguese": "pt", "Spanish": "es", "Italian": "it"}
UNHEARD = {"Malayalam", "Tamil", "Hindi", "Telugu", "Kannada", "Bengali", "Marathi", "Gujarati", "Punjabi", "Odia", "Assamese"}   # Whisper base cannot follow these: Malayalam came back as one letter, repeated


def load_audio(root, path):
    # first_pts=0: phones often start the sound later than the picture; without it that gap is lost and every word is early
    r = subprocess.run([str(ffmpeg_path(root)), "-v", "error", "-i", str(path), "-vn", "-af", f"aresample={RATE}:async=1:first_pts=0", "-ac", "1",
                        "-f", "f32le", "-"], capture_output=True)
    if r.returncode != 0:
        die(f"cannot read {path}: {r.stderr.decode(errors='replace').strip()}")
    return np.frombuffer(r.stdout, dtype=np.float32).copy()


def broken(words):
    """Stretches Whisper did not understand: the same few words again and again, or many words in no time. [(first, last)] as indexes."""
    keys, bad = ["".join(c for c in w.lower() if c.isalnum()) for w, _, _ in words], set()
    for n in range(1, 9):
        i = 0
        while i + n < len(keys):
            m = 0
            while i + m + n < len(keys) and keys[i + m] == keys[i + m + n]:
                m += 1
            if m >= 3 * n and m >= 4:          # at least four times in a row
                bad |= set(range(i, i + m + n))
            i += max(1, m)
    for i in range(len(words) - 5):
        if words[i + 5][1] - words[i][1] < 0.5:
            bad |= set(range(i, i + 6))
    out = []
    for i in sorted(bad):
        if out and i - out[-1][1] <= 8:
            out[-1][1] = i
        else:
            out.append([i, i])
    return out


class Listener:
    """What was heard once is remembered in assets/tools/cache/heard (ignored by Git), by the sound itself, the language and the model.
    The same clip or recording is not transcribed again, whichever flow asks."""

    def __init__(self, root, language=None):
        self.folder = find_model(root, model_spec("whisper-base"))
        if not self.folder:
            die("the Whisper model is missing; run setup first")
        self.memory, self.pipe = root / "assets" / "tools" / "cache" / "heard", None
        code = CODES.get(language, language)
        self.args = {"language": code} if code and code != "Auto" else {}

    def _load(self):
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        warnings.filterwarnings("ignore")
        from transformers import pipeline
        from transformers.utils import logging
        logging.set_verbosity_error()
        self.pipe = pipeline("automatic-speech-recognition", str(self.folder), device="cpu")

    def _run(self, wav, **kw):
        wav = np.ascontiguousarray(wav, np.float32)
        file = self.memory / (hashlib.sha1(wav.tobytes() + json.dumps(["whisper-base", RATE, self.args, kw], sort_keys=True).encode()).hexdigest() + ".json")
        try:
            return json.loads(file.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        if self.pipe is None:
            self._load()
        got = self.pipe({"raw": wav, "sampling_rate": RATE}, chunk_length_s=30, generate_kwargs=dict(self.args), **kw)
        self.memory.mkdir(parents=True, exist_ok=True)
        part = file.with_suffix(f".{os.getpid()}")
        part.write_text(json.dumps(got, ensure_ascii=False), encoding="utf-8")
        part.replace(file)
        return got

    def text(self, wav):
        return self._run(wav)["text"].strip()

    def words(self, wav):
        """[(word, start, end)] in seconds, always increasing. Stretches that were not understood are heard again in short pieces;
        `doubt` keeps those that stay unclear, [(start, end)]."""
        out, self.doubt = self._words(wav), []
        for a, b in reversed(broken(out)):
            a, b = max(0, a - 2), min(len(out) - 1, b + 2)          # the words beside it are often wrong too
            t0, t1 = out[a - 1][2] if a else 0.0, out[b + 1][1] if b + 1 < len(out) else len(wav) / RATE
            new, at = [], t0
            while at < t1 - 0.1:
                end = t1 if t1 - at <= 20 else self._quiet(wav, at + 10, at + 20)
                new += [(w, s + at, e + at) for w, s, e in self._words(wav[int(at * RATE):int(end * RATE)])]
                at = end
            for x, y in broken(new):
                self.doubt.append((new[x][1], new[y][2]))
            out[a:b + 1] = new
        self.doubt.sort()
        return out

    def _quiet(self, wav, lo, hi):
        """The middle of the quietest third of a second between two times."""
        n = RATE // 20
        x = wav[int(lo * RATE):int(hi * RATE)]
        power = np.convolve((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1), np.ones(7), "valid")
        return lo + (int(power.argmin()) + 3.5) * n / RATE

    def _words(self, wav):
        out, last = [], 0.0
        for c in self._run(wav, return_timestamps="word")["chunks"]:
            start, end = c["timestamp"]
            start = max(last, last if start is None else float(start))
            end = max(start, start + 0.2 if end is None else float(end))
            out.append((c["text"].strip(), start, min(end, len(wav) / RATE)))
            last = start
        return out


def hear(job):
    """One stretch of the sound, in a process of its own."""
    import torch
    torch.set_num_threads(job["threads"])
    ear = Listener(Path(job["root"]), job["language"])
    ws = ear.words(job["wav"])
    return [[w, s + job["at"], t + job["at"]] for w, s, t in ws], [[a + job["at"], b + job["at"]] for a, b in ear.doubt]


def listen_long(root, wav, language, job=None):
    """The words of a long recording, heard in stretches of about four minutes side by side."""
    if language in UNHEARD:
        die(f"the local listener cannot follow {language}, so there is no transcript. Tell the user")
    rate, n, edges, step = RATE, RATE // 20, [0], 240 * RATE
    while len(wav) - edges[-1] > step * 1.25:
        lo, hi = edges[-1] + step - 20 * rate, edges[-1] + step + 20 * rate
        x = wav[lo:hi]
        power = np.convolve((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1), np.ones(7), "valid")
        edges.append(lo + int((int(power.argmin()) + 3.5) * n))
    edges.append(len(wav))
    side = max(1, min(4, (os.cpu_count() or 4) // 3, len(edges) - 1))
    parts = [{"root": str(root), "language": language, "threads": max(2, (os.cpu_count() or 4) // side), "wav": wav[a:b], "at": a / rate} for a, b in zip(edges, edges[1:])]
    got = {}
    with ProcessPoolExecutor(side, mp_context=multiprocessing.get_context("spawn")) as pool:
        waiting = {pool.submit(hear, p): i for i, p in enumerate(parts)}
        for f in as_completed(waiting):
            got[waiting[f]] = f.result()
            if job:
                job.at(len(got))
    ws = []
    for w in (w for i in sorted(got) for w in got[i][0] if re.search(r"\w", w[0])):
        if ws and re.match(r"[-'’.,]\w", w[0]) and w[1] - ws[-1][2] < 0.25:       # "Pac" "-Man", "160" ",000": one word
            ws[-1] = [ws[-1][0] + w[0], ws[-1][1], w[2]]
        else:
            ws.append(w)
    return ws, [d for i in sorted(got) for d in got[i][1]]
