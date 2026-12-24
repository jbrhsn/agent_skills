"""Storyboard tools: word times, checks, the visual board, and free media.

  storyboard.py words --dir DIR --audio voice.wav [--script script.md] [--manifest manifest.json] [--language English]
  storyboard.py music --dir DIR --audio music.mp3      tempo, beats, hits and turns of the music, for a film without a voice
  storyboard.py start --dir DIR --look whiteboard --frame vertical --title "My video" [--no-voice]
  storyboard.py build --dir DIR            check storyboard.md, write its times, make the .html and the asset list
  storyboard.py find "whoosh" --kind audio
  storyboard.py fetch ID --kind audio --dir DIR --as sfx_whoosh.mp3

storyboard.md is the only file written by hand. `build` fills in the times and the build guide inside it.
"""
import argparse
import difflib
import hashlib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean

import parts
from align import align, key, pieces, script_lines, snap_to_manifest, spread
from repo_env import die, ffmpeg_path, repo_root, spoken_of, video_facts

HERE = Path(__file__).resolve().parent
VOCAB = json.loads((HERE / "motion.json").read_text(encoding="utf-8"))
MOVES, TRANSITIONS = VOCAB["moves"], VOCAB["transitions"]
KINDS = {"text", "rect", "circle", "line", "image", "video", "camera", "drawing", "same", *parts.KINDS}
STYLES = {"fill", "stroke", "size", "font", "align", "weight", "radius", "max", "shown", "dir", "bend", "face", "accent", "crop", "from"}
NUMBERS = {"size", "weight", "radius", "max", "shown", "bend", "from"}
CAMERA = {"main": "video_camera.mp4", "room": "video_room.mp4", "person": "video_person.webm", "empty": "video_empty.mp4"}  # made by the edit flow, as long as the film
LOOKS = {"line": (None, None), "whiteboard": ("Patrick Hand", "Patrick Hand"), "paper": ("Montserrat", "Nunito"), "editorial": ("Playfair Display", "Inter")}  # fonts if none are named
WHOLE = [0, 0, 100, 100]
OWNED = ("start", "duration", "poster")  # beat lines that `build` writes
MUSIC = {"start", "stop", "duck", "resume", "swell"}
FILE = re.compile(r"(?:sfx|music|img|logo|sticker|video)_[a-z0-9_]+\.(?:mp3|wav|svg|png|jpg|webp|gif|mp4|webm)")
VAGUE = re.compile(r"\b(engaging|dynamic|eye-catching|visually appealing|nice|cool|awesome|stunning|appropriate|"
                   r"some kind of|etc\.?|as needed|suitable)\b", re.I)
GUIDE = ("<!-- guide:start (written by build, do not edit) -->", "<!-- guide:end -->")
problems, warnings = [], []


def problem(where, text):
    problems.append(f"{where}: {text}")


def warn(where, text):
    warnings.append(f"{where}: {text}")


# ---------- reading storyboard.md ----------

