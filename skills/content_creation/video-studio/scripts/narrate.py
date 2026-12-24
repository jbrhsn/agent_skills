"""From a script to one voiceover, whichever model speaks: one clip per line, review, pauses, merge.

generate.py and clone.py each bring an engine with
  say(text, seed, line)   -> (sound at SR, what looks wrong or None)
  identity(line)          -> list of everything besides the text that changes how this line sounds
  compute, audio          seconds of work and of speech so far
and may set TAKES (how many versions `--redo` makes; above 1 the user picks one with --pick).
"""
import contextlib
import hashlib
import json
import os
import random
import re
import shutil
import subprocess
import sys
from pathlib import Path

from repo_env import INDIC, die, ffmpeg_path, keep_out_of_git

SR = 24000
CJK = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]")
AUDIO_CODECS = {".mp3": ["-b:a", "192k"], ".m4a": ["-c:a", "aac", "-b:a", "192k"], ".flac": []}


@contextlib.contextmanager
def quiet():
    """Hide import-time notices about SoX and flash-attn; neither is used for CPU cloning. Errors still raise."""
    sys.stdout.flush()
    sys.stderr.flush()
    saved, null = (os.dup(1), os.dup(2)), os.open(os.devnull, os.O_WRONLY)
    os.dup2(null, 1)
    os.dup2(null, 2)
    try:
        yield
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os.dup2(saved[0], 1)
        os.dup2(saved[1], 2)
        for fd in (*saved, null):
            os.close(fd)


