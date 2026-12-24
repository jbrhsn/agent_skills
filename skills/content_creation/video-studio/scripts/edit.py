"""Edit raw footage: sort it, find mistakes, cut it, and prepare it for the storyboard.

  edit.py start   --dir VIDEO [--language English]    `sort` and `words` in one
  edit.py next    --dir VIDEO                         where the video stands and what comes next; first command of a new conversation
  edit.py sort    --dir VIDEO                         what lies in raw/, measured; writes edit/footage.md and collages
  edit.py kind    --dir VIDEO f2 screen               correct a kind: talking, screen, extra, voice, music, notes, picture, reference
  edit.py words   --dir VIDEO [--language English]    every spoken word with a number, and where mistakes may be
  edit.py cut     --dir VIDEO                         edit/cut.md -> rough.mp4 (small, with the cleaned voice) and the final text
  edit.py approve --dir VIDEO cut                     only after the user said yes to rough.mp4; makes the full-size cut
  edit.py activity --dir VIDEO f2                     when and where a screen recording changes
  edit.py clip    --dir VIDEO f2 --from 3 --to 9 --as video_search.mp4 [--speed 2] [--crop "x y w h"] [--blur "x y w h"]
  edit.py rooms   --dir VIDEO --at 12                 the presenter in different backgrounds, as one picture to choose from
  edit.py board   --dir VIDEO [--room dim]            storyboard `build`, one finished picture per beat, direction.html for the user
  edit.py prepare --dir VIDEO [--room dim] [--beats 1-4] [--fine]   the footage for the clips: graded, and the person cut out where the storyboard shows it
  edit.py approve --dir VIDEO direction               only after the user said yes
  edit.py check   --dir VIDEO
  edit.py clean   --dir VIDEO [--yes]                 after the final film: lists large files that can be made again; --yes deletes them

VIDEO is the video's folder. Files in VIDEO/raw are only ever read.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from scipy import ndimage

import camera
import cuts
import footage
from align import align, key, pieces, script_lines
from camera import part_key
from frames import VIDEO, grab_all, sheet
from repo_env import Job, clean_up, die, ffmpeg_path, neighbour, repo_root, running, spoken_of, video_facts
from rhythm import clock

KINDS = ("talking", "screen", "extra", "voice", "music", "notes", "picture", "reference")


class Edit:
    def __init__(self, a):
        self.root = repo_root()
        self.ff = ffmpeg_path(self.root)
        if not self.ff.is_file():
            die("setup is not complete; run scripts/setup.sh --for edit")
        self.video = Path(a.dir).resolve()
        self.raw, self.edit = self.video / "raw", self.video / "edit"
        self.work = self.edit / "_work"
        if not self.raw.is_dir():
            die(f"{self.raw} does not exist; ask the user to put the footage, sound and notes there")
        self.work.mkdir(parents=True, exist_ok=True)

    def load(self, name, need=None):
        f = self.work / name
        if not f.is_file():
            if need:
                die(f"run `{need}` first")
            return {}
        return json.loads(f.read_text(encoding="utf-8"))

    def save(self, name, data):
        tmp = self.work / (name + ".tmp")
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        tmp.replace(self.work / name)

    def media(self):
        return self.load("media.json", "sort")

    def file(self, media, name):
        if name not in media:
            die(f"there is no file `{name}`; footage.md has {', '.join(media)}")
        path = self.raw / media[name]["file"]
        if not path.is_file():
            die(f"{path} is gone; run `sort` again")
        return path


# ---------- sort ----------

def sort(e, a):
    old = e.load("media.json")
    known = {v["file"]: (k, v) for k, v in old.items()}
    files = sorted(f for f in e.raw.rglob("*") if f.is_file() and not f.name.startswith("."))
    if not files:
        die(f"{e.raw} is empty; ask the user for the footage")
    media, used, todo = {}, {k for k, _ in known.values()}, []
    fresh = (f"f{i}" for i in range(1, 10000) if f"f{i}" not in used)
    for f in files:
        rel, stamp = f.relative_to(e.raw).as_posix(), [f.stat().st_size, int(f.stat().st_mtime)]
        k, v = known.get(rel, (None, None))
        if v and v["stamp"] == stamp:
            media[k] = v
            continue
        k = k or next(fresh)
        media[k] = {"file": rel, "stamp": stamp}
        if f.suffix.lower() in VIDEO:
            todo.append((k, f))
        elif f.suffix.lower() in footage.SOUND:
            n = len(footage.sound(e.ff, f, 8000)) / 8000
            media[k].update(kind="music" if "music" in rel.lower() else "voice", length=round(n, 2), audio=True)
        else:
            s = f.suffix.lower()
            media[k].update(kind="notes" if s in footage.TEXT else "picture" if s in footage.STILL else "notes", length=0)
    with ThreadPoolExecutor(3) as pool:
        for (k, f), m in zip(todo, pool.map(lambda x: footage.measure(e.ff, x[1]), todo)):
            media[k].update(m)
            if re.search(r"reference|inspiration|\bref\b", media[k]["file"].lower().replace("_", " ")):
                media[k]["kind"] = "reference"
    talks = [k for k, v in media.items() if v["kind"] == "talking"]
    for k, v in media.items():
        if v["kind"] != "voice" or "of" in v:
            continue
        best = (0, None, 0)
        mine = footage.sound(e.ff, e.raw / v["file"], 8000)
        for t in talks:
            at, sure = footage.match(footage.sound(e.ff, e.raw / media[t]["file"], 8000), mine)
            best = max(best, (sure, t, at))
        if best[0] > 8:
            v.update(of=best[1], shift=round(best[2], 3))
    e.save("media.json", media)
    out = ["# Footage", "", "Written by `edit.py sort`. The kinds are guesses from measurements; correct one with `edit.py kind`.", "",
           "| id | file | kind | length | picture | notes |", "|---|---|---|---|---|---|"]
    for k, v in media.items():
        note = []
        if v["kind"] == "screen":
            x, y, w, h = v["area"]
            note.append("no picture change most of the time")
            if w * h < 9500:
                note.append(f"window fills {x:g} {y:g} {w:g} {h:g}, the rest is an empty edge")
        if v.get("audio") is False:
            note.append("no sound")
        if v.get("of"):
            note.append(f"better sound for {v['of']}, starts {v['shift']:+.2f}s on its clock")
        if v.get("fps") and abs(v["fps"] - round(v["fps"])) > 0.05 and abs(v["fps"] * 1.001 - round(v["fps"])) > 0.05:
            note.append("changing frame rate, made even when cut")
        size = f"{v['w']}x{v['h']}, {v['fps']:g} fps" if "w" in v else ""
        out.append(f"| {k} | {v['file']} | {v['kind']} | {clock(v['length']) if v['length'] else ''} | {size} | {'; '.join(note)} |")
    (e.edit / "footage.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print("\n".join(out[4:]))
    shots, names = [], []
    show = [(k, v) for k, v in media.items() if "w" in v and v["kind"] != "reference"]
    for k, v in show:
        n = max(2, min(10, 20 // len(show)))
        for t, im in grab_all(e.ff, e.raw / v["file"], [v["length"] * (i + 0.5) / n for i in range(n)], width=480, crop=v["area"]):
            pad = im.resize((480, round(480 * im.height / im.width)))
            from PIL import Image
            page = Image.new("RGB", (480, 300), "black")
            pad.thumbnail((480, 300))
            page.paste(pad, ((480 - pad.width) // 2, (300 - pad.height) // 2))
            shots.append((t, page))
            names.append(f"{k}  {clock(t)}")
    if shots:
        s = sheet(shots, e.work / "footage.jpg", labels=names)
        print(f"\nLook at {s['file']} once: about {s['tokens']} tokens")
    for k, v in media.items():
        if v["kind"] == "reference":
            print(f"{k} is a reference: study it first with the topic flow, `analyze {e.video / 'reference'} --video \"{e.raw / v['file']}\" --style-only`")
        if v["kind"] == "notes":
            print(f"{k}: read {e.raw / v['file']}")
        if v["kind"] == "screen":
            print(f"{k} is a screen recording: look for private things before using it (names, addresses, messages, history, keys)")


def kind(e, a):
    media = e.media()
    e.file(media, a.id)
    if a.kind not in KINDS:
        die(f"kinds are {', '.join(KINDS)}")
    media[a.id]["kind"] = a.kind
    e.save("media.json", media)
    print(f"{a.id} is now `{a.kind}`")


# ---------- words ----------

def speech(media):
    """The files whose words count: talking heads, or a voice recording that belongs to no picture."""
    return [k for k, v in media.items() if v.get("audio") and (v["kind"] == "talking" or (v["kind"] == "voice" and "of" not in v) or (v["kind"] == "screen" and v.get("speech")))]


def voice_of(media, k):
    """(file with the best sound for this picture, its start on the picture's clock)"""
    return next(((n, v["shift"]) for n, v in media.items() if v.get("of") == k), (k, 0.0))


def words(e, a):
    from whisper_words import RATE, Listener, load_audio
    media, spoken = e.media(), e.load("words.json")
    names, ear = speech(media), None
    if not names:
        print("No file with speech. Cut to pictures or music instead: use times such as 3.2s-8.5s in cut.md.")
        return
    fixes = e.edit / "transcript.md"
    fixed = {}
    if fixes.is_file():
        for part in re.split(r"^## ", fixes.read_text(encoding="utf-8"), flags=re.M)[1:]:
            head, _, body = part.partition("\n")
            fixed[head.split()[0]] = re.sub(r"^\d+ +", "", body.strip(), flags=re.M)
    for k in names:
        src, shift = voice_of(media, k)
        stamp = [media[src]["stamp"], shift, a.language]
        have = spoken.get(k)
        if not have or have["stamp"] != stamp or a.again:
            ear = ear or Listener(e.root, a.language)
            wav = load_audio(e.root, e.raw / media[src]["file"])
            if not len(wav) or np.abs(wav).max() < 1e-3:
                print(f"NOTE  {k} is silent")
                continue
            heard = [w for w in ear.words(wav) if re.search(r"\w", w[0])]
            doubt = ear.doubt
            if not heard:
                print(f"NOTE  no speech was heard in {k}")
                continue
            db = cuts.envelope(wav, RATE)
            gaps = cuts.silences(db)
            have = spoken[k] = {"stamp": stamp, "heard": heard, "doubt": doubt, "gaps": gaps, "db": [round(float(x), 1) for x in db], "total": len(wav) / RATE}
            fixed.pop(k, None) if a.again else None
        if "voiced" not in have:
            have["voiced"] = cuts.voicing(load_audio(e.root, e.raw / media[src]["file"]), RATE)
        if "after" not in have:
            ear = ear or Listener(e.root, a.language)
            have["after"] = cuts.after_pauses(ear, load_audio(e.root, e.raw / media[src]["file"]), RATE, have["gaps"])
        text = fixed.get(k)
        if text:
            got, share = align(script_lines(text), have["heard"], have["total"])
            if share < 0.7:
                die(f"transcript.md says something else than {k}: only {share:.0%} of its words were heard. It must hold what is said, not what should have been said")
        else:
            got = [{"text": w, "start": s, "end": t} for w, s, t in have["heard"]]
        have["words"] = [{"text": w["text"], "start": round(w["start"], 3), "end": round(w["end"], 3)} for w in cuts.tidy(got, have["gaps"])]
        have["moved"] = cuts.put_right(have["words"], have["after"], have["gaps"])
    spoken = {k: v for k, v in spoken.items() if k in names}
    e.save("words.json", spoken)
    page = ["# What is said", "", "Correct words that were heard wrongly, exactly as they are spoken, mistakes included. Then run `words` again. The numbers do not matter here.", ""]
    for k, v in spoken.items():
        ws, gaps = v["words"], v["gaps"]
        line, marks = [], []
        page.append(f"## {k} {media[k]['file']}\n")
        print(f"\n## {k}: {len(ws)} words, {clock(v['total'])}. The number stands before its word, the time before its line.\n")
        for i, w in enumerate(ws, 1):
            wait = w["start"] - (ws[i - 2]["end"] if i > 1 else 0)
            if line and (wait > 0.45 or len(line) >= 22):
                print(" ".join(line))
                line = []
                page.append("")
            if not line:
                line.append(f"{clock(w['start']):>6} ")
            if wait > 0.45 and i > 1:
                line.append(f"<{wait:.1f}s>")
            line.append((f"[{i}]" if i % 5 == 1 or len(line) == 1 or line[-1].startswith("<") else "") + w["text"])
            page[-1] = (page[-1] + " " + w["text"]).strip()
        print(" ".join(line))
        page.append("")
        for x, y, again in cuts.repeats(ws):
            marks.append(f"said twice: words {x}-{y} start again at {again}: \"{' '.join(w['text'] for w in ws[x - 1:min(y, x + 7)])}\"")
        noises, voices = [], []
        for i, w in enumerate(ws, 1):
            if w["end"] - w["start"] > 2.5:
                marks.append(f"SPEECH MAY BE MISSING at {clock(w['start'])}-{clock(w['end'])}: word {i} (\"{w['text']}\") seems to last {w['end'] - w['start']:.1f}s. It hides a pause or other words; ask the user what is said there")
        for s, t in cuts.unheard(ws, gaps, v["total"]):
            i = sum(w["start"] < s for w in ws)
            if t - s > 1.2:
                marks.append(f"SPEECH MAY BE MISSING at {clock(s)}-{clock(t)}, after word {i}: a long sound without words. Do not cut there unheard; ask the user what is said, or give the row in seconds")
                continue
            (voices if cuts.has_voice(v, s, t) else noises).append(f"{clock(s)} after word {i} ({t - s:.1f}s)")
        if voices:
            marks.append(f"A VOICE without a word that was understood, \"um\" or a real word: {', '.join(voices)}. A word range that ends or starts there removes it; if it could be a word, ask the user")
        if noises:
            marks.append(f"sounds with no clear voice in them, a breath, a noise or a very soft end of a word; a word range that ends or starts there removes them: {', '.join(noises)}")
        for s, t in v.get("doubt", []):
            marks.append(f"NOT UNDERSTOOD at {clock(s)}-{clock(t)}: the words there are wrong. Ask the user what is said and write it into transcript.md")
        if v.get("moved"):
            marks.append(f"put behind the pause where they are spoken: {', '.join(v['moved'])}")
        for p in video_facts(e.video).get("private", []):
            n = len(p.split())
            at = [i + 1 for i in range(len(ws) - n + 1) if spoken_of(p, " ".join(w["text"] for w in ws[i:i + n]))]
            if at:
                marks.append(f"PRIVATE, says video.json: \"{p}\" at word {', '.join(map(str, at))}. Cut it out")
        long = [(s, t) for s, t in gaps if t - s > 0.5]
        marks.append(f"{len(long)} pauses over 0.5s, {sum(t - s for s, t in long):.1f}s together" if long else "no long pauses")
        print("\n" + "\n".join("- " + m for m in marks))
    names_ = video_facts(e.video).get("names")
    if names_:
        print(f"\nNames are written so (video.json): {', '.join(names_)}. Whisper often mishears them; correct them in transcript.md.")
    if not fixes.is_file() or a.again:
        fixes.write_text("\n".join(page), encoding="utf-8")
        print(f"\nWrote {fixes}. Correct what was heard wrongly there and run `words` again, before cutting.")


# ---------- cut ----------

def tables(text):
    """{heading: [row as dict]}"""
    out, head, cols = {}, None, None
    for s in text.splitlines():
        m = re.match(r"##+\s+(.+)", s)
        if m:
            head, cols = m[1].strip().lower(), None
            continue
        if s.lstrip().startswith("|") and head:
            row = [c.strip() for c in s.strip().strip("|").split("|")]
            if cols is None:
                cols = [c.lower() for c in row]
            elif not set("".join(row)) <= set("-: "):
                if len(row) != len(cols):
                    die(f"a row under '{head}' has {len(row)} cells instead of {len(cols)}: {s.strip()}")
                out.setdefault(head, []).append(dict(zip(cols, row)))
        else:
            cols = None if not s.strip() else cols
    return out


def settings(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    return {k.strip().lower(): v.strip().strip("\"'") for k, _, v in (s.partition(":") for s in (m[1].splitlines() if m else [])) if v.strip()}


def ranges(text, top, where):
    out = []
    for part in re.split(r"[,\s]+", text.strip()):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m or not 1 <= int(m[1]) <= int(m[2] or m[1]) <= top:
            die(f"{where}: cannot use words `{part}`; write ranges such as 1-17, 23-40 between 1 and {top}")
        out.append((int(m[1]), int(m[2] or m[1])))
    return out


def listen_again(e, said, language):
    """Whisper hears the finished cut. Where it hears something else than was kept, a cut probably damaged a word."""
    import difflib
    from whisper_words import Listener, load_audio
    heard = [key(p) for w, _, _ in Listener(e.root, language).words(load_audio(e.root, e.work / "cut.wav")) for p in pieces(w)]
    want = [key(w["text"]) for w in said]
    joins, out = set(), []
    for i, (x, y) in enumerate(zip(said, said[1:])):
        if x["from"][0] != y["from"][0] or y["from"][1] != x["from"][1] + 1:
            joins |= {i, i + 1}
    for op, i, j, m, n in difflib.SequenceMatcher(None, want, heard, autojunk=False).get_opcodes():
        if op != "equal" and joins & set(range(i - 1, j + 1)):
            a0, b0 = max(0, i - 2), min(len(said), j + 2)
            out.append(f"at {clock(said[min(i, len(said) - 1)]['start'])} the cut should say \"{' '.join(w['text'] for w in said[a0:b0])}\", but there \"{' '.join(heard[m:n]) or 'nothing'}\" was heard for "
                       f"\"{' '.join(want[i:j]) or 'nothing'}\". Move the cut to a pause, or have the user listen")
    return out


START = """---
format: 1920x1080
fps: 30
pause: 0.35
focus: 50 35
---

# Cut

`pause` is the longest silence left inside a part. `focus` is the point of the picture that stays when its shape does not fit the frame, in %.

## Keep

| file | words | zoom | why |
|---|---|---|---|

## Removed

| file | words | why |
|---|---|---|
"""


def cut_off(where, word, k, end, late):
    return f"{where}: ends at {end:.2f}s of {k} while \"{word}\" is still sounding, until about {late:.2f}s. End the row at {late + cuts.TAIL:.2f}s, or at another pause"


def cut(e, a):
    path = e.edit / "cut.md"
    if not path.is_file():
        path.write_text(START, encoding="utf-8")
        print(f"Wrote an empty {path}. Fill in both tables: `words` are numbers from `edit.py words`, such as 1-17, 23-40, or times such as 3.2s-8.5s. The order of the rows is the order of the film. Then run `cut` again.")
        return
    media, spoken = e.media(), e.load("words.json")
    source = path.read_bytes()
    text = source.decode("utf-8")
    head, rows = settings(text), tables(text)
    m = re.fullmatch(r"(\d+)\s*x\s*(\d+)", head.get("format", ""))
    if not m:
        die("cut.md: format must look like 1920x1080")
    size, fps, pause = (int(m[1]), int(m[2])), int(float(head.get("fps", 30))), float(head.get("pause", 0.35))
    focus = [float(v) for v in head.get("focus", "50 35").split()]
    if not rows.get("keep"):
        die("cut.md: the table under '## Keep' is empty")
    jobs, said, warn, kept, at = [], [], [], {}, 0
    for row in rows["keep"]:           # "1-17 +0.3s": the row ends with that much extra silence, if there is so much
        breath = re.search(r"\+\s*([\d.]+)\s*s?\s*$", row["words"])
        row["breath"] = float(breath[1]) if breath else 0
        row["words"] = row["words"][:breath.start()].rstrip(" ,") if breath else row["words"]
    for n, r in enumerate(rows["keep"], 1):
        k, where = r["file"].strip("`"), f"Keep, row {n}"
        src = e.file(media, k)
        if "w" not in media[k]:
            die(f"{where}: {k} has no picture. Voice without a picture belongs in the storyboard as the voiceover")
        zoom = float(r.get("zoom") or 1)
        mic, shift = voice_of(media, k)
        t = re.fullmatch(r"([\d.]+)s?\s*-\s*([\d.]+)s", r["words"])
        if t:
            pieces_, own = [(float(t[1]), float(t[2]))], []
            for i, w in enumerate(spoken.get(k, {}).get("words", []), 1):       # the words spoken in it count as kept
                if pieces_[0][0] <= (w["start"] + w["end"]) / 2 + shift <= pieces_[0][1]:
                    own.append((i, i))
                    if i in kept.setdefault(k, set()):
                        warn.append(f"{where}: word {i} of {k} is used twice")
                    kept[k].add(i)
            if not 0 <= pieces_[0][0] < pieces_[0][1] <= media[k]["length"] + 0.1:
                die(f"{where}: {r['words']} lies outside the file, which is {media[k]['length']:.1f}s long")
            r2, stop = rows["keep"][n] if n < len(rows["keep"]) else {}, pieces_[0][1]
            goes_on = r2.get("file", "").strip("`") == k and re.match(r"([\d.]+)s?\s*-", r2["words"]) and r2["words"].rstrip().endswith("s") and abs(float(re.match(r"[\d.]+", r2["words"])[0]) - stop) < 0.05
            if own and not goes_on:
                last = spoken[k]["words"][own[-1][1] - 1]
                late = cuts.still_sounding(last, stop - shift, spoken[k]["gaps"])
                if late:
                    warn.append(cut_off(where, last["text"], k, stop, late + shift))
        else:
            if k not in spoken:
                die(f"{where}: no words are known for {k}; run `words`, or give times such as 3.2s-8.5s")
            v = spoken[k]
            own = ranges(r["words"], len(v["words"]), where)
            for x, y in own:
                for i in range(x, y + 1):
                    if i in kept.setdefault(k, set()):
                        warn.append(f"{where}: word {i} of {k} is used twice")
                    kept[k].add(i)
            def beside(i, side):       # the last or first word of the row next to this one, if it is from the same file
                r2 = rows["keep"][i] if 0 <= i < len(rows["keep"]) else None
                if not r2 or r2["file"].strip("`") != k or r2["words"].rstrip().endswith("s"):
                    return None
                return ranges(r2["words"], len(v["words"]), where)[side][1 if side else 0]
            pieces_, hard = cuts.stretches(v["words"], own, v["gaps"], np.array(v["db"]), float(row_pause) if (row_pause := r.get("pause", "").strip().rstrip("s")) else pause, v["total"], beside(n - 2, -1), beside(n, 0))
            if r["breath"]:
                s1, t1 = pieces_[-1]
                quiet = next((b for g, b in v["gaps"] if g - 0.05 <= t1 <= b + 0.05), t1)
                more = min(r["breath"], max(0.0, quiet - cuts.LEAD - t1))
                pieces_[-1] = (s1, t1 + more)
                if more < r["breath"] - 0.05:
                    warn.append(f"{where}: only {more:.2f}s of silence follow, not {r['breath']:g}s")
            for x, y in own:
                nxt = v["words"][y]["start"] if y < len(v["words"]) else v["total"]
                lost = [q for q in cuts.unheard(v["words"], v["gaps"], v["total"]) if v["words"][y - 1]["end"] <= q[0] and q[1] <= nxt and q[1] - q[0] >= 0.3 and q[0] >= pieces_[-1][1]] if y == own[-1][1] else []
                for q in lost:
                    if y + 1 not in kept[k] and (n >= len(rows["keep"]) or beside(n, 0) == y + 1):
                        warn.append(f"{where}: a sound of {q[1] - q[0]:.1f}s at {clock(q[0])} of {k}, after word {y} (\"{v['words'][y - 1]['text']}\"), is left out. " + {True: "THERE IS A VOICE IN IT, so it may be a word: ask the user, or add it as a row in seconds", False: "No clear voice is in it: a breath, a noise, or a very soft end of that word",
                                                                                               None: "If it may be a word, add it as a row in seconds, or ask the user"}[cuts.has_voice(v, *q)])
            late = cuts.still_sounding(v["words"][own[-1][1] - 1], pieces_[-1][1], v["gaps"])
            if late and own[-1][1] not in hard and beside(n, 0) != own[-1][1] + 1:
                warn.append(cut_off(where, v["words"][own[-1][1] - 1]["text"], k, pieces_[-1][1], late))
            for i in hard:
                warn.append(f"{where}: no pause at word {i} (\"{v['words'][i - 1]['text']}\"), so the cut may be heard; listen there, or move the cut to a pause")
        _, k_scale = footage.cover(media[k], size, focus, zoom)
        if k_scale > 1.35:
            warn.append(f"{where}: the picture is enlarged {k_scale:.2f}x and will look soft; use less zoom")
        clockwise = []
        for s, t1 in pieces_:
            frames = max(2, round((t1 - s) * fps))
            jobs.append({"path": src, "file": k, "meta": media[k], "start": s + (shift if not t else 0), "frames": frames, "zoom": zoom, "focus": focus, "voice": mic, "shift": shift, "row": n, "first": at})
            s -= shift if t else 0              # from here on in the clock of the words
            clockwise.append((s, s + frames / fps, at / fps))
            at += frames
        if own:
            v = spoken[k]["words"]
            for x, y in own:
                for w in v[x - 1:y]:
                    mid = (w["start"] + w["end"]) / 2
                    s, t1, film = min(clockwise, key=lambda c: 0 if c[0] <= mid <= c[1] else min(abs(mid - c[0]), abs(mid - c[1])))
                    place = lambda q: round(film + min(max(q, s), t1) - s, 3)
                    # Whisper is often a little late after a pause; the measured end of the pause is where the word begins
                    i = v.index(w)
                    begins = next((b for g, b in spoken[k]["gaps"] if w["start"] - 0.35 < b < w["start"] and (not i or g > v[i - 1]["end"] - 0.15)), w["start"])
                    said.append({"text": w["text"], "line": n, "start": place(begins), "end": place(w["end"]), "sure": True, "from": [k, v.index(w) + 1]})
    for x, y in zip(said, said[1:]):
        y["start"] = max(y["start"], x["start"] + 0.01)
        x["end"] = max(x["start"] + 0.01, min(x["end"], y["start"]))
    # everything that is not kept needs a reason, so that the user can judge it
    reasons = {}
    for r in rows.get("removed", []):
        k = r["file"].strip("`")
        if k in spoken:
            for x, y in ranges(r["words"], len(spoken[k]["words"]), "Removed"):
                for i in range(x, y + 1):
                    reasons.setdefault(k, {})[i] = r["why"]
    removed, bad = [], []
    for k, v in spoken.items():
        gone = [i for i in range(1, len(v["words"]) + 1) if i not in kept.get(k, set())]
        both = [i for i in kept.get(k, set()) if i in reasons.get(k, {})]
        if both:
            bad.append(f"word {both[0]} of {k} is in both tables")
        run = []
        for i in gone + [10 ** 9]:
            why = reasons.get(k, {}).get(i)
            if run and (i != run[-1] + 1 or why != reasons.get(k, {}).get(run[-1])):
                a0, b0 = run[0], run[-1]
                line = " ".join(w["text"] for w in v["words"][a0 - 1:b0])
                if reasons.get(k, {}).get(a0):
                    removed.append({"file": k, "words": f"{a0}-{b0}", "text": line, "why": reasons[k][a0]})
                else:
                    bad.append(f"words {a0}-{b0} of {k} are neither kept nor explained under '## Removed': \"{line[:90]}\"")
                run = []
            run.append(i)
    if bad:
        print("\n".join(f"FIX   {b}" for b in bad))
        print("Nothing was cut.")
        sys.exit(1)
    # picture and sound
    small = tuple(round(v * 480 / min(size) / 2) * 2 for v in size)
    picture_file = e.work / "rough_picture.mp4"
    voices = sorted({j["voice"] for j in jobs})
    wavs = {v: footage.sound(e.ff, e.raw / media[v]["file"]) if media[v].get("audio") else np.zeros(1, np.float32) for v in voices}
    with ThreadPoolExecutor(2) as pool:
        picture = pool.submit(footage.cut_picture, e.ff, jobs, small, fps, picture_file, e.work, True)
        wav = pool.submit(footage.cut_sound, wavs, jobs, fps)
        picture.result(), wav.result()
    footage.run(e.ff, "-y", "-f", "f32le", "-ac", "1", "-ar", footage.RATE, "-i", "-", "-c:a", "pcm_s24le", e.work / "cut.wav", input=wav.result().tobytes())
    have = footage.frame_count(e.ff, picture_file)
    if have != at:
        die(f"the cut has {have} pictures instead of {at}; picture and voice would drift apart. Tell the user and look at {e.work}")
    clear = voice(e, jobs, fps)
    footage.run(e.ff, "-y", "-i", picture_file, "-i", e.edit / "voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                "-af", "loudnorm=I=-16:TP=-2", "-ar", "48000", "-c:a", "aac", "-movflags", "+faststart", e.edit / "rough.mp4")
    picture_file.unlink()
    before = sum(media[k]["length"] for k in {j["file"] for j in jobs})
    joins = [j["first"] / fps for j in jobs[1:]]
    key_ = hashlib.sha1(json.dumps([[j["file"], round(j["start"], 4), j["frames"], j["zoom"]] for j in jobs] + [size, fps, focus]).encode()).hexdigest()[:12]
    e.save("cut.json", {"key": key_, "source": hashlib.sha1(source).hexdigest()[:16], "preview": True, "size": size, "fps": fps, "frames": at, "length": at / fps, "before": before, "joins": joins, "focus": focus, "words": said, "removed": removed,
                        "parts": [{k: j[k] for k in ("file", "start", "frames", "first", "zoom", "row")} for j in jobs]})
    print("What the film says now. Read it as a listener would, does it still mean the same?\n")
    line, count = None, 0
    for w in said:
        count += 1
        if w["line"] != line or count > 14:
            line, count = w["line"], 0
            print(f"\n{clock(w['start']):>7}  ", end="")
        print(w["text"], end=" ")
    text_, last = [], None
    for w in said:
        text_ += ["\n\n" if last not in (None, w["line"]) else " " if last else "", w["text"]]
        last = w["line"]
    (e.edit / "spoken.md").write_text("".join(text_) + "\n", encoding="utf-8")
    print(f"\n\n{clock(before)} became {clock(at / fps)}, {len(joins)} cuts, {len(removed)} passages removed.")
    if said:
        warn += listen_again(e, said, a.language)
    for w in warn:
        print(f"CHECK {w}")
    if clear:
        print(f"Voice: speech stood {clear[0]:.0f} dB above the room before, {clear[1]:.0f} dB now. You cannot hear it: the user compares voice_before.m4a and voice_after.m4a in {e.edit}")
    print(f"Rough cut: {e.edit / 'rough.mp4'}, small on purpose")
    c = e.load("cut.json")
    if cut_ok(e, c):          # a later change inside an approved film is judged in its clips
        hand_over(e, c)
        print("The storyboard has the new word times. Next: its `build`, then `prepare`, then the clips that changed.")
    else:
        print("Give rough.mp4 to the user and WAIT. After their yes: `approve --dir VIDEO cut`")


# ---------- the presenter, the room and the voice ----------

GRADE = {"light": 0.93, "contrast": 1.08, "colour": 0.94, "warm": 0.02}


def cut_is_old(e, c):
    """Was cut.md changed after the cut was made? Its date is only asked where an older version left no hash."""
    if "source" in c:
        return c["source"] != hashlib.sha1((e.edit / "cut.md").read_bytes()).hexdigest()[:16]
    return (e.edit / "cut.md").stat().st_mtime > (e.work / "cut.json").stat().st_mtime + 1


def the_cut(e):
    c = e.load("cut.json", "cut")
    if cut_is_old(e, c):
        die("cut.md was changed after the last cut; run `cut` again")
    if not (e.work / "cut.wav").is_file():
        die("the cut's files are gone; run `cut` again")
    return c


def cut_ok(e, c):
    """Did the user approve this cut? Once the direction is approved, changes of the cut are judged in the clips."""
    state = e.load("status.json")
    return state.get("cut") == c["key"] or bool(state.get("approved"))


def need_ok(e, c):
    if not cut_ok(e, c):
        die("the user has not approved this cut yet. Give them edit/rough.mp4, and after their yes run `approve --dir VIDEO cut`. Nothing slow runs before that")


def full_cut(e, c):
    """The approved cut in full size, made once, from the originals. The same frames as in the rough cut."""
    out = e.work / "cut.mp4"
    if out.is_file() and (e.load("full.json").get("key") == c["key"] or "preview" not in c):
        return out
    media = e.media()
    jobs = [{**p, "path": e.file(media, p["file"]), "meta": media[p["file"]], "focus": c["focus"]} for p in c["parts"]]
    (e.work / "full.json").unlink(missing_ok=True)
    footage.cut_picture(e.ff, jobs, c["size"], c["fps"], out, e.work, keep=(e.work / "full", [part_key(p, c) for p in c["parts"]]))
    have = footage.frame_count(e.ff, out)
    if have != c["frames"]:
        die(f"the full-size cut has {have} pictures instead of {c['frames']}; picture and voice would drift apart. Tell the user and look at {e.work}")
    e.save("full.json", {"key": c["key"]})
    return out


def write_new(path, text):
    """Writes only what is new, so that file times say when something really changed."""
    if not path.is_file() or path.read_text(encoding="utf-8") != text:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def camera_file(e):
    return e.video / "storyboard" / "_work" / "camera.json"


def with_person(e, c):
    media = e.load("media.json")
    return [p for p in c["parts"] if media[p["file"]]["kind"] != "screen"]


def some_faces(e, c, parts=None):
    """Where the face is, about once a second, kept per part. Enough to place graphics before the whole footage is prepared."""
    import person as P
    known, out, fps, cutter = e.load("faces.json"), [], c["fps"], None
    parts = with_person(e, c) if parts is None else parts
    step = round(fps * max(1.0, c["length"] / 240))
    for p in parts:
        k = part_key(p, c)
        if k not in known:
            cutter = cutter or P.Cutter(e.root, "fast")
            known[k] = []
            for i in range(min(step, p["frames"]) // 2, p["frames"], step):
                where = P.face(cutter(next(P.read(e.ff, full_cut(e, c), c["size"], p["first"] + i, 1, fps))))
                if where:
                    known[k].append([i, *where])
        out += [[round((p["first"] + i) / fps, 2), *where] for i, *where in known[k]]
    e.save("faces.json", known)
    return out


def tell_face(faces):
    if faces:
        f = np.array(faces)[:, 1:]
        lo, hi = np.percentile(f, 5, axis=0), np.percentile(f, 95, axis=0)
        print(f"The face lies between x {lo[0]:.0f} and {hi[0] + hi[2]:.0f}, y {lo[1]:.0f} and {hi[1] + hi[3]:.0f} (% of the frame). Free for graphics: left of {lo[0] - 3:.0f}, right of {hi[0] + hi[2] + 3:.0f}, below {hi[1] + hi[3] + 3:.0f}")


def hand_words(e, c):
    if c["words"]:
        write_new(e.video / "storyboard" / "_work" / "words.json", json.dumps({"audio": str(e.edit / "voice.wav"), "duration": round(c["length"], 3), "words": c["words"]}, ensure_ascii=False, indent=0))


def hand_over(e, c, room=None):
    """What the storyboard needs from an approved cut: word times, the voice, and where the face is. Takes seconds, not minutes."""
    full_cut(e, c)
    hand_words(e, c)
    f = camera_file(e)
    old = json.loads(f.read_text(encoding="utf-8")) if f.is_file() else {}
    same = old.get("cut") == c["key"]
    if same and (room is None or "draft" in old or old.get("room") == room):
        return                                       # prepared footage in another room must not stand on the board
    faces = old["face"] if same else some_faces(e, c)
    write_new(f, json.dumps({"cut": c["key"], "length": c["length"], "fps": c["fps"], "room": room or old.get("room", "none"), "pieces": [], "draft": True, "face": faces}))
    tell_face(faces)


def plates(e, c, cutter=None):
    """The empty room for every camera position and zoom: {(file, zoom): picture}, and a warning if the camera moves."""
    import person as P
    from PIL import Image
    out, folder = {}, e.work / "plates"
    folder.mkdir(exist_ok=True)
    for f, z in sorted({(p["file"], p["zoom"]) for p in with_person(e, c)}):
        mine = [p for p in c["parts"] if (p["file"], p["zoom"]) == (f, z)]
        # one room for each recording and zoom: a changed cut must not change the room behind the beats it leaves alone
        saved = folder / f"{hashlib.sha1(json.dumps([f, z, e.load('media.json')[f]['stamp'], c['size'], c.get('focus')]).encode()).hexdigest()[:14]}.png"
        if not saved.is_file():
            cutter = cutter or P.Cutter(e.root)
            spots = [i for p in mine for i in range(p["first"], p["first"] + p["frames"])]
            spots = spots[::max(1, len(spots) // 16)][:16]
            got = [next(P.read(e.ff, e.work / "cut.mp4", c["size"], i, 1, c["fps"])) for i in spots]
            room, moved = P.plate(got, [cutter(g) for g in got])
            if moved > 6:
                print(f"CHECK the camera moves in {f}, so its empty room is only roughly right; use a colour or a strongly blurred room")
            Image.fromarray(room).save(saved)
        out[(f, z)] = np.asarray(Image.open(saved).convert("RGB"))
    return out


def room_kind(e, name, size):
    import person as P
    if name in P.ROOMS or re.fullmatch(r"#[0-9a-fA-F]{6}", name):
        return name
    f = Path(name) if Path(name).is_file() else e.video / name
    if not f.is_file():
        die(f"--room is {', '.join(P.ROOMS)}, a colour such as #0677B9, or a picture file")
    from PIL import Image, ImageOps
    return np.asarray(ImageOps.fit(Image.open(f).convert("RGB"), tuple(size), Image.LANCZOS))


def rooms(e, a):
    """The same moment in several rooms, to choose from."""
    import person as P
    from PIL import Image, ImageDraw
    from frames import font
    c = the_cut(e)
    need_ok(e, c)
    full_cut(e, c)
    names = [n.strip() for n in (a.rooms or "real,dim,soft").split(",")]
    kinds = [room_kind(e, n, c["size"]) for n in names]
    size, at = c["size"], min(c["frames"] - 1, round(a.at * c["fps"]))
    part = next(p for p in c["parts"] if p["first"] <= at < p["first"] + p["frames"])
    cutter = P.Cutter(e.root)
    f = next(P.read(e.ff, e.work / "cut.mp4", size, at, 1, c["fps"]))
    room, al = plates(e, c, cutter).get((part["file"], part["zoom"])), cutter(f)
    if room is None:
        die(f"at {a.at:g}s the film shows a screen recording; choose a moment with the presenter")
    me = P.tone(P.pure(f, al), **GRADE)
    cells = [("as filmed", f)] + [(n, P.tone(f, **GRADE) if n == "real" else P.lay(me, P.tight(al), P.dress(room, k))) for n, k in zip(names, kinds)]
    cols = 2 if size[0] > size[1] else 4
    w = 1540 // cols - 4
    h = round(w * size[1] / size[0])
    page = Image.new("RGB", (cols * (w + 4), -(-len(cells) // cols) * (h + 24)), "#222222")
    pen = ImageDraw.Draw(page)
    for i, (n, im) in enumerate(cells):
        x, y = i % cols * (w + 4), i // cols * (h + 24)
        page.paste(Image.fromarray(im).resize((w, h), Image.LANCZOS), (x, y + 22))
        pen.text((x + 4, y + 2), f"{chr(65 + i)}: {n}" + (f", {P.ROOMS[n][4]}" if n in P.ROOMS else ""), fill="white", font=font(14))
    page.save(e.edit / "rooms.jpg", quality=90)
    print(f"{e.edit / 'rooms.jpg'}: look at the edges of the hair and the hands, then show it to the user")


def quieter(x, rate, most=14):
    """Takes the room out of a voice: the room's spectrum is learned from the quietest moments of the same recording."""
    from scipy.signal import istft, stft
    n, hop, size = 1024, 256, 60 * rate // 256 * 256                  # a minute at a time, so that an hour of footage fits in memory
    spots = range(0, len(x), size)
    change = lambda w: stft(w, rate, nperseg=n, noverlap=n - hop)[2]
    loud = [(np.abs(change(x[i:i + size])[4:]) ** 2).sum(0) for i in spots]
    heard = np.concatenate(loud)
    heard = heard[heard > 1e-13]                                      # silence put in by a recorder says nothing about the room
    if not len(heard):
        return x
    limit = np.percentile(heard, 8)
    quiet = np.concatenate([(np.abs(change(x[i:i + size])[:, (q > 1e-13) & (q <= limit)]) ** 2) for i, q in zip(spots, loud)], axis=1)
    room = np.median(quiet, axis=1, keepdims=True) * 1.44 + 1e-14      # median of noise power to its mean
    out, edge = np.zeros_like(x), 8 * n
    for i in spots:
        a = max(0, i - edge)
        z = change(x[a:i + size + edge])
        calm = ndimage.uniform_filter(np.abs(z) ** 2, (3, 5))          # single specks would ring
        gain = np.sqrt(np.clip(1 - 2.0 * room / (calm + 1e-14), 10 ** (-most / 10), 1))
        y = istft(z * ndimage.uniform_filter(gain, (3, 3)), rate, nperseg=n, noverlap=n - hop)[1][i - a:i - a + size]
        out[i:i + len(y)] = y[:len(x) - i]
    return out


def loudness(x, rate):
    """The level twenty times a second, in dB."""
    n = rate // 20
    return 20 * np.log10(np.sqrt((x[:len(x) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-9)


def level(x, rate, high, most=6, share=0.8):
    """Rides the volume as a hand on the fader would: over whole phrases, so quiet sentences come up and words keep their shape."""
    n, d = rate // 20, loudness(x, rate)
    talk = (d > high - 18).astype(float)                              # pauses do not count and are not raised on their own
    around = lambda v: ndimage.gaussian_filter1d(v, 16, mode="nearest")           # about a second and a half
    power = around(talk * 10 ** (d / 10)) / (around(talk) + 1e-6)
    now = 10 * np.log10(power + 1e-9)
    goal = np.median(now[talk > 0]) if talk.any() else high
    gain = np.clip((goal - now) * share, -most, most) * np.clip(around(talk) * 4, 0, 1)
    return (x * 10 ** (np.interp(np.arange(len(x)), (np.arange(len(gain)) + 0.5) * n, gain) / 20)).astype(np.float32)


def stands_out(x):
    """How far speech stands above the pauses, in dB, and the level of speech."""
    d = loudness(x, footage.RATE)
    return float(np.median(d[d > np.percentile(d, 70)]) - np.median(d[d < np.percentile(d, 8)])), float(np.percentile(d, 85))


def clean(e, media, k):
    """One recording with rumble and room noise out and an even level, made once from the whole of it. The cut is taken from this:
    a word keeps its sound when the cut around it changes, so the other beats stay as the user approved them."""
    folder, path = e.work / "clean", e.raw / media[k]["file"]
    spoken = e.load("words.json")
    said = [(w["start"], w["end"]) for w in next((v["words"] for m, v in spoken.items() if voice_of(media, m)[0] == k), [])]
    recipe = hashlib.sha1(json.dumps([1, media[k]["stamp"], said[:1], said[-1:], len(said)]).encode()).hexdigest()[:10]
    out = folder / f"{k}_{recipe}.wav"
    if out.is_file():
        return footage.sound(e.ff, out)
    x = footage.sound(e.ff, path)
    if np.abs(x).max(initial=0) < 1e-4:
        return x
    d = loudness(x, footage.RATE)
    at = (np.arange(len(d)) + 0.5) / 20
    talk = np.zeros(len(d), bool)
    for s, t in said:
        talk |= (at >= s) & (at <= t)          # words are on the clock of the recording they were heard in
    high = float(np.percentile(d[talk] if talk.sum() > 20 else d, 85))        # by the words, because a recording can be mostly pauses
    if not said:
        high = max(high, -45)                                         # a recording without speech is not raised to the level of speech
    lift = 10 ** ((-20 - high) / 20)                                  # speech to the level the tools below expect
    chain = "highpass=f=85,acompressor=threshold=-20dB:ratio=2:attack=10:release=200,alimiter=limit=0.8:level=disabled"
    folder.mkdir(exist_ok=True)
    for old in folder.glob(f"{k}_*.wav"):
        old.unlink()
    tmp = out.with_suffix(".part.wav")
    footage.run(e.ff, "-y", "-f", "f32le", "-ac", "1", "-ar", footage.RATE, "-i", "-", "-af", chain, "-c:a", "pcm_s24le", tmp, input=level(quieter(x * lift, footage.RATE), footage.RATE, -20).tobytes())
    y = footage.sound(e.ff, tmp)
    if abs(len(y) - len(x)) > 480:
        die("cleaning changed the length of the voice; do not use it, tell the user")
    tmp.replace(out)
    return y


def voice(e, parts, fps):
    """voice.wav: the cut, from the cleaned recordings. Returns how far speech stands above the room before and after, or None for silence."""
    media, x, out = e.media(), footage.sound(e.ff, e.work / "cut.wav"), e.edit / "voice.wav"
    if np.abs(x).max() < 1e-4:
        shutil.copy2(e.work / "cut.wav", out)
        for name in ("voice_before.m4a", "voice_after.m4a"):
            (e.edit / name).unlink(missing_ok=True)
        return None
    jobs = [{**p, "voice": (v := voice_of(media, p["file"]))[0], "shift": v[1]} for p in parts]
    wavs = {k: clean(e, media, k) if media[k].get("audio") else np.zeros(1, np.float32) for k in sorted({j["voice"] for j in jobs})}
    y = footage.cut_sound(wavs, jobs, fps)
    footage.run(e.ff, "-y", "-f", "f32le", "-ac", "1", "-ar", footage.RATE, "-i", "-", "-c:a", "pcm_s24le", out, input=y.tobytes())
    n = 12 * footage.RATE
    for name, w in (("voice_before.m4a", x), ("voice_after.m4a", y)):
        footage.run(e.ff, "-y", "-f", "f32le", "-ac", "1", "-ar", footage.RATE, "-i", "-", "-af", "loudnorm=I=-16:TP=-2", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", e.edit / name, input=w[:n].astype(np.float32).tobytes())
    return stands_out(x)[0], stands_out(y)[0]


def storyboard_file(e):
    return e.video / "storyboard" / "_work" / "storyboard.json"


def the_room(e, name):
    """The room that was asked for now or before; remembered for `board` and `prepare`."""
    state, f = e.load("status.json"), camera_file(e)
    old = json.loads(f.read_text(encoding="utf-8")).get("room") if f.is_file() else None
    room = name or state.get("room") or old or "none"
    if state.get("room") != room:
        state["room"] = room
        e.save("status.json", state)
    return room


def prepare(e, a):
    import person as P
    c = the_cut(e)
    need_ok(e, c)
    full_cut(e, c)
    if not (e.edit / "voice.wav").is_file() or (e.edit / "voice.wav").stat().st_mtime < (e.work / "cut.wav").stat().st_mtime:
        voice(e, c["parts"], c["fps"])
    hand_words(e, c)
    plan, words, f = storyboard_file(e), e.video / "storyboard" / "_work" / "words.json", camera_file(e)
    if not plan.is_file():
        die("there is no storyboard yet, and `prepare` makes only what it shows; write it and run its `build` first")
    if words.is_file() and plan.stat().st_mtime < words.stat().st_mtime:
        die("the cut changed after the storyboard was built, so its times are old; run the storyboard's `build` first")
    film = json.loads(plan.read_text(encoding="utf-8"))
    needs = camera.needed(film, c)
    a.room = the_room(e, a.room)
    kind = None if a.room == "none" else room_kind(e, a.room, c["size"])
    if kind is None and any({"room", "empty"} & set(n["kinds"]) for n in needs):
        die("the storyboard shows the presenter's room; say which one: `prepare --room dim`, soft, real, a colour or a picture")
    now = needs
    if a.beats:
        asked = {n for part in a.beats.split(",") for n in (lambda m: range(int(m[1]), int(m[2] or m[1]) + 1) if m else die("--beats needs numbers such as 1-4,7"))(re.fullmatch(r"\s*(\d+)(?:-(\d+))?\s*", part))}
        now = [n for n in needs if n["n"] in asked]

    def rooms_():
        if isinstance(kind, np.ndarray) or kind.startswith("#"):
            blank = np.zeros((c["size"][1], c["size"][0], 3), np.uint8)
            return {(p["file"], p["zoom"]): P.dress(blank, kind) for p in with_person(e, c)}
        out = {k: P.dress(v, kind) for k, v in plates(e, c).items()}
        return {k: P.tone(v, **GRADE) for k, v in out.items()} if kind == "real" else out
    look = hashlib.sha1(kind.tobytes()).hexdigest()[:14] if isinstance(kind, np.ndarray) else a.room
    pieces_ = camera.Pieces(e, c, GRADE, look, rooms_, {p["file"] for p in with_person(e, c)}, a.fine)
    rough = some_faces(e, c)

    def tell():
        """Written after every beat, so that a clip can be rendered as soon as its own footage is there."""
        made = pieces_.index(needs)
        track, there = pieces_.track(needs)
        faces = sorted(track + [x for x in rough if not any(s <= x[0] * c["fps"] < t for s, t in there)])
        data = {"cut": c["key"], "length": c["length"], "fps": c["fps"], "room": a.room, "pieces": made, "face": faces}
        if len(made) < sum(len(n["kinds"]) for n in needs):
            data["draft"] = True
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(data), encoding="utf-8")
        tmp.replace(f)
        return data
    with Job(e.work, "preparing the presenter's footage") as job:
        camera.run(pieces_, now, tell, job)
    if "draft" not in tell():
        pieces_.tidy(needs)
        print(f"The footage of all {len(needs)} beats with the presenter is ready. The clips can be rendered now.")
    else:
        print("The footage of these beats is ready, and their clips can be rendered. Run `prepare` without --beats for the rest.")


# ---------- screen recordings and extra footage ----------

def activity(e, a):
    media = e.media()
    path, m = e.file(media, a.id), media[a.id]
    from frames import probe
    import person as P
    w = 320
    h = round(w * m["h"] / m["w"] / 2) * 2
    raw = footage.run(e.ff, "-i", path, "-an", "-vf", f"fps=5,scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-")
    f = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)
    print("Boxes are x y width height in % of the recording; they fit `view-to` and --crop. One line for each stretch in which something changes.\n")
    shown = []
    for s, t in m["acts"]:
        part = f[int(s * 5):int(t * 5) + 2]
        moved = (np.abs(np.diff(part, axis=0)) > 12).sum(0)
        ys, xs = np.where(moved > 0)
        if len(ys) < 3:
            continue
        x0, x1, y0, y1 = *np.percentile(xs, [2, 98]), *np.percentile(ys, [2, 98])
        box = [round(100 * v) for v in (x0 / w, y0 / h, max(4, x1 - x0) / w, max(4, y1 - y0) / h)]
        size = "nearly everything (page change or scrolling)" if box[2] * box[3] > 5000 else ""
        print(f"- {clock(s)}-{clock(t)}  box {' '.join(map(str, box))}  {size}")
        shown.append((s + t) / 2)
    idle = m["length"] - sum(t - s for s, t in m["acts"])
    print(f"\nNothing changes for {idle:.1f}s of {m['length']:.1f}s; leave those stretches out or play them faster.")
    shots = grab_all(e.ff, path, shown[:12], width=700)
    if shots:
        s = sheet(shots, e.work / f"activity_{a.id}.jpg")
        print(f"Look at {s['file']}: about {s['tokens']} tokens. Anything private in it must be cut, cropped or blurred.")


def box4(text, what):
    v = [float(x) for x in re.findall(r"[\d.]+", text or "")]
    if len(v) != 4 or v[0] + v[2] > 100.01 or v[1] + v[3] > 100.01 or min(v[2:]) <= 0:
        die(f'{what} is "x y width height" in % of the picture')
    return v


def clip(e, a):
    """A piece of a recording, ready to be a `video` layer."""
    media = e.media()
    path, m = e.file(media, a.id), media[a.id]
    if not re.fullmatch(r"video_[a-z0-9_]+\.mp4", a.name) or a.name in ("video_camera.mp4", "video_room.mp4", "video_empty.mp4"):
        die("name it like video_search.mp4 (video_camera.mp4, video_room.mp4 and video_empty.mp4 are taken)")
    if not 0 <= a.start < a.end <= m["length"] + 0.05:
        die(f"--from and --to must lie within the recording, which is {m['length']:.1f}s long")
    x, y, w, h = box4(a.crop, "--crop") if a.crop else m["area"]
    fps, vf = (e.load("cut.json") or {}).get("fps", 30), []
    px = lambda v, side: int(v / 100 * side // 2 * 2)
    graph, last = [], "0:v"
    for i, b in enumerate(a.blur or []):       # blurred before cropping, so that boxes are always those of the whole recording
        spot, _, when = b.partition("@")
        bx, by, bw, bh = box4(spot, "--blur")
        t = re.fullmatch(r"([\d.]+)-([\d.]+)", when.strip()) if when else None
        if when and not t:
            die('--blur takes "x y w h", or "x y w h@2-5" for the seconds of the recording in which it is needed')
        on = f":enable='between(t,{max(0, float(t[1]) - a.start)},{float(t[2]) - a.start})'" if t else ""
        area = f"crop={px(bw, m['w'])}:{px(bh, m['h'])}:{px(bx, m['w'])}:{px(by, m['h'])}"
        k = max(8, px(min(bw, bh), min(m["w"], m["h"])) // 6)
        graph.append(f"[{last}]split[k{i}][s{i}];[s{i}]{area},scale=iw/{k}:-2:flags=area,scale={px(bw, m['w'])}:{px(bh, m['h'])}:flags=bilinear[b{i}];[k{i}][b{i}]overlay={px(bx, m['w'])}:{px(by, m['h'])}{on}[v{i}]")
        last = f"v{i}"
    wide, high = px(w, m["w"]), px(h, m["h"])
    k = min(1, 1920 / wide, 1920 / high)
    graph.append(f"[{last}]crop={wide}:{high}:{px(x, m['w'])}:{px(y, m['h'])},setpts=PTS/{a.speed:g},fps={fps},scale={int(wide * k // 2 * 2)}:{int(high * k // 2 * 2)}:flags=lanczos,setsar=1[out]")
    out = e.video / "storyboard" / "assets" / a.name
    out.parent.mkdir(parents=True, exist_ok=True)
    footage.run(e.ff, "-y", "-ss", a.start, "-t", a.end - a.start, "-i", path, "-filter_complex", ";".join(graph), "-map", "[out]", "-an", "-c:v", "libx264", "-preset", "fast", "-crf", "15", "-g", fps, "-pix_fmt", "yuv420p", out)
    n = footage.frame_count(e.ff, out)
    made = e.load("clips.json")
    made[a.name] = {"file": a.id, "from": a.start, "to": a.end, "speed": a.speed, "crop": [x, y, w, h], "blur": a.blur or []}
    e.save("clips.json", made)
    shots = grab_all(e.ff, out, [n / fps * (i + 0.5) / 8 for i in range(8)], width=700)
    s = sheet(shots, e.work / f"clip_{Path(a.name).stem}.jpg")
    print(f"{out}: {n / fps:.2f}s, {int(wide * k // 2 * 2)}x{int(high * k // 2 * 2)}, shape {wide / high:.2f}. Look at {s['file']} for anything private, about {s['tokens']} tokens. Then add it to the Assets table of the storyboard.")


# ---------- direction board ----------

def direction_key(e):
    h = hashlib.sha1()
    for f in (e.edit / "cut.md", e.edit / "direction.md"):
        h.update(f.read_bytes())
    return h.hexdigest()[:16]


def stand_ins(e, c, film, name):
    """The presenter at the one moment each beat's still shows: seconds of work instead of the whole footage."""
    import person as P
    from PIL import Image
    used = {l["content"] for b in film["beats"] for l in b["layers"] if l["kind"] == "camera"}
    if not used:
        return
    if name == "none" and used & {"room", "empty"}:
        die(f"the storyboard uses the camera layers {', '.join(sorted(used & {'room', 'empty'}))}; say which room: `board --dir VIDEO --room dim`, soft, real, a colour or a picture")
    kind = None if name == "none" else room_kind(e, name, c["size"])
    folder, stamp = camera_file(e).parent / "draft", json.dumps([c["key"], name, GRADE])
    if not (folder / "stamp").is_file() or (folder / "stamp").read_text(encoding="utf-8") != stamp:
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir(parents=True)
        (folder / "stamp").write_text(stamp, encoding="utf-8")
    (W, H), fps, cutter, rooms_, talking = c["size"], c["fps"], None, None, {p["first"] for p in with_person(e, c)}
    for b in film["beats"]:
        want = {l["content"] for l in b["layers"] if l["kind"] == "camera"}
        first, last = round(b["start"] * fps), round(b["end"] * fps)
        at = min(last - 1, max(first, round(b["poster"] * fps)), c["frames"] - 1)          # the same moment as `still` in film.py
        files = {k: folder / f"camera_{k}_{at:06d}.png" for k in want}
        if all(f.is_file() for f in files.values()):
            continue
        part = next(p for p in c["parts"] if p["first"] <= at < p["first"] + p["frames"])
        f = next(P.read(e.ff, full_cut(e, c), (W, H), at, 1, fps))
        main = P.tone(f, **GRADE)
        got = {"main": main, "room": main, "empty": main, "person": np.zeros((H, W, 4), np.uint8)}
        if part["first"] in talking and want - {"main"}:
            cutter = cutter or P.Cutter(e.root)
            al = cutter(f)
            me = P.tone(P.pure(f, al), **GRADE)
            got["person"] = np.dstack([me, (P.tight(al) * 255).astype(np.uint8)])
            if kind is not None:
                if rooms_ is None:
                    rooms_ = {k: P.dress(v, kind) for k, v in plates(e, c, cutter).items()}
                    if isinstance(kind, str) and kind == "real":
                        rooms_ = {k: P.tone(v, **GRADE) for k, v in rooms_.items()}
                got["empty"] = np.asarray(rooms_[(part["file"], part["zoom"])])
                got["room"] = P.lay(me, P.tight(al), got["empty"])
        for k, path in files.items():
            Image.fromarray(got[k]).save(path, compress_level=1)


def board(e, a):
    """Everything between a written storyboard and the page for the user."""
    import html
    import os
    from PIL import Image
    c, text = the_cut(e), e.edit / "direction.md"
    need_ok(e, c)
    room = the_room(e, a.room)
    hand_over(e, c, room)
    if not (e.video / "storyboard" / "storyboard.md").is_file():
        die("write storyboard/storyboard.md first, with the storyboard flow")
    if neighbour("storyboard.py", "build", "--dir", e.video / "storyboard"):
        die("solve the FIX lines above in storyboard.md, then run `board` again")
    film = json.loads(storyboard_file(e).read_text(encoding="utf-8"))
    stand_ins(e, c, film, room)
    if neighbour("produce.py", "stills", "--dir", e.video / "production"):
        die("some pictures are not complete; solve the FIX lines above, then run `board` again")
    shots = []
    for b in film["beats"]:
        f = e.video / "production" / "_work" / "stills" / f"beat_{b['n']:02d}.png"
        if f.is_file():
            shots.append((b["n"], b["title"], Image.open(f).convert("RGB")))
    per = 6 if film["size"][0] >= film["size"][1] else 8
    for old in e.work.glob("stills_*.jpg"):
        old.unlink()
    for i in range(0, len(shots), per):
        s = sheet([(0, im) for _, _, im in shots[i:i + per]], e.work / f"stills_{i // per + 1}.jpg", labels=[f"{n}. {t}" for n, t, _ in shots[i:i + per]])
        print(f"Look at {s['file']}: about {s['tokens']} tokens")
    if not text.is_file():
        print(f"Solve what collides, is cut off or covers a face. Then write {text} (references/edit_direction.md shows its parts) and run `board` again; pictures that did not change are kept.")
        return
    rel = lambda f: os.path.relpath(f, e.edit).replace(os.sep, "/") + f"?{int(f.stat().st_mtime)}"
    stills = []
    for b in film["beats"]:
        f = e.video / "production" / "_work" / "stills" / f"beat_{b['n']:02d}.png"
        if f.is_file():
            stills.append({"src": rel(f), "n": b["n"], "title": b["title"], "at": clock(b["start"]), "scene": b["scene"], "say": " ".join(w for w, _ in b["words"])})
    if not stills:
        die("no key frames yet; run the render flow's `stills` first")
    data = {"title": film["title"], "before": c["before"], "after": c["length"], "removed": c["removed"], "words": c["words"], "palette": film["palette"], "fonts": film["fonts"],
            "stills": stills, "shape": film["size"], "text": text.read_text(encoding="utf-8"),
            "rooms": rel(e.edit / "rooms.jpg") if (e.edit / "rooms.jpg").is_file() else "", "rough": rel(e.edit / "rough.mp4"),
            "sound": [rel(e.edit / f) for f in ("voice_before.m4a", "voice_after.m4a") if (e.edit / f).is_file()],
            "need": (e.edit / "footage_needed.md").read_text(encoding="utf-8") if (e.edit / "footage_needed.md").is_file() else ""}
    page = (Path(__file__).with_name("edit_board.html")).read_text(encoding="utf-8").replace("__TITLE__", html.escape(film["title"])).replace("__DATA__", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    (e.edit / "direction.html").write_text(page, encoding="utf-8")
    state = e.load("status.json")
    state["shown"] = direction_key(e)
    e.save("status.json", state)
    cam = json.loads(camera_file(e).read_text(encoding="utf-8"))
    print(f"{e.edit / 'direction.html'}: {len(stills)} key frames. If the pictures are right, give it to the user and WAIT for their answer.")
    if "draft" in cam or cam.get("room") != room:
        print("While they look, run `prepare --dir VIDEO` in the background: it makes the footage for the film, which takes minutes.")


def only_cut(e, c):
    """The approved cut is all the user wants: full size, with the cleaned voice."""
    out = e.video / "final_cut.mp4"
    if not (e.edit / "voice.wav").is_file():
        voice(e, c["parts"], c["fps"])
    footage.run(e.ff, "-y", "-i", full_cut(e, c), "-i", e.edit / "voice.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5", "-ar", "48000",
                "-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out)
    print(f"{out}: the approved cut in full size with the cleaned voice. For graphics, a new room, music or subtitles later, run `approve cut` without --only and go on with step 4.")


def approve(e, a):
    if a.what == "cut":
        c, state = the_cut(e), e.load("status.json")
        state["cut"] = c["key"]
        e.save("status.json", state)
        if a.only:
            print("Cut approved. Making it in full size.", flush=True)
            return only_cut(e, c)
        print("Cut approved. Making it in full size and looking for the face.", flush=True)
        hand_over(e, c)
        print("Next: `rooms` if the background may change, then the storyboard and the direction board (step 4).")
        return
    if not (e.edit / "direction.md").is_file():
        die("there is no edit/direction.md, so there is nothing to approve yet")
    state = e.load("status.json")
    if state.get("shown") != direction_key(e):
        die("cut.md or direction.md changed since the board was made; run `board` again and show it to the user")
    state["approved"] = state["shown"]
    e.save("status.json", state)
    print(f"""Direction approved. Next: the whole storyboard, then the sample in the render flow.
A good moment for a new conversation: everything needed is in files, and a long conversation is read again at every step.
Tell the user they can start one with: Continue the video in {e.video} with the video-studio skill, flow edit. Run its `next` command first.""")


def check(e, a):
    media, bad, look = e.media(), [], []
    for k, v in media.items():
        f = e.raw / v["file"]
        if not f.is_file():
            bad.append(f"{k}: {v['file']} is gone from raw/")
        elif [f.stat().st_size, int(f.stat().st_mtime)] != v["stamp"]:
            bad.append(f"{k}: {v['file']} changed since `sort`")
    new = {f.relative_to(e.raw).as_posix() for f in e.raw.rglob("*") if f.is_file() and not f.name.startswith(".")} - {v["file"] for v in media.values()}
    if new:
        bad.append(f"new files in raw/: {', '.join(sorted(new))}; run `sort`")
    c, cam = e.load("cut.json"), e.video / "storyboard" / "_work" / "camera.json"
    if c and cam.is_file() and json.loads(cam.read_text(encoding="utf-8"))["cut"] != c["key"]:
        bad.append("the footage was prepared from an older cut; run `prepare` again")
    elif c and cam.is_file() and "draft" in json.loads(cam.read_text(encoding="utf-8")):
        look.append("the footage is prepared only for the direction board; run `prepare` before the clips")
    if c and cut_is_old(e, c):
        bad.append("cut.md is newer than the cut; run `cut`")
    sb, talk = e.video / "storyboard" / "_work" / "storyboard.json", e.edit / "voice.wav"
    if sb.is_file() and talk.is_file():      # every beat is judged as a clip of its own: one that stops inside a word sounds broken
        x = footage.sound(e.ff, talk)
        db = lambda w: 20 * np.log10(np.sqrt((w ** 2).mean()) + 1e-9)
        high = stands_out(x)[1]
        ws = (c or {}).get("words", [])
        loud = lambda t: db(x[max(0, round(t * footage.RATE) - footage.RATE // 12):round(t * footage.RATE)]) > high - 14
        quiet = [(n["start"], w["text"]) for w, n in zip(ws, ws[1:]) if n["start"] > 0.1 and not loud(n["start"])]      # a beat ends where the next word begins; only places that pass this very check
        for b in json.loads(sb.read_text(encoding="utf-8"))["beats"][:-1]:
            i = round(b["end"] * footage.RATE)
            if footage.RATE < i <= len(x) and loud(b["end"]):
                near = sorted(sorted(quiet, key=lambda q: abs(q[0] - b["end"]))[:3])
                at = ". It can end " + ", ".join(f'after "{t}" (at {s:.1f}s)' for s, t in near) if near else ""
                look.append(f"beat {b['n']} ends at {b['end']:.1f}s while the voice is still speaking; move words to or from the next beat, so that they part at a pause{at}")
    state = e.load("status.json")
    if c and not cut_ok(e, c):
        look.append("the user has not approved the cut as it is now")
    if (e.edit / "direction.md").is_file() and state.get("approved") != direction_key(e):
        look.append("the user has not approved the direction as it is now")
    need = e.edit / "footage_needed.md"
    for name in re.findall(r"^\|\s*`?((?:pickups/)?[\w.-]+\.(?:mov|mp4|m4a|wav|jpg|png))`?\s*\|", need.read_text(encoding="utf-8") if need.is_file() else "", re.M):
        if not any(v["file"].endswith(name.split("/")[-1]) for v in media.values()):
            look.append(f"{name} was asked for and is not there; its fallback is used")
    if storyboard_file(e).is_file():        # what would stop the clips
        r = neighbour("produce.py", "check", "--gaps", "--dir", e.video / "production", quiet=True)
        if r.returncode:
            bad.append(f"the film: {r.stderr.strip().removeprefix('ERROR: ')}")
        kinds = {}
        for line in filter(None, r.stdout.splitlines()):
            n, _, what = line.partition("\t")
            kinds.setdefault(what, []).append(n)
        for what, beats in kinds.items():
            soon = "presenter's footage" in what and (not cam.is_file() or "draft" in json.loads(cam.read_text(encoding="utf-8")))       # not made yet is no mistake
            (look if soon else bad).append(f"beat{'s' * (len(set(beats)) > 1)} {', '.join(dict.fromkeys(beats))}: {what}")
    print("\n".join([f"FIX   {b}" for b in bad] + [f"CHECK {x}" for x in look]) or "Everything fits together.")
    sys.exit(bool(bad))


def tidy(e, a):
    """The footage made for the film. cut.mp4 stays: a thumbnail is made from it."""
    if not (e.video / "production" / "final.mp4").is_file():
        die("the film is not finished, so its footage is still needed")
    assets = e.video / "storyboard" / "assets"
    clean_up([(e.work / "outline", "the outlines of the person, minutes to cut out again"), (e.work / "full", "the parts of the full-size cut, about a minute"),
              (e.work / "clean", "the cleaned recordings, seconds"), (e.video / "storyboard" / "_work" / "draft", "the presenter on the board's stills, seconds"),
              (assets / "camera", "the presenter's footage, needed to draw a beat again; `prepare` makes it"),
              *[(assets / name, "footage from an earlier version, as long as the film; needed to draw a beat again") for name in camera.OLD]], a.yes)
    neighbour("produce.py", "clean", "--dir", e.video / "production", *(["--yes"] if a.yes else []))


def start(e, a):
    """Sorting and listening in one step."""
    sort(e, a)
    if speech(e.media()):
        words(e, a)


def next_step(e, a):
    """Where the video stands, in a few lines, for somebody who knows nothing about it."""
    media, state, v = e.load("media.json"), e.load("status.json"), e.video
    done, todo, read = [], None, []
    refs = [k for k, m in media.items() if m["kind"] == "reference"]
    style = next(iter(sorted((v / "reference").rglob("video_style.md"))), None) if (v / "reference").is_dir() else None
    c, cut_md, plan, made = e.load("cut.json"), e.edit / "cut.md", v / "storyboard" / "storyboard.md", v / "production" / "_work" / "status.json"
    if media:
        done.append(f"{len(media)} raw files sorted" + (f"; reference style in {style}" if style else ""))
    if c:
        done.append(f"cut: {clock(c['before'])} became {clock(c['length'])}, {c['size'][0]}x{c['size'][1]}" + (", approved" if cut_ok(e, c) else ", not approved yet"))
    if state.get("room", "none") != "none":
        done.append(f"room: {state['room']}")
    film = json.loads(storyboard_file(e).read_text(encoding="utf-8")) if storyboard_file(e).is_file() else {}
    if film:
        done.append(f"storyboard: {len(film['beats'])} beats" + (" (a sample)" if film.get("sample") else ""))
    cam = json.loads(camera_file(e).read_text(encoding="utf-8")) if camera_file(e).is_file() else {}
    approved = (e.edit / "direction.md").is_file() and cut_md.is_file() and state.get("approved") == direction_key(e)
    if state.get("approved"):
        done.append("direction approved" + ("" if approved else ", but cut.md or direction.md changed after that"))
    if not media:
        todo = "step 2: `start`"
    elif refs and not style:
        todo = "step 2: study the reference with the topic flow, `--style-only`"
    elif not c:
        todo, read = "step 3: write edit/cut.md and run `cut`", [e.edit / "footage.md", e.edit / "transcript.md"]
    elif cut_is_old(e, c):
        todo = "step 3: cut.md is newer than the cut; run `cut`"
    elif not cut_ok(e, c):
        todo = "step 3: the user has to approve edit/rough.mp4, then `approve cut`"
    elif (v / "final_cut.mp4").is_file() and not plan.is_file():
        todo = "nothing, final_cut.mp4 is the result; for graphics, a new room or music go on with step 4"
    elif not plan.is_file() or not state.get("approved"):
        todo, read = "step 4: storyboard and direction board" + ("; the board was shown, its approval is open" if state.get("shown") else ""), [e.edit / "spoken.md", style, plan, e.edit / "direction.md"]
    elif film.get("sample"):
        todo, read = "step 5: the remaining beats of the storyboard", [e.edit / "spoken.md", plan, e.edit / "direction.md", style]
    elif "draft" in cam or cam.get("cut") != c["key"]:
        todo = "step 5: `prepare`, in the background"
    elif not made.is_file():
        todo = "step 6: the sample clips, with the render flow"
    elif (v / "production" / "final.mp4").is_file():
        todo = "nothing, final.mp4 is there; for a change see the table in step 6"
    else:
        todo = "step 6: go on in the render flow"
    print(f"{v}\n" + "\n".join(f"- {d}" for d in done))
    if made.is_file():
        print("Clips:")
        neighbour("produce.py", "next" if todo.startswith("step 6: go on") else "status", "--dir", v / "production")
    job = running(e.work)
    if job:
        print(job[1])
    if not (made.is_file() and todo.startswith("step 6: go on")):          # there the line above is the next step
        print(f"\nNEXT  {todo}")
    read = [str(f.relative_to(v)) for f in read if f and f.is_file()]
    if read:
        print(f"READ  only {', '.join(read)}")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    cmds = {"start": start, "next": next_step, "sort": sort, "kind": kind, "words": words, "cut": cut, "activity": activity, "clip": clip, "rooms": rooms, "prepare": prepare, "board": board, "approve": approve, "check": check, "clean": tidy}
    for c in cmds:
        q = sub.add_parser(c)
        q.add_argument("--dir", required=True)
        if c == "kind":
            q.add_argument("id")
            q.add_argument("kind")
        if c in ("start", "words", "cut"):
            q.add_argument("--language", default="English")
        if c in ("start", "words"):
            q.add_argument("--again", action="store_true", help="listen again and write a new transcript.md")
        if c in ("activity", "clip"):
            q.add_argument("id")
        if c == "clip":
            q.add_argument("--from", dest="start", type=float, required=True)
            q.add_argument("--to", dest="end", type=float, required=True)
            q.add_argument("--as", dest="name", required=True)
            q.add_argument("--speed", type=float, default=1)
            q.add_argument("--crop")
            q.add_argument("--blur", action="append")
        if c == "rooms":
            q.add_argument("--at", type=float, default=1, help="second of the cut film")
            q.add_argument("--rooms", help="for example dim,soft,#0677B9,raw/wall.jpg")
        if c == "prepare":
            q.add_argument("--beats", help="only these, 1-4,7: the beats of a sample first")
            q.add_argument("--fine", action="store_true", help="the largest model size, twice as slow, for hair or hands that look rough")
        if c in ("board", "prepare"):
            q.add_argument("--room", help="real, dim, soft, a colour, a picture, or none; remembered")
        if c == "clean":
            q.add_argument("--yes", action="store_true", help="only after the user saw the list and agreed")
        if c == "approve":
            q.add_argument("what", choices=["cut", "direction"])
            q.add_argument("--only", action="store_true", help="the cut is all the user wants: writes final_cut.mp4")
    a = ap.parse_args()
    cmds[a.cmd](Edit(a), a)


if __name__ == "__main__":
    main()