def cells(line):
    return [c.strip().replace(r"\|", "|") for c in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def seconds(text, default=None):
    m = re.search(r"\d+(?:\.\d+)?", text or "")
    return float(m.group()) if m else default


def voiceless(head):
    """`voiceover: none`: music, effects and pictures carry the film; beats have a `hold` instead of narration."""
    return head.get("voiceover", "").strip().lower() == "none"


class Beat:
    def __init__(self, number, title, line):
        self.number, self.title, self.line = number, title, line
        self.meta, self.layers, self.cues, self.notes = {}, [], [], []
        self.where = f"Beat {number}"


def parse(path):
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---" or "---" not in [s.strip() for s in lines[1:]]:
        die(f"{path} must start with a settings block between two --- lines")
    end = [s.strip() for s in lines].index("---", 1)
    head = {}
    for s in lines[1:end]:
        k, colon, v = s.partition(":")
        if colon:
            v = v.strip()
            head[k.strip().lower()] = v[1:-1] if len(v) > 1 and v[0] == v[-1] and v[0] in "\"'" else v
    beats, assets, beat, section, table = [], [], None, None, None
    for n, s in enumerate(lines[end + 1:], end + 1):
        m = re.match(r"##\s+Beat\s+(\d+)\s*[:.—–-]*\s*(.*)", s)
        if m:
            beat, section, table = Beat(int(m[1]), m[2].strip(), n), "beat", None
            beats.append(beat)
            continue
        if re.match(r"#{1,2}\s", s):
            section, beat, table = ("assets" if re.match(r"##\s+Assets\b", s, re.I) else None), None, None
            continue
        if s.lstrip().startswith("|") and section:
            row = cells(s)
            if table is None:
                table = [c.lower() for c in row]
            elif set("".join(row)) <= set("-: "):
                pass
            elif len(row) != len(table):
                problem(beat.where if beat else "Assets", f"table row has {len(row)} cells, expected {len(table)}: {s.strip()}")
            else:
                item = dict(zip(table, row), row=n)
                if section == "assets":
                    assets.append(item)
                elif "kind" in table:
                    beat.layers.append(item)
                elif "at" in table:
                    beat.cues.append(item)
                else:
                    problem(beat.where, f"unknown table with columns {', '.join(table)}")
            continue
        table = None
        if beat:
            m = re.match(r"-\s+([a-z_]+)\s*:\s*(.*)", s)
            if m:
                beat.meta[m[1]] = m[2].strip()
            elif s.strip():
                beat.notes.append(s.strip())
    return lines, head, beats, assets


# ---------- resolving words, layers and cues ----------

def find_run(keys, wanted, start, stop):
    return [i for i in range(start, stop - len(wanted) + 1) if keys[i:i + len(wanted)] == wanted]


HOLD = re.compile(r"(?:until|to)\s+music\s+(\d+(?:\.\d+)?)\s*s?$", re.I)


def held(b):
    """Length of a beat without speech: `2.5s`, or `until music 8.4s`."""
    m = HOLD.match(b.meta.get("hold", "").strip())
    if not m:
        return seconds(b.meta.get("hold"), 0)
    if float(m[1]) <= b.start:
        problem(b.where, f"`hold: {b.meta['hold']}` lies before the beat starts ({b.start:.2f}s)")
    return max(0.0, float(m[1]) - b.start)


def place_beats(beats, words, total, sample, mute=False):
    """Match each beat's narration to the spoken words, so nothing is skipped, repeated or paraphrased."""
    keys, p = [key(w["text"]) for w in words], 0
    for b in beats:
        text = b.meta.get("voiceover", "").strip().strip('"“”')
        b.silent = text.lower() in ("", "none")
        if mute and not b.silent:
            problem(b.where, "has a voiceover, but the settings say `voiceover: none`; put words to read in a text layer")
            b.silent = True
        if b.silent:
            b.first = b.last = p
            if not seconds(b.meta.get("hold")):
                problem(b.where, "has no voiceover, so it needs a line such as `- hold: 2s`")
            continue
        want = [key(w) for w in pieces(text)]
        hits = find_run(keys, want, p, len(keys)) if sample else ([p] if keys[p:p + len(want)] == want else [])
        if not hits:
            heard = " ".join(w["text"] for w in words[p:p + len(want)])
            problem(b.where, f'voiceover does not match the narration at this point. Expected it to begin: "{heard[:160]}"')
            b.first = b.last = p
            continue
        b.first, b.last = hits[0], hits[0] + len(want)
        p = b.last
    if not sample and p < len(words) and not problems:
        problem("Storyboard", 'the last words have no beat: "' + " ".join(w["text"] for w in words[p:p + 20]) + '"')
    for i, b in enumerate(beats):
        before = words[b.first - 1]["end"] if b.first else 0.0
        if b.silent:
            prev = beats[i - 1] if i else None
            b.start = prev.start + prev.length if prev and prev.silent else before
            b.length = held(b)
            limit = words[b.first]["start"] if b.first < len(words) else math.inf
            if b.start + b.length > limit + 0.05:
                problem(b.where, f"hold is {b.length:g}s but the voice pauses only {limit - b.start:.2f}s here; shorten it "
                                 "or lengthen that pause in the voiceover")
        else:
            b.start = 0.0 if b.first == 0 else words[b.first]["start"]
            after = beats[i + 1] if i + 1 < len(beats) else None
            if after and after.silent:
                stop = words[b.last - 1]["end"]
            else:
                stop = words[b.last]["start"] if b.last < len(words) else total
            b.length = stop - b.start
        b.end = b.start + b.length


AT = re.compile(r'(?:(start|end)|(after\s+)?"([^"]+)"(?:\s*#(\d+))?)\s*(?:([+-])\s*(\d+(?:\.\d+)?)\s*s?)?$', re.I)


def cue_time(b, text, words):
    m = re.match(r"music\s+(\d+(?:\.\d+)?)\s*s?$", text.strip(), re.I)
    if m:  # the music starts with the film, so its clock is the film's clock
        if b.start - 0.02 <= float(m[1]) <= b.end + 0.02:
            return min(max(float(m[1]), b.start), b.end)
        problem(b.where, f"cue `{text}` falls outside the beat (it runs from {b.start:.2f}s to {b.end:.2f}s)")
        return None
    m = AT.match(text.replace("“", '"').replace("”", '"').strip())
    if not m:
        problem(b.where, f'cannot read cue `{text}`; use start, end, "spoken words" or after "spoken words", with +0.5s if needed, or music 8.4s')
        return None
    if m[1]:
        t = b.start if m[1].lower() == "start" else b.end
    else:
        want = [key(w) for w in pieces(m[3])]
        hits = find_run([key(w["text"]) for w in words], want, b.first, b.last) if want else []
        nth = int(m[4] or 1)
        if not words:
            problem(b.where, f"cue `{text}` waits for spoken words, but there is no voice; use start +1.5s or music 8.4s")
            return None
        if len(hits) < nth or (len(hits) > 1 and not m[4]):
            problem(b.where, f'cue "{m[3]}" ' + (f'is spoken {len(hits)} times here; add #1, #2 ...' if len(hits) > 1
                                                 else "is not spoken in this beat"))
            return None
        i = hits[nth - 1]
        t = words[i + len(want) - 1]["end"] if m[2] else words[i]["start"]
    if m[5]:
        t += float(m[6]) * (1 if m[5] == "+" else -1)
    if not b.start - 0.02 <= t <= b.end + 0.02:
        problem(b.where, f"cue `{text}` falls outside the beat ({t:.2f}s, beat is {b.start:.2f}-{b.end:.2f}s)")
        return None
    return min(max(t, b.start), b.end)


def read_box(text):
    v = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", text)]
    return v if len(v) == 4 and v[2] > 0 and v[3] > 0 else None


def read_styles(where, text, palette):
    out = {}
    for part in re.split(r"[;,]\s*|\s+(?=\w+=)", text or ""):
        if not part.strip() or part.strip() == "-":
            continue
        k, eq, v = part.partition("=")
        k, v = k.strip(), v.strip()
        if not eq or k not in STYLES:
            problem(where, f"unknown style `{part.strip()}`; use {', '.join(sorted(STYLES))}")
        elif k in ("fill", "stroke", "accent") and v not in palette and v != "none":
            problem(where, f"colour `{v}` is not in the palette ({', '.join(palette)})")
        elif k == "crop":
            out[k] = read_box(v)
            if not out[k] or out[k][0] + out[k][2] > 100.01 or out[k][1] + out[k][3] > 100.01:
                problem(where, "crop needs four numbers, x y width height in % of the footage, for example crop=20 5 60 60")
                out.pop(k)
        elif k in NUMBERS and seconds(v) is None:
            problem(where, f"style {k} needs a number, not `{v}`")
        else:
            out[k] = seconds(v) if k in NUMBERS else v
    return out


def read_move(b, cue):
    """'move-to 0.6s box=10 20 30 40' -> dict, or None for a cue that only makes a sound."""
    text = cue["move"].strip()
    if text in ("", "-"):
        return None
    m = re.match(r"([a-z-]+)(?:\s+(\d+(?:\.\d+)?)s)?\s*(?:(box|fill|text|item|pose)=(.+))?$", text)
    if not m or m[1] not in MOVES:
        problem(b.where, f"unknown move `{text}`; use one of: {', '.join(MOVES)}")
        return None
    spec = MOVES[m[1]]
    move = {"name": m[1], "group": spec["group"], "sec": float(m[2]) if m[2] else spec["sec"]}
    if m[3] and m[3] not in spec.get("args", []) + spec.get("optional", []):
        problem(b.where, f"move `{m[1]}` does not take {m[3]}=")
        return None
    if m[3] in spec.get("optional", []):
        move["line"] = m[4].strip()
    for arg in spec.get("args", []):
        if m[3] != arg:
            problem(b.where, f"move `{m[1]}` needs {arg}=...")
            return None
        move[arg] = read_box(m[4]) if arg == "box" else m[4].strip().strip('"“”')
        if arg == "item":
            move[arg] = int(m[4]) if m[4].strip().isdigit() else 0
        if arg == "pose":
            try:
                parts.figure_words(move[arg])
            except ValueError as e:
                problem(b.where, str(e))
                return None
        if move[arg] is None:
            problem(b.where, f"`{text}`: box needs four numbers, x y width height in % of the frame")
            return None
    return move


def plain(text):
    return text.replace("*", "")


def words_on_time(text, spoken, start):
    """Seconds after `start` at which each word of a text is said. None if it is mostly other words."""
    want = [key(w) for w in plain(text).replace("<br>", " ").split()]
    said = [(key(w["text"]), w["start"]) for w in spoken if w["start"] >= start - 0.05]
    out, at, hits = [], 0, 0
    for w in want:
        i = next((i for i in range(at, len(said)) if said[i][0] == w), None)
        if i is None:  # not spoken like this, as in 48% for "forty eight percent": comes with the next spoken word
            out.append(said[min(at, len(said) - 1)][1] if said else start)
        else:
            out.append(said[i][1])
            at, hits = i + 1, hits + 1
    return [round(max(0, t - start), 3) for t in out] if hits * 2 >= len(want) and hits else None


def resolve(beats, words, palette, fps):
    ends = {}  # (beat, layer) -> how that layer looks when its beat ends; None once it has left
    for b in beats:
        seen, layers = set(), {}
        for row in b.layers:
            name, kind = row["layer"], row["kind"].lower()
            if name in seen:
                problem(b.where, f"two layers are called `{name}`")
            seen.add(name)
            if kind not in KINDS:
                problem(b.where, f"layer `{name}` has unknown kind `{kind}`; use {', '.join(sorted(KINDS))}")
                continue
            style = read_styles(f"{b.where}, {name}", row.get("style", ""), palette)
            box = read_box(row.get("box", ""))
            layer = {"name": name, "kind": kind, "content": row.get("content", "").strip(), "box": box, "style": style, "ref": None}
            if kind == "same":
                ref = layer["content"].strip("`")
                m = re.fullmatch(r"(\d+)\.(.+)", ref)
                old = ends.get((int(m[1]), m[2])) if m else None
                if not old:
                    problem(b.where, f"layer `{name}` is `same` as `{ref}`, but no such layer is on screen at the end of that beat")
                    continue
                layer = {**old, "name": name, "box": box or old["box"], "style": {**old["style"], **style}, "ref": ref}
                if "shown" in old:
                    layer["shown"] = list(old["shown"])
            elif not box:
                problem(b.where, f"layer `{name}` needs a box: x y width height in % of the frame")
                continue
            elif kind == "text":
                layer["content"] = layer["content"].strip('"“”')
                style.setdefault("size", 5)
                style.setdefault("fill", "ink")
            elif kind == "camera":
                layer["content"] = layer["content"].strip("`").lower()
                if layer["content"] not in CAMERA:
                    problem(b.where, f"camera layer `{name}`: content is main (the presenter as graded), room (in the chosen background), person (cut out, to stand before other layers) or empty (the room without them)")
            elif kind in parts.KINDS:
                layer["content"] = layer["content"].strip("`")
                style.setdefault("size", 3.2)
                style.setdefault("fill", {"figure": "paper", "arrow": "none"}.get(kind, "ink"))
                wrong = parts.check(kind, layer["content"], style, palette)
                if wrong:
                    problem(f"{b.where}, {name}", wrong)
                    continue
                if kind in parts.COUNTED:
                    layer["shown"] = list(range(1, int(style.get("shown", 99)) + 1))[:len(parts.items(kind, layer["content"]))]
            layers[name] = layer
        b.scene = layers
        b.events = []
        for row in b.cues:
            t = cue_time(b, row["at"], words)
            move, target = read_move(b, row), row["layer"].strip().strip("`")
            camera = move and move["name"] == "view-to"
            if camera:
                target = "frame"  # the camera, whatever the row says
            if move and not camera and target not in layers:
                problem(b.where, f"cue `{row['at']}` moves `{target}`, which is not in the layer table")
                move = None
            wants = {"add": parts.COUNTED, "pose-to": {"figure"}, "walk-to": {"figure"}}.get((move or {}).get("name"))
            if wants and layers[target]["kind"] not in wants:
                problem(b.where, f"`{move['name']}` works on {', '.join(sorted(wants))}, but `{target}` is a {layers[target]['kind']}")
                move = None
            for color in (move or {}).get("fill"), (move or {}).get("line"):
                if color and color not in palette:
                    problem(b.where, f"colour `{color}` is not in the palette")
            if t is None:
                continue
            t = min(round(t * fps), math.ceil(b.end * fps) - 1) / fps
            if move and move["name"] == "speak-in":
                said = words_on_time(layers[target]["content"], words[b.first:b.last], t)
                if said:
                    move["times"], move["sec"] = said, round(said[-1] + move["sec"], 3)
                    heard = {key(w["text"]) for w in words[b.first:b.last]}
                    other = [w for w in plain(layers[target]["content"]).replace("<br>", " ").split() if key(w) and not re.search(r"\d", w) and key(w) not in heard]
                    if other:
                        warn(b.where, f"`speak-in`: the voice does not say {', '.join(f'`{w}`' for w in other)} from `{target}` in this beat; use the script's words")
                else:
                    problem(b.where, f"`speak-in`: fewer than half of the words in `{target}` are spoken in this beat after its cue; use the script's words, or `lift-in`")
            if move and move["name"] == "highlight" and not move.get("line"):
                problem(b.where, "`highlight` needs the colour of its bar, such as `highlight fill=ai`")
            sound = row.get("sound", "").strip().strip("`")
            b.events.append({"t": t, "layer": target if move else None, "move": move, "sound": "" if sound == "-" else sound, "row": row["row"]})
        order = [e["t"] for e in b.events]
        if order != sorted(order):
            late = next(y for x, y in zip(b.events, b.events[1:]) if y["t"] < x["t"])
            warn(b.where, f"cues are not listed in the order they happen: row {late['row']} (`{late['layer'] or late['sound']}` at {late['t'] - b.start:.1f}s of the beat) comes before the row above it")
        b.events.sort(key=lambda e: e["t"])
        before = beats[beats.index(b) - 1] if b is not beats[0] else None
        view = b.meta.get("view")
        b.view = read_box(view) if view else before.view_end if before and b.meta.get("transition_in", "").startswith("carry") else WHOLE
        if not b.view:
            problem(b.where, "`view` needs four numbers, x y width height in % of the frame")
            b.view = WHOLE
        b.view_end = next((e["move"]["box"] for e in reversed(b.events) if e["move"] and e["move"]["name"] == "view-to"), b.view)
        for name, layer in layers.items():
            if "shown" in layer:
                adds, count = [e["move"]["item"] for e in b.events if e["layer"] == name and e["move"]["name"] == "add"], len(parts.items(layer["kind"], layer["content"]))
                if not layer["ref"] and "shown" not in layer["style"]:  # what a cue brings in is not there before
                    layer["shown"] = [i for i in layer["shown"] if i not in adds]
                for i in adds:
                    if not 1 <= i <= count:
                        problem(b.where, f"`{name}` has {count} items, so `add` cannot bring in item {i or '?'}; write item=1 to item={count}")
                    elif i in layer["shown"] or adds.count(i) > 1:
                        problem(b.where, f"item {i} of `{name}` is already there; give the layer shown=N where it first appears, for the number of items to start with")
            mine = [e for e in b.events if e["layer"] == name and e["move"]["name"] != "view-to"]
            enter = next((e for e in mine if e["move"]["group"] == "enter"), None)
            leave = next((e for e in mine if e["move"]["group"] == "exit"), None)
            if enter and layer["ref"]:
                problem(b.where, f"`{name}` is carried over from {layer['ref']}, so it is already visible and cannot enter again")
            if enter and mine[0] is not enter:
                problem(b.where, f"`{name}` is animated before it enters")
            if leave and mine[-1] is not leave:
                problem(b.where, f"`{name}` is animated after it leaves")
            layer["from"] = enter["t"] if enter else b.start
            layer["ready"] = enter["t"] + enter["move"]["sec"] if enter else b.start
            layer["to"] = leave["t"] if leave else b.end
            layer["left"] = bool(leave)
            if enter and enter["t"] + enter["move"]["sec"] > b.end + 0.05:
                warn(b.where, f"`{name}` is still entering when the beat ends")
            final = {k: layer[k] for k in ("kind", "content", "box")} | {"style": dict(layer["style"]), "dim": layer.get("dim", False), "mark": layer.get("mark")}
            for e in mine:
                mv = e["move"]
                final["box"] = mv.get("box") or final["box"]
                if mv.get("fill"):
                    final["style"]["fill"] = mv["fill"]
                final["content"] = mv.get("text") or mv.get("pose") or final["content"]
                if mv["name"] == "highlight":
                    final["mark"] = mv.get("line")
                final["dim"] = {"dim": True, "undim": False}.get(mv["name"], final["dim"])
            if "shown" in layer:
                final["shown"] = sorted({*layer["shown"], *(e["move"]["item"] for e in mine if e["move"]["name"] == "add")})
            ends[(b.number, name)] = None if leave else final


# ---------- checks ----------

def luminance(color):
    v = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def inside(box, x, y):
    return box[0] <= x <= box[0] + box[2] and box[1] <= y <= box[1] + box[3]


def seen_until(beats, i, name):
    """When a layer finally leaves, following it through later beats that carry it on."""
    layer = beats[i].scene[name]
    if layer["left"] or i + 1 == len(beats):
        return layer["to"]
    ref = f"{beats[i].number}.{name}"
    later = next((n for n, l in beats[i + 1].scene.items() if l["ref"] == ref), None)
    return seen_until(beats, i + 1, later) if later else layer["to"]


NARROW = {"Bebas Neue": 0.42, "Oswald": 0.46, "League Gothic": 0.36, "Patrick Hand": 0.44, "Playfair Display": 0.49, "Caveat": 0.4}  # letter width; others are near 0.54


def caption_place(size, head):
    return parts.captions_box(size, head.get("captions-style"), float(head["captions-top"]) if head.get("captions-top") else None)


def check_beat(beats, i, palette, size, safe, head, captions):
    b, (width, height) = beats[i], size
    small = 2.4 if width > height else round(3.4 * width / height, 1)  # 26 px of 1080 in landscape, 36 px where the frame is as wide as the phone
    b.back = b.meta.get("background", "ground")
    if b.back not in palette:
        problem(b.where, f"background `{b.back}` is not in the palette")
        b.back = "ground"
    b.enter = b.meta.get("transition_in", "cut").split()[0]
    if b.enter not in TRANSITIONS:
        problem(b.where, f"unknown transition `{b.enter}`; use one of: {', '.join(TRANSITIONS)}")
        b.enter = "cut"
    if b.enter == "carry" and not any(l["ref"] for l in b.scene.values()):
        warn(b.where, "uses `carry`, but no layer is `same` as one in the beat before")
    for k, why in (("scene", "one line that says what we see"), ("focus", "the one thing to look at"), ("done", "how to tell the beat is right")):
        if not b.meta.get(k):
            problem(b.where, f"needs a `- {k}:` line ({why})")
    if not b.scene:
        problem(b.where, "has no layers")
    vague = VAGUE.search(" ".join([*b.meta.values(), *b.notes, *(l["content"] for l in b.scene.values())]).replace(b.meta.get("voiceover", "\0"), ""))
    if vague:
        warn(b.where, f'"{vague.group()}" does not tell the builder what to make')
    if b.length < 1:
        warn(b.where, f"lasts only {b.length:.1f}s")
    if b.length > (20 if voiceless(head) else 14):  # one picture that keeps changing can carry a film without words
        warn(b.where, f"lasts {b.length:.1f}s; split it where the idea changes")
    empty_from = b.start
    for lo, hi in sorted((l["from"], l["to"]) for l in b.scene.values()) + [(b.end, b.end)]:
        if lo - empty_from > 0.4:
            warn(b.where, f"the frame is empty for {lo - empty_from:.1f}s from +{empty_from - b.start:.1f}s; show something, "
                          "or say in the notes that it is meant")
        empty_from = max(empty_from, hi)
    if head.get("look") == "whiteboard":
        pens = [e for e in b.events if e["move"] and e["move"]["name"] in ("draw-in", "wipe-in", "add")]
        for e, f in zip(pens, pens[1:]):
            if f["t"] < e["t"] + e["move"]["sec"] - 0.05:
                warn(b.where, f"`{f['layer']}` starts while `{e['layer']}` is still being drawn, so two pens show; start it {e['t'] + e['move']['sec'] - f['t']:.1f}s later or draw faster")
    for e in b.events:
        if e["sound"] and re.search(r"typing|keyboard|keys", e["sound"]) and e["move"] and e["move"]["name"] in ("draw-in", "wipe-in", "add", "words-in", "lift-in", "speak-in"):
            warn(b.where, f"`{e['sound'].split()[0]}` plays on `{e['move']['name']}`, where no keyboard is at work; a marker has its own sound (`sfx_marker.mp3 fit`), and text that only appears needs none")
        if captions and e["move"] and e["move"]["name"] == "speak-in" and len(e["move"]["times"]) > 4:
            warn(b.where, f"`{e['layer']}` shows the spoken words and so do the captions; set `captions: off`")
        if e["move"] and e["move"]["name"] == "walk-to" and (e["move"]["box"][0] < b.scene[e["layer"]]["box"][0]) != (b.scene[e["layer"]]["style"].get("face") == "left"):
            warn(b.where, f"`{e['layer']}` walks backwards; use face=left to walk left, and leave it out to walk right")
    names = list(b.scene)
    for n, name in enumerate(names):
        layer = b.scene[name]
        x, y, w, h = layer["box"]
        if captions and layer["kind"] in ("text", *parts.COUNTED):
            band = caption_place(size, head)[0]
            if min(x + w, band[0] + band[2]) > max(x, band[0]) and min(y + h, band[1] + band[3]) > max(y, band[1]) + 0.5:
                warn(f"{b.where}, {name}", f"reaches into the captions ({' '.join(map(str, band))}); keep words and charts out of there")
        if height > 1.3 * width and layer["kind"] == "text" and (y + h > 80 or x + w > 88.01 and y + h > 50):
            warn(f"{b.where}, {name}", "is under the app's buttons: in a vertical film keep words out of the bottom 20% and, in the lower half, the right 12%")
        if layer["kind"] in parts.KINDS and layer["kind"] not in ("arrow", "figure") and layer["style"]["size"] < small:
            warn(f"{b.where}, {name}", f"size {layer['style']['size']:g}% is too small to read on a phone; {small:g}% is the smallest")
        if layer["kind"] != "text":
            continue
        where, text, px = f"{b.where}, {name}", plain(layer["content"]), layer["style"]["size"] / 100 * height
        if x < safe - 0.01 or y < safe - 0.01 or x + w > 100 - safe + 0.01 or y + h > 100 - safe + 0.01:
            warn(where, f"text box leaves the safe area ({safe:g}% from each edge)")
        if layer["style"]["size"] < small:
            warn(where, f"size {layer['style']['size']:g}% is too small to read on a phone; {small:g}% is the smallest for labels")
        letter, tall = NARROW.get(head.get("font-" + layer["style"].get("font", "body")), 0.54), 1.02 if head.get("look") == "editorial" else 1.15
        wide = max(1, int(w / 100 * width / (px * letter)))
        rows = 0
        for part in text.split("<br>"):
            used = 0
            rows += 1
            for word in part.split():
                if used and used + 1 + len(word) > wide:
                    rows, used = rows + 1, 0
                used += len(word) + bool(used)
                if len(word) > wide + 1:
                    warn(where, f'"{word}" is wider than its box at size {layer["style"]["size"]:g}%')
        if rows * px * tall > h / 100 * height * 1.05:
            warn(where, f"needs about {rows} lines and does not fit its box; make the box taller or wider, or the text smaller")
        cx, cy, ground = x + w / 2, y + h / 2, palette[b.back]
        for under in names[:n]:
            u = b.scene[under]
            if any(e["layer"] == under and e["move"].get("box") for e in b.events):  # it may have moved away by then
                continue
            if u["kind"] in ("image", "video", "camera", "drawing", *parts.KINDS) and inside(u["box"], cx, cy):
                ground = None
            elif u["kind"] in ("rect", "circle") and u["style"].get("fill") in palette and inside(u["box"], cx, cy):
                ground = palette[u["style"]["fill"]]
        ink = palette.get(layer["style"]["fill"])
        if ground and ink:
            need = 3 if layer["style"]["size"] >= 4 else 4.5
            if contrast(ink, ground) < need:
                warn(where, f"contrast is {contrast(ink, ground):.1f}:1 against its background; needs {need}:1")
        if not layer["ref"] and not any(e["layer"] == name and e["move"]["name"] == "speak-in" for e in b.events):  # those are read as they are said
            count, have = len(text.replace("<br>", " ").split()), seen_until(beats, i, name) - layer["ready"]
            if have < 0.3 + 0.27 * count:
                warn(where, f'{count} words stay readable for {have:.1f}s; they need {0.3 + 0.27 * count:.1f}s')
        for m, other in enumerate(names):
            o = b.scene[other]
            if m == n or (o["kind"] == "camera" and (o["content"] == "person" or m < n)) or o["kind"] in ("rect", "circle", "line", "drawing", "arrow") or (o["kind"] == "text" and m < n):
                continue
            ox, oy, ow, oh = o["box"]
            shared = max(0, min(x + w, ox + ow) - max(x, ox)) * max(0, min(y + h, oy + oh) - max(y, oy))
            if m < n and shared > 0.95 * w * h:  # words placed on a picture on purpose
                continue
            if shared > 0.12 * min(w * h, ow * oh) and min(layer["to"], o["to"]) - max(layer["from"], o["from"]) > 0.35 \
                    and not any(e["move"] and e["move"].get("box") for e in b.events if e["layer"] in (name, other)):
                warn(where, f"overlaps `{other}` while both are visible")


def check_face(beats, folder):
    """Nothing may lie on the presenter's face. The edit flow wrote where it is, every quarter of a second."""
    known = folder / "_work" / "camera.json"
    if not any(l["kind"] == "camera" for b in beats for l in b.scene.values()):
        return
    if not known.is_file():
        problem("Storyboard", "has `camera` layers, but no prepared footage; run the edit flow's `prepare` first")
        return
    data = json.loads(known.read_text(encoding="utf-8"))
    late = []  # only a hint: `prepare` reads from this storyboard what it has to cut out
    for b in beats:
        for what in {l["content"] for l in b.scene.values() if l["kind"] == "camera"}:
            if "pieces" in data:             # a file for every beat, exactly as long as the beat was when it was made
                if not any(p["content"] == what and p["first"] <= b.start * data["fps"] + 1 and p["last"] >= b.end * data["fps"] - 1 and (folder / "assets" / p["file"]).is_file() for p in data["pieces"]):
                    late.append(b.number)
                continue
            made, stretches = data.get("made"), data.get({"room": "lined", "person": "person"}.get(what, ""))
            there = (folder / "assets" / CAMERA[what]).is_file() and (made is None or CAMERA[what] in made)
            if not there or (stretches is not None and not any(s <= b.start + 0.1 and e >= b.end - 0.1 for s, e in stretches)):
                late.append(b.number)
    if late and "draft" not in data:
        warn("Assets", f"the footage is not prepared for beats {', '.join(map(str, sorted(set(late))))}; run the edit flow's `prepare` before their clips")
    if abs(data["length"] - beats[-1].end) > 0.5 and beats[-1].end > data["length"]:
        problem("Storyboard", f"runs {beats[-1].end:.1f}s, but the footage only {data['length']:.1f}s; the cut changed, so build the storyboard on the new one")
    for b in beats:
        names = list(b.scene)
        for n, name in enumerate(names):
            cam = b.scene[name]
            if cam["kind"] != "camera" or cam["content"] == "empty":
                continue
            x, y, w, h = cam["box"]
            cx, cy, cw, ch = cam["style"].get("crop") or WHOLE
            for above in names[n + 1:]:
                o = b.scene[above]
                if o["kind"] in ("camera", "line") or any(e["layer"] in (name, above) and e["move"].get("box") for e in b.events if e["move"]):
                    continue
                hit = 0
                for t, fx, fy, fw, fh in data["face"]:
                    if not max(cam["from"], o["from"]) <= t <= min(cam["to"], o["to"]):
                        continue
                    left, top, wide, high = x + (fx - cx) / cw * w, y + (fy - cy) / ch * h, fw / cw * w, fh / ch * h
                    ox, oy, ow, oh = o["box"]
                    shared = max(0, min(left + wide, ox + ow) - max(left, ox)) * max(0, min(top + high, oy + oh) - max(top, oy))
                    hit = max(hit, shared / max(wide * high, 1e-6))
                if 0.08 < hit < 0.98 and not cam.get("dim") and not any(e["layer"] == name and e["move"]["name"] == "dim" for e in b.events if e["move"]):        # dimmed on purpose, as the ground of a drawing
                    warn(b.where, f"`{above}` covers {hit:.0%} of the presenter's face")


def bare(beats):
    """[[what, beat, start, seconds, layer]]: stretches with nothing on screen, or with one small thing and at most its label.
    Backdrops, lines and small notes do not count; a headline or the presenter alone is a picture of its own."""
    area = lambda l: l["box"][2] * l["box"][3] / 100          # % of the frame
    whole = [l["content"] for b in beats for l in b.scene.values() if l["kind"] == "image" and area(l) >= 90]
    out = []
    for b in beats:
        things = [l for l in b.scene.values() if not (l["kind"] == "line" or l["kind"] in ("rect", "circle") and area(l) >= 90
                                                      or l["kind"] == "image" and whole.count(l["content"]) >= 3 or l["kind"] == "text" and l["style"].get("size", 9) <= 3.2)]
        times = sorted({b.start, b.end, *[t for l in things for t in (l["from"], l["to"]) if b.start < t < b.end]})
        for t, u in zip(times, times[1:]):
            on = [l for l in things if l["from"] <= t + 0.001 < l["to"]]
            main = [l for l in on if l["kind"] != "text" or l["style"].get("size", 9) > 5] or on[:1]
            small = len(main) == 1 and main[0]["kind"] != "camera" and area(main[0]) < (7 if main[0]["kind"] == "text" else 15)
            what, name = ("empty", "") if not on else ("alone", main[0]["name"]) if small else (None, "")
            if out and out[-1][0] == what and out[-1][4] == name and abs(out[-1][2] + out[-1][3] - t) < 0.01:
                out[-1][3] = u - out[-1][2]
            else:
                out.append([what, b, t, u - t, name])
    return [x for x in out if x[0] and x[3] > (0.4 if x[0] == "empty" else 2.5)]


def check_film(head, beats, assets, folder):
    still, last, changes = seconds(head.get("max-still"), 5), 0.0, []
    for b in beats:
        changes += [b.start] + [e["t"] for e in b.events if e["move"]]
    changes = sorted(changes) + [beats[-1].end]
    if head.get("stage") != "sample":
        for t in changes:
            b = next((b for b in reversed(beats) if b.start <= last + 0.01), beats[0])
            if t - last > still * (1 if not any(l["kind"] == "camera" for l in b.scene.values()) else 2):  # a person talking is not a still picture
                warn(b.where, f"nothing changes on screen for {t - last:.1f}s from {last:.1f}s (limit {still:g}s); add a cue {'where the music gives one' if voiceless(head) else 'on a spoken word'}")
            last = t
    for what, b, t, sec, name in bare(beats):
        warn(b.where, f"nothing but the background is on screen for {sec:.1f}s from +{t - b.start:.1f}s; let the next thing arrive as the last one leaves" if what == "empty" else
             f"`{name}` stands alone and small for {sec:.1f}s from +{t - b.start:.1f}s; make it larger, or bring in what belongs to it")
    kinds = {b.enter for b in beats[1:]} - {"cut", "carry"}
    if len(kinds) > 4:
        warn("Storyboard", f"uses {len(kinds)} transitions besides cuts ({', '.join(sorted(kinds))}); 2-4 read as one style")
    for a, b, c in zip(beats[1:], beats[2:], beats[3:]):
        if a.enter == b.enter == c.enter and a.enter not in ("cut", "carry"):
            warn(c.where, f"third `{a.enter}` in a row")
    used = {}  # file -> [(beat, when, what for)]
    for b in beats:
        for layer in b.scene.values():
            if layer["kind"] in ("image", "video"):
                used.setdefault(layer["content"].strip("`"), []).append((b, layer["from"], layer))
        for e in b.events:
            if not e["sound"]:
                continue
            m = re.match(r"music:\s*(\w+)", e["sound"])
            if m:
                if m[1] not in MUSIC:
                    problem(b.where, f"unknown `{e['sound']}`; use music: {', '.join(sorted(MUSIC))}")
                continue
            odd = [] if e["sound"].startswith("music:") else [w for w in e["sound"].split()[1:] if w != "fit" and not re.fullmatch(r"vol=[\d.]+", w)]
            if odd:
                problem(b.where, f"`{e['sound']}`: unknown sound option `{' '.join(odd)}`; use `vol=0.5` and `fit`")
            if re.search(r"\bfit\b", e["sound"]) and not (e["move"] and e["move"]["sec"]):
                problem(b.where, f"`{e['sound']}`: `fit` cuts a sound to the length of its move, so it needs a move in the same row")
            used.setdefault(e["sound"].split()[0], []).append((b, e["t"], None))
    if head.get("music", "none").lower() != "none":
        used.setdefault(head["music"], []).append((beats[0], 0.0, None))
    listed = {}
    for a in assets:
        name = a.get("file", "").strip("`")
        listed[name] = a
        how = a.get("how", "")
        if not re.match(r"(draw|sfx:|find:|user)", how):
            problem("Assets", f"`{name}`: how must be draw, sfx: ..., find: ... or user")
    idle = [n for n in listed if n not in used]
    for text in ([f"`{n}` is listed but no beat uses it" for n in idle] if len(idle) < 4 else [f"{len(idle)} files are listed but no beat uses them yet: {', '.join(idle)}"]):
        warn("Assets", text)
    for name in used:
        if not FILE.fullmatch(name):
            problem("Assets", f"`{name}`: name files like sfx_whoosh_soft.mp3 or img_kitchen.svg "
                              "(sfx_, music_, img_, logo_, sticker_ or video_; lower case, digits and _)")
        elif name not in listed:
            problem("Assets", f"`{name}` is used in {used[name][0][0].where} but missing from the Assets table")
    # `fit` sounds accompany a stroke and take another stretch of the recording each time, so they do not count as repeats
    fits = [e["sound"].split()[0] for b in beats for e in b.events if re.search(r"\bfit\b", e["sound"])]
    hits = sum(len(v) for k, v in used.items() if k.startswith("sfx_")) - len(fits)
    span = max(0.2, sum(b.length for b in beats) / 60)
    if hits / span > (45 if voiceless(head) else 14):  # without a voice the effects may lead
        warn("Storyboard", f"{hits} sound effects is {hits / span:.0f} a minute; keep the ones with a clear cause on screen")
    for name, uses in used.items():
        if name.startswith("sfx_") and len(uses) - fits.count(name) > 5:
            warn("Assets", f"`{name}` plays {len(uses)} times; make a second version so it does not grate")
    return used, listed


# ---------- writing ----------

def clock(t):
    return f"{int(t // 60)}:{t % 60:04.1f}"


def poster(b):
    """A moment of the beat that shows most of it: after things have arrived, before they leave."""
    best, score = b.start + b.length * 0.6, -1
    for t in sorted([b.start + 0.05, b.end - 0.05] + [e["t"] + (e["move"]["sec"] if e["move"] else 0) + 0.05 for e in b.events]):
        if b.start <= t < b.end:
            n = sum(l["ready"] <= t < l["to"] for l in b.scene.values())
            if n >= score:
                best, score = t, n
    return best - b.start


def guide(head, beats, size, fps):
    used = {e["move"]["name"] for b in beats for e in b.events if e["move"]}
    entry = {b.enter for b in beats}
    w, h = size
    out = [GUIDE[0], "## Build guide", "",
           f"Frame {w}x{h} at {fps:g} fps. Build one beat at a time, in order, and check it against its `done` line before the next.", "",
           "- **Boxes** are `x y width height` in % of the frame, measured from the top left corner. "
           f"`10 20 30 40` is left {round(w * .1)}px, top {round(h * .2)}px, width {round(w * .3)}px, height {round(h * .4)}px.",
           "- **Layers** are listed back to front. A layer whose first cue is an entrance is invisible until then; any other layer is visible when the beat starts. Nothing else moves: no idle floating, pulsing or slow zooms.",
           f"- **Text** `size` is the font size in % of the frame height (`5` is {round(h * .05)}px). Line height 1.15. Text is centred in its box both ways; `align` changes only the horizontal side. `<br>` is a line break. Copy the words exactly.",
           "- **Colours** are the `color-` names in the settings block at the top. Use no other colours.",
           "- **radius** is in % of the frame height; **stroke** is an outline in that colour, 0.4% of the frame height thick unless an image is used.",
           "- **Files that are missing** from `assets/`: leave a sound or music out; for a picture, draw a plain outlined box with its file name. Tell the user which.",
           "- A move affects only the layer it names, not the labels around it.",
           "- **same** layers continue from an earlier beat: same place, colour and words as at the end of that beat, and still at 30% opacity if it was dimmed.",
           "- **image** and **video** layers show the file from `assets/`, whole and undistorted inside the box (`object-fit: contain`). **drawing** layers are built in code from their description. **camera** is the presenter's footage, cut to the film's clock: `main` as graded, `room` in the chosen background, `person` cut out so that layers below show behind, `empty` the room without them. It fills its box (`object-fit: cover`); `crop` is the part of it that is used. **video** starts at `from=` seconds.",
           "- **Cue times** read `+0.86s (7.86s)`: seconds after the beat starts, then seconds from the start of the video. Use the first inside a scene with its own clock.",
           "- **Sound:** there is no voice; the music leads at full volume and starts with the film. Effects at 0.35 unless a cue says `vol=`, one frame after their picture. "
           "`music: duck` lowers the music to 40%, `resume` brings it back, `swell` raises it to 140%, `stop` cuts it off." if voiceless(head) else
           f"- **Sound:** voiceover at full volume, music at {head['music-level'] + " of its file's own level" if head.get('music-level') else format(0.14 * float(head.get('music-volume') or 1), '.3g')}, effects at 0.35 unless a cue says `vol=`. Start an effect one frame after its picture. "
           "`music: duck` halves the music, `resume` brings it back, `swell` raises it to 0.3, `stop` cuts it off.", ""]
    kinds = {l["kind"] for b in beats for l in b.scene.values()} & set(parts.KINDS)
    more = [f"- **{k}** layers: {parts.KINDS[k]}." for k in parts.KINDS if k in kinds]
    if kinds & parts.COUNTED:
        more.append("- Every item of a chart or chat keeps its place from the start; one that an `add` cue brings in is invisible until then. `shown=2` means only the first two are there at first. `max` is the value that fills the chart's height.")
    if any(b.view != WHOLE or b.view_end != WHOLE for b in beats):
        more.append("- **view** is the part of the picture that fills the frame when a beat starts, as a box. Text, captions and drawings keep their boxes; only the camera moves.")
    if head.get("look", "line") != "line":
        more.append(f"- **look** is `{head['look']}`: " + {"whiteboard": "hand-drawn lines a little uneven; `draw-in`, `wipe-in` and `add` follow a marker pen, line after line. Bars are outlined and hatched, messages written.",
                    "paper": "everything is cut paper: grain on the ground, a white cut edge round pictures, soft shadows, moves in 12 steps a second.",
                    "editorial": "a moving magazine page: big serif headlines, thin rules, much empty space; line height 1.02, letters 1.5% closer, lining figures."}[head["look"]])
    if parts.captions_on(head.get("captions"), size):
        box = " ".join(map(str, caption_place(size, head)[0]))
        more.append(f"- **Captions** are on: the spoken words in short groups in the box `{box}`, " + ("few and large, light with a dark edge, each popping up when it is spoken" + (f"; in the accent colour and larger: {head['captions-key']}" if head.get("captions-key") else "")
                    if head.get("captions-style") == "kinetic" else "the current word in colour") + ", above everything.")
    out[-1:] = [*more, ""]
    if used:
        out += ["In the code below `el` is the layer, `T` the cue time, `D` the length, `W` and `H` the frame size in px. The length in the cue wins over the usual one.", "",
                "| Move | What it does | Usual length | GSAP |", "|---|---|---|---|"]
        out += [f"| {n} | {m['what']} | {m['sec']:g}s | `{m['gsap']}` |".replace(" || ", r" \|\| ") for n, m in MOVES.items() if n in used]
        out.append("")
    out += ["Transitions play as the new beat starts, at time `S`. Keep the old beat on screen, on its last picture, for the length of the transition after its own end; the new beat lies on top. Layers without an entrance arrive with the transition.", "",
            "| Transition | What it does | Length | GSAP |", "|---|---|---|---|"]
    out += [f"| {n} | {m['what']} | {m['sec']:g}s | `{m['gsap']}` |" for n, m in TRANSITIONS.items() if n in entry]
    return out + [GUIDE[1]]


def write_times(path, lines, beats, head, size, fps, end):
    lines = list(lines)
    for b in beats:
        for e in b.events:
            row = lines[e["row"]]
            parts = re.split(r"(?<!\\)\|", row.strip().strip("|"))
            at = [c.lower() for c in b.columns].index("time")
            parts[at] = f" +{round(e['t'], 2) - round(b.start, 2):.2f}s ({e['t']:.2f}s) "
            lines[e["row"]] = "|" + "|".join(parts) + "|"
    out, beat, by_line, skip = [], None, {b.line: b for b in beats}, False
    for n, s in enumerate(lines):
        if s == GUIDE[0]:
            skip = True
        if skip:
            skip = s != GUIDE[1]
            continue
        if re.match(r"#{1,2}\s", s):
            beat = by_line.get(n)
        if beat and re.match(rf"-\s+({'|'.join(OWNED)})\s*:", s):
            continue
        out.append(s)
        if n in by_line:
            out += ["", f"- start: {beat.start:.2f}s", f"- duration: {round(beat.end, 2) - round(beat.start, 2):.2f}s", f"- poster: {beat.poster:.2f}s"]
        elif beat and out[-1] == "" and re.match(r"- poster:", out[-2]):
            out.pop()  # keep the list in one piece
    first = next(i for i, s in enumerate(out) if re.match(r"##\s+Beat\s", s))
    while out[first - 1] == "":
        first -= 1
        del out[first]
    out[first:first] = ["", *guide(head, beats, size, fps), ""]
    top = out.index("---", 1)
    out[1:top] = [s for s in out[1:top] if not s.startswith("duration:")] + [f"duration: {end:.2f}s"]
    path.write_text("\n".join(out).rstrip() + "\n", encoding="utf-8")


def asset_list(folder, used, listed, beats, size):
    known = folder / "assets" / "credits.json"
    credits = json.loads(known.read_text(encoding="utf-8")) if known.is_file() else {}
    rows = {"need": [], "todo": [], "ready": []}
    for name, uses in sorted(used.items(), key=lambda kv: kv[1][0][1]):
        a = listed.get(name, {"what": "", "how": "user"})
        have = (folder / "assets" / name).is_file()
        spots = ", ".join(dict.fromkeys(f"beat {b.number} ({clock(t)})" for b, t, _ in uses))
        layer = uses[0][2]
        if layer:
            w, h = (round(layer["box"][2] / 100 * size[0]), round(layer["box"][3] / 100 * size[1]))
            form = "vector" if name.endswith(".svg") else f"at least {w}x{h} px"
            form += ", see-through background" if name.startswith(("logo_", "sticker_")) else ""
        else:
            form = "clean recording, no music or voices" if name.startswith("sfx_") else "no vocals; you must hold the rights"
        how = a["how"]
        if have:
            c = credits.get(name)
            source = f"[{c['license'].upper()}, {c['creator']}]({c['page']})" if c else {"d": "drawn, free to use", "s": "made here, free to use"}.get(how[0], "supplied by you")
            rows["ready"].append(f"| `{name}` | {a['what']} | {spots} | {source} |")
        elif how.startswith("user") or how.startswith("find"):
            words = how.partition(":")[2].strip() or a["what"]
            rows["need"].append(f"| `{name}` | {a['what']} | {form} | {spots} | {words} |")
        else:
            rows["todo"].append(f"| `{name}` | {a['what']} | {spots} | {how} |")
    out = [f"# Assets: {len(rows['ready'])} of {len(used)} ready", "",
           "Put every file in the `assets` folder beside this page, with exactly the name shown. Then ask for the storyboard to be rebuilt, and this list updates.", ""]
    if rows["need"]:
        out += ["## For you to collect", "", "| File name | What it is | Format | Where it plays | Where to look or what to search |", "|---|---|---|---|---|", *rows["need"], "",
                "Free sources: [Pixabay](https://pixabay.com), [Mixkit](https://mixkit.co) (check each item's licence), [Freesound](https://freesound.org) "
                "(choose CC0 or Attribution, not NonCommercial). Take logos from the brand's own press page.", ""]
    if rows["todo"]:
        out += ["## Still to be made", "", "| File name | What it is | Where it plays | How |", "|---|---|---|---|", *rows["todo"], ""]
    if rows["ready"]:
        out += ["## Ready", "", "| File name | What it is | Where it plays | Source |", "|---|---|---|---|", *rows["ready"], ""]
    need = [credits[n]["credit"] for n in used if credits.get(n, {}).get("credit") and (folder / "assets" / n).is_file()]
    if need:
        out += ["## Credits to publish", "", "These licences require credit. Paste this into the video description:", "", *[f"- {c}" for c in need], ""]
    (folder / "storyboard_assets.md").write_text("\n".join(out), encoding="utf-8")
    return rows


def write_board(folder, head, beats, words, palette, size, fps, used):
    data = {"title": head.get("title", "Storyboard"), "type": head.get("type", ""), "style": head.get("style", ""),
            "voice": head.get("voiceover", ""), "music": head.get("music", "none"), "size": size, "fps": fps, "palette": palette, "moves": {n: m["group"] for n, m in MOVES.items()},
            "fonts": {k[5:]: head[k] for k in ("font-display", "font-body") if head.get(k)}, "sample": head.get("stage") == "sample",
            "look": head.get("look", "line"), "captions": parts.captions_on(head.get("captions"), size), "captionsColor": head.get("captions-color"),
            "assets": {n: (folder / "assets" / n).is_file() for n in used}, "end": beats[-1].end,
            "beats": [{"n": b.number, "title": b.title, "start": b.start, "end": b.end, "poster": b.start + b.poster, "back": b.back, "view": b.view,
                       "enter": b.enter, "enterSec": TRANSITIONS[b.enter]["sec"], "focus": b.meta.get("focus", ""), "scene": b.meta.get("scene", ""),
                       "done": b.meta.get("done", ""), "notes": b.notes, "layers": list(b.scene.values()), "events": b.events,
                       "words": [] if b.silent else [[w["text"], round(w["start"], 2)] for w in words[b.first:b.last]]} for b in beats]}
    if head.get("captions-style") == "kinetic":
        data["captionsStyle"] = "kinetic"
        data["captionsKey"] = [k.strip() for k in head.get("captions-key", "").split(",") if k.strip()]
    if head.get("captions-top"):
        data["captionsTop"] = float(head["captions-top"])
    if head.get("music-level"):
        data["musicLevel"] = float(head["music-level"].rstrip("% "))
    if head.get("music-volume"):
        data["musicVolume"] = float(head["music-volume"])
    data["source"] = hashlib.sha1((folder / "storyboard.md").read_bytes()).hexdigest()[:16]     # so that a later edit is noticed, whatever the file's date says
    (folder / "_work" / "storyboard.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    del data["source"]
    sketch = lambda l, content: parts.draw(l["kind"], content, l["style"], l["box"][2] * size[0] / 100, l["box"][3] * size[1] / 100, size, palette, head.get("look", "line"))
    if voiceless(head):
        data["voice"], data["mute"] = "_work/preview.m4a", True
    data["captionsBox"] = caption_place(size, head)
    for b, old in zip(data["beats"], beats):  # the page shows the parts as they are drawn in the film
        b["layers"] = [{**l, "html": sketch(l, l["content"])} if l["kind"] in parts.KINDS else l for l in b["layers"]]
        b["events"] = [{**e, "html": sketch(old.scene[e["layer"]], e["move"]["pose"])} if e["move"] and e["move"].get("pose") else e for e in b["events"]]
    text = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    page = (HERE / "storyboard_board.html").read_text(encoding="utf-8")
    page = page.replace("__TITLE__", html.escape(data["title"])).replace("__DATA__", text)
    (folder / "storyboard.html").write_text(page, encoding="utf-8")


def listen_to(folder, head, length, root):
    """Without a voice the page needs something to play along with: the music, or silence, as long as the film."""
    ff, bed = ffmpeg_path(root), folder / "assets" / head.get("music", "none")
    run = lambda *a: subprocess.run([str(ff), "-v", "error", "-y", *map(str, a), "-t", f"{length:.3f}", "-c:a", "aac", str(folder / "_work" / "preview.m4a")],
                                    capture_output=True, text=True)
    if bed.is_file():
        r = run("-stream_loop", "-1", "-i", bed, "-vn")
        if r.returncode:
            problem("Assets", f"`{bed.name}` cannot be played: {r.stderr.strip()[-150:]}")
            return stop_if_problems()
        text = subprocess.run([str(ff), "-hide_banner", "-i", str(bed)], capture_output=True, text=True, errors="replace").stderr
        m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", text)
        have = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else length
        if have < length - 0.5:
            warn("Settings", f"the music is {have:.1f}s long and the film {length:.1f}s, so it starts again at {have:.1f}s; `music {have:.1f}s` and later cues follow the film's clock")
    else:
        run("-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo")


def music(a, root):
    """Where things happen in a piece of music, so that pictures can land on it."""
    import numpy as np
    from rhythm import clock as at, grid, hits, level, pulse, spark, squeeze, turns
    from whisper_words import RATE, load_audio
    wav = load_audio(root, a.audio)
    total = len(wav) / RATE
    if total < 2 or np.abs(wav).max() < 1e-3:
        die(f"{a.audio} is shorter than two seconds or silent")
    wav = wav / np.abs(wav).max()
    db, (lift, found) = level(wav), hits(wav)
    bpm, steady = pulse(lift)
    print(f"{Path(a.audio).name}: {total:.1f}s. Nobody has listened; these are measurements.\n")
    rows = max(1, math.ceil(total / 30))
    for i in range(rows):
        part = db[i * 300:(i + 1) * 300]
        if len(part) > 5:
            print(f"Level {at(i * 30):>7} on, one mark each {len(part) / 10 / min(60, len(part)):.1f}s: {spark(squeeze(part, 60), max(db.min(), db.max() - 40), db.max())}")
    if steady >= 0.2:
        bass, _ = hits(wav, low=True)
        first, step = grid(bass if bass.std() > 0.02 else lift, bpm)
        rise = max(turns(db), key=lambda x: x[1], default=(0, 0))      # a new section starts on the first beat of a bar
        bar = first + (round((rise[0] - first) / step) % 4 if rise[1] > 0 else 0) * step
        print(f"\nBeat: about {60 / step:.0f} per minute, one every {step:.3f}s from {first:.2f}s. Bars, if it counts in four: "
              + ", ".join(f"{bar + i * 4 * step:.2f}" for i in range(min(16, int((total - bar) / (4 * step)) + 1))))
    else:
        print("\nBeat: none that is steady; use the turns and hits.")
    change = turns(db)
    print("Turns: " + (", ".join(f"{at(t)} {'louder' if s > 0 else 'quieter'} by {abs(s):.0f} dB" for t, s in change[:12]) or "none, the level is even"))
    strong = []
    for t, s in sorted(found, key=lambda x: -x[1]):
        if len(strong) < 16 and all(abs(t - u) > 0.4 for u in strong):
            strong.append(t)
    print("Strongest hits: " + ", ".join(f"{t:.2f}" for t in sorted(strong)))
    best = max((t for t, s in change if s > 0), key=lambda t: dict(change)[t], default=None)
    if best is not None:
        print(f"\nThe music opens up most at {best:.1f}s: the biggest change in the picture belongs there (`music {best:.1f}s` as a cue, `- hold: until music {best:.1f}s` for a beat).")


def check_facts(folder, beats, words):
    """video.json: private things that would be seen or read, and names that are nearly right."""
    facts = video_facts(folder)
    for b in beats:
        shown = []
        for l in b.scene.values():
            if l["kind"] in ("text", *parts.KINDS):
                shown.append((l["name"], re.sub(r"<br>|\*", " ", l["content"])))
        shown += [(e["layer"], e["move"]["text"]) for e in b.events if e["move"] and e["move"].get("text")]
        for name, text in shown:
            for p in facts.get("private", []):
                if spoken_of(p, text):
                    problem(b.where, f"`{name}` shows \"{p}\", which video.json lists as private")
            for n in facts.get("names", []):
                k = len(n.split())
                said = re.findall(r"[\w'’.-]+", text)
                for i in range(len(said) - k + 1):
                    got = " ".join(said[i:i + k]).strip(".'’-")
                    if got != n and difflib.SequenceMatcher(None, got.lower(), n.lower()).ratio() > 0.8 and not got.isupper():
                        warn(b.where, f"`{name}` says \"{got}\"; video.json writes it \"{n}\"")
        if not b.silent:
            for p in facts.get("private", []):
                if spoken_of(p, " ".join(w["text"] for w in words[b.first:b.last])):
                    problem(b.where, f"the voice says \"{p}\", which video.json lists as private, so it would be heard and stand in the subtitles; cut it out of the voice")


def stop_if_problems():
    if problems:
        print("\n".join(f"FIX   {p}" for p in problems))
        print(f"\n{len(problems)} to fix. No file was changed.")
        sys.exit(1)


def build(a, root):
    folder = Path(a.dir)
    path, timing = folder / "storyboard.md", folder / "_work" / "words.json"
    if not path.is_file():
        die(f"no {path}")
    lines, head, beats, assets = parse(path)
    mute = voiceless(head)
    if not mute and not timing.is_file():
        die("run `words` first; there are no word times in _work/words.json. For a film without a voice write `voiceover: none` in the settings")
    spoken = {"words": [], "duration": 0} if mute else json.loads(timing.read_text(encoding="utf-8"))
    words = spoken["words"]
    if mute:
        timing.parent.mkdir(parents=True, exist_ok=True)
        if head.get("captions") == "on":
            problem("Settings", "captions show spoken words, and there is no voice; leave `captions` out")
        head["captions"] = "off"
        if head.get("music", "none").lower() == "none":
            warn("Settings", "there is no voice and no music, so only the effects are heard; name a file in `music`, or say in the Look section that silence is meant")
    if not beats:
        die("no beats; each one starts with a line like `## Beat 1: The hook`")
    palette = {k[6:]: v for k, v in head.items() if k.startswith("color-")}
    m = re.fullmatch(r"(\d+)\s*x\s*(\d+)", head.get("format", ""))
    if not m:
        problem("Settings", "format must look like 1920x1080")
    for need in ("ground", "ink"):
        if need not in palette:
            problem("Settings", f"color-{need} is missing")
    for k, v in palette.items():
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", v):
            problem("Settings", f"color-{k} must be a hex colour such as #1A2B3C")
    look = head.get("look", "line")
    if look not in LOOKS:
        problem("Settings", f"unknown look `{look}`; use {', '.join(LOOKS)}")
    elif look != "line":
        for role, font in zip(("font-display", "font-body"), LOOKS[look]):
            head.setdefault(role, font)
    if head.get("captions", "on") not in ("on", "off"):
        problem("Settings", "captions is `on` or `off`; leave it out for on in a vertical film and off in others")
    if head.get("music-volume") and not re.fullmatch(r"\d*\.?\d+", head["music-volume"]):
        problem("Settings", f"music-volume `{head['music-volume']}` is a number: 1 is the usual level of the music, 0.5 half of it")
    if head.get("music-level"):
        share = re.fullmatch(r"(\d*\.?\d+)\s*%", head["music-level"])
        if not share or not 0 < float(share[1]) <= 100:
            problem("Settings", f"music-level `{head['music-level']}` must look like 2%: how much of the music file's own level is left under the voice")
        elif head.get("music-volume"):
            problem("Settings", "music-level and music-volume set the same thing; keep music-level")
        elif mute:
            problem("Settings", "music-level is for music under a voice; without a voice the music leads, so leave it out, or use music-volume")
    if head.get("captions-color") and head["captions-color"] not in palette:
        problem("Settings", f"captions-color `{head['captions-color']}` is not in the palette")
    if head.get("captions-style", "plain") not in ("plain", "kinetic"):
        problem("Settings", "captions-style is `kinetic` (few large words that pop up as they are spoken, for footage), or leave it out")
    if head.get("captions-top") and not (re.fullmatch(r"\d+(\.\d+)?", head["captions-top"]) and float(head["captions-top"]) <= 86):
        problem("Settings", "captions-top is the height of the captions' upper edge in % of the frame, for example 44")
    if head.get("captions-key") and head.get("captions-style") != "kinetic":
        problem("Settings", "captions-key works only with `captions-style: kinetic`")
    missed = [k.strip() for k in head.get("captions-key", "").split(",") if k.strip() and not parts.key_words(words, [k])]
    if missed:
        warn("Settings", f"captions-key: {', '.join(missed)} is not spoken, so nothing is lifted; use the words as they are said")
    if [b.number for b in beats] != list(range(1, len(beats) + 1)) and head.get("stage") != "sample":
        problem("Storyboard", "beats must be numbered 1, 2, 3 ... without gaps")
    for b in beats:
        b.columns = []
        first = next((c["row"] for c in b.cues), None)
        if first is not None:
            b.columns = next(cells(lines[n]) for n in range(first, 0, -1) if "at" in [c.lower() for c in cells(lines[n])])
            for need in ("time", "layer", "move", "sound"):
                if need not in [c.lower() for c in b.columns]:
                    problem(b.where, f"the cue table needs a `{need}` column")
        for row in b.layers:
            if not {"layer", "kind", "content", "box"} <= set(row):
                problem(b.where, "the layer table needs the columns layer, kind, content, box and style")
                break
    stop_if_problems()
    size, fps, safe = (int(m[1]), int(m[2])), seconds(head.get("fps"), 30), seconds(head.get("safe"), 5)
    place_beats(beats, words, spoken["duration"], head.get("stage") == "sample", mute)
    stop_if_problems()
    resolve(beats, words, palette, fps)
    stop_if_problems()
    for i in range(len(beats)):
        check_beat(beats, i, palette, size, safe, head, parts.captions_on(head.get("captions"), size))
    check_face(beats, folder)
    check_facts(folder, beats, words)
    stop_if_problems()
    used, listed = check_film(head, beats, assets, folder)
    stop_if_problems()
    for b in beats:
        b.poster = poster(b)
    write_times(path, lines, beats, head, size, fps, beats[-1].end)
    if mute:
        listen_to(folder, head, beats[-1].end, root)
    write_board(folder, head, beats, words, palette, size, fps, used)
    rows = asset_list(folder, used, listed, beats, size)
    for w in warnings:
        print(f"CHECK {w}")
    print(f"\n{len(beats)} beats, {beats[-1].end:.1f}s, {len(warnings)} to check")
    print(f"Assets: {len(rows['ready'])} ready, {len(rows['todo'])} still to be made, {len(rows['need'])} for the user to collect")
    print(f"Wrote {path}, storyboard.html and storyboard_assets.md")


def kit(a, root):
    """Save the look of an approved film for the next video of the channel: settings, the Look section, sounds, shared pictures and some beats as examples."""
    folder = Path(a.dir)
    lines, head, beats, assets = parse(folder / "storyboard.md")
    if not re.fullmatch(r"[a-z0-9_]+", a.name):
        die("name the kit in lower case, digits and _, for example my_channel")
    out = root / "assets" / "kits" / a.name
    if out.exists() and not a.again:
        die(f"{out} exists; choose another name, or add --again to replace it")
    if a.music_level and not re.fullmatch(r"\d*\.?\d+%", a.music_level):
        die("--music-level must look like 2%")
    data = folder / "_work" / "storyboard.json"
    if not data.is_file():
        die("run `build` first")
    shared = {}
    for b in json.loads(data.read_text(encoding="utf-8"))["beats"]:
        for f in {l["content"].strip("`") for l in b["layers"] if l["kind"] == "image"}:
            shared[f] = shared.get(f, 0) + 1
    listed = {x["file"].strip("`"): x for x in assets}
    more = [f.strip() for f in (a.files or "").split(",") if f.strip()]
    wanted = list(dict.fromkeys([f for f in listed if f.startswith("sfx_")] + [f for f, k in shared.items() if k >= 3] + more))
    leave = {f.strip() for f in (a.without or "").split(",")}
    wanted = [f for f in wanted if f not in leave]
    for f in wanted:
        if f not in listed or not (folder / "assets" / f).is_file():
            die(f"{f} is not in the Assets table or not in {folder / 'assets'}")
        if f.startswith("video_"):
            die(f"{f} is footage; a kit holds only drawings, sounds and music")
    if out.exists():
        shutil.rmtree(out)
    (out / "media").mkdir(parents=True)
    book = folder / "assets" / "credits.json"
    credits = json.loads(book.read_text(encoding="utf-8")) if book.is_file() else {}
    for f in wanted:
        shutil.copy2(folder / "assets" / f, out / "media" / f)
    (out / "media" / "credits.json").write_text(json.dumps({f: credits[f] for f in wanted if f in credits}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    keep = {k: v for k, v in head.items() if k.startswith(("color-", "font-")) or k in ("type", "style", "format", "fps", "look", "captions", "captions-color", "captions-style", "max-still", "safe", "music-level", "music-volume")}
    if a.music_level:
        keep.pop("music-volume", None)
        keep["music-level"] = a.music_level
    text = "\n".join(lines)
    look = re.search(r"^## Look\n(.*?)(?=^## |^<!-- guide|\Z)", text, re.S | re.M)
    (out / "kit.json").write_text(json.dumps({"settings": keep, "music": head["music"] if head.get("music") in wanted else None, "look": look[1].strip() if look else "",
                                              "assets": [[f, listed[f]["what"], listed[f]["how"]] for f in wanted]}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    chosen = [int(n) for n in re.findall(r"\d+", a.beats)] if a.beats else [b.number for b in beats[:4]]
    texts = dict(zip([b.number for b in beats], re.findall(r"^## Beat .*?(?=^## |\Z)", text, re.S | re.M)))
    lost = [n for n in chosen if n not in texts]
    if lost:
        die(f"there is no beat {lost[0]}")
    (out / "example.md").write_text(f"# Finished beats in this look, {head['format']}\n\nTake over boxes, sizes and moves, not the words or the pictures.\n\n" + "".join(texts[n] for n in chosen), encoding="utf-8")
    print(f"Wrote {out}: settings, {len(wanted)} files, beats {', '.join(map(str, chosen))} as examples.\nFiles: {', '.join(wanted)}")
    print("Look at the pictures and read example.md: nothing private, no face, and nothing that belongs to one video only. Leave files out with --without, take others with --files. "
          "Then use it with `start --kit " + a.name + "`, or `\"kit\": \"" + a.name + "\"` in a video.json.")


def start_from_kit(a, root, folder, name):
    home = root / "assets" / "kits" / name
    if not (home / "kit.json").is_file():
        have = sorted(p.parent.name for p in (root / "assets" / "kits").glob("*/kit.json"))
        die(f"there is no kit `{name}`" + (f"; there are: {', '.join(have)}" if have else "; make one from an approved film with `kit`"))
    k = json.loads((home / "kit.json").read_text(encoding="utf-8"))
    settings, own = k["settings"], k["settings"]["format"]
    size = {"landscape": "1920x1080", "square": "1080x1080", "vertical": "1080x1920"}.get(a.frame, own)
    if a.no_voice:
        settings = {x: v for x, v in settings.items() if x not in ("captions", "captions-color", "captions-style", "music-level")}
    level = video_facts(folder).get("music_level")
    if level and not a.no_voice:
        settings = {**{x: v for x, v in settings.items() if x != "music-volume"}, "music-level": level}
    (folder / "assets").mkdir(parents=True, exist_ok=True)
    for f, _, _ in k["assets"]:
        if not (folder / "assets" / f).exists():
            shutil.copy2(home / "media" / f, folder / "assets" / f)
    new = json.loads((home / "media" / "credits.json").read_text(encoding="utf-8"))
    book = folder / "assets" / "credits.json"
    if new:
        book.write_text(json.dumps({**new, **(json.loads(book.read_text(encoding="utf-8")) if book.is_file() else {})}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    title = " ".join(a.title.split())
    head = {"title": title, **{x: v for x, v in settings.items() if not x.startswith("color-")}, "format": size, "voiceover": voice_for(a, folder), "music": k["music"] or "none", "stage": "sample",
            **{x: f'"{v}"' for x, v in settings.items() if x.startswith("color-")}}
    (folder / "storyboard.md").write_text("---\n" + "\n".join(f"{x}: {v}" for x, v in head.items()) + f"\n---\n\n# {title}\n\n## Look\n\n{k['look']}\n\n## Assets\n\n| file | what | how |\n|---|---|---|\n"
                                         + "".join(f"| {f} | {what} | {how} |\n" for f, what, how in k["assets"]), encoding="utf-8")
    print(f"Wrote {folder / 'storyboard.md'} with the kit `{name}` and {len(k['assets'])} files in assets/.")
    print(f"Now read {home / 'example.md'}: finished beats in this look. Take over their boxes and text sizes, not their pictures or words." + ("" if size == own else f" They are for {own}; this film is {size}, so the boxes need new places."))
    print("Correct the Look section where it speaks about the earlier film. Files no beat uses in the end can go from the Assets table. Then write your beats above `## Assets` and run `build`.")


def voice_for(a, folder):
    timing = folder / "_work" / "words.json"
    if timing.is_file() and not a.no_voice:
        return Path(os.path.relpath(json.loads(timing.read_text(encoding="utf-8"))["audio"], folder)).as_posix()
    return "none" if a.no_voice else "../voiceover/voiceover.wav"


def start(a, root):
    """A new storyboard.md with the settings of an approved look, and that look's sounds."""
    facts = video_facts(a.dir)
    if (Path(a.dir) / "storyboard.md").exists():
        die(f"{Path(a.dir) / 'storyboard.md'} exists and is left as it is; edit it, or use another --dir")
    if not a.look and (a.kit or facts.get("kit")):
        return start_from_kit(a, root, Path(a.dir), a.kit or facts["kit"])
    a.look = a.look or facts.get("look") or die("say which look: --look whiteboard, paper or editorial, or --kit NAME")
    if a.look not in LOOKS or a.look == "line":
        die(f"unknown look `{a.look}` in video.json; `start` knows whiteboard, paper and editorial")
    if not a.frame:
        die("say which --frame: landscape, square or vertical")
    folder, looks = Path(a.dir), HERE.parent / "assets" / "looks"
    path, example = folder / "storyboard.md", looks / f"{a.look}_{a.frame}.md"
    title, voice = " ".join(a.title.split()), voice_for(a, folder)
    text = example.read_text(encoding="utf-8").split("## Beat 1")[0]
    text = re.sub(r"^title: .*$", lambda _: f"title: {title}", text, count=1, flags=re.M)
    text = re.sub(r"^# .*$", lambda _: f"# {title}", text, count=1, flags=re.M)
    text = re.sub(r"^voiceover: .*$", lambda _: f"voiceover: {voice}", text, count=1, flags=re.M)
    if a.no_voice:
        text = re.sub(r"^captions(-color)?: .*\n", "", text, flags=re.M).replace(" with captions", "")
    if facts.get("music_level") and not a.no_voice:
        text = re.sub(r"^(music: .*)$", lambda m: f"{m[1]}\nmusic-level: {facts['music_level']}", text, count=1, flags=re.M)
    sounds = [row for row in example.read_text(encoding="utf-8").splitlines() if row.startswith("| sfx_")]
    assets = folder / "assets"
    assets.mkdir(parents=True, exist_ok=True)
    book = assets / "credits.json"
    credits = json.loads(book.read_text(encoding="utf-8")) if book.is_file() else {}
    known = json.loads((looks / "media" / "credits.json").read_text(encoding="utf-8"))
    for name in (cells(row)[0] for row in sounds):
        if not (assets / name).exists():
            shutil.copy2(looks / "media" / name, assets / name)
            if name in known:
                credits[name] = known[name]
    if credits:
        book.write_text(json.dumps(credits, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    path.write_text(text + "## Assets\n\n| file | what | how |\n|---|---|---|\n" + "\n".join(sounds) + "\n", encoding="utf-8")
    print(f"Wrote {path} with the settings of `{a.look}`, {a.frame}, and {len(sounds)} sounds in {assets}")
    print(f"Now read {example}: finished beats in this look and frame. Take over their boxes and text sizes, not their pictures or words.")
    if a.no_voice:
        print("The example is timed to a voice. Without one, give each beat `- voiceover: none` and `- hold: 3s`, and write cues as `start +0.8s` or `music 8.4s`. "
              "There are no captions, so their place is free.")
        print(f"For the timing read {looks / 'no_voice_vertical.md'}: a finished film on music.")
    print("Then write your beats above `## Assets` and run `build`.")


def words(a, root):
    from whisper_words import RATE, UNHEARD, Listener, load_audio
    folder, script = Path(a.dir), Path(a.script) if a.script else None
    if a.language in UNHEARD and not (script and a.manifest):
        die(f"the local listener cannot follow {a.language}; give --script and the --manifest that the voice flow wrote beside its clips")
    wav = load_audio(root, a.audio)
    total = len(wav) / RATE
    heard = None if a.language in UNHEARD else Listener(root, a.language).words(wav)
    work = folder / "_work"
    work.mkdir(parents=True, exist_ok=True)
    if heard is None:
        lines, clips = script_lines(script.read_text(encoding="utf-8")), json.loads(Path(a.manifest).read_text(encoding="utf-8"))["clips"]
        if {c["line"] for c in clips} != set(range(1, len(lines) + 1)):
            die("the manifest was made from another script: it has a different number of lines")
        found = spread(lines, clips, wav, RATE)
        print(f"{len(found)} words. Lines and pauses are exact; words inside a sentence are shared out by length, usually right to 0.1 s and at worst to about 0.8 s")
    elif script:
        lines = script_lines(script.read_text(encoding="utf-8"))
        found, share = align(lines, heard, total)
        if share < 0.7:
            die(f"only {share:.0%} of the script was heard in the recording; is it the right script and language?")
        if a.manifest:
            clips = json.loads(Path(a.manifest).read_text(encoding="utf-8"))["clips"]
            if len({c["line"] for c in clips}) == len(lines):
                snap_to_manifest(found, clips)
            else:
                print("NOTE: the manifest has a different number of lines than the script, so it was not used")
        print(f"{len(found)} words, {share:.0%} heard as written; the rest are timed from their neighbours")
    else:
        text = re.sub(r"\s+%", "%", " ".join(w for w, _, _ in heard))  # Whisper may split "17%"
        text = re.sub(r"([.!?])\s+", r"\1\n", text)
        draft = work / "transcript.md"
        draft.write_text(text + "\n", encoding="utf-8")
        found, _ = align(script_lines(text), heard, total)
        print(f"{len(found)} words. No script was given, so correct {draft} and run this again with --script {draft}")
    for w in found:
        w["start"], w["end"] = round(w["start"], 3), round(w["end"], 3)
    (work / "words.json").write_text(json.dumps({"audio": str(a.audio), "duration": round(total, 3), "words": found}, ensure_ascii=False, indent=0), encoding="utf-8")
    line = 0
    for w in found:
        if w["line"] != line:
            line = w["line"]
            print(f"\n{line:>3}  {w['start']:7.2f}s  ", end="")
        print(w["text"], end=" ")
    print()


def next_step(a, root):
    """Where the storyboard stands, in a few lines, for somebody who knows nothing about it."""
    folder = Path(a.dir)
    path, data, timing = folder / "storyboard.md", folder / "_work" / "storyboard.json", folder / "_work" / "words.json"
    if not path.is_file():
        print(f"{folder}\n- word times: {'there' if timing.is_file() else 'none'}\n\nNEXT  " + ("step 3: let the user choose look and frame, then `start`" if timing.is_file() else "step 2: gather; `words` if there is a voice"))
        return
    _, head, beats, _ = parse(path)
    d = json.loads(data.read_text(encoding="utf-8")) if data.is_file() else {}
    sample = head.get("stage") == "sample"
    fresh = d["source"] == hashlib.sha1(path.read_bytes()).hexdigest()[:16] if "source" in d else bool(d) and data.stat().st_mtime >= path.stat().st_mtime - 2
    print(f"{path}\n- {len(beats)} beats{' (stage: sample)' if sample else ''}, {head.get('format')}, look {head.get('look', 'line')}, " + ("no voice" if voiceless(head) else f"voice {head.get('voiceover')}"))
    lost = [n for n in d.get("assets", {}) if not (folder / "assets" / n).is_file()]
    if d:
        print(f"- built: {d['end']:.1f}s" + ("" if fresh else ", but storyboard.md changed since") + (f"; {len(lost)} files missing in assets/, listed in storyboard_assets.md" if lost else "; every file is there"))
    print("\nNEXT  " + ("step 3: write the opening beats" if not beats else "`build`" if not d or not fresh else
                         "step 3: the user has to approve the opening on storyboard.html; then step 4, the remaining beats" if sample else
                         "step 5: the missing files, then `build`" if any(n.startswith(("img_", "logo_", "sticker_", "video_")) for n in lost) else
                         "step 6: the user has to approve storyboard.html; then the render flow"))
    if beats and sample:
        print("READ  only storyboard.md, the script and references/storyboard_quick.md")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("words", help="time every spoken word")
    p.add_argument("--dir", required=True)
    p.add_argument("--audio", required=True)
    p.add_argument("--script", help="the exact narration, one paragraph per line")
    p.add_argument("--manifest", help="manifest.json from voice-generator or voice-cloning, for exact line starts")
    p.add_argument("--language", default="English")
    p = sub.add_parser("start", help="a new storyboard.md in an approved look")
    p.add_argument("--dir", required=True)
    p.add_argument("--kit", help="the saved look of a channel, from `kit`")
    p.add_argument("--look", choices=[k for k in LOOKS if k != "line"])
    p.add_argument("--frame", choices=["landscape", "square", "vertical"])
    p.add_argument("--title", required=True)
    p.add_argument("--no-voice", action="store_true", help="music and effects only")
    p = sub.add_parser("kit", help="save the look of an approved film for the channel's next video")
    p.add_argument("--dir", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--beats", help="finished beats to keep as examples, such as 2,7,10")
    p.add_argument("--files", help="more files from the Assets table, with commas between")
    p.add_argument("--without", help="files to leave out")
    p.add_argument("--music-level", help="percent of the music's own level, such as 2%%")
    p.add_argument("--again", action="store_true")
    p = sub.add_parser("next", help="where the storyboard stands and what comes next; first command of a new conversation")
    p.add_argument("--dir", required=True)
    p = sub.add_parser("music", help="measure a piece of music, to time a film without a voice on it")
    p.add_argument("--dir", help="not needed; accepted like in the other commands")
    p.add_argument("--audio", required=True)
    p = sub.add_parser("build", help="check the storyboard and write the board and asset list")
    p.add_argument("--dir", required=True)
    for c in ("find", "fetch"):
        p = sub.add_parser(c)
        p.add_argument("what")
        p.add_argument("--kind", required=True, choices=["audio", "images"])
        if c == "fetch":
            p.add_argument("--dir", required=True)
            p.add_argument("--as", dest="name", required=True)
    a = ap.parse_args()
    if a.cmd in ("find", "fetch"):
        import free_media
        if a.cmd == "find":
            return free_media.find(a.what, a.kind)
        if not FILE.fullmatch(a.name):
            die("name the file like sfx_whoosh_soft.mp3 or img_kitchen.jpg")
        return free_media.fetch(a.what, a.kind, Path(a.dir) / "assets" / a.name)
    {"words": words, "music": music, "start": start, "build": build, "kit": kit, "next": next_step}[a.cmd](a, repo_root())


if __name__ == "__main__":
    main()
