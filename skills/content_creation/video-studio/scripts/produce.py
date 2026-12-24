"""Make a faceless video from a finished storyboard: clips to approve one by one, then the whole film.

  produce.py check   --dir DIR [--storyboard SB]        what will be built, what is missing
  produce.py clips   --dir DIR --sample 1-4,26          first clips, to agree on the look
  produce.py clips   --dir DIR [--beats 5-15]           render clips; without --beats, all that are missing or out of date
                                                        (--redraw draws again even if only the sound changed)
  produce.py stills  --dir DIR [--beats 1-4]            one finished picture per beat, for a direction board
  produce.py approve --dir DIR 1-4,7                    record what the USER approved
  produce.py change  --dir DIR 5 "what to change"       record what the user wants changed
  produce.py status  --dir DIR
  produce.py next    --dir DIR                          where the film stands, what runs, and what comes next; first command of a new conversation
  produce.py film    --dir DIR                          the whole film as draft.mp4, joined from the approved clips
  produce.py approve --dir DIR film
  produce.py final   --dir DIR                          the approved draft as final.mp4, and final.srt
  produce.py clean   --dir DIR [--yes]                  lists work files that can be made again; --yes deletes them

DIR is `production` inside the video's folder. The storyboard is expected in `storyboard` beside it.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

import film as page
import sound
from frames import grab, sheet
from repo_env import Job, chrome_path, clean_up, die, ffmpeg_path, ffprobe_path, needs, node_path, npm_folder, repo_root, running

HERE = Path(__file__).resolve().parent


def numbers(text, film):
    """'1-4,7' -> [1, 2, 3, 4, 7]"""
    out = []
    for part in re.split(r"[,\s]+", text.strip()):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            die(f"cannot read beats `{text}`; write them like 1-4,7")
        out += range(int(m[1]), int(m[2] or m[1]) + 1)
    unknown = [n for n in out if n not in film.by_number]
    if unknown:
        die(f"the storyboard has no beat {unknown[0]}; it has {min(film.by_number)}-{max(film.by_number)}")
    return sorted(set(out))


def spans(ns):
    out = []
    for n in sorted(ns):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(f"{a}-{b}" if a != b else str(a) for a, b in out) or "none"


def difference(a, b):
    """The largest visible difference between two runs of small frames, 0-255. The graphics chip smooths edges slightly
    differently from run to run, in single pixels nobody can see; averaged over a small area that stays small."""
    return 255 if a.shape != b.shape else int(np.abs(a.astype(np.int16) - b).max())


SAME = 6  # noise measured up to 4; one comma added to the smallest label measures 10


def sounds_like(old, new):
    """How far two takes of a clip's sound are apart at their worst moment, in dB below the clip's loud parts.
    A small change of the overall level (0.3 dB) is taken out first: it comes from other beats, not from this one."""
    if abs(len(old) - len(new)) > 2400:
        return 0.0
    n = min(len(old), len(new)) // 2400 * 2400
    a, b = old[:n].mean(1), new[:n].mean(1)
    power = float(a @ a)
    if power < 1e-6:
        return -99.0 if float(b @ b) < 1e-6 else 0.0
    gain = float(a @ b) / power
    if abs(20 * np.log10(max(gain, 1e-6))) > 0.3:
        return 0.0
    level = lambda x: np.sqrt((x.reshape(-1, 2400) ** 2).mean(1)) + 1e-9
    return float(20 * np.log10(level(b - gain * a).max() / np.percentile(level(a), 90)))


SAME_SOUND = -24
ON_ONE = 5     # beats on one overview sheet
CLOSE = 6      # average difference between a joined film and its clips, 0-255; only compression lies between them
BATCH = 150    # seconds of film that one `clips` run draws
COLOURS = "setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709"


def runs(beats):
    """Beats that follow each other without a gap, together."""
    out = []
    for b in beats:
        if out and out[-1][-1]["last"] == b["first"]:
            out[-1].append(b)
        else:
            out.append([b])
    return out


def digest(*parts):
    h = hashlib.sha1()
    for p in parts:
        h.update(p if isinstance(p, bytes) else str(p).encode())
    return h.hexdigest()[:16]


class Production:
    def __init__(self, a):
        self.root = repo_root()
        self.folder = Path(a.dir).resolve()
        self.work = self.folder / "_work"
        self.state_file = self.work / "status.json"
        self.state = json.loads(self.state_file.read_text(encoding="utf-8")) if self.state_file.is_file() else {"beats": {}, "sample": [], "film": {}}
        board = getattr(a, "storyboard", None)
        board = Path(board).resolve() if board else Path(self.state["storyboard"]) if self.state.get("storyboard") else self.folder.parent / "storyboard"
        if not board.is_absolute():
            board = (self.folder / board).resolve()
        self.film = page.Film(board, self.folder)
        self.state["storyboard"] = os.path.relpath(board, self.folder)
        self.ffmpeg, self.ffprobe = ffmpeg_path(self.root), ffprobe_path(self.root)
        self.spec = needs()["npm"]
        self.tools = npm_folder(self.root, self.spec)
        for what in (self.ffmpeg, self.ffprobe, node_path(self.root), chrome_path(self.root), self.tools / "node_modules" / "hyperframes"):
            if not what or not Path(what).exists():
                die(f"setup is not complete; run {HERE / 'setup.sh'}")

    def save(self):
        self.work.mkdir(parents=True, exist_ok=True)
        tmp = self.state_file.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, indent=1), encoding="utf-8")
        tmp.replace(self.state_file)

    # ---------- where each beat stands ----------

    def clip(self, n):
        return self.folder / "clips" / f"beat_{n:02d}.mp4"

    def master(self, n):
        """The clip almost without loss and without sound. The film is joined from these, so nothing is drawn twice."""
        return self.work / "masters" / f"beat_{n:02d}.mp4"

    def has_master(self, b):
        s = self.state["beats"].get(str(b["n"]), {})
        return bool(s) and s.get("master") == s["picture"] and self.master(b["n"]).is_file()

    def drawn(self, b):
        """Is the clip there with the picture the storyboard wants now? Then only its sound can be out of date."""
        s = self.state["beats"].get(str(b["n"]))
        return bool(s) and self.clip(b["n"]).is_file() and s["key"] == self.film.picture_key(b)

    def standing(self, b, mix=None):
        """missing, outdated, approved, change or waiting"""
        s = self.state["beats"].get(str(b["n"]))
        if not s or not self.clip(b["n"]).is_file():
            return "missing"
        if s["key"] != self.film.picture_key(b) or (mix and s["sound"] != self.sound_key(b, mix)):
            return "outdated"
        if s.get("note"):
            return "change"
        return "approved" if s.get("approved") == [s["picture"], s["sound"]] else "waiting"

    def sound_key(self, b, mix):
        return digest((mix.clip(b["first"], b["last"]) * 32767).astype(np.int16).tobytes())

    def mix(self):
        return sound.Mix(self.film, self.ffmpeg, self.work)

    def table(self, mix=None):
        out = {}
        for b in self.film.beats:
            out.setdefault(self.standing(b, mix), []).append(b["n"])
        return out

    # ---------- HyperFrames ----------

    def hyperframes(self, *args, log="render.log"):
        """Run the installed HyperFrames: its own settings folder, no usage reports, no other browser or ffmpeg."""
        home = self.tools / "home"
        home.mkdir(exist_ok=True)
        env = {**os.environ, "HOME": str(home), "USERPROFILE": str(home), "HYPERFRAMES_NO_TELEMETRY": "1", "DO_NOT_TRACK": "1", "NO_COLOR": "1",
               "HYPERFRAMES_BROWSER_PATH": str(chrome_path(self.root)), "PRODUCER_HEADLESS_SHELL_PATH": str(chrome_path(self.root)),
               "HYPERFRAMES_FFMPEG_PATH": str(self.ffmpeg), "HYPERFRAMES_FFPROBE_PATH": str(self.ffprobe),
               "PATH": os.pathsep.join([str(self.ffmpeg.parent), str(node_path(self.root).parent), os.environ.get("PATH", "")])}
        entry = self.tools / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs"
        over, mark = threading.Event(), self.film.board / "_work" / "rendering"

        def here():
            """The edit flow's `prepare` waits while this file is fresh: together both are several times slower."""
            while not over.is_set():
                mark.touch()
                over.wait(4)
        sign = threading.Thread(target=here, daemon=True)
        sign.start()
        try:
            r = subprocess.run([str(node_path(self.root)), str(entry), *map(str, args)], env=env, cwd=self.work, capture_output=True, text=True, encoding="utf-8", errors="replace")
        finally:
            over.set()
            sign.join()
        (self.work / log).write_text(r.stdout + "\n" + r.stderr, encoding="utf-8")
        return r

    def draw(self, beats, name="page"):
        """Write the page for these beats; return its folder and what is still missing in it."""
        folder = self.work / name
        gaps = page.write_page(self.film, beats, folder, self.tools)
        return folder, gaps

    def frames(self, folder, first, last, name):
        """Render frames first..last-1 of the film as lossless pictures."""
        out = self.work / name
        shutil.rmtree(out, ignore_errors=True)
        fps = self.film.fps
        r = self.hyperframes("render", folder, "--format", "png-sequence", "--start", f"{first / fps:.6f}", "--end", f"{last / fps:.6f}", "-o", out, "--no-best-effort")
        got = sorted(out.glob("frame_*.png")) if out.is_dir() else []
        if r.returncode or len(got) < last - first:
            tail = "\n".join([s for s in re.split(r"[\r\n]+", r.stdout + r.stderr) if re.search(r"error|fail|✗|not ", s, re.I)][-12:])
            die(f"HyperFrames did not render frames {first}-{last} ({len(got)} came out). Full log: {self.work / 'render.log'}\n{tail}")
        return got[:last - first]

    def write(self, source, wav, out, *how):
        """Write a film from one input, with this sound or with none."""
        out.parent.mkdir(parents=True, exist_ok=True)
        track, tmp = self.work / "track.wav", out.with_name(out.stem + ".part.mp4")
        voice = []
        if wav is not None:
            sound.save(self.ffmpeg, wav, track)
            voice = ["-i", track, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "256k"]
        r = subprocess.run([str(c) for c in (self.ffmpeg, "-v", "error", "-y", *source, *voice, *how, "-movflags", "+faststart", tmp)], capture_output=True, text=True)
        track.unlink(missing_ok=True)
        if r.returncode:
            die(f"ffmpeg could not write {out.name}: {r.stderr[-400:]}")
        tmp.replace(out)

    def pictures_in(self, pictures):
        m = re.search(r"(\d+)\.png$", pictures[0].name)
        return ["-framerate", f"{self.film.fps:g}", "-start_number", int(m[1]), "-i", pictures[0].parent / f"frame_%0{len(m[1])}d.png"]

    def encode(self, pictures, wav, n):
        """A clip for the user, and its master."""
        look = ["-frames:v", len(pictures), "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{COLOURS}", "-c:v", "libx264"]
        self.write(self.pictures_in(pictures), wav, self.clip(n), *look, "-preset", "fast", "-crf", "18")
        self.keep(pictures, n)

    def keep(self, pictures, n):
        look = ["-frames:v", len(pictures), "-vf", f"scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,{COLOURS}", "-c:v", "libx264"]
        self.write(self.pictures_in(pictures), None, self.master(n), *look, "-preset", "veryfast", "-crf", "6", "-bf", "0", "-g", round(self.film.fps), "-an")

    def join(self, beats, wav, out):
        """The film from the masters, in the quality of the final file."""
        listing = self.work / "masters" / "film.txt"
        listing.write_text("".join(f"file '{self.master(b['n']).name}'\n" for b in beats), encoding="utf-8")
        fps = f"{self.film.fps:g}"
        self.write(["-f", "concat", "-i", listing], wav, out, "-frames:v", self.film.total, "-vf", f"setpts=N/({fps})/TB,format=yuv420p,{COLOURS}", "-r", fps,
                   "-c:v", "libx264", "-preset", "slow", "-crf", "15")
        listing.unlink()

    def unlike(self, path):
        """Beats of a joined film that are not the approved ones: a wrong order, a missing or a shifted picture."""
        w, h = 192, round(192 * self.film.size[1] / self.film.size[0])
        p = subprocess.Popen([str(self.ffmpeg), "-v", "error", "-i", str(path), "-an", "-vf", f"scale={w}:{h}:flags=area:in_color_matrix=bt709:in_range=tv", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        bad = []
        for b in self.film.beats:
            want = np.load(self.work / "look" / f"beat_{b['n']:02d}.npz")["f"]
            raw = p.stdout.read(len(want) * w * h * 3)
            got = np.frombuffer(raw[:len(raw) // (w * h * 3) * (w * h * 3)], np.uint8).reshape(-1, h, w, 3)
            if len(got) != len(want) or len(want) != b["last"] - b["first"]:
                bad.append(f"beat {b['n']} ({len(got)} pictures instead of {b['last'] - b['first']})")
            elif (worst := float(np.abs(got.astype(np.int16) - want).mean((1, 2, 3)).max())) > CLOSE:
                bad.append(f"beat {b['n']} (differs by {worst:.0f} of 255)")
        more = p.stdout.read(1)
        p.stdout.close()
        p.wait()
        return bad + (["there are pictures after the last beat"] if more else [])

    def small(self, pictures, width=192):
        """Small copies of the frames, to compare them and to find empty ones."""
        m = re.search(r"(\d+)\.png$", pictures[0].name)
        w, h = width, round(width * self.film.size[1] / self.film.size[0])
        raw = subprocess.run([str(self.ffmpeg), "-v", "error", "-start_number", m[1], "-i", str(pictures[0].parent / f"frame_%0{len(m[1])}d.png"),
                              "-frames:v", str(len(pictures)), "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        return np.frombuffer(raw, np.uint8).reshape(-1, h, w, 3)


# ---------- commands ----------

def check(p, a):
    f = p.film
    folder, gaps = p.draw(f.beats, "looked_at")       # its own folder: a render may be reading the other one
    shutil.rmtree(folder)
    if a.gaps:                                        # for the edit flow's `check`
        print("\n".join(f"{n}\t{what}" for n, what in gaps))
        return
    p.save()
    print(f"{f.title}\n{len(f.beats)} beats, {f.total / f.fps:.1f}s, {f.size[0]}x{f.size[1]} at {f.fps:g} fps" + (" (sample storyboard)" if f.sample else "") + ("" if f.voice else ", without a voice"))
    kinds = {}
    for b in f.beats:
        for l in b["layers"]:
            kinds[l["kind"]] = kinds.get(l["kind"], 0) + 1
    print("Layers: " + ", ".join(f"{v} {k}" for k, v in sorted(kinds.items(), key=lambda x: -x[1])))
    for n, what in gaps:
        print(f"FIX   Beat {n}: {what}")
    mix = p.mix()
    mix.music()
    for name in sorted(mix.absent):
        print(f"NOTE  {name} is not in {f.assets}; the film is made without it until it is there")
    busy = sorted(f.beats, key=lambda b: -(len([e for e in b["events"] if e["move"]]) + len(b["layers"]) / 2))
    print("Busiest beats, good for the sample: " + ", ".join(f"{b['n']} ({b['title']})" for b in busy[:3]))
    print(f"\n{len(gaps)} to fix" if gaps else "\nReady to render.")
    sys.exit(bool(gaps))


def inspect(p, folder, beats, stills=None):
    """Measure the page in Chrome at each beat's settled moments: script errors, missing files, words that do not fit or collide.
    stills: {beat number: file} for pictures to take on the way."""
    fps, jobs = p.film.fps, []
    for b in beats:
        ends = [e["frame"] / fps + (e["move"]["sec"] if e["move"] else 0) + 0.05 for e in b["events"]]
        times = [b["first"] / fps + b["enterSec"] + 0.05, *ends, b["last"] / fps - 0.05]
        times = sorted({round(t, 3) for t in times if b["first"] / fps <= t < b["last"] / fps})
        moving = lambda t: [e["layer"] for e in b["events"] if e["move"] and e["frame"] / fps - 0.01 <= t  # on its way, or leaving on purpose
                            and (e["move"]["group"] == "exit" or t < e["frame"] / fps + e["move"]["sec"])]
        jobs.append({"beat": b["n"], "times": [[t, moving(t)] for t in times], "still": [b["still"] / fps, str(stills[b["n"]])] if b["n"] in (stills or {}) else None})
    lib = p.tools / "node_modules" / "puppeteer-core"
    entry = lib / json.loads((lib / "package.json").read_text(encoding="utf-8"))["exports"]["."]["import"]
    r = subprocess.run([str(node_path(p.root)), str(HERE / "probe.mjs"), str(folder / "index.html"), str(chrome_path(p.root)), str(entry), *map(str, p.film.size)],
                       input=json.dumps(jobs), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    if r.returncode:
        die("the page could not be opened in Chrome: " + r.stderr[-600:])
    return json.loads(r.stdout)


def clips(p, a):
    f, mix = p.film, p.mix()
    if a.sample:
        chosen = numbers(a.sample, f)
        p.state["sample"] = chosen
        with_music(p, mix, [f.by_number[n] for n in chosen])
    else:
        chosen = numbers(a.beats, f) if a.beats else [b["n"] for b in f.beats if p.standing(b, mix) in ("missing", "outdated", "change")]
        sample = p.state["sample"]
        if not sample:
            die("start with a sample of 3-5 beats: clips --sample 1-3,26")
        waiting = [n for n in sample if p.standing(f.by_number[n], mix) != "approved"]
        if waiting and set(chosen) - set(sample):
            die(f"the user has not approved the sample yet (beats {spans(waiting)}). Render only sample beats until then.")
    if not chosen:
        print("Every clip is up to date.")
        return review(p)
    ready = [n for n in chosen if not a.redraw and p.standing(f.by_number[n], mix) in ("approved", "waiting")]
    if ready:
        print(f"Beats {spans(ready)} are up to date; nothing was done to them.")
        chosen = [n for n in chosen if n not in ready]
        if not chosen:
            return review(p)
    heard_only = [n for n in chosen if not a.redraw and p.drawn(f.by_number[n])]
    chosen = [n for n in chosen if n not in heard_only]
    if not a.sample and not a.beats:
        sec, some = 0, []
        for n in chosen:
            sec += (f.by_number[n]["last"] - f.by_number[n]["first"]) / f.fps
            if some and sec > BATCH:
                print(f"{len(chosen)} beats to draw; doing the first {len(some)} now. Run the same command again for the rest.")
                break
            some.append(n)
        chosen = some
    kept, notes = [], []
    if heard_only:
        for n in heard_only:
            if revoice(p, f.by_number[n], mix):
                kept.append(n)
        p.save()
        print(f"Beats {spans(heard_only)}: the picture is as before, only the sound was made again.")
    if not chosen:
        if kept:
            print(f"Beats {spans(kept)} sound as approved, so they stay approved.")
        return review(p)
    beats = [f.by_number[n] for n in chosen]
    folder, gaps = p.draw(beats)
    gaps = [g for g in gaps if g[0] in chosen]
    if gaps:
        print("\n".join(f"FIX   Beat {n}: {what}" for n, what in gaps))
        sys.exit(1)
    found = inspect(p, folder, beats)
    for x in sorted(found, key=lambda x: x["level"] != "FIX"):
        spot = f"Beat {x['beat']}, {x['name']}, at +{x['t'] - f.by_number[x['beat']]['first'] / f.fps:.1f}s: " if x["beat"] else ""
        print(f"{x['level']:5} {spot}{x['text']}")
    if any(x["level"] == "FIX" for x in found):
        print("Nothing was rendered.")
        sys.exit(1)
    pieces, count = runs(beats), sum(b["last"] - b["first"] for b in beats)
    with Job(p.work, f"drawing the clips of beats {spans(chosen)}", count, count * p.state.get("pace", 0.1)) as job:
        for g in pieces:
            notes += one_run(p, g, folder, mix, kept)
            job.at(job.data["done"] + g[-1]["last"] - g[0]["first"])
    shutil.rmtree(p.work / "frames", ignore_errors=True)
    if kept:
        print(f"Beats {spans(kept)} came out exactly as approved, so they stay approved.")
    for n in notes:
        print(f"CHECK {n}")
    for name in sorted(mix.absent):
        print(f"NOTE  {name} is missing, so it is silent")
    review(p)
    if len(chosen) < 4:
        print(f"Look at the sheets of beats {spans(chosen)} in {p.work / 'sheets'}, all in one step: left to right through each beat.")
        return
    sheets, alone = overview(p, chosen, notes)
    print(f"Look at {', '.join(s['file'].name for s in sheets)} in {p.work / 'sheets'}, all in one step (about {sum(s['tokens'] for s in sheets):,} tokens): up to 5 moments of each beat, left to right.")
    if alone:
        print(f"Then at beat_NN.jpg of beats {spans(alone)}: many moves, a CHECK or a change the user asked for. Open another beat's only if something in the overview looks wrong.")


def one_run(p, g, folder, mix, kept):
    """Draw beats that follow each other, and write their clips. Returns what to look at; adds to kept what stays approved."""
    f, notes, t = p.film, [], time.time()
    pictures = p.frames(folder, g[0]["first"], g[-1]["last"], "frames")
    for b in g:
        mine = pictures[b["first"] - g[0]["first"]:b["last"] - g[0]["first"]]
        tiny, seen = p.small(mine), p.work / "look" / f"beat_{b['n']:02d}.npz"
        old = p.state["beats"].get(str(b["n"]), {})
        heard = mix.heard(b["first"], b["last"])
        same_sound = bool(old) and p.clip(b["n"]).is_file() and sounds_like(sound.load(p.ffmpeg, p.clip(b["n"])), heard) <= SAME_SOUND
        p.encode(mine, heard, b["n"])
        as_before = old and seen.is_file() and difference(np.load(seen)["f"], tiny) <= SAME
        if not as_before:
            seen.parent.mkdir(exist_ok=True)
            np.savez_compressed(seen, f=tiny)
        new = {"key": f.picture_key(b), "picture": old["picture"] if as_before else digest(tiny.tobytes(), time.time()),
               "sound": p.sound_key(b, mix), "approved": old.get("approved"), "note": ""}
        new["master"] = new["picture"]
        if new["approved"] and new["approved"] == [old["picture"], old["sound"]] and as_before and same_sound:
            new["approved"] = [new["picture"], new["sound"]]
        if new["approved"] == [new["picture"], new["sound"]]:
            kept.append(b["n"])
        else:
            new["approved"] = None
        if old.get("note"):
            new["did"] = old["note"]
        p.state["beats"][str(b["n"])] = new
        notes += look(p, b, mine, tiny)
    print(f"Rendered beats {spans(b['n'] for b in g)}: {len(pictures) / f.fps:.1f}s of film in {time.time() - t:.0f}s", flush=True)
    p.state["pace"] = (time.time() - t) / len(pictures)
    p.save()
    return notes


def with_music(p, mix, beats, most=20):
    """The sample's sound with the music under it, so that its level is settled before the whole film is joined. The clips stay without music."""
    if not p.film.voice or p.film.music.lower() == "none":
        return
    wav, there = mix.whole()
    if not there:
        print(f"NOTE  {p.film.music} is not in {p.film.assets} yet, so its level under the voice cannot be judged with the sample")
        return
    g = max(runs(beats), key=lambda g: g[-1]["last"] - g[0]["first"])
    a, b = (round(n / p.film.fps * sound.RATE) for n in (g[0]["first"], g[-1]["last"]))
    out = p.folder / "sample_with_music.m4a"
    sound.save(p.ffmpeg, wav[a:min(b, a + most * sound.RATE)], out)
    print(f"Give the user {out} together with the sample clips: the music at {mix.percent():.1f}% of its file's own level. Ask whether the music is right; `music-level` in the storyboard's settings changes it.")


def revoice(p, b, mix):
    """New sound under the clip as it is; no picture is drawn or compressed again. True if it stays approved."""
    s, clip, heard = p.state["beats"][str(b["n"])], p.clip(b["n"]), mix.heard(b["first"], b["last"])
    same = sounds_like(sound.load(p.ffmpeg, clip), heard) <= SAME_SOUND
    now = p.sound_key(b, mix)
    if s.get("note") and now == s["sound"]:
        print(f"CHECK Beat {b['n']}: neither its picture nor its sound changed in the storyboard, although a change was asked for: {s['note']}")
        return False
    p.write(["-i", clip], heard, clip, "-c:v", "copy")
    if s.get("approved") == [s["picture"], s["sound"]] and same:
        s["approved"] = [s["picture"], now]
    else:
        s["approved"] = None
    if s.get("note"):
        s["did"] = s["note"]
    s["sound"], s["note"] = now, ""
    return bool(s["approved"])


def stills(p, a):
    """The poster moment of each beat as it will look in the film, before any clip is rendered."""
    f = p.film
    f.stand_in = True
    chosen = [f.by_number[n] for n in (numbers(a.beats, f) if a.beats else [b["n"] for b in f.beats])]
    out = p.work / "stills"
    out.mkdir(parents=True, exist_ok=True)
    known = json.loads((out / "keys.json").read_text(encoding="utf-8")) if (out / "keys.json").is_file() else {}

    def key(b):
        shown = [[k, p.film.prepared(b, k), s.stat().st_mtime if s.is_file() else 0] for k, s in f.stand_ins(b).items()]
        return digest(f.picture_key(b), b["still"] - b["first"], json.dumps(shown))
    keys = {b["n"]: key(b) for b in chosen}
    old = [b["n"] for b in chosen if known.get(str(b["n"])) == keys[b["n"]] and (out / f"beat_{b['n']:02d}.png").is_file()]
    if old:
        print(f"Stills of beats {spans(old)} are up to date.")
    chosen = [b for b in chosen if b["n"] not in old]
    if not chosen:
        return
    folder, gaps = p.draw(chosen)
    page_text = (folder / "index.html").read_text(encoding="utf-8")
    quick = {b["n"]: out / f"beat_{b['n']:02d}.png" for b in chosen if f'<video id="b{b["n"]}-' not in page_text}       # only films need the slow renderer
    for x in [f"FIX   Beat {n}: {what}" for n, what in gaps] + [f"{x['level']:5} Beat {x['beat']}: {x.get('name', '')} {x['text']}" for x in inspect(p, folder, chosen, quick)]:
        print(x)

    def one(b):
        at, name = b["still"], f"one_{b['n']}"
        shutil.copy2(p.frames(folder, at, at + 1, name)[0], out / f"beat_{b['n']:02d}.png")
        shutil.rmtree(p.work / name, ignore_errors=True)

    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, [b for b in chosen if b["n"] not in quick]))
    gone = {n for n, _ in gaps}          # a still with something missing is made again next time
    known.update({str(b["n"]): "" if b["n"] in gone else keys[b["n"]] for b in chosen})
    (out / "keys.json").write_text(json.dumps(known), encoding="utf-8")
    print(f"Stills of beats {spans(b['n'] for b in chosen)}: {out}")
    if gone & {b["n"] for b in chosen}:
        sys.exit(1)


def halfway(b, fps):
    """The middle of each move, as a frame of the beat: where a collision shows."""
    return {e["frame"] - b["first"] + round((e["move"]["sec"] if e["move"] else 0) * fps * 0.5) for e in b["events"] if e["move"]}


def thinned(moments, most):
    """Evenly fewer; the first and the last always stay."""
    return [moments[round(k * (len(moments) - 1) / (most - 1))] for k in range(most)]


def overview(p, chosen, notes, each=5, on_one=ON_ONE):
    """Several beats on one sheet, from their clips. Returns the sheets and the beats that are worth their own sheet."""
    fps, shots = p.film.fps, []
    beats = [p.film.by_number[n] for n in chosen]
    for b in beats:
        n = b["last"] - b["first"]
        after = {e["frame"] - b["first"] + round(e["move"]["sec"] * fps) + 3 for e in b["events"] if e["move"]}       # what has arrived
        points = sorted({min(n - 1, x) for x in ({3, n - 1} | (after or {n // 2}))})
        points = thinned(points, each) if len(points) > each else points
        while len(points) < min(each, n):               # fill the widest gap, so that every beat has a row of its own
            k = max(range(len(points) - 1), key=lambda k: points[k + 1] - points[k])
            points.insert(k + 1, (points[k] + points[k + 1] + 1) // 2)
        shots += [(b, i / fps, k == 0) for k, i in enumerate(points)]
    with ThreadPoolExecutor(6) as pool:
        got = list(pool.map(lambda s: grab(p.ffmpeg, p.clip(s[0]["n"]), s[1] - 0.5 / fps, width=480), shots))
    (p.work / "sheets").mkdir(exist_ok=True)
    for old in (p.work / "sheets").glob("overview_*.jpg"):
        old.unlink()
    out = []
    for i in range(0, len(beats), on_one):
        part = {b["n"] for b in beats[i:i + on_one]}
        cells = [((b["first"] / fps + t), im, f"BEAT {b['n']}  +{t:.1f}s" if first else f"+{t:.1f}s") for (b, t, first), im in zip(shots, got) if im and b["n"] in part]
        s = sheet([(t, im) for t, im, _ in cells], p.work / "sheets" / f"overview_{len(out) + 1}.jpg", labels=[x for _, _, x in cells])
        out.append(s)
    busy = {b["n"] for b in beats if sum(bool(e["move"]) for e in b["events"]) > 9}
    asked = {n for n in chosen if p.state["beats"][str(n)].get("did")}
    return out, sorted(busy | asked | {int(m[1]) for x in notes if (m := re.match(r"Beat (\d+)", x))})


def look(p, b, pictures, tiny):
    """Save a strip of the beat's key moments for the agent to look at, and report frames that show nothing."""
    fps, notes = p.film.fps, []
    empty = (tiny.reshape(len(tiny), -1, 3).max(1) - tiny.reshape(len(tiny), -1, 3).min(1)).max(1) < 12
    run = 0
    for i, e in enumerate([*empty, False]):
        if e:
            run += 1
        else:
            if run > 0.4 * fps:
                notes.append(f"Beat {b['n']}: nothing is on screen for {run / fps:.1f}s from +{(i - run) / fps:.1f}s")
            run = 0
    n = len(pictures)
    moments = sorted({min(n - 1, x) for x in [3, *[round(n * k / 5) for k in range(1, 5)], n - 1]} | {min(n - 1, x) for x in halfway(b, fps)})
    if len(moments) > 12:
        moments = thinned(moments, 12)
    sheets = p.work / "sheets"
    sheets.mkdir(exist_ok=True)
    pick = p.work / "pick"
    shutil.rmtree(pick, ignore_errors=True)
    pick.mkdir()
    for k, i in enumerate(moments):
        shutil.copy2(pictures[i], pick / f"{k:03d}.png")
    cols = min(len(moments), 6 if p.film.size[1] > p.film.size[0] else 3 if len(moments) < 7 else 4)
    wide = (1540 // cols - 6) // 2 * 2                # the largest side a model sees unshrunk
    subprocess.run([str(p.ffmpeg), "-v", "error", "-y", "-i", str(pick / "%03d.png"), "-vf",
                    f"scale={wide}:-2,tile={cols}x{-(-len(moments) // cols)}:padding=6:color=0x888888", "-frames:v", "1", "-update", "1", str(sheets / f"beat_{b['n']:02d}.jpg")], check=True)
    shutil.rmtree(pick)
    return notes


def review(p):
    f = p.film
    rows = []
    for b in f.beats:
        s, st = p.state["beats"].get(str(b["n"]), {}), p.standing(b)
        rows.append({"n": b["n"], "title": b["title"], "start": b["first"] / f.fps, "sec": (b["last"] - b["first"]) / f.fps, "state": st,
                     "poster": b["poster"], "scene": b["scene"], "done": b["done"], "did": s.get("did", ""), "note": s.get("note", ""),
                     "say": " ".join(w for w, _ in b["words"]), "v": s.get("picture", "") + s.get("sound", "")})
    data = {"title": f.title, "shape": f.size, "board": os.path.relpath(f.board / "storyboard.html", p.folder).replace(os.sep, "/"), "beats": rows,
            "sample": p.state["sample"], "mute": not f.voice, "draft": digest((p.folder / "draft.mp4").stat().st_mtime) if (p.folder / "draft.mp4").is_file() else ""}
    text = (HERE / "clips_review.html").read_text(encoding="utf-8").replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (p.folder / "review.html").write_text(text, encoding="utf-8")
    p.save()
    print(f"\nReview page: {p.folder / 'review.html'}")
    status(p, quick=True)


def status(p, a=None, quick=False):
    t = p.table(None if quick else p.mix())
    names = {"approved": "Approved", "waiting": "Waiting for the user", "change": "Change asked for", "outdated": "Out of date, render again", "missing": "Not rendered yet"}
    for k, name in names.items():
        if t.get(k):
            print(f"{name}: {spans(t[k])}")
            if k == "change":
                for n in t[k]:
                    print(f"  {n}: {p.state['beats'][str(n)]['note']}")


def next_step(p, a):
    """Where the film stands, in a few lines, for somebody who knows nothing about it."""
    f, mix = p.film, p.mix()
    t = p.table(mix)
    left, sample = sum((t.get(k, []) for k in ("missing", "outdated", "change")), []), [n for n in p.state["sample"] if n in f.by_number]
    print(f"{f.title}: {len(f.beats)} beats, {f.total / f.fps:.0f}s, {f.size[0]}x{f.size[1]}" + (", without a voice" if not f.voice else "") + (" (the storyboard is only a sample)" if f.sample else ""))
    status(p)
    job, wait, d = running(p.work), t.get("waiting", []), p.state["film"]
    if job:
        print(job[1])
    draft = (p.folder / "draft.mp4").is_file() and d.get("draft")
    fresh = not left and not wait and draft and d["draft"] == film_key(p, mix)
    unsettled = [n for n in sample if n not in t.get("approved", [])]
    if job and job[0]:
        todo = "wait for the job above"
    elif (p.folder / "final.mp4").is_file() and d.get("approved") and not wait and not t.get("change") and not t.get("missing") and len(left) == len(f.beats):
        todo = "nothing, final.mp4 is there. The clips are out of date, for example after an update of this skill; that matters only when the film is changed"
    elif not sample:
        todo = "step 2 and 3: `check`, then the sample, for example `clips --sample 1-3,N`"
    elif unsettled:
        ready = not set(unsettled) & set(left)
        todo = "step 3: the user has to watch the sample on review.html; then `approve` or `change`" if ready else f"step 3: `clips --sample {spans(sample).replace(' ', '')}`, look, then show the user"
    elif left:
        todo = "step 5: make the changes above in the storyboard, then `clips`" if t.get("change") else "step 4: `clips`, in the background"
    elif wait:
        todo = "step 4: the user has to watch the clips on review.html; then `approve` or `change`"
    elif f.sample:
        todo = "the rest of the storyboard, with the storyboard flow"
    elif not fresh:
        todo = "step 7: `film`"
    elif d.get("approved") != d["draft"]:
        todo = "step 7: the user has to watch draft.mp4 from start to end; then `approve film`"
    elif not (p.folder / "final.mp4").is_file() or digest((p.folder / "final.mp4").read_bytes()) != d.get("file"):
        todo = "step 8: `final`"
    else:
        todo = "nothing, final.mp4 is the approved film"
    print(f"NEXT  {todo}")


def approve(p, a):
    if a.what == ["film"]:
        d = p.state["film"]
        if not d.get("draft") or not (p.folder / "draft.mp4").is_file():
            die("there is no draft to approve; run `film` first")
        if d["draft"] != film_key(p, p.mix()):
            die("the film changed after this draft; run `film` again and show the user the new one")
        d["approved"] = d["draft"]
        p.save()
        print("Draft approved. Next: final")
        return
    mix = p.mix()
    for n in numbers(",".join(a.what), p.film):
        s = p.state["beats"].get(str(n))
        st = p.standing(p.film.by_number[n], mix)
        if st in ("missing", "outdated"):
            die(f"beat {n} is {st}, so the user has not seen it as it is now; render it first")
        s["approved"], s["note"] = [s["picture"], s["sound"]], ""
    p.save()
    review(p)
    left = [b["n"] for b in p.film.beats if p.standing(b, mix) != "approved"]
    if not left:
        print("Every beat is approved. Next: film")
    elif len(left) > 3 and set(numbers(",".join(a.what), p.film)) & set(p.state["sample"]) and not set(left) & set(p.state["sample"]):
        print(f"""The sample is approved. A good moment for a new conversation: everything needed is in files, and a long conversation is read again at every step.
Tell the user they can start one with: Continue the video in {p.folder.parent} with the video-studio skill, flow render. The sample is approved; run `status`, then go on at step 4.""")


def change(p, a):
    for n in numbers(a.beat, p.film):
        s = p.state["beats"].get(str(n)) or die(f"beat {n} has not been rendered yet")
        s["note"], s["approved"] = a.note, None
    p.save()
    review(p)


def film_key(p, mix):
    wav, _ = mix.whole()
    return digest(*[p.state["beats"][str(b["n"])]["picture"] for b in p.film.beats], (wav * 32767).astype(np.int16).tobytes())


def whole(p, out):
    """Join the film from the masters of the approved clips. Only a beat whose master is missing is drawn again, and compared with its clip."""
    f, mix = p.film, p.mix()
    left = [b["n"] for b in f.beats if p.standing(b, mix) != "approved"]
    if left:
        die(f"the user has not approved beats {spans(left)} as they are now; the film is made only from approved beats")
    if f.sample:
        die("this storyboard is only a sample; finish it, take `stage: sample` out and run `build`")
    need = [b for b in f.beats if not p.has_master(b)]
    if need:
        folder, gaps = p.draw(need)
        gaps = [g for g in gaps if g[0] in {b["n"] for b in need}]
        if gaps:
            die("; ".join(f"beat {n}: {what}" for n, what in gaps))
        t = time.time()
        for g in runs(need):
            pictures = p.frames(folder, g[0]["first"], g[-1]["last"], "frames")
            for b in g:
                mine = pictures[b["first"] - g[0]["first"]:b["last"] - g[0]["first"]]
                d = difference(np.load(p.work / "look" / f"beat_{b['n']:02d}.npz")["f"], p.small(mine))
                if d > SAME:
                    die(f"beat {b['n']} does not look like its approved clip ({d} of 255). The frames are in {p.work / 'frames'}")
                p.keep(mine, b["n"])
                p.state["beats"][str(b["n"])]["master"] = p.state["beats"][str(b["n"])]["picture"]
            p.save()
        shutil.rmtree(p.work / "frames", ignore_errors=True)
        print(f"Drew beats {spans(b['n'] for b in need)} again, whose masters were missing, in {time.time() - t:.0f}s", flush=True)
    wav, music = mix.whole()
    with Job(p.work, "joining the film", expect=f.total * 0.012):
        p.join(f.beats, wav, out)
        bad = p.unlike(out)
    if bad:
        die(f"{out.name} is not made of the approved clips: {', '.join(bad)}. Render these beats again with `clips --beats N --redraw`")
    print(f"Joined {len(f.beats)} approved clips, {f.total} pictures, all in place.")
    return mix, music


def film(p, a):
    draft, d = p.folder / "draft.mp4", p.state["film"]
    shown = digest(*[p.state["beats"].get(str(b["n"]), {}).get("picture", "") for b in p.film.beats])
    ready = all(p.standing(b) == "approved" for b in p.film.beats) and not p.film.sample
    if ready and d.get("shown") == shown and draft.is_file() and digest(draft.read_bytes()) == d["file"]:
        mix = p.mix()
        left = [b["n"] for b in p.film.beats if p.standing(b, mix) != "approved"]
        if left:
            die(f"the user has not approved beats {spans(left)} as they are now; the film is made only from approved beats")
        wav, music = mix.whole()
        if d["draft"] == film_key(p, mix):
            print("The draft is up to date.")
        else:
            p.write(["-i", draft], wav, draft, "-c:v", "copy")
            print("The pictures of the draft are as before, so only its sound was written again.")
    else:
        mix, music = whole(p, draft)
    now = film_key(p, mix)
    p.state["film"] = {"draft": now, "music": music, "file": digest(draft.read_bytes()), "shown": shown, **({"approved": now} if d.get("approved") == now else {})}
    p.save()
    review(p)
    print(f"Draft: {p.folder / 'draft.mp4'}" + ("" if music or p.film.music == "none" else f"\nNOTE  there is no music: {p.film.music} is not in {p.film.assets}"))


def final(p, a):
    d = p.state["film"]
    if not d.get("approved") or d["approved"] != film_key(p, p.mix()):
        die("the user has not approved the draft of the film as it is now; run `film`, show it and ask")
    out = p.folder / "final.mp4"
    draft = p.folder / "draft.mp4"
    if d.get("file") and draft.is_file() and digest(draft.read_bytes()) == d["file"]:
        shutil.copy2(draft, out)          # the approved draft already has the final quality
    else:
        whole(p, out)
    if p.film.voice:
        (p.folder / "final.srt").write_text(sound.subtitles(p.film), encoding="utf-8")
    probe = json.loads(subprocess.run([str(p.ffprobe), "-v", "error", "-show_entries", "stream=codec_type,width,height,duration,nb_frames", "-of", "json", str(out)],
                                      capture_output=True, text=True).stdout)["streams"]
    v, s = (next(x for x in probe if x["codec_type"] == k) for k in ("video", "audio"))
    lufs, peak = sound.loudness(p.ffmpeg, out)
    want = p.film.total / p.film.fps
    ok = [v["width"], v["height"]] == p.film.size and int(v["nb_frames"]) == p.film.total and abs(float(s["duration"]) - want) < 0.1
    print(f"{out}\n{v['width']}x{v['height']}, {float(v['duration']):.2f}s, {out.stat().st_size / 1e6:.1f} MB, {lufs:.1f} LUFS, peak {peak:.1f} dB")
    print("Subtitles: final.srt" if p.film.voice else "No voice, so no subtitles.")
    if not ok or peak > -0.5:
        die(f"the file is not as planned: expected {p.film.size}, {want:.2f}s, peak under -0.5 dB")


def clean(p, a):
    """The masters stay: with them a change of music or of one beat does not draw the others again."""
    sign = p.film.board / "_work" / "rendering"
    if sign.is_file() and time.time() - sign.stat().st_mtime < 12:
        die("clips are being rendered; wait until that is done")
    again = "made again with the next clip"
    clean_up([(p.work / "page", again), (p.work / "frames", again), (p.work / "pick", again), *[(f, again) for f in sorted(p.work.glob("one_*"))],
              (p.work / "stills", "the board's stills, made again by `stills`"), (p.work / "sheets", again)], a.yes)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cmds = {"check": check, "clips": clips, "stills": stills, "approve": approve, "change": change, "status": status, "next": next_step, "film": film, "final": final, "clean": clean}
    for c in cmds:
        q = sub.add_parser(c)
        q.add_argument("--dir", required=True)
        if c == "check":
            q.add_argument("--storyboard")
            q.add_argument("--gaps", action="store_true", help=argparse.SUPPRESS)
        if c == "clips":
            q.add_argument("--sample")
            q.add_argument("--redraw", action="store_true")
        if c in ("clips", "stills"):
            q.add_argument("--beats")
        if c == "clean":
            q.add_argument("--yes", action="store_true")
        if c == "approve":
            q.add_argument("what", nargs="+")
        if c == "change":
            q.add_argument("beat")
            q.add_argument("note")
    a = ap.parse_args()
    cmds[a.cmd](Production(a), a)


if __name__ == "__main__":
    main()
