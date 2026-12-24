"""Clone a voice locally on the CPU: Qwen3-TTS for ten languages; for Malayalam a ready-made voice with the user's laid over it.

  add-voice   register a reference recording and its transcript
  list-voices
  speak       script -> one clip per line -> one file with random pauses
  check       compare review clips with their text, to know which to listen to first
  dub         .srt -> speech placed on the subtitle timings
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean

import narrate
from narrate import (SR, clean, estimate_seconds, even, ffmpeg, output_path, parse_ranges, quiet, render, report, script_of, trim,
                     write_output)
from repo_env import die, find_model, keep_out_of_git, model_spec, repo_root

FRAMES_PER_SEC = 12.5  # codec tokens per second of audio
LANGS = ["Auto", "Chinese", "English", "Japanese", "Korean", "German", "French", "Russian",
         "Portuguese", "Spanish", "Italian", "Malayalam"]
MALAYALAM = re.compile("[\u0d00-\u0d7f]")
RECORDINGS = ["reference.wav", "reference_malayalam.wav"]


def parse_srt(path):
    ts = r"(\d+):(\d\d):(\d\d)[,.](\d{1,3})"
    cues = []
    for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")):
        m = re.search(ts + r"\s*-->\s*" + ts, block)
        if not m:
            continue
        g = m.groups()
        t = [int(g[i]) * 3600 + int(g[i + 1]) * 60 + int(g[i + 2]) + int(g[i + 3].ljust(3, "0")) / 1000 for i in (0, 4)]
        text = clean(re.sub(r"<[^>]+>|\{[^}]+\}", "", block[m.end():]))
        if any(c.isalnum() for c in text):
            cues.append((t[0], t[1], text))
    return sorted(cues)


# ---------- voices ----------

def voice_dir(root, name):
    if not re.fullmatch(r"[\w-]+", name):
        die("voice names may use letters, digits, - and _ only")
    return root / "assets" / "voices" / name


def load_voice(root, name):
    d = voice_dir(root, name)
    if not (d / "voice.json").is_file():
        have = [p.parent.name for p in (root / "assets" / "voices").glob("*/voice.json")]
        die(f"no voice '{name}'. Available: {', '.join(have) or 'none, use add-voice'}")
    return d, json.loads((d / "voice.json").read_text(encoding="utf-8"))


def add_voice(a, root):
    import numpy as np
    import soundfile as sf
    if len(a.consent.strip()) < 4:
        die("--consent must say whose voice this is and how they agreed")
    src = Path(a.audio)
    if not src.is_file():
        die(f"no such file: {src}")
    text = Path(a.text_file).read_text(encoding="utf-8-sig") if a.text_file else (a.text or "")
    text = " ".join(text.split())
    malayalam = a.language == "Malayalam"
    if not text and not a.no_transcript and not malayalam:
        die("give the exact words spoken in the clip with --text or --text-file "
            "(--no-transcript works too, but the clone is noticeably less faithful)")
    if MALAYALAM.search(text) and not malayalam:
        die("the recording is in Malayalam: add --language Malayalam")
    d = voice_dir(root, a.name)
    target = d / RECORDINGS[malayalam]
    meta = json.loads((d / "voice.json").read_text(encoding="utf-8")) if (d / "voice.json").is_file() else {}
    if target.is_file() and not a.replace:
        die(f"voice '{a.name}' already has {target.name}; pass --replace to overwrite it")
    keep_out_of_git(root / "assets" / "voices")  # voice recordings are personal data
    tmp = root / "assets" / "voices" / f".{a.name}.tmp.wav"
    cut = (["-ss", a.start] if a.start is not None else []) + (["-to", a.end] if a.end is not None else [])
    # Phones often record quietly. Raised here, a clip for Malayalam is as loud as any other.
    louder = ["-af", "highpass=f=60"] if malayalam else []
    ffmpeg(root, *cut, "-i", src, "-vn", *louder, "-ac", 1, "-ar", SR, "-c:a", "pcm_s16le", tmp)
    wav, _ = sf.read(tmp, dtype="float32")
    tmp.unlink()
    wav = trim(wav, pad=0.15)
    secs, peak = len(wav) / SR, float(np.abs(wav).max()) if len(wav) else 0.0
    if secs < 3:
        die(f"only {secs:.1f}s of audio; the model needs at least 3s, and 8-15s works better")
    if secs > 30:
        die(f"{secs:.0f}s is too long and slows every line; pick a clean 8-15s part with --start/--end")
    if peak < 0.02:
        die("the recording is almost silent")
    if malayalam:
        wav = even(wav, 0.13)
    warn = []
    if secs < 6:
        warn.append(f"only {secs:.1f}s; 8-15s usually clones better")
    if float((np.abs(wav) > 0.99).mean()) > 0.0005:
        warn.append("the recording is clipped; re-record with lower input gain")
    if text and not 0.45 < estimate_seconds(text) / secs < 2.2:
        warn.append("transcript length does not fit the audio length; check it is word for word")
    d.mkdir(parents=True, exist_ok=True)
    sf.write(target, wav, SR, subtype="PCM_16")
    new = {"transcript": text or None, "consent": a.consent.strip(), "seconds": round(secs, 2),
           "source": src.name, "added": datetime.date.today().isoformat()}
    meta = {**meta, "name": a.name, **({"malayalam": new} if malayalam else new)}
    (d / "voice.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {target.name} of voice '{a.name}' ({secs:.1f}s) in {d}")
    for w in warn:
        print("WARNING:", w)


def list_voices(a, root):
    found = sorted((root / "assets" / "voices").glob("*/voice.json"))
    for p in found:
        m = json.loads(p.read_text(encoding="utf-8"))
        parts = [(n, x) for n, x in (("recording", m), ("Malayalam recording", m.get("malayalam"))) if x and "seconds" in x]
        print(f"{m['name']}: " + "; ".join(f"{n} {x['seconds']}s, consent: {x['consent']}" for n, x in parts))
    if not found:
        print("No voices yet.")


# ---------- generation ----------

def faster_dtype(torch, op, make):
    """Time one operation in both precisions. Returns (faster dtype, float32 speed / bfloat16 speed)."""
    speed = {}
    for dt in (torch.float32, torch.bfloat16):
        args = [torch.randn(*shape, dtype=dt) for shape in make]
        op(*args)
        t, n = time.perf_counter(), 0
        while time.perf_counter() - t < 0.4:
            op(*args)
            n += 1
        speed[dt] = n / (time.perf_counter() - t)
    ratio = speed[torch.float32] / speed[torch.bfloat16]
    return (torch.float32 if ratio > 1 else torch.bfloat16), ratio


def pick_dtypes(torch, wanted):
    """Precision for the language model and for the audio codec.

    bfloat16 halves memory, but CPUs without native support run its convolutions many times slower, and the
    codec is mostly convolutions. It is small, so float32 costs little there. The language model is 4x the size.
    """
    f = torch.nn.functional
    codec, _ = faster_dtype(torch, f.conv1d, [(1, 256, 2000), (256, 256, 7)])
    if wanted != "auto":
        return getattr(torch, wanted), codec
    main, ratio = faster_dtype(torch, f.linear, [(1, 1, 4096), (2048, 4096)])
    if main == torch.float32:
        import psutil
        ram = psutil.virtual_memory().total / 1024 ** 3
        if ram < 11:  # float32 needs about 10 GB
            main = torch.bfloat16
            if ratio > 1.5:
                print(f"NOTE: with 12 GB or more of memory this CPU could run about {ratio:.0f}x faster (float32).")
    return main, codec


class Engine:
    """Loads the model on first use, so a fully cached run starts instantly."""

    def __init__(self, a, root):
        self.a, self.root, self.model = a, root, None
        self.vdir, self.voice = load_voice(root, a.voice)
        if not (self.vdir / "reference.wav").is_file():
            die(f"voice '{a.voice}' only has a Malayalam recording; for other languages add one with add-voice")
        ref = (self.vdir / "reference.wav").read_bytes() + str(self.voice["transcript"]).encode()
        self.voice_hash = hashlib.sha256(ref).hexdigest()[:12]
        self.compute = self.audio = 0.0

    def load(self):
        folder = find_model(self.root, model_spec("Qwen3-TTS-12Hz-1.7B-Base"))
        if not folder:
            die("no complete Qwen3-TTS 1.7B Base model in this repo; run setup first")
        os.environ["HF_HUB_OFFLINE"] = "1"  # everything is local from here on
        with quiet():
            import torch
            from qwen_tts import Qwen3TTSModel
            from transformers.utils import logging as hf_logging
        hf_logging.set_verbosity_error()
        if self.a.threads:
            torch.set_num_threads(self.a.threads)
        dtype, codec = pick_dtypes(torch, self.a.dtype)
        print(f"Loading {folder.name} on CPU ({str(dtype)[6:]}, codec {str(codec)[6:]}, {torch.get_num_threads()} threads)...", flush=True)
        self.torch = torch
        self.model = Qwen3TTSModel.from_pretrained(str(folder), device_map="cpu", dtype=dtype,
                                                   attn_implementation="sdpa")
        self.model.model.speech_tokenizer.model.to(codec)
        text = self.voice["transcript"]
        self.prompt = self.model.create_voice_clone_prompt(
            ref_audio=str(self.vdir / "reference.wav"), ref_text=text, x_vector_only_mode=not text)

    def identity(self, line):
        return [self.voice_hash, self.a.language, self.a.seed]

    def say(self, text, seed, line=None):
        """Generate one clip. Retries when the length shows a runaway or cut-off generation."""
        if self.model is None:
            self.load()
        est = estimate_seconds(text)
        cap = est * 2 + 3
        best = None
        for attempt in range(2):
            self.torch.manual_seed(seed + attempt)
            t = time.time()
            wavs, sr = self.model.generate_voice_clone(
                text=text, language=self.a.language, voice_clone_prompt=self.prompt,
                max_new_tokens=int(cap * FRAMES_PER_SEC))
            if sr != SR:
                die(f"unexpected sample rate {sr}")
            raw = len(wavs[0]) / SR
            self.compute += time.time() - t
            self.audio += raw
            wav = trim(wavs[0])
            secs = len(wav) / SR
            problem = ("ran on to the length limit" if raw > cap - 0.5 else
                       "is suspiciously short" if secs < est * 0.35 else None)
            if best is None or abs(secs - est) < abs(len(best[0]) / SR - est):
                best = (wav, problem)
            if not problem:
                return wav, None
            print(f"    attempt {attempt + 1} {problem}" + ("; retrying" if attempt == 0 else ""), flush=True)
        return best


class Over:
    """Malayalam. Arjun of Mozhi-TTS reads the line, then the user's voice is laid over his: he brings the pronunciation
    and the melody, the recordings bring the sound of the voice. Chosen by ear over models that clone in one step."""
    NAME, READER = "overlay 1", "Arjun"
    FLOOR = 110      # Hz. Below about 95 the overlay has nothing of a usual voice to go by, and the sound broke up at the ends of sentences
    SAMPLE = ("ഒരു പുസ്തകം വായിക്കുമ്പോൾ നിങ്ങളുടെ മനസ്സ് പണിയെടുക്കുകയാണ്. ആ രംഗം നിങ്ങൾ മനസ്സിൽ കാണുന്നു. "
              "പിന്നെ അത് എങ്ങനെ ചെയ്യണം എന്ന് നിങ്ങൾക്ക് മനസ്സിലാകും!")      # any text will do: it tells the overlay how the reader sounds
    CREDIT = "{} Changed: another voice was laid over it with OpenVoice V2 by MyShell.ai (MIT licence)."
    take = 0

    def __init__(self, a, root):
        self.a, self.root, self.tts = a, root, None
        self.vdir, _ = load_voice(root, a.voice)
        self.recordings = [self.vdir / n for n in RECORDINGS if (self.vdir / n).is_file()]
        if not (self.vdir / RECORDINGS[1]).is_file():
            print("NOTE: this voice has no Malayalam recording; with one (add-voice --language Malayalam) it usually sounds more like the person.")
        self.voice_hash = hashlib.sha256(b"".join(p.read_bytes() for p in self.recordings)).hexdigest()[:12]
        self.compute = self.audio = 0.0

    def load(self):
        folder = find_model(self.root, model_spec("openvoice-v2"))
        if not folder:
            die("the models for Malayalam are missing; run setup with --language Malayalam")
        os.environ["HF_HUB_OFFLINE"] = "1"
        import soundfile as sf
        import torch
        import mozhi
        from overlay import Overlay
        torch.set_num_threads(self.a.threads or min(4, os.cpu_count() or 4))
        print("Loading the models for Malayalam...", flush=True)
        self.tts, self.overlay = mozhi.Mozhi(self.root, self.FLOOR), Overlay(folder)
        self.reader = self.overlay.describe(self.tts.speak(self.SAMPLE, self.READER), SR)
        self.person = sum(self.overlay.describe(*sf.read(p, dtype="float32")) for p in self.recordings) / len(self.recordings)

    def identity(self, line):
        return [self.NAME, self.voice_hash, "Malayalam", self.a.seed]

    def say(self, text, seed, line=None):
        if self.tts is None:
            self.load()
        t = time.time()
        wav = trim(self.overlay.convert(self.tts.speak(text, self.READER, self.take), SR, self.reader, self.person, seed))
        self.compute, self.audio = self.compute + time.time() - t, self.audio + len(wav) / SR
        secs, want, level = len(wav) / SR, estimate_seconds(text), even(wav)
        if level is None:
            return wav, "is silent"
        return level, ("is much longer than its text" if secs > want * 2 + 2 else "is suspiciously short" if secs < want * 0.35 else None)


def engine(a, root, texts):
    """The model for the language, after a look at whether the text is in it."""
    written = any(MALAYALAM.search(t) for t in texts)
    if a.language != "Malayalam":
        if written:
            die("the text is in Malayalam: add --language Malayalam")
        return Engine(a, root)
    if not written:
        die("--language Malayalam needs text in Malayalam letters; single English words in it are fine")
    return Over(a, root)


def give_credit(a, out):
    if a.language == "Malayalam" and out.is_file():
        import mozhi
        text, file = Over.CREDIT.format(mozhi.CREDIT), out.with_name(out.stem + "_credit.txt")
        file.write_text(text + "\n", encoding="utf-8")
        print(f"The licence asks for this credit in the video's description (also in {file}):\n  {text}")


def speak(a, root):
    narrate.speak(a, root, lambda: engine(a, root, script_of(a.script)))
    if not (a.dry_run or a.clips_only or a.only):
        give_credit(a, Path(a.out))


def dub(a, root):
    if a.max_speed < 1 or a.max_speed > 2:
        die("--max-speed must be between 1 and 2")
    srt, out = Path(a.srt), output_path(a.out)
    if not srt.is_file() or (a.video and not Path(a.video).is_file()):
        die("subtitle or video file not found")
    cues = parse_srt(srt)
    if not cues:
        die("no subtitles with text found")
    redo = parse_ranges(a.redo, len(cues))
    import numpy as np
    import soundfile as sf
    work = out.parent / f"{out.stem}_clips"
    results = render(engine(a, root, [c[2] for c in cues]), [(i, c[2]) for i, c in enumerate(cues, 1)], work, redo)
    placed, infos, prev_end, late = [], [], 0.0, []
    for i, ((wav, info), (start, end, _)) in enumerate(zip(results, cues)):
        begin = max(start, prev_end)
        slot = (cues[i + 1][0] if i + 1 < len(cues) else max(end, begin + len(wav) / SR)) - begin
        speed = min(max(len(wav) / SR / max(slot, 0.1), 1.0), a.max_speed)
        if speed > 1.01:
            src, fit = work / info["clip"], work / "fit.wav"
            ffmpeg(root, "-i", src, "-filter:a", f"atempo={speed:.4f}", "-ar", SR, "-c:a", "pcm_s16le", fit)
            wav, _ = sf.read(fit, dtype="float32")
            fit.unlink()
        if begin - start > 0.15:
            late.append((i + 1, begin - start))
        placed.append((int(begin * SR), wav))
        prev_end = begin + len(wav) / SR
        infos.append({**info, "start": round(begin, 3), "cue_start": start, "speed": round(speed, 3)})
    track = np.zeros(max(p + len(w) for p, w in placed), dtype="float32")
    for p, w in placed:
        track[p:p + len(w)] += w
    write_output(root, track, out)
    report(work, out, infos, len(track) / SR)
    give_credit(a, out)
    for n, d in late:
        print(f"LATE cue {n}: starts {d:.1f}s after its subtitle. Shorten the text of the cue before it.")
    if a.video:
        video = Path(a.video)
        dubbed = out.with_name(out.stem + "_video" + video.suffix)
        ffmpeg(root, "-i", video, "-i", out, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
               *(["-c:a", "libopus"] if video.suffix.lower() == ".webm" else ["-c:a", "aac", "-b:a", "192k"]), dubbed)
        print(f"Video with the new voice (original audio replaced): {dubbed}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repo root (default: git top level of the current folder)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("add-voice"); p.set_defaults(fn=add_voice)
    p.add_argument("--name", required=True)
    p.add_argument("--audio", required=True)
    p.add_argument("--text"); p.add_argument("--text-file")
    p.add_argument("--no-transcript", action="store_true")
    p.add_argument("--language", choices=LANGS, help="Malayalam adds a second recording to the voice, used only for Malayalam")
    p.add_argument("--consent", required=True, help='e.g. "my own voice" or "Dana agreed by email, 2026-12-20"')
    p.add_argument("--start", type=float); p.add_argument("--end", type=float)
    p.add_argument("--replace", action="store_true")

    sub.add_parser("list-voices").set_defaults(fn=list_voices)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--voice", required=True)
    common.add_argument("--out", required=True)
    common.add_argument("--language", default="Auto", choices=LANGS)
    common.add_argument("--redo", help="line or cue numbers to generate again, e.g. 3 or 2,5-7")
    common.add_argument("--seed", type=int, default=7)
    common.add_argument("--threads", type=int)
    common.add_argument("--dtype", default="auto", choices=["auto", "bfloat16", "float32"])

    p = sub.add_parser("speak", parents=[common]); p.set_defaults(fn=speak)
    p.add_argument("--script", required=True)
    p.add_argument("--pause-min", type=float, default=1.0)
    p.add_argument("--pause-max", type=float, default=2.0)
    p.add_argument("--max-chars", type=int, default=500)
    p.add_argument("--only", help="generate just these lines for review, e.g. 1-3; never merges")
    p.add_argument("--hold", help="exact pause after a line in seconds, e.g. 3=2,16=1.5")
    p.add_argument("--dry-run", action="store_true")
    p.add_argument("--work", help="folder for clips and manifest (default: <output name>_clips beside the output)")
    p.add_argument("--clips-only", action="store_true", help="generate numbered clips for review, do not merge")
    p.add_argument("--merge-only", action="store_true", help="join reviewed clips; never generates anything")

    p = sub.add_parser("check"); p.set_defaults(fn=narrate.check)
    p.add_argument("--language", default="Auto", choices=LANGS)
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--work", help="the --work folder of a speak --clips-only run")
    g.add_argument("--words", help="print word timings of this recording instead")

    p = sub.add_parser("dub", parents=[common]); p.set_defaults(fn=dub)
    p.add_argument("--srt", required=True)
    p.add_argument("--video")
    p.add_argument("--max-speed", type=float, default=1.25)

    a = ap.parse_args()
    a.fn(a, repo_root(a.root))


if __name__ == "__main__":
    main()