def ffmpeg(root, *args):
    exe = ffmpeg_path(root)
    if not exe.is_file():
        die("ffmpeg is missing from assets/tools; run setup first")
    r = subprocess.run([str(exe), "-hide_banner", "-loglevel", "error", "-y", *map(str, args)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        die("ffmpeg failed: " + r.stderr.strip()[-800:])


def estimate_seconds(text):
    cjk = len(CJK.findall(text))
    return cjk * 0.22 + (len(text) - cjk) / (13.0 if re.search(f"[{INDIC}]", text) else 15.0)


def clean(line):
    line = re.sub(r"\s+", " ", line.replace("\ufeff", "")).strip()
    return re.sub(r"([?!])\.(?=\s|$)", r"\1", line)  # "move your money?." -> "move your money?"


def split_long(text, limit):
    """Split only over-long lines, at sentence ends. Long single generations drift or cut off."""
    if len(text) <= limit:
        return [text]
    parts, cur = [], ""
    for s in re.split(r"(?<=[.!?。！？…])\s*(?=\S)", text) if CJK.search(text) else re.split(r"(?<=[.!?…।])\s+", text):
        if cur and len(cur) + len(s) + 1 > limit:
            parts.append(cur)
            cur = s
        else:
            cur = f"{cur} {s}".strip()
    return parts + [cur] if cur else parts


def read_lines(path):
    """One entry per non-empty line. A <script> wrapper and lines with nothing to say are dropped."""
    out = []
    for raw in path.read_text(encoding="utf-8-sig").splitlines():
        line = clean(raw)
        if re.fullmatch(r"</?script>", line, re.I) or not any(c.isalnum() for c in line):
            continue
        out.append(line)
    return out


def trim(wav, pad=0.04):
    """Cut silence at both ends, so the pauses are the length we choose, and fade the edges to avoid clicks."""
    import numpy as np
    win = int(SR * 0.01)
    n = len(wav) // win
    if n == 0:
        return wav
    rms = np.sqrt((wav[:n * win].reshape(n, win) ** 2).mean(axis=1))
    loud = np.flatnonzero(rms > max(rms.max() * 0.01, 1e-4))
    if len(loud) == 0:
        return wav
    a = max(0, loud[0] * win - int(pad * SR))
    b = min(len(wav), (loud[-1] + 1) * win + int(pad * SR))
    wav = wav[a:b].astype("float32").copy()
    f = min(int(SR * 0.008), len(wav) // 2)
    if f:
        wav[:f] *= np.linspace(0, 1, f, dtype="float32")
        wav[-f:] *= np.linspace(1, 0, f, dtype="float32")
    return wav


def even(wav, level=0.1):
    """The loudness every clip gets, so lines and voices match. None for silence."""
    import numpy as np
    loud = wav[np.abs(wav) > 0.01]
    return wav * min(level / float(np.sqrt((loud ** 2).mean())), 0.95 / float(np.abs(wav).max())) if len(loud) else None


def parse_ranges(spec, top):
    picked = set()
    for part in filter(None, (spec or "").split(",")):
        a, _, b = part.strip().partition("-")
        try:
            lo, hi = int(a), int(b or a)
        except ValueError:
            die(f"cannot read line selection '{part}', use e.g. 3 or 2,5-7")
        if not 1 <= lo <= hi <= top:
            die(f"line selection {part} is outside 1-{top}")
        picked.update(range(lo, hi + 1))
    return picked


def write_output(root, wav, out):
    import numpy as np
    import soundfile as sf
    peak = float(np.abs(wav).max()) if len(wav) else 0.0
    if peak > 0.97:
        wav = wav * (0.97 / peak)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix.lower() == ".wav":
        sf.write(out, wav, SR, subtype="PCM_16")
    else:
        tmp = out.with_name(out.stem + ".tmp.wav")
        sf.write(tmp, wav, SR, subtype="PCM_16")
        ffmpeg(root, "-i", tmp, *AUDIO_CODECS[out.suffix.lower()], out)
        tmp.unlink()


def output_path(value):
    p = Path(value)
    if p.suffix.lower() not in {".wav", *AUDIO_CODECS}:
        die("--out must end in .wav, .mp3, .m4a or .flac")
    return p


def render(engine, units, work, redo=(), picks=None, cached_only=False):
    """units: [(line_no, text)]. Returns [(wav, info)], reusing every clip whose text and voice are unchanged."""
    import soundfile as sf
    clips, tries, picks = work / "clips", getattr(engine, "TAKES", 1), picks or {}
    chatty = getattr(engine, "CHATTY", True)      # a slow model reports every line, a fast one only the result
    keep_out_of_git(work)
    clips.mkdir(exist_ok=True)
    takes_file = work / "takes.json"
    takes = json.loads(takes_file.read_text()) if takes_file.is_file() else {}
    seen, plan, choices = {}, [], []
    for line, text in units:
        seen[text] = seen.get(text, 0) + 1
        # Keyed by content, not position: inserting a line does not regenerate the ones after it.
        key = hashlib.sha256(json.dumps([text, seen[text], *engine.identity(line)]).encode()).hexdigest()[:16]
        if line in redo and tries == 1:
            takes[key] = takes.get(key, 0) + 1
        elif line in redo:
            new = max([int(p.stem.rpartition("take")[2]) for p in clips.glob(f"{key}-take*.wav")], default=takes.get(key, 0))
            choices += [(line, text, key, n) for n in range(new + 1, new + 1 + tries)]
        if line in picks:
            if not (clips / f"{key}-take{picks[line]}.wav").is_file():
                die(f"line {line} has no take {picks[line]}; the takes to choose from are in {work / 'review' / 'takes'}")
            takes[key] = picks[line]
        plan.append((line, text, key, takes.get(key, 0)))
    path_of = lambda key, take: clips / f"{key}-take{take}.wav"
    todo = [p for p in plan + choices if not path_of(p[2], p[3]).is_file()]
    if cached_only and todo:
        die("no clip yet for line " + ", ".join(str(n) for n in sorted({p[0] for p in todo})) + "; " +
            getattr(engine, "MISSING", "generate and review it with --clips-only first (use the same --voice, --language and --seed)"))
    left = sum(estimate_seconds(p[1]) for p in todo)
    if chatty:
        print(f"{len(plan)} clips: {len(plan) - len(todo)} cached, {len(todo)} to generate (about {left:.0f}s of speech)")
    results = []
    for n, (line, text, key, take) in enumerate(plan + choices):
        path, note = path_of(key, take), None
        if not path.is_file():
            if chatty:
                print(f"[line {line}] {text[:70]}", flush=True)
            engine.take = take                    # for a model whose takes do not differ by the seed alone
            wav, note = engine.say(text, int(key[:7], 16) + 1000 * take, line)
            part = path.with_suffix(".part")
            sf.write(part, wav, SR, subtype="PCM_16", format="WAV")
            part.replace(path)
            if note:
                path.with_suffix(".note").write_text(note)
            left -= estimate_seconds(text)
            speed = engine.compute / max(engine.audio, 0.01)
            if chatty:
                print(f"    {len(wav) / SR:.1f}s of audio; {speed:.1f}s compute per second; "
                      f"about {max(left, 0) * speed / 60:.0f} min left", flush=True)
        elif path.with_suffix(".note").is_file():
            note = path.with_suffix(".note").read_text()
        if n < len(plan):
            wav, _ = sf.read(path, dtype="float32")
            results.append((wav, {"line": line, "text": text, "clip": str(path.relative_to(work)),
                                  "seconds": round(len(wav) / SR, 2), "check": note}))
    takes_file.write_text(json.dumps(takes))
    if choices:
        folder = work / "review" / "takes"
        folder.mkdir(parents=True, exist_ok=True)
        for line in {c[0] for c in choices}:
            for old in folder.glob(f"{line:02d}*_take*.wav"):
                old.unlink()
        parts = {}
        for line, _, key, take in choices:
            letter = chr(97 + parts.setdefault(line, []).index(key)) if key in parts.setdefault(line, []) else chr(97 + len(parts[line]))
            if key not in parts[line]:
                parts[line].append(key)
            split = sum(p[0] == line for p in plan) > 1
            shutil.copy2(path_of(key, take), folder / f"{line:02d}{letter if split else ''}_take{take}.wav")
    return results


def report(work, out, infos, total):
    (work / "manifest.json").write_text(json.dumps({"output": str(out), "clips": infos}, indent=2, ensure_ascii=False),
                                        encoding="utf-8")
    print(f"\nDone: {out} ({int(total // 60)}m{total % 60:04.1f}s)\nClips and timings: {work / 'manifest.json'}")
    for i in infos:
        if i["check"]:
            print(f"CHECK line {i['line']}: {i['check']}. Listen, then use --redo {i['line']} if it is wrong.")


def review_names(infos):
    """04 for line 4, or 04a, 04b when the line was split."""
    lines, part, names = [i["line"] for i in infos], {}, []
    for n in lines:
        part[n] = part.get(n, 0) + 1
        names.append(f"{n:02d}" + (chr(96 + part[n]) if lines.count(n) > 1 else ""))
    return names


def require_reviewed(work, infos, how="--clips-only"):
    """Stop unless every clip about to be merged is the one the user had in front of them."""
    bad = []
    for name, i in zip(review_names(infos), infos):
        copy = work / "review" / f"{name}.wav"
        if not copy.is_file() or copy.read_bytes() != (work / i["clip"]).read_bytes():
            bad.append(name)
    if bad:
        die("not the reviewed version: " + ", ".join(bad) + f". Run {how} and have the user approve these again")


def parse_holds(spec, top):
    """"3=2,16=1.5" -> {3: 2.0, 16: 1.5}"""
    holds = {}
    for part in filter(None, (spec or "").split(",")):
        m = re.fullmatch(r"\s*(\d+)=(\d+(?:\.\d+)?)\s*", part)
        if not m or not 1 <= int(m[1]) <= top:
            die(f"cannot read hold '{part}', use LINE=SECONDS with lines 1-{top}, e.g. 3=2,16=1.5")
        holds[int(m[1])] = float(m[2])
    return holds


def write_review(work, infos, partial, say=True):
    """Copy clips to review/04.wav (04a, 04b for a split line), so a person can find and approve each line."""
    folder = work / "review"
    if folder.is_dir() and not partial:
        for old in folder.glob("*.*"):           # review/takes stays: the user may still be choosing
            old.unlink()
    folder.mkdir(exist_ok=True)
    for n in {i["line"] for i in infos}:
        for old in folder.glob(f"{n:02d}*.wav"):
            if re.fullmatch(rf"{n:02d}[a-z]*", old.stem):
                old.unlink()
                old.with_suffix(".txt").unlink(missing_ok=True)
    for name, i in zip(review_names(infos), infos):
        shutil.copy2(work / i["clip"], folder / f"{name}.wav")
        (folder / f"{name}.txt").write_text(i["text"], encoding="utf-8")
    if not say:
        return
    print(f"\nNot merged. Clips to review: {folder}")
    for i in infos:
        print(f"{i['line']:>4}  {i['seconds']:5.1f}s  {i['text'][:70]}" + (f"  CHECK: {i['check']}" if i["check"] else ""))


def check(a, root):
    import check_clips
    from whisper_words import UNHEARD
    if a.words and a.language in UNHEARD:
        die(f"nothing here can hear words in {a.language}; choose the cut by ear or from the silences in the recording")
    if a.words:
        check_clips.print_words(root, a.words, a.language)
    else:
        check_clips.check(root, Path(a.work) / "review", a.language, words=a.language not in UNHEARD)


def units_of(lines, only=(), max_chars=500):
    return [(n, part) for n, line in enumerate(lines, 1) if not only or n in only for part in split_long(line, max_chars)]


def print_plan(units, pause_min, pause_max):
    for n, t in units:
        print(f"{n:>4}  ~{estimate_seconds(t):4.1f}s  {t}")
    speech = sum(estimate_seconds(t) for _, t in units)
    count = len({n for n, _ in units})
    print(f"\n{count} lines, about {speech:.0f}s of speech plus {(count - 1) * (pause_min + pause_max) / 2:.0f}s of pauses")


def merge(root, work, out, results, holds, pause_min, pause_max, seed):
    """Join the clips with pauses. Returns [{line, text, clip, seconds, start, pause_after}] and the length."""
    import numpy as np
    # Pauses come from their own seeded generator, so redoing a line keeps the pacing of all the others.
    rng, pos, pieces, infos = random.Random(seed), 0, [], []
    for i, (wav, info) in enumerate(results):
        gap = 0.0
        if i + 1 < len(results):
            same_line = results[i + 1][1]["line"] == info["line"]
            gap = 0.3 if same_line else holds.get(info["line"], rng.uniform(pause_min, pause_max))
        silence = np.zeros(int(gap * SR), dtype="float32")
        infos.append({**info, "start": round(pos / SR, 3), "pause_after": round(gap, 3)})
        pieces += [wav, silence]
        pos += len(wav) + len(silence)
    write_output(root, np.concatenate(pieces), out)
    report(work, out, infos, pos / SR)
    return infos


def print_starts(infos):
    print("Line starts: " + "  ".join(f"{i['line']}={int(i['start'] // 60)}:{int(i['start'] % 60):02d}"
                                      for k, i in enumerate(infos) if not k or infos[k - 1]["line"] != i["line"]))


def script_of(path):
    if not Path(path).is_file():
        die(f"no such file: {path}")
    return read_lines(Path(path)) or die("the script has no speakable lines")


def speak(a, root, engine):
    """All steps behind one command, for a model that is slow enough to run them one at a time. `engine` is made only when it is needed."""
    if a.merge_only and (a.clips_only or a.only or a.redo):
        die("--merge-only joins the approved clips of the whole script; drop --clips-only, --only and --redo")
    if not 0 <= a.pause_min <= a.pause_max:
        die("need 0 <= --pause-min <= --pause-max")
    out, lines = output_path(a.out), script_of(a.script)
    only, redo = parse_ranges(a.only, len(lines)), parse_ranges(a.redo, len(lines))
    if only and redo - only:
        die("--redo lines " + ", ".join(map(str, sorted(redo - only))) + " are not in --only; add them there or drop --only")
    holds = parse_holds(a.hold, len(lines))
    units = units_of(lines, only, a.max_chars)
    if a.dry_run:
        print_plan(units, a.pause_min, a.pause_max)
        return
    work = Path(a.work) if a.work else out.parent / f"{out.stem}_clips"
    results = render(engine(), units, work, redo, cached_only=a.merge_only)
    if a.clips_only or only:  # a sample never replaces a finished voiceover
        write_review(work, [info for _, info in results], bool(only))
        return
    if a.merge_only:
        require_reviewed(work, [info for _, info in results])
    infos = merge(root, work, out, results, holds, a.pause_min, a.pause_max, a.seed)
    if a.merge_only:
        print_starts(infos)
