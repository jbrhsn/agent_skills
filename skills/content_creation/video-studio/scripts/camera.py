"""The presenter's footage for the film: one short file for every beat and kind of picture, and only where the storyboard shows it.

A file is named after what it shows: the pictures of the recording, the grading and the room. So a beat that only moves in time,
or whose neighbour changes, keeps its file, and a changed cut costs the beats it touches. Outlines are kept by their place in the
recording, so a row that becomes longer costs only the pictures that were added.
"""
import hashlib
import json
import math
import subprocess
import time
from collections import deque
from concurrent.futures import ThreadPoolExecutor

import numpy as np

import person as P
from repo_env import die

KINDS = {"main": "mp4", "room": "mp4", "empty": "mp4", "person": "webm"}
OLD = ("video_camera.mp4", "video_room.mp4", "video_empty.mp4", "video_person.webm")     # as long as the film; made by earlier versions


def digest(data):
    return hashlib.sha1(json.dumps(data).encode()).hexdigest()[:14]


def part_key(p, c):
    return digest([p["file"], round(p["start"], 3), p["frames"], p["zoom"], c["size"], c["fps"], c.get("focus")])


def source_key(p, c):
    """The same for every length of a part, so that its pictures keep their numbers when its end moves."""
    return digest(["source", p["file"], round(p["start"], 3), p["zoom"], c["size"], c["fps"], c.get("focus")])


def let_pass(renderer):
    """Waits while clips are being rendered: the user waits for those, and together both are several times slower. Returns the seconds it waited."""
    said, start = False, time.time()
    while renderer.is_file() and time.time() - renderer.stat().st_mtime < 12:
        if not said:
            print("Clips are being rendered; the footage goes on after them", flush=True)
            said = True
        time.sleep(2)
    return time.time() - start if said else 0


# ---------- outlines ----------

class Outlines:
    def __init__(self, e, c, fine):
        self.e, self.c, self.fine, self.cutter = e, c, fine, None
        self.folder = e.work / "outline"
        self.folder.mkdir(exist_ok=True)

    def known(self, p, fine):
        """[(first, after the last, file)] of a part's pictures that are there."""
        out, end = [], "_fine" if fine else ""
        for f in self.folder.glob(f"{source_key(p, self.c)}_*.mkv"):
            bits = f.stem.split("_")
            if (len(bits) == 4) == fine and ".part" not in f.name:
                out.append((int(bits[1]), int(bits[2]), f))
        whole = self.folder / f"{part_key(p, self.c)}{end}.mkv"      # from an earlier version
        return sorted(out + ([(0, p["frames"], whole)] if whole.is_file() else []))

    def cover(self, p, a, b, fine):
        """How a..b is put together: [(first, after the last, file or None, first picture in the file)]"""
        out, at, have = [], a, self.known(p, fine)
        while at < b:
            fit = max((h for h in have if h[0] <= at < h[1]), key=lambda h: h[1], default=None)
            if fit:
                out.append((at, min(b, fit[1]), fit[2], at - fit[0]))
            else:
                out.append((at, min([b, *(h[0] for h in have if h[0] > at)]), None, 0))
            at = out[-1][1]
        return out

    def is_fine(self, p, a, b):
        return self.fine or all(x[2] for x in self.cover(p, a, b, True))

    def missing(self, p, a, b):
        return [(s, t) for s, t, f, _ in self.cover(p, a, b, self.is_fine(p, a, b)) if not f]

    def make(self, p, a, b, tick):
        fine, (W, H), fps = self.is_fine(p, a, b), self.c["size"], self.c["fps"]
        for s, t in self.missing(p, a, b):
            if self.cutter is None:
                self.cutter = P.Cutter(self.e.root, "fine" if self.fine else "normal")
                if self.cutter.kind == "cpu":
                    print("There is no graphics chip to cut out the person, so this is slow", flush=True)
            out = self.folder / f"{source_key(p, self.c)}_{s}_{t}{'_fine' if fine else ''}.mkv"
            tmp = out.with_suffix(".part.mkv")
            w = subprocess.Popen([str(self.e.ff), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "ffv1", str(tmp)], stdin=subprocess.PIPE)
            n = 0
            for f in P.read(self.e.ff, self.e.work / "cut.mp4", (W, H), p["first"] + s, t - s, fps):
                w.stdin.write((self.cutter(f) * 255).astype(np.uint8).tobytes())
                n += 1
                tick()
            w.stdin.close()
            if w.wait() or n != t - s:
                die("the outlines could not be saved; run `prepare` again")
            tmp.replace(out)

    def read(self, p, a, b):
        W, H = self.c["size"]
        for s, t, f, at in self.cover(p, a, b, self.is_fine(p, a, b)):
            if f is None:
                die("an outline is missing; run `prepare` again")
            r = subprocess.Popen([str(self.e.ff), "-v", "error", "-ss", f"{max(0, (at - 0.25) / self.c['fps']):.5f}", "-i", str(f), "-frames:v", str(t - s), "-f", "rawvideo", "-pix_fmt", "gray", "-"], stdout=subprocess.PIPE)
            for _ in range(t - s):
                raw = r.stdout.read(W * H)
                if len(raw) < W * H:
                    die(f"the outlines in {f.name} are damaged; delete it and run `prepare` again")
                yield np.frombuffer(raw, np.uint8).reshape(H, W).astype(np.float32) / 255
            r.stdout.close()
            r.wait()


