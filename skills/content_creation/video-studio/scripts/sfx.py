# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "scipy", "lameenc"]
# ///
"""Make sound effects as MP3 files, offline, on the CPU.

  sfx.py list [preset]
  sfx.py render PRESET -o out.mp3 [--duration S] [--seed N] [--set key=value ...] [--variants N] [--loop]
  sfx.py custom my_sound.py -o out.mp3 [same options]
  sfx.py batch sounds.json --outdir DIR
  sfx.py ai "PROMPT" -o out.mp3 -d S [--from guide.wav] [--avoid TEXT] [same options]
  sfx.py ai-setup            show size and license, then install with --accept-license

Every file is followed by a measured report. Add --play to hear it, --wav to also write a WAV.
"""
import argparse
import importlib.util
import inspect
import json
import shutil
import subprocess
import sys
import wave
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np
import ai
import dsp
from dsp import SR
from presets import PRESETS

PEAK_DB = -1.5  # headroom: MP3 encoding can push peaks slightly above the source
TARGET_LUFS = {"ambient": -24.0, "ui": -17.0}  # other categories are peak-normalised


def die(msg):
    sys.exit(f"error: {msg}")


def parse_set(pairs):
    out = {}
    for p in pairs or []:
        k, eq, v = p.partition("=")
        if not eq:
            die(f"--set needs key=value, got '{p}'")
        try:
            out[k] = float(v)
        except ValueError:
            out[k] = v
    return out


