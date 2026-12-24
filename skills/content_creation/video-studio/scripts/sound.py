"""The sound of the film: voice, effects and music, mixed on the clock of the whole film. Without a voice the music leads."""
import json
import re
import subprocess
from pathlib import Path

import numpy as np

RATE = 48000
EFFECT, MUSIC, SWELL = 0.35, 0.14, 0.30  # the levels the storyboard's build guide promises
LEAD = {"start": 1.0, "resume": 1.0, "duck": 0.4, "swell": 1.4, "stop": 0.0}  # the music when no voice is there to lead
LOUD = -14.0  # LUFS of the finished film, YouTube's level


def load(ffmpeg, path):
    r = subprocess.run([str(ffmpeg), "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-"], capture_output=True)
    if r.returncode or not r.stdout:
        raise SystemExit(f"ERROR: cannot read {path}: {r.stderr.decode(errors='replace')[-300:]}")
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()


def save(ffmpeg, wav, path):
    subprocess.run([str(ffmpeg), "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(RATE), "-i", "-", *(["-c:a", "aac", "-b:a", "192k"] if str(path).endswith(".m4a") else ["-c:a", "pcm_s24le"]), str(path)],
                   input=wav.astype(np.float32).tobytes(), check=True)


def loudness(ffmpeg, path):
    """(LUFS, true peak in dB) of a file."""
    err = subprocess.run([str(ffmpeg), "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    end = err[err.rfind("Summary:"):]
    return float(re.search(r"I:\s+(-?[\d.]+|-inf) LUFS", end)[1]), float(re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", end)[1])


def strongest(wav, sec=0.1):
    """Loudness of the loudest tenth of a second, so quiet and loud recordings start from the same place."""
    n = int(sec * RATE)
    p = np.concatenate([[0], np.cumsum((wav ** 2).mean(1))])
    if len(p) <= n:
        return float(np.sqrt(p[-1] / max(1, len(p) - 1)))
    return float(np.sqrt((p[n:] - p[:-n]).max() / n))


def fitted(wav, sec, frame):
    """A stretch of a recording exactly as long as the move it belongs to, a different one each time."""
    n, edge = max(1, round(sec * RATE)), round(0.03 * RATE)
    loud = np.flatnonzero(np.abs(wav).max(1) > 0.05 * np.abs(wav).max())
    wav = wav[loud[0]:loud[-1] + 1]
    if len(wav) < n + edge:
        wav = np.tile(wav, (n // len(wav) + 2, 1))
    at = frame * 7919 % (len(wav) - n)
    out, ramp = wav[at:at + n].copy(), np.linspace(0, 1, min(edge, n // 2), dtype=np.float32)[:, None]
    if len(ramp):
        out[:len(ramp)] *= ramp
        out[-len(ramp):] *= ramp[::-1]
    return out


def add(out, wav, at):
    if at < len(out):
        part = wav[:len(out) - at]
        out[at:at + len(part)] += part


def peaks(wav):
    """Peak at every sample, counting the curve between samples, which players reproduce and stored values hide."""
    top = np.abs(wav).max(1)
    t = np.arange(-12, 12)
    for part in (0.25, 0.5, 0.75):
        taps = (np.sinc(t + part) * np.hanning(26)[1:-1]).astype(np.float32)
        for c in (0, 1):
            top = np.maximum(top, np.abs(np.convolve(wav[:, c], taps / taps.sum(), "same")))
    return top


def limit(wav, ceiling=0.79):
    """Hold peaks under -2 dB with a 5 ms look-ahead, which leaves room for AAC; everything quieter stays untouched."""
    peak = peaks(wav)
    if peak.max() <= ceiling:
        return wav
    need = np.minimum(1, ceiling / np.maximum(peak, 1e-9))
    n = int(0.005 * RATE)
    view = np.lib.stride_tricks.sliding_window_view(np.pad(need, (n, n), mode="edge"), 2 * n + 1).min(1)
    smooth = np.convolve(np.pad(view, (n, n), mode="edge"), np.ones(2 * n + 1) / (2 * n + 1), "valid")
    return wav * smooth[:, None]


class Mix:
    def __init__(self, film, ffmpeg, work):
        self.film, self.ffmpeg, self.work = film, ffmpeg, Path(work)
        self.length = round(film.total / film.fps * RATE)
        self.absent, self.done = set(), None
        self.talk, self.bed = np.zeros((self.length, 2), np.float32), False
        if film.voice:
            voice = load(ffmpeg, film.voice)
            add(self.talk, voice, 0)
            lufs, _ = loudness(ffmpeg, film.voice)
            self.gain = 10 ** ((LOUD - lufs) / 20)
            self.level = strongest(voice)
        else:  # fixed, so that approved clips do not change when another beat gets a sound
            self.gain, self.level = 1.0, 0.4
        self.fx = np.zeros_like(self.talk)
        cache = {}
        for b in film.beats:
            for frame, text in b["hits"]:
                if text.startswith("music:"):
                    continue
                name = text.split()[0]
                path = film.assets / name
                if not path.is_file():
                    self.absent.add(name)
                    continue
                if name not in cache:
                    w = load(ffmpeg, path)
                    cache[name] = w * (self.level / max(strongest(w), 1e-6))
                m = re.search(r"vol=([\d.]+)", text)
                wav, fit = cache[name], re.search(r"fit=([\d.]+)", text)
                if fit:
                    wav = fitted(wav, float(fit[1]), frame)
                # One frame after the picture: a sound that comes first reads as a mistake.
                add(self.fx, wav * float(m[1] if m else EFFECT), round((frame + 1) / film.fps * RATE))

    def clip(self, first, last):
        """Voice and effects of one stretch, without music."""
        a, b = (round(f / self.film.fps * RATE) for f in (first, last))
        return limit((self.talk[a:b] + self.fx[a:b]) * self.gain)

    def heard(self, first, last):
        """What a clip plays. Without a voice the pictures are timed to the music, so it belongs in the clip."""
        if self.film.voice:
            return self.clip(first, last)
        if self.bed is False:
            self.bed = self.music()
        a, b = (round(f / self.film.fps * RATE) for f in (first, last))
        return self.clip(first, last) if self.bed is None else limit(self.fx[a:b] + self.bed[a:b])

    def music(self):
        """The music with its cues, a little louder in the pauses of the voice; None if there is no file."""
        film = self.film
        if film.music.lower() == "none":
            return None
        path = film.assets / film.music
        if not path.is_file():
            self.absent.add(film.music)
            return None
        bed = load(self.ffmpeg, path)
        self.lift = self.level * (1 if film.voice else 0.7) / max(strongest(bed, 0.4), 1e-6)
        bed *= self.lift
        if len(bed) < self.length:  # loop it, with a one second crossfade at the seam
            n = min(RATE, len(bed) // 4)
            ramp = np.linspace(0, 1, n, dtype=np.float32)[:, None]
            seam = bed[-n:] * np.sqrt(1 - ramp) + bed[:n] * np.sqrt(ramp)
            loop = np.concatenate([seam, bed[n:-n]])
            bed = np.concatenate([bed[:-n]] + [loop] * (self.length // len(loop) + 1))
        cues = [(0, "start")] + [(f, t.split(":")[1].strip()) for b in film.beats for f, t in b["hits"] if t.startswith("music:")]
        goal, level = np.zeros(self.length, np.float32), 0.0
        for frame, cue in cues:
            level = ({"start": MUSIC, "resume": MUSIC, "duck": MUSIC / 2, "swell": SWELL, "stop": 0.0} if film.voice else LEAD)[cue]
            goal[round(frame / film.fps * RATE):] = level
        quiet, end = np.ones(self.length, np.float32), 0.0
        for w in film.spoken + [{"start": film.total / film.fps, "end": 0}] if film.voice else []:
            if w["start"] - end > 0.8:
                quiet[round((end + 0.15) * RATE):round((w["start"] - 0.15) * RATE)] = 1.4
            end = max(end, w["end"])
        goal *= quiet
        step = RATE // 100  # smooth the level in steps of 10 ms: quick to stop, slower to come back
        coarse, now, out = goal[::step], 0.0, []
        for g in coarse:
            now += (g - now) * (0.18 if g < now else 0.05)
            out.append(now)
        env = np.interp(np.arange(self.length), np.arange(len(out)) * step, out).astype(np.float32)
        tail = min(self.length, int(1.5 * RATE))
        env[-tail:] *= np.linspace(1, 0, tail, dtype=np.float32)
        return bed[:self.length] * env[:, None] * np.float32(self.volume())

    def volume(self):
        """The factor on the usual level of the music. `music-level` is the % of the file's own level that is heard under the voice of the finished film."""
        if self.film.music_level is None:
            return self.film.music_volume
        return self.film.music_level / 100 / (self.lift * MUSIC * self.gain)

    def percent(self):
        return 100 * self.lift * MUSIC * self.volume() * self.gain

    def whole(self):
        if self.done is None:
            self.done = self.together()
        return self.done

    def together(self):
        wav = (self.talk + self.fx) * self.gain
        music = self.music()
        if not self.film.voice:
            wav = wav if music is None else wav + music
            return self.loud(wav), music is not None
        return limit(wav if music is None else wav + music * self.gain), music is not None

    def loud(self, wav):
        """Bring a film without a voice to YouTube's level as a whole, if there is anything to hear."""
        track = self.work / "level.wav"
        self.work.mkdir(parents=True, exist_ok=True)
        for _ in range(2):  # the limiter takes a little away, so look again
            save(self.ffmpeg, wav, track)
            lufs, _peak = loudness(self.ffmpeg, track)
            if lufs < -60:
                break
            wav = limit(wav * 10 ** (min(LOUD - lufs, 20) / 20))
        track.unlink()
        return wav


def subtitles(film, per_line=42):
    """SRT text: up to two lines, broken at sentence ends and pauses; a long sentence is split into even parts."""
    say = lambda g: " ".join(x["text"] for x in g)

    def split(g):
        if len(say(g)) <= per_line * 2 - 6 or len(g) < 2:
            return [g]
        middle = len(say(g)) / 2
        # A comma near the middle is a better place to break than the exact middle.
        cut = min(range(1, len(g)), key=lambda i: abs(len(say(g[:i])) - middle) - (12 if g[i - 1]["text"][-1] in ",;:" else 0))
        return split(g[:cut]) + split(g[cut:])

    groups, now = [], []
    words = film.spoken
    for i, w in enumerate(words):
        now.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if not nxt or re.search(r"[.!?]['\"”]?$", w["text"]) or nxt["start"] - w["end"] > 0.6:
            groups += split(now)
            now = []

    def clock(t):
        ms = int(round(t * 1000))
        return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"

    out = []
    for i, g in enumerate(groups):
        text = say(g)
        if len(text) > per_line:
            cuts = [m.start() for m in re.finditer(" ", text)]
            cut = min(cuts, key=lambda c: abs(c - len(text) / 2))
            text = text[:cut] + "\n" + text[cut + 1:]
        end = g[-1]["end"] + 0.4
        if i + 1 < len(groups):
            end = min(end, groups[i + 1][0]["start"] - 0.02)
        end = min(max(end, g[-1]["end"]), film.total / film.fps)
        out.append(f"{i + 1}\n{clock(g[0]['start'])} --> {clock(end)}\n{text}\n")
    return "\n".join(out)
