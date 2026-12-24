"""Find the moments of a long video that work as Shorts, Reels or TikToks, and prepare each approved one for the storyboard and render flows.

  shorts.py start   --video talk.mp4 [--dir FOLDER] [--language English]   listens, finds shots and faces; writes transcript.md and overview.jpg
  shorts.py next    --dir SHORTS                      where things stand and what comes next; first command of a new conversation
  shorts.py look    --dir SHORTS 310-420 900-1010     what is seen during these words, as one picture, with faces and shots
  shorts.py ideas   --dir SHORTS                      ideas.md -> a rough vertical cut of every idea and ideas.html, one tab each
  shorts.py approve --dir SHORTS ideas 1,3            only what the user said yes to
  shorts.py change  --dir SHORTS 2 "their words"      keeps a wish of the user until the idea is changed
  shorts.py drop    --dir SHORTS 4,5                  the user does not want these
  shorts.py make    --dir SHORTS [1,3]                approved ideas -> a folder each: vertical footage, voice, word times and a storyboard.md to finish
  shorts.py board   --dir SHORTS [1,3]                builds the storyboards, one finished picture per beat, storyboards.html, one tab each
  shorts.py approve --dir SHORTS storyboards 1,3
  shorts.py finish  --dir SHORTS                      collects the finished films and their post texts in finished/
  shorts.py clean   --dir SHORTS [--yes]              lists work files that can be made again

SHORTS is the folder `start` made, `shorts/` beside the video. The video itself is only ever read.
"""
import argparse
import difflib
import hashlib
import html
import json
import os
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np

import cuts
import faces
import footage
import reframe
from align import key, pieces
from frames import VIDEO, changes, find_cuts, grab_all, probe, sheet, small_frames
from repo_env import LOOKS, Job, clean_up, die, ffmpeg_path, keep_out_of_git, neighbour, repo_root, running
from rhythm import clock

HERE = Path(__file__).resolve().parent
SIZE = (1080, 1920)
SCORES = ("hook", "emotion", "payoff", "share", "fit")
TURNS = set("not no never none nothing dont doesnt didnt cant cannot wont isnt arent wasnt if unless but except only sometimes maybe probably joking kidding".split())     # left out, they can turn a statement round
FILLERS = set("so and now but well okay ok like look see right alright um uh".split())
SOUNDS = [("sfx_tap.mp3", "Short soft tap for something small that lands"), ("sfx_thud_soft.mp3", "Soft thud for the strongest word"), ("sfx_slide_away.mp3", "Quiet swish for something that slides")]
EXTRA = ("alternatives", "look", "key-words", "context", "risk", "post", "caption", "pause", "fix")
FIELDS = {"headline": "the words on screen in the first seconds, under 10", "type": "opinion, story, confession, surprise, tip, humor, tension ...", "payoff": "the line that pays off, word for word",
          "score": "hook 2, emotion 1, payoff 2, share 2, fit 1", "send": "who sends it to whom, and why", "why": "why a stranger stops for it"}