def load_custom(path):
    path = Path(path)
    if not path.is_file():
        die(f"no such file: {path}")
    spec = importlib.util.spec_from_file_location("custom_sound", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not hasattr(mod, "make"):
        die(f"{path} must define make(d, rng)")
    params = {k: p.default for k, p in list(inspect.signature(mod.make).parameters.items())[2:]}
    return dict(fn=mod.make, cat=getattr(mod, "CATEGORY", "custom"), dur=getattr(mod, "DURATION", 1.0),
                loop=getattr(mod, "LOOP", False), params=params)


def render(p, duration, seed, params, loop, lufs, peak_db):
    d = float(duration or p["dur"])
    if not 0.02 <= d <= 600:
        die("duration must be between 0.02 and 600 seconds")
    unknown = set(params) - set(p["params"])
    if unknown:
        die(f"unknown parameter {', '.join(sorted(unknown))}; available: {', '.join(p['params']) or 'none'}")
    for k, v in params.items():
        if isinstance(p["params"][k], (int, float)) and not isinstance(v, (int, float)):
            die(f"{k} must be a number")
    rng = np.random.default_rng(seed)
    xf = min(2.0, d * .25) if loop else 0
    try:
        x = p["fn"](d + xf, rng, **params)
    except ValueError as e:
        die(str(e))
    x = dsp.fit(dsp.stereo(np.asarray(x, float)), dsp.ns(d + xf))
    if not np.isfinite(x).all():
        die("the sound contains NaN or infinity; check for divisions by zero or log of 0")
    if np.max(np.abs(x)) < 1e-9:
        die("the sound is silent")
    x = dsp.highpass(x, 20, 1)  # remove DC and inaudible rumble that eats headroom
    if loop:
        x = dsp.seamless(x, xf)
    else:
        x = dsp.fade(x, .0005, min(.25, d * .12))
    ceiling = 10 ** (peak_db / 20)
    if lufs is None:
        lufs = TARGET_LUFS.get(p["cat"])
    if lufs is None:
        x = dsp.norm(x, ceiling)
    else:
        x = x * 10 ** ((lufs - dsp.lufs(x)) / 20)
        pk = np.max(np.abs(x))
        if pk > ceiling:  # turn down rather than squash
            x *= ceiling / pk
    return x


def ai_sound(prompt, negative=None, guidance=1.0, source=None, strength=0.8):
    """Wrap an AI prompt so that it goes through the same path as a preset."""
    if source and not Path(source).is_file():
        die(f"no such file: {source}")
    if not 0.05 <= strength <= 1:
        die("strength must be between 0.05 and 1")

    def fn(d, rng):
        if d > 120:
            die("the AI engine makes at most 120 seconds (118 with --loop)")
        # ask for a little extra: the model often starts with a moment of silence
        x = ai.generate(prompt, min(max(d + (0 if source else .5), 1.0), 120), int(rng.integers(2 ** 31)), negative, guidance, source, strength)
        return x if source else ai.trim_start(x, SR)
    return dict(fn=fn, cat="ai", dur=5.0, loop=False, params={})


def to_pcm(x, rng):
    dither = (rng.random(x.shape) - rng.random(x.shape))
    return np.clip(np.round(x * 32767 + dither), -32768, 32767).astype("<i2")


def write(x, out, kbps, wav):
    import lameenc
    out = Path(out)
    if out.suffix.lower() not in (".mp3", ".wav"):
        die("output must end in .mp3 or .wav")
    out.parent.mkdir(parents=True, exist_ok=True)
    pcm = to_pcm(x, np.random.default_rng(0)).tobytes()
    files = []
    if out.suffix.lower() == ".mp3":
        enc = lameenc.Encoder()
        enc.set_bit_rate(kbps)
        enc.set_in_sample_rate(SR)
        enc.set_channels(2)
        enc.set_quality(2)
        enc.silence()
        out.write_bytes(bytes(enc.encode(pcm)) + bytes(enc.flush()))
        files.append(out)
    if wav or out.suffix.lower() == ".wav":
        w = out.with_suffix(".wav")
        with wave.open(str(w), "wb") as f:
            f.setnchannels(2)
            f.setsampwidth(2)
            f.setframerate(SR)
            f.writeframes(pcm)
        files.append(w)
    return files


BARS = " .:-=+*#%@"


def report(x, loop):
    """Numbers and text plots, so an agent that cannot hear can still judge the sound."""
    m = x.mean(1)
    n = len(m)
    db = lambda v: 20 * np.log10(max(float(v), 1e-6))
    P = np.abs(np.fft.rfft(m * np.hanning(n))) ** 2
    fr = np.fft.rfftfreq(n, 1 / SR)
    tot = P.sum() + 1e-20
    bands = [("sub<80", 0, 80), ("low80-300", 80, 300), ("mid300-2k", 300, 2000), ("high2k-8k", 2000, 8000), ("air>8k", 8000, 1e9)]
    share = {k: 100 * P[(fr >= a) & (fr < b)].sum() / tot for k, a, b in bands}
    cells = min(48, max(8, n // 64))
    chunks = np.array_split(np.arange(n), cells)
    lev = np.array([db(np.sqrt(np.mean(x[c] ** 2))) for c in chunks])
    env = "".join(BARS[int(np.clip((v - lev.max() + 45) / 45 * 9, 0, 9))] for v in lev)
    cen = []
    for c in chunks:
        q = np.abs(np.fft.rfft(m[c] * np.hanning(len(c)), 2048 if len(c) < 2048 else None)) ** 2
        f = np.fft.rfftfreq(2048 if len(c) < 2048 else len(c), 1 / SR)
        cen.append((q * f).sum() / (q.sum() + 1e-20))
    pit = "".join(BARS[int(np.clip(np.log2(max(v, 60) / 60) / np.log2(12000 / 60) * 9, 0, 9))] for v in cen)
    side, mid = np.std(x[:, 0] - x[:, 1]), np.std(x[:, 0] + x[:, 1])
    print(f"  {n / SR:.2f}s  peak {db(np.max(np.abs(x))):.1f} dBFS  loudness {dsp.lufs(x):.1f} LUFS  "
          f"loudest at {np.argmax(lev) / cells * n / SR:.2f}s  stereo width {side / (mid + 1e-9):.2f}")
    print("  energy  " + "  ".join(f"{k} {v:.0f}%" for k, v in share.items()))
    print(f"  level   |{env}|  (45 dB range)")
    print(f"  tone    |{pit}|  (low to high)")
    warn = []
    if share["sub<80"] > 85:
        warn.append("almost all energy is below 80 Hz: inaudible on phones and laptops; use drive() or add mids")
    if side > mid * 1.05:
        warn.append("channels partly cancel: it will sound thin on mono speakers")
    quiet = np.flatnonzero(lev > lev.max() - 45)
    if quiet[0] / cells * n / SR > .08:
        warn.append(f"starts with {quiet[0] / cells * n / SR:.2f}s of near silence: it may feel late")
    tail = (cells - 1 - quiet[-1]) / cells * n / SR
    if tail > max(.15, .3 * n / SR):
        warn.append(f"last {tail:.2f}s is near silent: shorten the duration")
    if loop:
        e = lev[0] - lev[-1]
        jump = np.max(np.abs(x[0] - x[-1])) / (np.max(np.abs(np.diff(x, axis=0))) + 1e-9)
        if jump > 1 or abs(e) > 9:
            warn.append("the loop seam may be audible")
    for w in warn:
        print(f"  WARNING {w}")


def play(path):
    for cmd in (["afplay"], ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"], ["mpv", "--really-quiet"], ["mpg123", "-q"]):
        if shutil.which(cmd[0]):
            subprocess.run(cmd + [str(path)])
            return
    print("  (no player found: install ffmpeg, mpv or mpg123 to use --play)")


def make(p, name, out, duration=None, seed=1, params=None, loop=False, lufs=None, peak=PEAK_DB,
         variants=1, kbps=192, wav=False, playit=False):
    if variants < 1:
        die("variants must be at least 1")
    out = Path(out)
    for i in range(variants):
        path = out if variants == 1 else out.with_stem(f"{out.stem}_{i + 1:02d}")
        x = render(p, duration, seed + i, params or {}, loop, lufs, peak)
        files = write(x, path, kbps, wav)
        print(f"{' + '.join(map(str, files))}  [{name}, seed {seed + i}{', loop' if loop else ''}]")
        report(x, loop)
        if playit:
            play(files[0])


def cmd_list(name):
    if name:
        p = PRESETS.get(name) or die(f"unknown preset '{name}'")
        print(f"{name} ({p['cat']}, default {p['dur']}s): {p['about']}")
        for k, v in p["params"].items():
            print(f"  {k} = {v}")
        return
    for cat in dict.fromkeys(p["cat"] for p in PRESETS.values()):
        print(f"\n{cat.upper()}")
        for k, p in PRESETS.items():
            if p["cat"] == cat:
                extra = [q for q in p["params"] if q not in ("pitch", "bright")]
                print(f"  {k:<14} {p['dur']:>5}s  {p['about']}" + (" [loopable]" if p["loop"] else "")
                      + (f"  params: {', '.join(extra)}" if extra else ""))
    print("\nAll presets also take pitch and bright (1.0 = default).")


def cmd_batch(path, outdir):
    try:
        items = json.loads(Path(path).read_text())
    except (OSError, json.JSONDecodeError) as e:
        die(f"cannot read {path}: {e}")
    allowed = {"preset", "custom", "ai", "from", "strength", "avoid", "guidance", "file", "duration", "seed", "params", "loop", "lufs", "peak", "variants", "kbps", "wav"}
    for it in items:
        if set(it) - allowed:
            die(f"unknown key {', '.join(set(it) - allowed)}; allowed: {', '.join(sorted(allowed))}")
        if "file" not in it or sum(k in it for k in ("preset", "custom", "ai")) != 1:
            die(f"each item needs 'file' and exactly one of 'preset', 'custom' or 'ai': {it}")
        it = dict(it)
        out = Path(outdir) / it.pop("file")
        if "preset" in it:
            name = it.pop("preset")
            p = PRESETS.get(name) or die(f"unknown preset '{name}'; run: sfx.py list")
        elif "ai" in it:
            name = it.pop("ai")
            p = ai_sound(name, it.pop("avoid", None), it.pop("guidance", 1.0), it.pop("from", None), it.pop("strength", .8))
        else:
            name = it.pop("custom")
            p = load_custom(Path(path).parent / name)
        make(p, name, out, **it)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("list", help="show presets, or one preset's parameters")
    s.add_argument("preset", nargs="?")
    for c, arg in (("render", "preset"), ("custom", "script"), ("ai", "prompt")):
        s = sub.add_parser(c)
        s.add_argument(arg)
        s.add_argument("-o", "--out", required=True)
        s.add_argument("-d", "--duration", type=float)
        s.add_argument("--seed", type=int, default=1)
        if c == "ai":
            s.add_argument("--from", dest="source", help="audio file that guides timing and shape")
            s.add_argument("--strength", type=float, default=.8, help="with --from: 0.4 stays close, 0.9 is loose")
            s.add_argument("--avoid", help="what should not be in the sound")
            s.add_argument("--guidance", type=float, default=1.0, help="above 1 follows the prompt harder, twice as slow")
        else:
            s.add_argument("--set", nargs="+", action="extend", metavar="KEY=VALUE")
        s.add_argument("--variants", type=int, default=1, help="write N takes as name_01, name_02, ...")
        s.add_argument("--loop", action="store_true", help="make the end flow into the start")
        s.add_argument("--lufs", type=float, help="target loudness; may be missed to avoid clipping")
        s.add_argument("--peak", type=float, default=PEAK_DB, help="peak level in dBFS")
        s.add_argument("--kbps", type=int, default=192, choices=[96, 128, 160, 192, 256, 320])
        s.add_argument("--wav", action="store_true", help="also write a WAV")
        s.add_argument("--play", action="store_true")
    s = sub.add_parser("batch")
    s.add_argument("json")
    s.add_argument("--outdir", default=".")
    s = sub.add_parser("ai-setup")
    s.add_argument("--accept-license", action="store_true", help="only after the user has agreed to the terms")
    a = ap.parse_args()
    if a.cmd == "ai-setup":
        return ai.setup(a.accept_license)
    if a.cmd == "list":
        return cmd_list(a.preset)
    if a.cmd == "batch":
        return cmd_batch(a.json, a.outdir)
    if a.cmd == "render":
        name = a.preset
        p = PRESETS.get(name) or die(f"unknown preset '{name}'; run: sfx.py list")
    elif a.cmd == "ai":
        name = a.prompt
        p = ai_sound(name, a.avoid, a.guidance, a.source, a.strength)
    else:
        name = a.script
        p = load_custom(name)
    make(p, name, a.out, a.duration, a.seed, parse_set(getattr(a, "set", None)), a.loop or (a.cmd == "custom" and p["loop"]),
         a.lufs, a.peak, a.variants, a.kbps, a.wav, a.play)


if __name__ == "__main__":
    main()