# ---------- pieces ----------

def needed(film, c):
    """[{n, first, last, kinds}]: the frames in which each beat shows the presenter, with the transition into the next beat."""
    out, beats, fps = [], film["beats"], c["fps"]
    for b, after in zip(beats, [*beats[1:], None]):
        kinds = sorted({l["content"] for l in b["layers"] if l["kind"] == "camera"})
        first = round(b["start"] * fps)
        end = round(after["start"] * fps) if after and abs(after["start"] - b["end"]) < 0.05 else round(b["end"] * fps)      # as in film.py
        tail = math.ceil(after["enterSec"] * fps) + 1 if after and after["enterSec"] else 0
        last = min(end + tail, c["frames"])
        if kinds and first < last:
            out.append({"n": b["n"], "first": first, "last": last, "kinds": kinds})
    return out


def slices(c, first, last):
    """[(part, first, after the last)] of the cut's parts, in their own numbers."""
    return [(p, max(0, first - p["first"]), min(p["frames"], last - p["first"])) for p in c["parts"] if p["first"] < last and p["first"] + p["frames"] > first]


class Pieces:
    """rooms(): {(file, zoom): the picture behind the person}, asked for only when a beat shows it."""

    def __init__(self, e, c, grade, room, rooms, people, fine):
        self.e, self.c, self.grade, self.room, self.rooms, self.people = e, c, grade, room, rooms, people
        self.lines, self.dressed = Outlines(e, c, fine), None
        self.folder = e.video / "storyboard" / "assets" / "camera"
        self.folder.mkdir(parents=True, exist_ok=True)
        self.renderer = e.video / "storyboard" / "_work" / "rendering"
        self.faces = e.load("piece_faces.json")

    def cut_out(self, need):
        """The slices of a beat that need an outline."""
        return [s for s in slices(self.c, need["first"], need["last"]) if s[0]["file"] in self.people] if set(need["kinds"]) & {"room", "person"} else []

    def name(self, need, kind):
        shown = [[source_key(p, self.c), a, b] + ([self.lines.is_fine(p, a, b)] if kind in ("room", "person") and p["file"] in self.people else []) for p, a, b in slices(self.c, need["first"], need["last"])]
        return f"{kind}_{digest([shown, self.grade, self.room if kind in ('room', 'empty') else ''])}.{KINDS[kind]}"

    def stale(self, need):
        return [k for k in need["kinds"] if not (self.folder / self.name(need, k)).is_file()]

    def make(self, need, tick):
        """Writes the files of one beat that are missing."""
        todo, (W, H), fps = self.stale(need), self.c["size"], self.c["fps"]
        if not todo:
            return
        if set(todo) & {"room", "empty"} and self.dressed is None:
            self.dressed = self.rooms()
        names = {k: self.name(need, k) for k in todo}
        temp = {k: self.folder / f"part_{n}" for k, n in names.items()}
        outs = {k: P.writer(self.e.ff, temp[k], (W, H), fps, k == "person") for k in todo}
        empty, faces, count = np.zeros((H, W, 4), np.uint8).tobytes(), [], 0

        def one(job):
            i, f, al, room, talking = job
            main = P.tone(f, **self.grade) if "main" in outs or not talking else None
            got = {}
            if not talking:                          # a screen recording has nobody in it, so it stands in for the room as it is
                return i, {k: empty if k == "person" else main.tobytes() for k in outs}, None
            if "main" in outs:
                got["main"] = main.tobytes()
            if "empty" in outs:
                got["empty"] = np.asarray(room).tobytes()
            if al is not None:
                me, a = P.tone(P.pure(f, al), **self.grade), P.tight(al)
                if "room" in outs:
                    got["room"] = P.lay(me, a, room).tobytes()
                if "person" in outs:
                    got["person"] = np.dstack([me, (a * 255).astype(np.uint8)]).tobytes()
            return i, got, P.face(al) if al is not None and i % max(1, fps // 4) == 0 else None

        def jobs():
            for p, a, b in slices(self.c, need["first"], need["last"]):
                talking, at = p["file"] in self.people, p["first"] - need["first"]
                films = P.read(self.e.ff, self.e.work / "cut.mp4", (W, H), p["first"] + a, b - a, fps)
                line = self.lines.read(p, a, b) if talking and set(outs) & {"room", "person"} else iter(lambda: None, 0)
                for i, (f, al) in enumerate(zip(films, line), a):
                    yield at + i, f, al, (self.dressed or {}).get((p["file"], p["zoom"])), talking

        pens, written = {k: ThreadPoolExecutor(1) for k in outs}, deque()       # every film has its own writer, so that no film waits for another
        with ThreadPoolExecutor(6) as pool:
            waiting, source, more = deque(), jobs(), True
            while more or waiting:
                while more and len(waiting) < 12:
                    j = next(source, None)
                    more = j is not None
                    if j:
                        waiting.append(pool.submit(one, j))
                if waiting:
                    i, got, where = waiting.popleft().result()
                    written.append([pens[k].submit(outs[k].stdin.write, data) for k, data in got.items()])
                    if len(written) > 8:
                        for w in written.popleft():
                            w.result()
                    if where:
                        faces.append([i, *where])
                    count += 1
                    tick()
        for w in (w for some in written for w in some):
            w.result()
        for k, w in outs.items():
            pens[k].shutdown()
            w.stdin.close()
            if w.wait():
                die(f"{names[k]} could not be written")
        if count != need["last"] - need["first"]:
            die(f"beat {need['n']}: {count} pictures came out instead of {need['last'] - need['first']}")
        for k in todo:
            temp[k].replace(self.folder / names[k])
            if k in ("room", "person"):
                self.faces[names[k]] = faces

    def index(self, needs):
        """What is there, for the storyboard and the production: which file shows which frames of the film."""
        return [{"beat": n["n"], "content": k, "first": n["first"], "last": n["last"], "file": f"camera/{self.name(n, k)}"} for n in needs for k in n["kinds"] if (self.folder / self.name(n, k)).is_file()]

    def track(self, needs):
        """Where the face is in the beats whose outlines are known: [[second, x, y, w, h]], and those stretches."""
        out, there = [], []
        for n in needs:
            found = next((self.faces[f] for k in ("person", "room") if k in n["kinds"] and (f := self.name(n, k)) in self.faces), None)
            if found:
                there.append((n["first"], n["last"]))
                out += P.steady([[round((n["first"] + i) / self.c["fps"], 2), *where] for i, *where in found])
        return out, there

    def tidy(self, needs):
        """Nothing may stay that belongs to an older cut."""
        used = {self.name(n, k) for n in needs for k in n["kinds"]}
        for f in self.folder.iterdir():
            if f.name not in used:
                f.unlink()
        for name in OLD:
            (self.folder.parent / name).unlink(missing_ok=True)
        self.faces = {k: v for k, v in self.faces.items() if k in used}
        self.e.save("piece_faces.json", self.faces)


def run(pieces, needs, done, job=None):
    """Outlines and files side by side: the graphics chip works on the next beat while the last one is written. done(): after every beat."""
    lines, e = pieces.lines, pieces.e
    todo = [n for n in needs if pieces.stale(n)]
    left = sum(t - s for n in todo for p, a, b in pieces.cut_out(n) for s, t in lines.missing(p, a, b))
    total = sum(n["last"] - n["first"] for n in todo)
    if not todo:
        return done()
    print(f"{len(todo)} beats to prepare, {total} pictures" + (f"; the person is cut out in {left} of them, about {max(1, round(left * (0.8 if lines.fine else 0.4) / 60))} minutes with a graphics chip" if left else ""), flush=True)
    pace = P.Pace(left or total, "Cutting out" if left else "Pictures")

    if job:
        job.data["total"], job.data["began"] = left or total, time.time()

    def give_way():
        return let_pass(pieces.renderer)

    def tick():
        waited = give_way()
        pace.start, pace.last = pace.start + waited, pace.last + waited      # so that the time left stays true
        pace()
        if job and pace.n % 10 == 0:
            job.at(pace.n)

    with ThreadPoolExecutor(1) as writer:
        jobs = deque()
        for n in todo:
            for p, a, b in pieces.cut_out(n):
                lines.make(p, a, b, tick)
            jobs.append(writer.submit(lambda n=n: (pieces.make(n, give_way if left else tick), done())))
            while jobs and jobs[0].done():
                jobs.popleft().result()              # a failure stops everything here
        for j in jobs:
            j.result()
    e.save("piece_faces.json", pieces.faces)