def digest(*data):
    return hashlib.sha1(json.dumps(data, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:12]


def write_new(path, text):
    """Writes only what is new, so that file times say when something really changed."""
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


class Shorts:
    def __init__(self, folder):
        self.root = repo_root()
        self.ff = ffmpeg_path(self.root)
        if not self.ff.is_file():
            die("setup is not complete; run scripts/setup.sh --for shorts")
        self.dir = Path(folder).resolve()
        self.work = self.dir / "_work"
        self._finder = None

    def load(self, name, need=None):
        f = self.work / name
        if not f.is_file():
            if need:
                die(f"run `{need}` first; {f} is missing")
            return {}
        return json.loads(f.read_text(encoding="utf-8"))

    def save(self, name, data):
        self.work.mkdir(parents=True, exist_ok=True)
        tmp = self.work / (name + ".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.work / name)

    def source(self):
        """What `start` learned about the video; stops if the video is gone or is another one now."""
        s = self.load("source.json", "start --video FILE")
        path = (self.dir / s["file"]).resolve()
        if not path.is_file():
            die(f"{path} is gone; put it back, or run `start` with its new place")
        if path.stat().st_size != s["bytes"]:
            die(f"{path} is not the file these ideas were made from; run `start` with another --dir")
        return s, path

    def finder(self):
        self._finder = self._finder or faces.Finder(self.root)
        return self._finder


# ---------- start: listen and measure ----------

def start(a):
    from whisper_words import RATE, listen_long, load_audio
    video = Path(a.video).resolve() if a.video else die("say which video: --video FILE")
    if not video.is_file() or video.suffix.lower() not in VIDEO:
        die(f"{video} is not a video file")
    e = Shorts(a.dir or video.parent / "shorts")
    old = e.load("source.json")
    if old and (e.dir / old["file"]).resolve() != video and (e.dir / "ideas.md").exists():
        die(f"{e.dir} belongs to {old['file']}; choose another folder with --dir")
    m = probe(e.ff, video)
    if not m["audio"]:
        die("this video has no sound. The moments are chosen by what is said, so there is nothing to search")
    keep_out_of_git(e.work)
    same = old.get("bytes") == video.stat().st_size and old.get("language") == a.language and e.load("words.json")
    if not same:
        with Job(e.work, "listening to the video", max(1, round(m["length"] / 240)), 30 + m["length"] / 8) as job, ThreadPoolExecutor(2) as pool:
            print(f"Listening to {clock(m['length'])} of video, about {max(1, round((30 + m['length'] / 8) / 60))} min", flush=True)
            seen = pool.submit(lambda: [[t, found] for t, found in faces.track(e.finder(), e.ff, video, m, 0, m["length"], max(0.25, min(0.5, 1200 / m["length"])))])
            shots = pool.submit(lambda: (lambda f, r: [round(i / r, 1) for i in find_cuts(f, changes(f))])(*small_frames(e.ff, video, m)))
            wav = load_audio(e.root, video)
            heard, doubt = listen_long(e.root, wav, a.language, job)
            if len(heard) < 20:
                die("almost no speech was heard; this needs a video in which somebody talks")
            db = cuts.envelope(wav, RATE)
            gaps = cuts.silences(db)
            ws = cuts.tidy([{"text": w, "start": s, "end": t} for w, s, t in heard], gaps)
            e.save("words.json", {"words": [{"text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in ws], "gaps": gaps, "db": [round(float(x), 1) for x in db],
                                  "total": len(wav) / RATE, "doubt": doubt})
            e.save("source.json", {"file": os.path.relpath(video, e.dir), "bytes": video.stat().st_size, "language": a.language, "meta": m, "faces": seen.result(), "shots": shots.result()})
    s, spoken = e.load("source.json"), e.load("words.json")
    write_transcript(e, s, spoken)
    n = min(60, max(12, round(m["length"] / 20)))
    over = sheet(grab_all(e.ff, video, [(i + 0.5) * m["length"] / n for i in range(n)], width=400), e.dir / "_work" / "overview.jpg")
    db = np.array(spoken["db"])
    bed = float(np.percentile(db, 85) - np.percentile(db, 5))
    big = np.mean([any(f[3] >= faces.BIG for f in found) for _, found in s["faces"]])
    two = np.mean([sum(f[3] >= faces.BIG for f in found) > 1 for _, found in s["faces"]])
    k = SIZE[1] / m["h"] if m["w"] / m["h"] > SIZE[0] / SIZE[1] else SIZE[0] / m["w"]
    print(f"{video.name}: {clock(m['length'])}, {m['w']}x{m['h']}, {m['fps']:g} fps, {len(spoken['words'])} words, {len(s['shots'])} cuts. A face is large in the picture {big:.0%} of the time" + (f", two or more {two:.0%}" if two > 0.03 else "") + ".")
    if k > 1.9:
        print(f"CHECK the picture is only {m['h']} pixels high, so a face that fills an upright frame is enlarged {k:.1f}x and looks soft. Ask the user for the original file, best 1080 or more; go on with this one if there is none")
    if bed < 22:
        print("CHECK there seems to be music or noise under the voice; cuts inside a moment may be heard in it. Prefer moments that need few cuts")
    if spoken["doubt"]:
        print(f"CHECK not understood, so the words there are wrong: {', '.join(f'{clock(x)}-{clock(y)}' for x, y in spoken['doubt'][:12])}. Do not build an idea on them unheard")
    print(f"Read {e.dir / 'transcript.md'} (about {round((e.dir / 'transcript.md').stat().st_size / 3.6 / 100) * 100} tokens), and look at {over['file']} once ({over['tokens']} tokens).")
    print(f"Then write {e.dir / 'ideas.md'}")


def picture_at(s, t):
    """What the picture shows at a second, in a word, from the samples `start` took."""
    near = min(s["faces"], key=lambda x: abs(x[0] - t), default=None)
    n = sum(f[3] >= faces.BIG for f in near[1]) if near else 0
    return "no face" if not n else "face" if n == 1 else f"{n} faces"


def write_transcript(e, s, spoken):
    ws, gaps, out = spoken["words"], spoken["gaps"], []
    level = lambda a, b: float(np.mean(sorted(spoken["db"][int(a * 100):int(b * 100) + 1])[-30:] or [-90]))
    wordless = cuts.unheard(ws, gaps, spoken["total"])
    lines, now = [], []
    for i, w in enumerate(ws):
        now.append(i)
        wait = ws[i + 1]["start"] - w["end"] if i + 1 < len(ws) else 9
        if (re.search(r"[.!?]$", w["text"]) and len(now) >= 4) or wait > 1.2 or len(now) >= 40:
            lines.append(now)
            now = []
    if now:
        lines.append(now)
    loud = [level(ws[l[0]]["start"], ws[l[-1]]["end"]) for l in lines]
    high, shown = np.percentile(loud, 93) if loud else 0, None
    for l, v in zip(lines, loud):
        a, text = ws[l[0]], []
        what = picture_at(s, (a["start"] + ws[l[-1]]["end"]) / 2)
        for k, i in enumerate(l):
            wait = ws[i]["start"] - ws[i - 1]["end"] if i else 0
            if k and wait > 0.7:
                text.append(f"<{wait:.1f}s>")
            text.append((f"[{i + 1}]" if k and k % 8 == 0 else "") + ws[i]["text"])
        until = ws[l[-1] + 1]["start"] if l[-1] + 1 < len(ws) else spoken["total"]
        sounds = [q for q in wordless if ws[l[-1]]["end"] - 0.05 <= q[0] < until and q[1] - q[0] > 0.7]
        notes = [what] * (what != shown) + ["louder"] * bool(v >= high) + [f"{q[1] - q[0]:.1f}s of sound without words after it, perhaps laughter" for q in sounds[:1]]
        shown = what
        out.append(f"[{l[0] + 1}] {clock(a['start'])} " + (f"({'; '.join(notes)}) " if notes else "") + " ".join(text))
    write_new(e.dir / "transcript.md", f"# {Path(s['file']).name}\n\nThe number in brackets belongs to the word after it; ideas.md uses these numbers. The time follows. In round brackets: what the picture shows from here on.\n\n" + "\n".join(out) + "\n")


# ---------- a passage: shots, faces, exact words ----------

def passage(e, s, video, a, b):
    """Shots and faces between two seconds, measured once and remembered."""
    a, b = max(0.0, round(a - 0.4, 2)), min(s["meta"]["length"], round(b + 0.4, 2))
    known = e.load("passages.json")
    name = next((k for k, v in known.items() if v["from"] <= a and v["to"] >= b), None)
    if not name:
        m = s["meta"]
        got = {"from": a, "to": b, "cuts": reframe.cuts_in(e.ff, video, m, a, b), "faces": faces.track(e.finder(), e.ff, video, m, a, b - a)}
        known = {k: v for k, v in e.load("passages.json").items() if not (v["from"] >= a and v["to"] <= b)}
        name = f"{a}-{b}"
        known[name] = got
        e.save("passages.json", known)
    p = known[name]
    return reframe.shots_of(p["cuts"], p["faces"], p["from"], p["to"], faces.BIG, faces.people), p["faces"]


def one_range(text, top, where):
    m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", text.strip())
    if not m or not 1 <= int(m[1]) <= int(m[2]) <= top:
        die(f"{where}: write words as numbers of transcript.md, such as 310-420, between 1 and {top}")
    return int(m[1]), int(m[2])


def pause_after(ws, gaps, db, i):
    """Whether a cut is clean between word i and the next one: `stretches` finds a pause on both sides."""
    if i < 1 or i >= len(ws):
        return True
    return not cuts.stretches(ws, [(1, i)], gaps, db, 9, 1e9)[1] and not cuts.stretches(ws, [(i + 1, len(ws))], gaps, db, 9, 1e9)[1]


def phrases(ws, gaps, db, x, y):
    """[(first, last)]: the smallest pieces that can be cut out of these words without being heard."""
    out, first = [], x
    for i in range(x, y + 1):
        if i == y or pause_after(ws, gaps, db, i):
            out.append((first, i))
            first = i + 1
    return out


def drawing_in(pictures):
    """The part [x y w h] in % that a slide or graphic really uses, or None if it uses nearly all of the picture."""
    if not pictures:
        return None
    marks = np.zeros((90, 160), bool)
    for im in pictures:
        g = np.asarray(im.convert("L").resize((640, 360)), np.int16)
        edge = np.zeros(g.shape, bool)
        edge[:, 2:] |= np.abs(g[:, 2:] - g[:, :-2]) > 26                   # a soft light in the ground is no edge
        edge[2:] |= np.abs(g[2:] - g[:-2]) > 26
        marks |= edge.reshape(90, 4, 160, 4).any((1, 3))
    xs, ys = np.flatnonzero(marks.sum(0) > 1), np.flatnonzero(marks.sum(1) > 1)
    if not len(xs) or not len(ys):
        return None
    x0, x1, y0, y1 = max(0, xs[0] / 1.6 - 3), min(100, (xs[-1] + 1) / 1.6 + 3), max(0, ys[0] / 0.9 - 4), min(100, (ys[-1] + 1) / 0.9 + 4)
    box = [int(x0), int(y0), round(x1 - int(x0)), round(y1 - int(y0))]
    return box if box[2] * box[3] < 8000 else None


def look(e, a):
    from PIL import ImageDraw
    s, video = e.source()
    spoken, m = e.load("words.json"), s["meta"]
    ws, gaps, shots_, labels = spoken["words"], spoken["gaps"], [], []
    many = [one_range(r, len(ws), "look") for r in a.words]
    each = max(4, 48 // len(many))
    for x, y in many:
        t0, t1 = ws[x - 1]["start"], ws[y - 1]["end"]
        if t1 - t0 > 240:
            die(f"{x}-{y} lasts {clock(t1 - t0)}; look at stretches of up to 4 minutes")
        shots, samples = passage(e, s, video, t0, t1)
        shots = [q for q in shots if q["to"] > t0 and q["from"] < t1]
        times = [(max(q["from"], t0) + min(q["to"], t1)) / 2 for q in shots]
        while len(times) < min(each, (t1 - t0) / 1.5):                    # the widest hole gets the next picture
            edges = sorted([t0, *times, t1])
            i = max(range(len(edges) - 1), key=lambda k: edges[k + 1] - edges[k])
            times.append((edges[i] + edges[i + 1]) / 2)
        times = sorted(times)[::max(1, -(-len(times) // each))]
        print(f"\nWords {x}-{y}, {clock(t0)}-{clock(t1)}, {t1 - t0:.0f}s with its pauses" + "".join(f"; no pause {w}" for w, ok in (("before the first word", cuts.snap(t0, gaps, np.array(spoken["db"]), True)[1]), ("after the last word", cuts.snap(t1, gaps, np.array(spoken["db"]), False)[1])) if not ok))
        db = np.array(spoken["db"])
        print("  Pieces that can be cut cleanly; a row begins and ends with one:")
        for u, v in phrases(ws, gaps, db, x, y):
            print(f"  {f'{u}-{v}' if v > u else u}  {' '.join(w['text'] for w in ws[u - 1:v])}")
        print("  What the picture shows:")
        ends = {i: [min(q["to"], t1) - 0.2, (max(q["from"], t0) + min(q["to"], t1)) / 2] for i, q in enumerate(shots) if not any(z["h"] >= 30 for z in q["people"])}
        still = dict(grab_all(e.ff, video, [t for v in ends.values() for t in v], width=640))
        for i, q in enumerate(shots):
            used = drawing_in([still[t] for t in ends[i] if t in still]) if i in ends else None
            word = next((i for i, w in enumerate(ws, 1) if w["end"] > max(q["from"], t0)), y)
            who = "; ".join(f"face {'ABCDEF'[i]} at x {p['x'] + p['w'] / 2:.0f}, {p['h']:.0f}% high" + (f", mouth {p['moving']:.2f}" if len(q["people"]) > 1 else "") for i, p in enumerate(q["people"][:6]))
            print(f"  from word {word:>5} {clock(max(q['from'], t0)):>7} for {min(q['to'], t1) - max(q['from'], t0):4.1f}s  {who or 'no large face'}" + (f"; the graphic lies in `part {' '.join(map(str, used))}`" if used else ""))
        for t, im in grab_all(e.ff, video, times, width=640):
            near = min(samples, key=lambda q: abs(q[0] - t), default=[0, []])
            pen = ImageDraw.Draw(im)
            for f in near[1]:
                if f[3] >= faces.BIG:
                    pen.rectangle([f[0] / 100 * im.width, f[1] / 100 * im.height, (f[0] + f[2]) / 100 * im.width, (f[1] + f[3]) / 100 * im.height], outline="#FFD60A", width=4)
            shots_.append((t, im))
            labels.append(f"w{next((i for i, w in enumerate(ws, 1) if w['end'] > t), y)}  {clock(t)}")
    out = sheet(shots_, e.work / "look.jpg", labels=labels)
    print(f"\nLook at {out['file']} ({out['tokens']} tokens): word number and time stand above each picture, found faces are framed in yellow.")


# ---------- ideas.md ----------

def settings(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return {k.strip().lower(): v.strip().strip("\"'") for k, _, v in (l.partition(":") for l in (m[1].splitlines() if m else [])) if v.strip()}


def read_ideas(e, spoken):
    """ideas.md -> (settings, [idea]). Stops at anything it cannot use."""
    f = e.dir / "ideas.md"
    if not f.is_file():
        die(f"write {f} first; flows/shorts.md shows its form")
    text, bad = f.read_text(encoding="utf-8"), []
    head, top = settings(text), len(spoken["words"])
    if not head.get("rights"):
        bad.append("settings: `rights:` is missing. Ask the user whether the video is theirs or whose permission they have, and write their answer down")
    if not head.get("audience"):
        bad.append("settings: `audience:` is missing, one line")
    if "accent" in head and not re.fullmatch(r"#[0-9A-Fa-f]{6}", head["accent"]):
        bad.append("settings: accent must be a colour such as \"#FFD60A\"")
    ideas = []
    for part in re.split(r"^## (?=\d)", text, flags=re.M)[1:]:
        first, _, body = part.partition("\n")
        m = re.fullmatch(r"(\d+)[.:]\s*(.+?)\s*", first)
        if not m:
            bad.append(f"`## {first}`: write `## 1. A short title`")
            continue
        n, where = int(m[1]), f"idea {m[1]}"
        d = {k.lower(): v.strip() for k, v in re.findall(r"^- ([\w-]+):[ \t]*(.*)$", body, re.M)}
        missing = [f"`{k}` ({why})" for k, why in FIELDS.items() if not d.get(k)]
        if missing:
            bad.append(f"{where}: missing {'; '.join(missing)}")
        unknown = sorted(set(d) - set(FIELDS) - set(EXTRA))
        if unknown:
            bad.append(f"{where}: unknown {', '.join(f'`{k}`' for k in unknown)}; possible are {', '.join([*FIELDS, *EXTRA])}")
        rows, names = [], None
        for line in body.splitlines():
            if not line.startswith("|"):
                names = None if names is None or rows else names
                continue
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if names is None:
                names = [x.lower() for x in c]
                if names[:1] != ["words"]:
                    bad.append(f"{where}: its table needs the columns words, view, on screen, sound")
            elif not re.fullmatch(r":?-+:?", c[0]):
                rows.append(dict(zip(names, c)))
        if not rows:
            bad.append(f"{where}: has no table of words")
            continue
        for i, r in enumerate(rows, 1):
            w = re.fullmatch(r"([\d\s,-]+?)(?:\+\s*([\d.]+)\s*s?)?", r["words"])
            spans = [re.fullmatch(r"(\d+)(?:-(\d+))?", p) for p in re.split(r"[,\s]+", w[1].strip())] if w else [None]
            if not all(spans) or not all(1 <= int(p[1]) <= int(p[2] or p[1]) <= top for p in spans):
                bad.append(f"{where}, row {i}: cannot use words `{r['words']}`; write 310-324, 330-341, with +0.4s for a longer pause after it, up to {top}")
                break
            r["ranges"], r["breath"] = [(int(p[1]), int(p[2] or p[1])) for p in spans], float(w[2] or 0)
            r["read"] = reframe.read_view(r.get("view", ""), f"{where}, row {i}")
        else:
            fixes = {}
            for piece in filter(None, (x.strip() for x in d.get("fix", "").split(";"))):
                g = re.fullmatch(r"(\d+)(?:-(\d+))?\s*=\s*(.*)", piece)
                if not g:
                    bad.append(f"{where}: cannot use fix `{piece}`; it must look like `2130 = slop; 3823-3824 = with`: word numbers, then what is really said there")
                else:
                    fixes[(int(g[1]), int(g[2] or g[1]))] = g[3].strip()
            score = {k: int(v) for k, v in re.findall(r"(\w+)\s+([012])\b", d.get("score", "").lower())}
            if d.get("score") and set(score) != set(SCORES):
                bad.append(f"{where}: cannot use score `{d['score']}`; it must look like `hook 2, emotion 1, payoff 2, share 2, fit 1`, all five, each 0 to 2")
            try:
                pause = float(d.get("pause", head.get("pause", "0.2")).rstrip("s "))
            except ValueError:
                bad.append(f"{where}: pause is a number of seconds, such as 0.2")
                pause = 0.2
            ideas.append({"n": n, "title": m[2], **d, "rows": rows, "fixes": fixes, "points": score, "wait": pause})
            ideas[-1]["key"] = digest([[r["words"], r.get("view", ""), r.get("on screen", ""), r.get("sound", "")] for r in rows], d.get("fix"), d.get("headline"), pause)
            ideas[-1]["cutkey"] = digest([[r["words"], r.get("view", "")] for r in rows], pause, 2)
    if len({i["n"] for i in ideas}) < len(ideas):
        bad.append("two ideas have the same number")
    if bad:
        print("\n".join(f"FIX   {b}" for b in bad))
        sys.exit(1)
    if not ideas:
        die("ideas.md has no ideas yet; each begins with a line like `## 1. A short title`")
    return head, ideas


def corrected(ws, first, last, fixes):
    """The words first..last as they are really said: [{text, start, end, from}]. One correction may cover several words or take one away."""
    out, i = [], first
    while i <= last:
        hit = next(((a, b, t) for (a, b), t in fixes.items() if a == i and b <= last), None)
        if hit:
            a, b, text = hit
            new, s, t = text.split(), ws[a - 1]["start"], ws[b - 1]["end"]
            long = sum(len(w) + 1 for w in new) or 1
            for w in new:
                u = s + (t - s) * (len(w) + 1) / long if w is not new[-1] else t
                out.append({"text": w, "start": s, "end": u, "from": a})
                s = u
            i = b + 1
        else:
            out.append({**ws[i - 1], "from": i})
            i += 1
    return out


def after_the_pauses(e, spoken, video, a, b):
    """Whisper sometimes puts a word before a pause that is spoken after it. Checked only where ideas are, and remembered."""
    from whisper_words import RATE, Listener
    known, gaps = e.load("behind.json"), [g for g in spoken["gaps"] if a - 1 < g[0] < b + 1 and g[1] - g[0] >= 0.3]
    new = [g for g in gaps if str(g[0]) not in known]
    if new:
        off = max(0.0, new[0][0] - 1)
        wav = np.frombuffer(footage.run(e.ff, "-ss", f"{off:.3f}", "-i", video, "-t", f"{new[-1][1] - off + 3:.3f}", "-vn", "-ac", "1", "-ar", RATE, "-f", "f32le", "-"), np.float32)
        ear = e.ear = getattr(e, "ear", None) or Listener(e.root, e.load("source.json")["language"])
        heard = {round(g + off, 3): h for g, _, h in cuts.after_pauses(ear, wav, RATE, [(g - off, t - off) for g, t in new])}
        for g in new:
            known[str(g[0])] = heard.get(round(g[0], 3), [])
        e.save("behind.json", known)
    return cuts.put_right(spoken["words"], [(g[0], g[1], known[str(g[0])]) for g in gaps if known[str(g[0])]], spoken["gaps"])


# ---------- the cut of one idea ----------

def plan(e, s, video, spoken, idea):
    """Exactly what an idea shows and says: {jobs, words, rows, frames, joins, warn}."""
    ws, gaps, db, m, fps, n = spoken["words"], spoken["gaps"], np.array(spoken["db"]), s["meta"], rate_of(s["meta"]), idea["n"]
    flat, warn = [r for row in idea["rows"] for r in row["ranges"]], []
    jobs, said, at, before, rows, changes_ = [], [], 0, None, [], []
    closer = 1.0
    for i, row in enumerate(idea["rows"]):
        where = f"idea {n}, row {i + 1}"
        prev = idea["rows"][i - 1]["ranges"][-1][1] if i else None
        nxt = idea["rows"][i + 1]["ranges"][0][0] if i + 1 < len(idea["rows"]) else None
        spans, hard = cuts.stretches(ws, row["ranges"], gaps, db, idea["wait"], spoken["total"], prev, nxt)
        if row["breath"]:
            a, b = spans[-1]
            quiet = next((h for g, h in gaps if g - 0.05 <= b <= h + 0.05), b)
            more = min(row["breath"], max(0.0, quiet - cuts.LEAD - b))
            spans[-1] = (a, b + more)
            if more < row["breath"] - 0.05:
                warn.append(f"{where}: only {more:.2f}s of silence follow, not {row['breath']:g}s; it is used, nothing to do unless the end feels cut off")
        late = cuts.still_sounding(ws[row["ranges"][-1][1] - 1], spans[-1][1], gaps)
        if late and row["ranges"][-1][1] not in hard and nxt != row["ranges"][-1][1] + 1:
            warn.append(f"{where}: its last word \"{ws[row['ranges'][-1][1] - 1]['text']}\" is still sounding when it is cut; add the next words or end at another pause")
        for w in hard:
            near = [v for v in range(max(1, w - 25), min(len(ws), w + 25)) if pause_after(ws, gaps, db, v)]
            back, on = max((v for v in near if v < w), default=None), min((v for v in near if v >= w), default=None)
            warn.append(f"{where}: no pause at word {w} (\"{ws[w - 1]['text']}\"), so the cut may be heard. The nearest pauses are {' and '.join(f'between {v} "{ws[v - 1]["text"]}" and {v + 1} "{ws[v]["text"]}"' for v in (back, on) if v)}")
        first, clockwise = at, []
        for a, b in spans:
            shots, samples = passage(e, s, video, a, b)
            if row["read"]["kind"] == "auto" and any(len(q["people"]) > 1 for q in shots):        # several people in one picture: go to the one who speaks
                shots = with_turns(shots, samples, a, b)
            count = max(2, round((b - a) * fps))
            clockwise.append((a, a + count / fps, at / fps))
            edges = sorted({0, count, *[min(count, max(0, round((q["from"] - a) * fps))) for q in shots if a < q["from"] < b]})
            changes_ += [(at + f) / fps for f in edges[:-1]]
            for f0, f1 in zip(edges, edges[1:]):
                t = a + (f0 + f1) / 2 / fps
                shot = next((q for q in shots if q["from"] <= t < q["to"]), shots[-1])
                real = reframe.settle(row["read"], shot, m, SIZE, closer, where)
                if before and before["kind"] == "fill" and reframe.alike(before, real):
                    if f0 == 0 and abs(a - jobs[-1]["until"]) > 0.3 and at == first and row["read"].get("zoom") is None:       # a jump within one shot: another size hides it
                        closer = reframe.CLOSER if closer == 1.0 else 1.0
                        real = reframe.settle(row["read"], shot, m, SIZE, closer, where)
                    elif row["read"]["kind"] in ("auto", "face") and abs(a - jobs[-1]["until"]) < 60:
                        real = {**real, "x": before["x"], "y": before["y"]}                      # the same camera keeps the same crop
                if f1 - f0 < 0.25 * fps and before and 0 < f0:                                        # a flash of another picture
                    warn.append(f"{where}: another picture shows for only {(f1 - f0) / fps:.1f}s at {clock(a + f0 / fps)}; start or end the row a word earlier or later")
                begin = a + f0 / fps
                jobs.append({"path": video, "file": "f1", "meta": m, "start": begin, "frames": f1 - f0, "voice": "f1", "shift": 0.0, "first": at + f0, "until": begin + (f1 - f0) / fps, "real": real,
                             "row": i, "vf": reframe.filters(real, m, SIZE, begin, (f1 - f0) / fps)})
                before = real
            at += count
        for a, b in row["ranges"]:
            for w in corrected(ws, a, b, idea["fixes"]):
                mid = (w["start"] + w["end"]) / 2
                p, q, film = min(clockwise, key=lambda c: 0 if c[0] <= mid <= c[1] else min(abs(mid - c[0]), abs(mid - c[1])))
                k = w["from"]
                begins = next((h for g, h in gaps if w["start"] - 0.35 < h < w["start"] and (k < 2 or g > ws[k - 2]["end"] - 0.15)), w["start"])
                put = lambda v: round(film + min(max(v, p), q) - p, 3)
                said.append({"text": w["text"], "line": i + 1, "start": put(begins), "end": put(w["end"]), "sure": True, "from": k})
        rows.append({"first": first, "last": at, "shows": list(dict.fromkeys(reframe.name(j["real"]) for j in jobs if j["row"] == i))})
    for x, y in zip(said, said[1:]):
        y["start"] = max(y["start"], x["start"] + 0.01)
        x["end"] = max(x["start"] + 0.01, min(x["end"], y["start"]))
    joins = [i for i, (x, y) in enumerate(zip(flat, flat[1:])) if y[0] != x[1] + 1]
    return {"jobs": jobs, "words": said, "rows": rows, "shots": changes_, "frames": at, "fps": fps, "joins": len(joins), "warn": warn, "flat": flat, "big": max(reframe.enlarged(j["real"], m, SIZE) for j in jobs)}


def with_turns(shots, samples, a, b):
    out = []
    for q in shots:
        lo, hi = max(q["from"], a), min(q["to"], b)
        edges = [q["from"], *(reframe.turns(samples, q["people"], lo, hi) if hi - lo > 1.5 else []), q["to"]]
        for x, y in zip(edges, edges[1:]):
            seen = [v for v in samples if max(x, a) - 0.05 <= v[0] < min(y, b)]
            out.append({"from": x, "to": y, "people": (faces.people(seen) or q["people"]) if seen else q["people"]})
    return out


def rate_of(meta):
    f = meta["fps"]
    return next((v for v in (24, 25, 30) if abs(f - v) < 0.6), 25 if abs(f - 50) < 1 else 30)


def judge(idea, p, ws):
    """What a careful editor would ask about this idea."""
    out, where, length = list(p["warn"]), f"idea {idea['n']}", p["frames"] / p["fps"]
    plain = lambda t: [k for w in t.split() for k in map(key, pieces(w)) if k]
    said = [(k, w["start"]) for w in p["words"] for k in plain(w["text"])]

    def when(line):
        k = plain(line)
        return next((said[i][1] for i in range(len(said) - len(k) + 1) if [x for x, _ in said[i:i + len(k)]] == k), None) if k else None
    for line in filter(None, (x.strip() for x in idea.get("key-words", "").split(","))):
        if when(line) is None:
            out.append(f"{where}: key word \"{line}\" is not said in this cut, so nothing is lifted")
    used = {i for row in idea["rows"] for a, b in row["ranges"] for i in range(a, b + 1)}
    for (a, b), _ in idea["fixes"].items():
        if not used & set(range(a, b + 1)):
            out.append(f"{where}: fix for word {a} does nothing, the cut does not use that word")
    pay = when(idea["payoff"])
    if pay is None:
        out.append(f"{where}: the payoff is not what is said in this cut, word for word (corrections included): \"{idea['payoff']}\"")
    elif pay < 0.45 * length:
        out.append(f"{where}: the payoff comes at {pay:.0f}s of {length:.0f}s; what follows it weakens the end, so cut it")
    if len(idea["headline"].split()) > 9:
        out.append(f"{where}: the headline has {len(idea['headline'].split())} words; under 10 are read in time")
    opening = [k for k, t in said if t < 3.2]
    line = plain(idea["headline"])
    if line and len(set(line) & set(opening)) / len(set(line)) > 0.7:
        out.append(f"{where}: the headline repeats what is being said; let it add something, such as the stake or the result")
    if length > 180:
        out.append(f"{where}: {length:.0f}s; YouTube Shorts and recommended Reels end at 3 minutes")
    elif length > 90:
        out.append(f"{where}: {length:.0f}s is long; is every sentence needed for the payoff?")
    elif length < 8:
        out.append(f"{where}: only {length:.0f}s; is it understood without the rest of the video?")
    for i, row in enumerate(p["rows"], 1):
        if (row["last"] - row["first"]) / p["fps"] > 7:
            out.append(f"{where}, row {i}: lasts {(row['last'] - row['first']) / p['fps']:.1f}s; make two rows of it, they may meet at any word; a row becomes one beat")
    small = sum(j["frames"] for j in p["jobs"] if j["real"]["kind"] == "part" and reframe.place(j["real"]["box"], j["meta"], SIZE)[3] < 0.345 * SIZE[1]) / p["fps"]
    if small > max(6, 0.3 * length):
        out.append(f"{where}: for {small:.0f}s of {length:.0f}s a picture fills only a third of the frame's height. Use the `part` that `look` names, `auto` for some rows, or plan a drawing of your own for them")
    first, end = p["flat"][0][0], p["flat"][-1][1]
    begun = first - 1
    while begun > 1 and key(ws[begun - 1]["text"]) in FILLERS:             # "So, now," may go
        begun -= 1
    if first > 1 and not re.search(r"[.!?]$", ws[begun - 1]["text"]) and ws[first - 1]["start"] - ws[first - 2]["end"] < 0.3:
        out.append(f"{where}: starts inside a sentence: \"... {' '.join(w['text'] for w in ws[max(0, first - 4):first - 1])} | {' '.join(w['text'] for w in ws[first - 1:first + 4])}\"")
    if end < len(ws) and not re.search(r"[.!?]$", ws[end - 1]["text"]) and ws[end]["start"] - ws[end - 1]["end"] < 0.3:
        out.append(f"{where}: ends inside a sentence: \"{' '.join(w['text'] for w in ws[max(0, end - 4):end])} | {' '.join(w['text'] for w in ws[end:end + 4])} ...\"")
    total = sum(idea["points"].values())
    if total < 6:
        out.append(f"{where}: {total} of 10 points; leave it out unless the user asked for it")
    if idea["points"].get("payoff") == 0 or idea["points"].get("hook") == 0:
        out.append(f"{where}: has no hook or no payoff; it does not pass")
    if p["flat"] != sorted(p["flat"]):
        out.append(f"{where}: is not in the order it was said. Is the meaning still the speaker's? Say so in `risk`")
    kept = {i for a, b in p["flat"] for i in range(a, b + 1)}
    lost = []
    for (_, a), (b, _) in zip(p["flat"], p["flat"][1:]):
        if a < b - 1 and b - a < 200:
            ends = [i for i in range(a, b) if re.search(r"[.!?]$", ws[i - 1]["text"])]
            whole = range(ends[0] + 1, ends[-1] + 1) if ends else ()                        # sentences that are gone completely cannot turn a kept one ...
            for i in range(a + 1, b):
                if key(ws[i - 1]["text"]) in TURNS and (i not in whole or i <= ends[0] + 2):       # ... unless they come right after it: "But not if ..."
                    u = max([q for q in range(max(1, i - 15), i) if re.search(r"[.!?]$", ws[q - 1]["text"])], default=max(0, i - 8))
                    v = next((q for q in range(i, min(len(ws), i + 15)) if re.search(r"[.!?]$", ws[q - 1]["text"])), min(len(ws), i + 8))
                    lost.append(f"{i} \"{' '.join(w['text'] for w in ws[u:v])}\"")
    if lost:
        out.append(f"{where}: words that can turn the meaning were cut out, at {'; '.join(lost[:5])}{' ...' if len(lost) > 5 else ''}. Is it still what the speaker meant?")
    if p["big"] > 2.6:
        out.append(f"{where}: enlarged up to {p['big']:.1f}x and soft")
    return out


def sound_of(e, video, p):
    """The voice of a cut, straight from the video."""
    a, b = min(j["start"] for j in p["jobs"]) - 0.2, max(j["until"] for j in p["jobs"]) + 0.2
    a = max(0.0, a)
    wav = np.frombuffer(footage.run(e.ff, "-ss", f"{a:.4f}", "-i", video, "-t", f"{b - a:.4f}", "-vn", "-af", f"aresample={footage.RATE}:async=1:first_pts=0", "-ac", "1", "-f", "f32le", "-"), np.float32)
    joined = []                                       # pieces that go on in the source are one piece of sound
    for j in p["jobs"]:
        if joined and abs(joined[-1]["start"] + joined[-1]["frames"] / p["fps"] - j["start"]) < 0.002:
            joined[-1]["frames"] += j["frames"]
        else:
            joined.append({"start": j["start"], "frames": j["frames"], "voice": "f1", "shift": a})
    return footage.cut_sound({"f1": wav}, joined, p["fps"])


def write_sound(e, x, out, *how):
    footage.run(e.ff, "-y", "-f", "f32le", "-ac", "1", "-ar", footage.RATE, "-i", "-", *how, out, input=x.astype(np.float32).tobytes())


def render(e, video, p, out, quick):
    """The vertical film of a cut; quick: half the size, only to look at."""
    size, meta = (540, 960) if quick else SIZE, p["jobs"][0]["meta"]
    jobs = [{**j, "vf": reframe.filters(j["real"], meta, size, j["start"], j["frames"] / p["fps"])} for j in p["jobs"]]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + "_new.mp4")
    footage.cut_picture(e.ff, jobs, size, p["fps"], tmp, out.parent, quick)
    have = footage.frame_count(e.ff, tmp)
    if have != p["frames"]:
        die(f"the cut has {have} pictures instead of {p['frames']}; picture and voice would drift apart. Tell the user")
    return tmp


def heard_again(e, x, p, n):
    """Whisper hears the finished cut. Where it hears something else, a word was misheard at first, or a cut damaged it."""
    from whisper_words import RATE, Listener
    ear = e.ear = getattr(e, "ear", None) or Listener(e.root, e.load("source.json")["language"])
    down = np.frombuffer(footage.run(e.ff, "-f", "f32le", "-ac", "1", "-ar", footage.RATE, "-i", "-", "-ar", RATE, "-f", "f32le", "-", input=x.tobytes()), np.float32)
    got = [key(q) for w, _, _ in ear.words(np.concatenate([np.zeros(RATE // 4, np.float32), down])) for q in pieces(w)]
    want = [(key(q), w) for w in p["words"] for q in pieces(w["text"])]
    out = []
    for op, a, b, c, d in difflib.SequenceMatcher(None, [k for k, _ in want], got, autojunk=False).get_opcodes():
        if op != "equal" and "".join(k for k, _ in want[a:b]) != "".join(got[c:d]):
            ends = {q for pair in p["flat"] for q in pair}
            if not got[c:d] and all(len(k) <= 4 and w["from"] not in ends for k, w in want[a:b]):       # a small word lost in the middle of running speech: no cut is near it
                continue
            near = want[a:b] or want[max(0, a - 1):a] or want[:1]
            out.append(f"{near[0][1]['from'] if near else '?'} \"{' '.join(w['text'] for _, w in want[a:b]) or '(nothing)'}\" or \"{' '.join(got[c:d]) or '(nothing)'}\"")
    return [f"idea {n}: heard differently the second time, at word {'; '.join(out[:10])}{' ...' if len(out) > 10 else ''}. Decide from the sense; correct with `fix` (a missing word too: `1269 = that was`), or move a cut that damages the word"] if out else []


def ideas(e, a):
    s, video = e.source()
    spoken = e.load("words.json")
    head, all_ = read_ideas(e, spoken)
    state = e.load("status.json")
    made, notes, folder = e.load("previews.json"), [], e.dir / "previews"
    keep_out_of_git(folder)
    plans = {}
    with Job(e.work, "making the rough cuts", len(all_), 12 * len(all_)) as job:
        for k, idea in enumerate(all_):
            flat = [r for row in idea["rows"] for r in row["ranges"]]
            after_the_pauses(e, spoken, video, spoken["words"][min(x for x, _ in flat) - 1]["start"], spoken["words"][max(y for _, y in flat) - 1]["end"])
            p = plans[idea["n"]] = plan(e, s, video, spoken, idea)
            out = folder / f"idea_{idea['n']:02d}.mp4"
            again = []
            if made.get(str(idea["n"]), {}).get("cut") != idea["cutkey"] or not out.is_file():
                x = sound_of(e, video, p)
                picture = render(e, video, p, out, True)
                wav = e.work / "preview.wav"
                write_sound(e, x, wav, "-c:a", "pcm_s16le")
                footage.run(e.ff, "-y", "-i", picture, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-16:TP=-2", "-ar", "48000", "-c:a", "aac", "-movflags", "+faststart", out)
                picture.unlink()
                wav.unlink()
            else:
                x = sound_of(e, video, p)
            again = heard_again(e, x, p, idea["n"])
            made[str(idea["n"])] = {"cut": idea["cutkey"]}
            notes += judge(idea, p, spoken["words"]) + again
            job.at(k + 1)
    e.save("previews.json", {str(i["n"]): made[str(i["n"])] for i in all_})
    for f in folder.glob("idea_*.mp4"):
        if int(f.stem[5:7]) not in plans:
            f.unlink()
    spans = [(i["n"], x, y) for i in all_ for x, y in plans[i["n"]]["flat"]]
    for i, (n, x, y) in enumerate(spans):
        for o, u, v in spans[i + 1:]:
            if o != n and min(y, v) - max(x, u) > 12:
                notes.append(f"ideas {n} and {o} share the words {max(x, u)}-{min(y, v)}; both are fine to offer, but post only one, or tell them apart")
    tabs, shots, labels = [], [], []
    for idea in all_:
        n, p = idea["n"], plans[idea["n"]]
        times = [(r["first"] + r["last"]) / 2 / p["fps"] for r in p["rows"]]
        got = grab_all(e.ff, folder / f"idea_{n:02d}.mp4", times, width=270)
        more = []                                                          # other pictures within a row, which its middle does not show
        for i, r in enumerate(p["rows"]):
            for j in p["jobs"]:
                if j["row"] == i and j["frames"] > 0.4 * p["fps"] and not j["first"] / p["fps"] <= times[i] < (j["first"] + j["frames"]) / p["fps"] and any(abs(j["first"] / p["fps"] - c) < 0.08 for c in p["shots"]):
                    more.append((i, (j["first"] + j["frames"] / 2) / p["fps"]))
        more.append((0, 0.04))                                              # what a feed shows before anybody presses play
        extra = dict(zip([m for m in more], [im for _, im in grab_all(e.ff, folder / f"idea_{n:02d}.mp4", [t for _, t in more], width=270)]))
        for (t, im), i in zip(got, range(len(times))):
            im.save(folder / f"idea_{n:02d}_{i + 1:02d}.jpg", quality=80)
            here = sorted([(t, im, "")] + [(v, pic, "+") for (row, v), pic in extra.items() if row == i], key=lambda q: q[0])
            for v, pic, sign in here:
                shots.append((v, pic))
                labels.append(f"{n} FIRST" if v == 0.04 else f"{n}.{i + 1}{sign} {clock(v)}")
        tabs.append(tab(e, idea, p, spoken, state))
    write_page(e, "ideas", head, s, tabs)
    for old in e.work.glob("ideas_*.jpg"):
        old.unlink()
    for i in range(0, len(shots), 36):
        q = sheet(shots[i:i + 36], e.work / f"ideas_{i // 36 + 1}.jpg", labels=labels[i:i + 36])
        print(f"Look at {q['file']} ({q['tokens']} tokens): idea.row and time above each picture, + for another shot in the same row, FIRST for the very first frame")
    soft = [re.match(r"idea (\d+): enlarged up to ([\d.]+)x", w) for w in notes]
    if any(soft):
        print(f"CHECK ideas {', '.join(m[1] for m in soft if m)}: the picture is enlarged up to {max(float(m[2]) for m in soft if m):.1f}x and soft; only a larger original file helps. Tell the user once")
    for w, m in zip(notes, soft):
        if not m:
            print(f"CHECK {w}")
    for idea in all_:
        p = plans[idea["n"]]
        print(f"{idea['n']}. {idea['title']}: {p['frames'] / p['fps']:.0f}s, {sum(idea['points'].values())}/10, {p['joins']} joins")
        if a.text:
            print("   " + " ".join(w["text"] for w in p["words"]))
    print(f"\n{e.dir / 'ideas.html'}: {len(all_)} ideas, one tab each. Solve the CHECK lines or have a reason, then give it to the user and WAIT for their answer.")


def marked(words, wanted):
    """The places of the words that are lifted in the captions."""
    out, said = set(), [key(w["text"]) for w in words]
    for phrase in wanted.split(","):
        k = [key(x) for x in phrase.split()]
        out |= {j for i in range(len(said) - len(k) + 1) if k and said[i:i + len(k)] == k for j in range(i, i + len(k))}
    return out


def tab(e, idea, p, spoken, state):
    n, fps, ws = idea["n"], p["fps"], spoken["words"]
    rel = lambda f: os.path.relpath(f, e.dir).replace(os.sep, "/") + f"?{int(f.stat().st_mtime)}"
    rows = []
    for i, (r, q) in enumerate(zip(idea["rows"], p["rows"]), 1):
        rows.append({"at": round(q["first"] / fps, 2), "img": rel(e.dir / "previews" / f"idea_{n:02d}_{i:02d}.jpg"), "say": " ".join(w["text"] for w in p["words"] if w["line"] == i),
                     "view": ", then ".join(q["shows"]), "screen": r.get("on screen", ""), "sound": r.get("sound", "")})
    text, last = [], None                             # the passage as it was said, with what is left out
    for a, b in p["flat"]:
        if last is not None and last < a - 1:
            gone = a - 1 - last
            text.append([1, " ".join(w["text"] for w in ws[last:a - 1]) if gone <= 60 else f"... {gone} words ..."])
        elif last is not None and a <= last:
            text.append([2, "jumps back to " + clock(ws[a - 1]["start"])])
        text.append([0, " ".join(w["text"] for w in corrected(ws, a, b, idea["fixes"]))])
        last = b
    mark = state.get("ideas", {}).get(str(n), {})
    return {"n": n, "title": idea["title"], "video": rel(e.dir / "previews" / f"idea_{n:02d}.mp4"), "length": round(p["frames"] / fps, 1), "from": clock(ws[min(a for a, _ in p["flat"]) - 1]["start"]),
            "headline": idea["headline"], "other": [x.strip() for x in idea.get("alternatives", "").split(" / ") if x.strip()], "words": [[w["text"], w["start"], w["end"]] for w in p["words"]],
            "keys": sorted(marked(p["words"], idea.get("key-words", ""))), "captop": 44 if sum(r["read"]["kind"] == "stack" for r in idea["rows"]) > len(idea["rows"]) / 2 else 61,
            "points": idea["points"], "facts": [[k, idea[f]] for k, f in (("Kind", "type"), ("Why a stranger stops", "why"), ("Payoff", "payoff"), ("Who sends it to whom", "send"), ("How it will look", "look"), ("What a stranger must be told", "context"),
                                                                                         ("What to watch out for", "risk"), ("Title for the post", "post")) if idea.get(f)],
            "rows": rows, "source": text, "state": mark.get("state", "") if mark.get("key") == idea["key"] else "new version" if mark.get("state") == "approved" else "", "wish": mark.get("wish", ""), "v": idea["key"]}


def write_page(e, stage, head, s, tabs):
    data = {"stage": stage, "name": Path(s["file"]).stem, "accent": head.get("accent", "#FFD60A"), "tabs": tabs}
    page = (HERE / "shorts_review.html").read_text(encoding="utf-8").replace("__TITLE__", html.escape(f"{data['name']}: {'ideas' if stage == 'ideas' else 'storyboards'}")).replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    write_new(e.dir / f"{stage}.html", page)


# ---------- the user's answers ----------

def numbers(text, have, what):
    out = []
    for part in (text or "").split(","):
        m = re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*", part)
        if not m:
            die(f"write numbers such as 1,3 or 2-4, not `{text}`")
        out += range(int(m[1]), int(m[2] or m[1]) + 1)
    wrong = [n for n in out if n not in have]
    if wrong:
        die(f"there is no {what} {', '.join(map(str, wrong))}; there are {', '.join(map(str, sorted(have)))}")
    return out


def approve(e, a):
    head, all_ = read_ideas(e, e.load("words.json", "start"))
    state, by = e.load("status.json"), {i["n"]: i for i in all_}
    if a.what == "ideas":
        made = e.load("previews.json")
        for n in numbers(a.numbers, by, "idea"):
            if made.get(str(n), {}).get("cut") != by[n]["cutkey"]:
                die(f"idea {n} was changed after its rough cut, so the user has not seen it like this; run `ideas` and show them")
            state.setdefault("ideas", {})[str(n)] = {"state": "approved", "key": by[n]["key"]}
        e.save("status.json", state)
        print("Next: `make`, then finish each storyboard.md")
        return
    for n in numbers(a.numbers, clips(e), "made clip"):
        f = clips(e)[n]
        key_ = board_key(f)
        if state.get("shown", {}).get(str(n)) != key_:
            die(f"the storyboard of clip {n} was changed after the user saw it; run `board` and show them")
        state.setdefault("boards", {})[str(n)] = {"state": "approved", "key": key_}
    e.save("status.json", state)
    print("Next: the render flow for each clip, from its step 3: " + "; ".join(f"--dir {clips(e)[n] / 'production'}" for n in numbers(a.numbers, clips(e), "made clip")))


def change(e, a):
    _, all_ = read_ideas(e, e.load("words.json", "start"))
    state, by = e.load("status.json"), {i["n"]: i for i in all_}
    n = numbers(a.numbers, by, "idea")[0]
    stage = "boards" if str(n) in state.get("shown", {}) else "ideas"
    state.setdefault(stage, {})[str(n)] = {"state": "change", "wish": a.text, "key": by[n]["key"] if stage == "ideas" else board_key(clips(e)[n])}
    e.save("status.json", state)
    print("Noted. Change it in ideas.md, then `ideas`, and show the user again." if stage == "ideas" else
          f"Noted. Drawings, words on screen, zooms, sounds: the storyboard.md of clip {n}, then `board`. Other spoken words, start, end or crop: ideas.md, then `ideas`, `make` and `board`. Then show the user again.")


def drop(e, a):
    _, all_ = read_ideas(e, e.load("words.json", "start"))
    state = e.load("status.json")
    for n in numbers(a.numbers, {i["n"] for i in all_}, "idea"):
        state.setdefault("ideas", {})[str(n)] = {"state": "dropped", "key": next(i["key"] for i in all_ if i["n"] == n)}
    e.save("status.json", state)
    print("Noted. Their text stays in ideas.md, and nothing is made from them.")


# ---------- make: a folder for each approved idea ----------

def slug(n, title):
    return f"{n:02d}_" + "_".join(re.findall(r"[a-z0-9]+", title.lower())[:5])


def clips(e):
    return {int(d.name[:2]): d for d in sorted(e.dir.glob("[0-9][0-9]_*")) if (d / "_work" / "cut.json").is_file()}


def apart(words):
    """"Pac-Man" as two words, as the storyboard flow counts them."""
    out = []
    for w in words:
        ps = pieces(w["text"]) or [w["text"]]
        long, s = sum(map(len, ps)), w["start"]
        for q in ps:
            t = w["end"] if q is ps[-1] else round(s + (w["end"] - w["start"]) * len(q) / long, 3)
            out.append({**w, "text": q, "start": s, "end": t, **({} if q is ps[0] else {"join": True})})
            s = t
    return out


def make(e, a):
    s, video = e.source()
    spoken = e.load("words.json")
    head, all_ = read_ideas(e, spoken)
    state = e.load("status.json").get("ideas", {})
    yes = {i["n"]: i for i in all_ if state.get(str(i["n"]), {}).get("state") == "approved"}
    if not yes:
        die("the user has not approved an idea yet. Give them ideas.html, and after their yes run `approve --dir SHORTS ideas 1,3`")
    for n in numbers(a.numbers, yes, "approved idea") if a.numbers else sorted(yes):
        idea = yes[n]
        if state[str(n)]["key"] != idea["key"]:
            die(f"idea {n} was changed after the user approved it; run `ideas`, show them, and approve it again")
        d = clips(e).get(n) or e.dir / slug(n, idea["title"])
        old = json.loads((d / "_work" / "cut.json").read_text(encoding="utf-8")) if (d / "_work" / "cut.json").is_file() else {}
        if old.get("key") == idea["cutkey"] and old.get("fix") == idea.get("fix"):
            print(f"{d.name}: its footage is there")
            continue
        flat = [r for row in idea["rows"] for r in row["ranges"]]
        after_the_pauses(e, spoken, video, spoken["words"][min(x for x, _ in flat) - 1]["start"], spoken["words"][max(y for _, y in flat) - 1]["end"])
        p = plan(e, s, video, spoken, idea)
        keep_out_of_git(d / "_work")
        with Job(e.work, f"making the footage of {d.name}", 0, 20):
            render(e, video, p, d / "_work" / "cut.mp4", False).replace(d / "_work" / "cut.mp4")
            write_sound(e, sound_of(e, video, p), d / "voice.wav", "-c:a", "pcm_s24le")
        length = p["frames"] / p["fps"]
        write_new(d / "storyboard" / "_work" / "words.json", json.dumps({"audio": str(d / "voice.wav"), "duration": round(length, 3), "words": apart(p["words"])}, ensure_ascii=False, indent=0))
        where = []
        for j in p["jobs"]:                           # where the faces are in the vertical picture, for the storyboard's checks
            for t, found in passage(e, s, video, j["start"], j["until"])[1]:
                if j["start"] <= t < j["until"]:
                    for f in found:
                        spot = reframe.seen_at(j["real"], s["meta"], SIZE, f) if f[3] >= faces.BIG else None
                        if spot:
                            where.append([round((j["first"] / p["fps"]) + t - j["start"], 2), *spot])
        parts = [{"id": digest(round(j["start"], 4), j["real"].get("zoom"), j["vf"]), "first": j["first"], "frames": j["frames"], "shows": reframe.name(j["real"])} for j in p["jobs"]]
        (d / "_work" / "cut.json").write_text(json.dumps({"key": idea["cutkey"], "fix": idea.get("fix"), "length": length, "fps": p["fps"], "frames": p["frames"], "parts": parts, "face": where}), encoding="utf-8")
        pieces_(e, d)
        md = d / "storyboard" / "storyboard.md"
        if md.is_file():
            print(f"{d.name}: new footage and word times. Its storyboard.md was kept: bring the `voiceover` lines in step with {d.name}/spoken.md, then `board`")
        else:
            first_board(e, d, head, idea, p)
            print(f"{d.name}: {length:.1f}s. Finish {md}")
        write_new(d / "spoken.md", "\n\n".join(" ".join(w["text"] for w in p["words"] if w["line"] == i + 1) for i in range(len(p["rows"]))) + "\n")
        report_faces(p, where)
    print("\nNow finish each storyboard.md (references/shorts_storyboard.md), then run `board`.")


def report_faces(p, where):
    if where:
        f = np.array(where)[:, 1:]
        lo, hi = np.percentile(f, 5, axis=0), np.percentile(f, 95, axis=0)
        print(f"   faces lie between x {max(0, lo[0]):.0f} and {min(100, hi[0] + hi[2]):.0f}, y {lo[1]:.0f} and {hi[1] + hi[3]:.0f} (% of the frame)")
    now, line = None, []
    for q in p["jobs"]:
        name = reframe.name(q["real"])
        if name.split()[0] != now:
            now = name.split()[0]
            line.append(f"{q['first'] / p['fps']:.1f}s {name}")
    print("   picture: " + ", ".join(line))


def first_board(e, d, head, idea, p):
    """A storyboard.md with everything that is already decided: settings, beats, words, footage, headline."""
    looks = LOOKS / "media"
    assets, fps = d / "storyboard" / "assets", p["fps"]
    assets.mkdir(parents=True, exist_ok=True)
    for name, _ in SOUNDS:
        if (looks / name).is_file() and not (assets / name).exists():
            shutil.copy2(looks / name, assets / name)
    short, need = " ".join(idea["headline"].split()), 3.2
    lines = max(1, -(-len(short) // 24))
    high = 3.6 * lines + 2.6
    stacked = sum(r["read"]["kind"] == "stack" for r in idea["rows"])
    out = [f"""---
title: {idea['title']}
type: short from a long video
format: 1080x1920
fps: {fps}
voiceover: ../voice.wav
message: {idea.get('payoff', '')}
audience: {head['audience']}
style: {idea.get('look') or 'the speaker fills the frame, large captions, one drawn thing at a time'}
look: line
captions-style: kinetic
captions-color: accent{chr(10) + "captions-top: 44" if stacked > len(idea["rows"]) / 2 else ""}
{'captions-key: ' + idea['key-words'] if idea.get('key-words') else '# captions-key: words that matter, as they are spoken'}
max-still: 3
font-display: {head.get('font', 'Montserrat')}
font-body: {head.get('font', 'Montserrat')}
color-ground: "#0B0D12"
color-ink: "#FFFFFF"
color-accent: "{head.get('accent', '#FFD60A')}"
music: none
---

# {idea['title']}

## Look

{idea.get('look') or 'The speaker fills the frame.'}
"""]
    for i, (r, q) in enumerate(zip(idea["rows"], p["rows"]), 1):
        said = " ".join(w["text"] for w in p["words"] if w["line"] == i)
        long = (q["last"] - q["first"]) / fps
        layers, cues = ["| cam | camera | main | 0 0 100 100 | |"], []
        if i == 1:
            layers += [f"| card | rect | plate of the headline | 8 11.6 78 {high:g} | fill=ink; radius=1.4 |", f"| headline | text | {short} | 10 {11.6 + 0.6:g} 74 {high - 1.2:g} | size=3; fill=ground; font=display; weight=800 |"]
            if long > need + 0.8:
                cues += [f"| start +{need}s | | card | fade-out | - |", f"| start +{need}s | | headline | fade-out | - |"]
        out.append(f"""## Beat {i}: {' '.join(said.split()[:5]).strip('.,?!')}

- transition_in: cut
- background: ground
- voiceover: "{said.replace('"', "'")}"
- scene: {r.get('on screen') or 'The speaker talks'}
- focus: {'the headline, then the face' if i == 1 else 'TODO'}
- done: TODO

| layer | kind | content | box | style |
|---|---|---|---|---|
""" + "\n".join(layers) + "\n\n| at | time | layer | move | sound |\n|---|---|---|---|---|\n" + "\n".join(cues or ["| start | | - | - | - |"])
                   + (f"\n\nPlanned sound: {r['sound']}" if r.get("sound", "").strip(" -") else "") + "\n")
    out.append("## Assets\n\n| file | what | how |\n|---|---|---|\n" + "\n".join(f"| {n} | {w} | sfx: from the storyboard flow |" for n, w in SOUNDS) + "\n")
    (d / "storyboard" / "storyboard.md").write_text("\n".join(out), encoding="utf-8")


# ---------- footage for the storyboard's beats ----------

def pieces_(e, d):
    """One file for each beat that shows the footage, named after what it shows, and camera.json, which tells the other flows about them."""
    c = json.loads((d / "_work" / "cut.json").read_text(encoding="utf-8"))
    folder, board = d / "storyboard" / "assets" / "camera", d / "storyboard" / "_work"
    keep_out_of_git(folder)
    plan_, made = board / "storyboard.json", []
    film = json.loads(plan_.read_text(encoding="utf-8")) if plan_.is_file() else {"beats": []}
    todo, fps = [], c["fps"]
    for b, after in zip(film["beats"], [*film["beats"][1:], None]):
        if not any(l["kind"] == "camera" for l in b["layers"]):
            continue
        first = round(b["start"] * fps)
        end = round(after["start"] * fps) if after and abs(after["start"] - b["end"]) < 0.05 else round(b["end"] * fps)      # as in film.py
        last = min(c["frames"], end + (int(np.ceil(after["enterSec"] * fps)) + 1 if after and after["enterSec"] else 0))
        shown = [[p["id"], max(first, p["first"]) - p["first"], min(last, p["first"] + p["frames"]) - p["first"]] for p in c["parts"] if p["first"] < last and p["first"] + p["frames"] > first]
        name = f"main_{digest(shown)}.mp4"
        made.append({"beat": b["n"], "content": "main", "first": first, "last": last, "file": f"camera/{name}"})
        if not (folder / name).is_file():
            todo.append((name, first, last))

    def one(job):
        name, first, last = job
        tmp = folder / f"part_{name}"
        footage.run(e.ff, "-y", "-ss", f"{max(0, (first - 0.25) / fps):.5f}", "-i", d / "_work" / "cut.mp4", "-frames:v", last - first, "-an", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-r", fps,
                    "-c:v", "libx264", "-preset", "fast", "-crf", "14", "-g", fps, "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", tmp)
        have = footage.frame_count(e.ff, tmp)
        if have != last - first:
            die(f"{name}: {have} pictures came out instead of {last - first}")
        tmp.replace(folder / name)
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, {t[0]: t for t in todo}.values()))
    used = {Path(m["file"]).name for m in made}
    for f in folder.glob("*.mp4"):
        if made and f.name not in used:
            f.unlink()
    data = {"cut": c["key"], "length": c["length"], "fps": fps, "room": "none", "pieces": made, "face": c["face"]}
    if not made:
        data["draft"] = True                          # before the first build
    write_new(board / "camera.json", json.dumps(data))


def board_key(d):
    """The storyboard as the user sees it: its text and its drawings."""
    h = hashlib.sha1((d / "storyboard" / "storyboard.md").read_bytes())
    for f in sorted((d / "storyboard" / "assets").glob("*.*")):
        h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:12]


def board(e, a):
    from PIL import Image
    s, _ = e.source()
    head, all_ = read_ideas(e, e.load("words.json"))
    have, state = clips(e), e.load("status.json")
    if not have:
        die("no clip is made yet; run `make` first")
    wanted, stopped, shots, labels = numbers(a.numbers, have, "made clip") if a.numbers else sorted(have), [], [], []
    for n in wanted:
        d = have[n]
        md = (d / "storyboard" / "storyboard.md").read_text(encoding="utf-8")
        print(f"\n== {d.name}")
        if "TODO" in md:
            print(f"FIX   {md.count('TODO')} places say TODO: write what to look at and how to tell that the beat is right")
            stopped.append(n)
            continue
        r = neighbour("storyboard.py", "build", "--dir", d / "storyboard", quiet=True)
        text = r.stdout + r.stderr
        lines = [l for l in text.splitlines() if re.match(r"FIX|CHECK|ERROR|\d+ beats|Assets:", l)]
        ours = [l for l in lines if "edit flow's `prepare`" in l or "no beat uses" in l and set(re.findall(r"\w+\.\w{3,4}\b", l)) <= {n for n, _ in SOUNDS}]       # the footage is made below; three sounds lie there to choose from
        print("\n".join(re.sub(r", \d+ to check", f", {len([q for q in lines if q.startswith('CHECK') and q not in ours])} to check", l) for l in lines if l not in ours))
        if r.returncode:
            stopped.append(n)
            continue
        pieces_(e, d)
        r = neighbour("produce.py", "stills", "--dir", d / "production", quiet=True)
        if r.returncode:
            print("\n".join(l for l in (r.stdout + r.stderr).splitlines() if l.strip())[-1500:])
            stopped.append(n)
            continue
        print("\n".join(l for l in r.stdout.splitlines() if re.match(r"FIX|CHECK|NOTE", l)))
        state.setdefault("shown", {})[str(n)] = board_key(d)
        film = json.loads((d / "storyboard" / "_work" / "storyboard.json").read_text(encoding="utf-8"))
        for b in film["beats"]:
            f = d / "production" / "_work" / "stills" / f"beat_{b['n']:02d}.png"
            if f.is_file():
                shots.append((b["poster"], Image.open(f).convert("RGB")))
                labels.append(f"{n}.{b['n']} {clock(b['poster'])}")
    e.save("status.json", state)
    tabs = [t for n in sorted(have) if (t := board_tab(e, n, have[n], next((i for i in all_ if i["n"] == n), None), state))]
    if tabs:
        write_page(e, "storyboards", head, s, tabs)
    for old in e.work.glob("boards_*.jpg"):
        old.unlink()
    for i in range(0, len(shots), 18):
        q = sheet(shots[i:i + 18], e.work / f"boards_{i // 18 + 1}.jpg", labels=labels[i:i + 18])
        print(f"Look at {q['file']} ({q['tokens']} tokens): clip.beat and time above each picture")
    if stopped:
        die(f"solve the lines above for clip {', '.join(map(str, stopped))}, then run `board` again")
    print(f"\n{e.dir / 'storyboards.html'}: {len(tabs)} storyboards, one tab each. If the pictures are right, give it to the user and WAIT for their answer.")


def board_tab(e, n, d, idea, state):
    f = d / "storyboard" / "_work" / "storyboard.json"
    if not f.is_file() or not idea:
        return None
    film = json.loads(f.read_text(encoding="utf-8"))
    rel = lambda p: os.path.relpath(p, e.dir).replace(os.sep, "/") + f"?{int(p.stat().st_mtime)}"
    rows = []
    for b in film["beats"]:
        still = d / "production" / "_work" / "stills" / f"beat_{b['n']:02d}.png"
        if still.is_file():
            moves = [f"{x['t'] - b['start']:.1f}s {x['layer']}: {x['move']['name']}" + (f" ♪ {x['sound'].split()[0]}" if x["sound"] else "") for x in b["events"] if x["move"]]
            rows.append({"at": round(b["start"], 2), "img": rel(still), "say": " ".join(w for w, _ in b["words"]), "view": f"{b['n']}. {b['title']}", "screen": b["scene"], "sound": " · ".join(moves)})
    if not rows:
        return None
    words = json.loads((d / "storyboard" / "_work" / "words.json").read_text(encoding="utf-8"))["words"]
    mark, preview = state.get("boards", {}).get(str(n), {}), e.dir / "previews" / f"idea_{n:02d}.mp4"
    return {"n": n, "title": idea["title"], "video": rel(preview) if preview.is_file() else "", "length": round(film["end"], 1), "headline": idea["headline"], "other": [], "words": [[w["text"], w["start"], w["end"]] for w in words],
            "keys": [], "captop": film.get("captionsTop") or 61, "points": {}, "facts": [["Look", film["style"]]], "link": rel(d / "storyboard" / "storyboard.html").split("?")[0], "rows": rows, "source": [],
            "state": mark.get("state", "") if mark.get("key") == board_key(d) else "new version" if mark.get("state") == "approved" else "", "wish": mark.get("wish", ""), "v": board_key(d)}


# ---------- the end, and where things stand ----------

def finish(e, a):
    _, all_ = read_ideas(e, e.load("words.json", "start"))
    state = e.load("status.json").get("boards", {})
    out, posts, by = e.dir / "finished", [], {i["n"]: i for i in all_}
    for n, d in clips(e).items():
        film = d / "production" / "final.mp4"
        if not film.is_file() or n not in by:
            continue
        out.mkdir(exist_ok=True)
        for f in (film, film.with_suffix(".srt")):
            if f.is_file():
                shutil.copy2(f, out / f"{d.name}{f.suffix}")
        i = by[n]
        posts.append(f"## {d.name}.mp4\n\n**{i.get('post') or i['headline']}**\n\n{i.get('caption', '')}".rstrip() + "\n")
        if state.get(str(n), {}).get("key") != board_key(d) or state[str(n)].get("state") != "approved":
            print(f"CHECK clip {n}: its storyboard as it stands now was never approved; run `board` and ask the user")
    if not posts:
        die("no clip has its final.mp4 yet; finish them with the render flow")
    write_new(out / "posts.md", "# Texts for the posts\n\nLink the full video from each post where the app allows it.\n\n" + "\n".join(posts))
    print(f"{len(posts)} films in {out}, with posts.md and subtitles")


def tidy(e, a):
    have = clips(e)
    clean_up([(e.dir / "previews", "the rough cuts, seconds each"), *[(d / "_work" / "cut.mp4", "the footage of a clip, about 20 s") for d in have.values() if (d / "production" / "final.mp4").is_file()],
              *[(d / "storyboard" / "assets" / "camera", "the footage of its beats, seconds") for d in have.values() if (d / "production" / "final.mp4").is_file()]], a.yes)


def next_step(e, a):
    s, _ = e.source()
    print(f"{e.dir}\n- {Path(s['file']).name}: {clock(s['meta']['length'])}, transcript.md is there")
    job = running(e.work)
    if job:
        print(job[1])
    if not (e.dir / "ideas.md").is_file():
        print("\nNEXT  step 3: choose the moments and write ideas.md\nREAD  transcript.md, _work/overview.jpg")
        return
    _, all_ = read_ideas(e, e.load("words.json"))
    state, have, made = e.load("status.json"), clips(e), e.load("previews.json")
    old = [i["n"] for i in all_ if made.get(str(i["n"]), {}).get("cut") != i["cutkey"]]
    todo = {}
    for i in all_:
        n, mark = i["n"], state.get("ideas", {}).get(str(i["n"]), {})
        d, b = have.get(n), state.get("boards", {}).get(str(n), {})
        if mark.get("state") == "dropped":
            say = "dropped"
        elif mark.get("state") == "change" and mark["key"] == i["key"]:
            say = f"the user wants a change: {mark['wish']}"
            todo.setdefault("change ideas.md, then `ideas`, then show the user", []).append(n)
        elif mark.get("state") != "approved" or mark["key"] != i["key"]:
            say = "waits for the user" + (" (changed after their yes)" if mark else "")
            todo.setdefault("run `ideas`: ideas.md is newer than the page" if old else "step 4: give the user ideas.html and wait", []).append(n)
        elif not d:
            say = "approved"
            todo.setdefault("step 5: `make`", []).append(n)
        elif b.get("state") == "change" and b["key"] == board_key(d):
            say = f"storyboard, the user wants a change: {b['wish']}"
            todo.setdefault("change storyboard.md, then `board`, then show the user", []).append(n)
        elif str(n) not in state.get("shown", {}):
            say = "footage is made, storyboard not finished"
            todo.setdefault("step 5: finish storyboard.md, then `board`", []).append(n)
        elif b.get("state") != "approved" or b["key"] != board_key(d):
            say = "storyboard waits for the user"
            todo.setdefault("step 6: give the user storyboards.html and wait", []).append(n)
        elif (d / "production" / "final.mp4").is_file():
            say = "finished"
            if not (e.dir / "finished" / f"{d.name}.mp4").is_file():
                todo.setdefault("`finish`", []).append(n)
        else:
            say = "in production"
            r = neighbour("produce.py", "next", "--dir", d / "production", quiet=True)
            line = next((l for l in r.stdout.splitlines() if l.startswith("NEXT")), "NEXT  step 2 of the render flow")
            todo.setdefault(f"render flow: {line[4:].strip()}", []).append(n)
        print(f"- {n}. {i['title']}: {say}")
    for what, ns in todo.items():
        print(f"\nNEXT  {what} ({'clip' if 'render' in what or 'production' in what or 'storyboard' in what else 'idea'} {', '.join(map(str, ns))})")
    if not todo:
        print("\nNEXT  nothing; everything the user wanted is finished")


def main():
    for f in (sys.stdout, sys.stderr):
        f.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cmds = {"start": start, "next": next_step, "look": look, "ideas": ideas, "approve": approve, "change": change, "drop": drop, "make": make, "board": board, "finish": finish, "clean": tidy}
    for c in cmds:
        q = sub.add_parser(c)
        q.add_argument("--dir", required=c != "start")
        if c == "start":
            q.add_argument("--video", required=True)
            q.add_argument("--language", default="English")
        if c == "look":
            q.add_argument("words", nargs="+", help="word numbers, such as 310-420")
        if c == "ideas":
            q.add_argument("--text", action="store_true", help="print the final words of every idea")
        if c == "approve":
            q.add_argument("what", choices=["ideas", "storyboards"])
        if c in ("approve", "change", "drop"):
            q.add_argument("numbers")
        if c in ("make", "board"):
            q.add_argument("numbers", nargs="?")
        if c == "change":
            q.add_argument("text")
        if c == "clean":
            q.add_argument("--yes", action="store_true", help="only after the user saw the list and agreed")
    a = ap.parse_args()
    cmds[a.cmd](a) if a.cmd == "start" else cmds[a.cmd](Shorts(a.dir), a)


if __name__ == "__main__":
    main()
