#!/usr/bin/env python3
"""Drawing Studio: draws a scene file with the browser that is already on this computer.

  draw.py find "coffee mug"          search the ready objects
  draw.py preview scene.txt          check and draw small  -> _work/scene/preview.png
  draw.py final scene.txt            draw at full size     -> scene.png
          --layers                   also back and front, or object and shadow, as separate pictures
          --page                     no browser here: write _work/scene/page.html, any browser draws it
          --serve                    no browser here: wait until a browser tool opens the address
  draw.py next [folder or scene]     where things stand and what comes next
  draw.py clean scene.txt            only after the user's yes: remove the working files, keep picture and scene
          --drop other.txt           also remove a version the user did not choose
  draw.py doctor                     check this computer

Needs Python 3.9 or newer and Chrome, Edge, Brave or Chromium. No other packages, no internet.
"""
import hashlib
import http.server
import json
import os
import platform
import re
import secrets
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import threading
import time
import zlib
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "shared"))
import browser_setup as setup

HERE = Path(__file__).resolve().parent
ENGINE, OBJECTS = HERE / "engine", HERE.parents[1] / "assets/drawing/objects"
PARTS = ("core", "land", "plants", "solid", "compose", "extra", "scene")
HARD_STOP = 90          # seconds for one picture, browser start included
MARK = b"Software\0Drawing Studio"
WORK = "_work"


class Stop(Exception):
    """A problem the user or agent must solve. The message says what to do next."""


def workers():
    return max(1, min(8, (os.cpu_count() or 2) // 2))


def library(folder=None):
    """Ready objects, plus the user's own from an "objects" folder next to the scene. Own ones win."""
    lib = {}
    for d in (OBJECTS, folder and folder / "objects"):
        if d and d.is_dir():
            for f in sorted(d.glob("*.txt")):
                if re.fullmatch(r"[a-z][a-z0-9_-]*", f.stem) and f.stat().st_size < 20000:
                    lib[f.stem] = f.read_text(encoding="utf-8")
    return lib


def about(text):
    m = re.search(r"^about:\s*(.+)$", text, re.M)
    return m.group(1).strip() if m else ""


def find(query):
    lib, words, hits = library(Path.cwd()), re.findall(r"[a-z]+", query.lower()), []
    for name, text in lib.items():
        have, score = set(re.findall(r"[a-z]+", about(text).lower())), 0
        for w in words:
            one = w[:-1] if w.endswith("s") and len(w) > 3 else w
            if one == name or w == name:
                score += 5
            elif {w, one, w + "s"} & have:
                score += 2
            elif len(one) > 3 and any(h.startswith(one) or (len(h) > 3 and one.startswith(h) and one[len(h):] in ("s", "es", "ed", "er", "ing", "y")) for h in have | {name}):
                score += 1
        if score:
            hits.append((-score, name))
    for _, name in sorted(hits)[:5]:
        print(f"{name}: {about(lib[name])}")
    if not hits:
        print(f'No ready object fits "{query}". Make one with references/drawing_new-objects.md, or use: {", ".join(lib)}')


def make_job(scene, mode, layers, back):
    text = scene.read_text(encoding="utf-8-sig")
    if len(text) > 20000:
        raise Stop("the scene file is far too long. A scene has 4 to 12 short lines.")
    return {"files": {k: (ENGINE / f"{k}.js").read_text(encoding="utf-8") for k in PARTS}, "scene": text, "objects": library(scene.resolve().parent),
            "mode": mode, "layers": layers, "workers": workers(), "back": back, "name": scene.stem, "limit": 62000}


def make_page(job):
    data = json.dumps(job).replace("<", "\\u003c").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
    return ('<!doctype html><meta charset="utf-8"><title>drawing</title><style>body{font:16px sans-serif}</style>'
            '<p id="say">Drawing...</p><script>const JOB=' + data + '</script><script>' + (ENGINE / "page.js").read_text(encoding="utf-8") + '</script>')


class Desk:
    """A tiny web server, for this computer only. The secret in the address keeps other programs out."""

    def __init__(self, page):
        self.pictures, self.result, self.done, self.opened = {}, None, threading.Event(), False
        desk, key = self, secrets.token_urlsafe(16)

        class H(http.server.BaseHTTPRequestHandler):
            def answer(self, code, body=b"", kind="text/html; charset=utf-8"):
                self.send_response(code)
                self.send_header("Content-Type", kind)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                if self.path == f"/{key}/":
                    desk.opened = True
                    return self.answer(200, page)
                self.answer(404)

            def do_POST(self):
                size = int(self.headers.get("Content-Length") or 0)
                if not self.path.startswith(f"/{key}/") or size > 200_000_000:
                    return self.answer(404)
                body, name = self.rfile.read(size), self.path[len(key) + 2:]
                if name.startswith("png/") and re.fullmatch(r"main|back|front|object|shadow", name[4:]) and body[:8] == b"\x89PNG\r\n\x1a\n":
                    desk.pictures[name[4:]] = body
                elif name == "done":
                    desk.result = json.loads(body)
                    desk.done.set()
                self.answer(204)

            def log_message(self, *a):
                pass

        self.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.server.server_port}/{key}/"
        threading.Thread(target=self.server.serve_forever, daemon=True).start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()


def run_browser(exe, desk):
    """Start the browser without a window and at low priority. It is always closed again."""
    work, posix = Path(tempfile.mkdtemp(prefix="drawing-")), os.name == "posix"
    cmd = [exe, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check", "--disable-extensions", "--disable-sync",
           "--disable-background-networking", "--disable-component-update", "--mute-audio", f"--user-data-dir={work / 'profile'}", desk.url]
    if posix and shutil.which("nice"):
        cmd = ["nice", "-n", "10"] + cmd
    how = {"start_new_session": True} if posix else {"creationflags": 0x00004000 | 0x00000200}
    if platform.system() == "Linux":        # keep crash notes and settings out of the user's home folder
        how["env"] = {**os.environ, "XDG_CONFIG_HOME": str(work), "XDG_CACHE_HOME": str(work)}
    try:
        with open(work / "log.txt", "wb") as log:
            p = subprocess.Popen(cmd, stdout=log, stderr=log, stdin=subprocess.DEVNULL, **how)
            end = time.time() + HARD_STOP
            early = False
            try:
                while time.time() < end and not desk.done.wait(.1):
                    if p.poll() is not None and not desk.done.wait(1):
                        early = True
                        break
            finally:
                close_browser(p, posix)
        if not desk.done.is_set():
            lines = [x for x in (work / "log.txt").read_text(errors="replace").splitlines() if x.strip()]
            why = "it closed by itself while drawing. Try once more, then a smaller size" if desk.opened and early else "it opened the page but did not finish in time. Use a smaller size" if desk.opened else "it did not start" + (": " + next((x for x in lines if "FATAL" in x), lines[0])[:260] if lines else "")
            raise Stop(f"the browser gave no picture; {why}.\nOther ways: IMAGE_BROWSER=/path/to/another/browser, or add --serve (a browser tool opens the address), or --page.")
    finally:
        shutil.rmtree(work, ignore_errors=True)


def close_browser(p, posix):
    if not posix:
        subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
    for sig in ("SIGTERM", "SIGKILL"):
        if posix:
            try:
                os.killpg(p.pid, getattr(signal, sig))
            except (ProcessLookupError, PermissionError):
                pass
        try:
            p.wait(3)
            if sig == "SIGTERM":
                time.sleep(.1)
        except subprocess.TimeoutExpired:
            pass


def digest(scene):
    """One value for the scene and the user's own objects it names. Dates do not count: a copy changes them."""
    text = scene.read_text(encoding="utf-8-sig")
    h = hashlib.sha256(text.encode())
    for f in sorted((scene.resolve().parent / "objects").glob("*.txt")):
        if re.search(rf"\b{re.escape(f.stem)}", text):
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:16]


def chunk(body):
    return struct.pack(">I", len(body)) + b"tEXt" + body + struct.pack(">I", zlib.crc32(b"tEXt" + body))


def ours(path):
    """None when Drawing Studio did not make this picture, else the digest of the scene it was made from."""
    head = path.read_bytes()[:300]
    m = re.search(rb"Source\0([0-9a-f]{16})", head)
    return (m[1].decode() if m else "") if MARK in head else None


def save(path, png, source):
    """Write the picture. A file with this name that Drawing Studio did not make is never replaced."""
    if path.exists() and ours(path) is None:
        path = path.with_name(path.stem + "-drawing.png")
        if path.exists() and ours(path) is None:
            raise Stop(f"{path.name} already exists and is not from Drawing Studio. Rename the scene file.")
    path.write_bytes(png[:33] + chunk(MARK) + chunk(b"Source\0" + source.encode()) + png[33:])
    return path


def folder(scene):
    """_work/NAME/ beside the scene. It keeps itself out of Git."""
    d = scene.resolve().parent / WORK / scene.stem
    d.mkdir(parents=True, exist_ok=True)
    if not (d.parent / ".gitignore").exists():
        (d.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    return d


def finals(scene):
    """The final pictures of this scene that are here, with the digest each was made from."""
    names = [scene.stem + a + b for a in ("", "-back", "-front", "-object", "-shadow") for b in ("", "-drawing")]
    files = [scene.with_name(n + ".png") for n in names]
    return {f: ours(f) for f in files if f.is_file() and ours(f) is not None and not (f.with_suffix(".txt").is_file() and f.stem != scene.stem)}


def is_scene(f):
    return f.suffix == ".txt" and f.stat().st_size < 20000 and bool(re.search(r"(?mi)^\s*(light|place|back|middle|front|object|pattern)\s*:", f.read_text(encoding="utf-8", errors="replace")))


def status(scene):
    """(what is true, what to do next)"""
    have, now, work = finals(scene), digest(scene), scene.resolve().parent / WORK / scene.stem
    if not have:
        return ("previewed, not final yet", f"look at {WORK}/{scene.stem}/preview.png; when it is right: draw.py final {scene.name}") if (work / "preview.png").is_file() else ("not drawn yet", f"draw.py preview {scene.name}")
    old = [f.name for f, d in have.items() if d != now]
    if old:
        return f"changed after {', '.join(old)}", f"draw.py final {scene.name}" + (" --layers" if len(have) > 1 else "")
    if work.is_dir():
        return "final, not yet approved", f"show the user {', '.join(f.name for f in have)}, and wait for their yes. Only then: draw.py clean {scene.name}"
    return "finished, cleaned up", "nothing. For a change edit the scene, then preview again"


def show_next(place):
    if not place.exists():
        raise Stop(f"{place} does not exist.")
    scenes = [place] if place.is_file() else [f for d in (place, *sorted(x for x in place.iterdir() if x.is_dir() and x.name not in (WORK, "objects") and not x.name.startswith("."))) for f in sorted(d.glob("*.txt")) if is_scene(f)]
    found = [(f, *status(f)) for f in scenes]
    tries = [f.name for f, line, _ in found if not line.startswith(("final", "finished", "changed"))] if any(line.startswith(("final", "finished")) for _, line, _ in found) else []
    for f, line, todo in [x for x in found if x[0].name not in tries][:12]:
        print(f"{f}: {line}\nNEXT  {todo}")
    if tries:
        print(f"Other scenes, tries or not begun: {', '.join(tries[:12])}. Not wanted any more: name them after --drop in clean.")
    if not scenes:
        print("No scene here yet.\nNEXT  write NAME.txt, then: draw.py preview NAME.txt")
    return 0


def clean(scenes, dropped, everything=False):
    """Only after the user's yes. Removes what was needed on the way and the versions that were not chosen."""
    why, gone, doomed, left = [], [], [], []
    for f in scenes + dropped:
        if not f.is_file() or f.suffix != ".txt":
            raise Stop(f"{f} is not a scene file. Name the scene, such as NAME.txt.")
    if {f.resolve() for f in scenes} & {f.resolve() for f in dropped}:
        raise Stop("a scene is both approved and dropped. Name it once.")
    for f in scenes:
        have, now = finals(f), digest(f)
        if not have:
            why.append(f"{f.name}: the final picture is missing. Draw it first")
        elif any(d != now for d in have.values()):
            why.append(f"{f.name}: changed after {', '.join(p.name for p, d in have.items() if d != now)}. Draw it again")
    if why:
        raise Stop("nothing was removed.\n  " + "\n  ".join(why))
    for f in dropped:
        doomed += [f, *finals(f)]
    for f in doomed:
        f.unlink()
    work = [f.resolve().parent / WORK / f.stem for f in scenes + dropped]
    for d in work:
        if d.is_dir():
            gone.append(d)
            shutil.rmtree(d, ignore_errors=True)
    for w in dict.fromkeys(d.parent for d in work):
        rest = [x for x in w.iterdir() if x.name not in (".gitignore", ".DS_Store")] if w.is_dir() else []
        if everything:                             # what the agent put there itself; other scenes keep theirs
            for x in [x for x in rest if not (w.parent / (x.name + ".txt")).is_file()]:
                gone.append(x)
                shutil.rmtree(x, ignore_errors=True) if x.is_dir() else x.unlink()
                rest.remove(x)
        if w.is_dir() and not rest:
            shutil.rmtree(w, ignore_errors=True)
        left += [x.name for x in rest if not (w.parent / (x.name + ".txt")).is_file() and x.name not in left]
    kept = [x.name for f in scenes for x in (f, *finals(f))]
    kept += ["objects/" + x.name for d in dict.fromkeys(f.resolve().parent for f in scenes + dropped) for x in sorted((d / "objects").glob("*.txt"))]
    print(f"Removed {'the working files' if gone else 'nothing'}" + (f", and {', '.join(f.name for f in doomed)}" if doomed else "") + f". Kept: {', '.join(kept) or 'none of these, as the user wanted'}")
    if left:
        print(f"Still in {WORK}/: {', '.join(left[:8])}. Files you made yourself on the way: run the same command with --all. Files of the user: move them out first.")
    return 0


def draw(mode, scene, layers=False, page=False, serve=False):
    if not scene.is_file():
        raise Stop(f"{scene} does not exist. Write the scene file first.")
    if page:
        out = folder(scene) / "page.html"
        out.write_text(make_page(make_job(scene, mode, layers, False)), encoding="utf-8")
        print(f"Wrote {out}. Open it in any browser: it draws the picture and shows a Save link. Not checked yet.")
        return 0
    exe = None if serve else setup.find_browser()
    if not exe and not serve:
        raise Stop(setup.missing() + "\nOr without one: add --serve (a browser tool opens the address) or --page.")
    desk, start = Desk(make_page(make_job(scene, mode, layers, True)).encode("utf-8")), time.time()
    try:
        if serve:
            print(f"Open this address in the browser tool within 5 minutes: {desk.url}", flush=True)
            if not desk.done.wait(300):
                raise Stop("no browser opened the address, or it did not finish.")
        else:
            run_browser(exe, desk)
    finally:
        desk.close()
    r = desk.result
    if not r.get("ok"):
        lines = str(r.get("error", "unknown problem")).splitlines()
        print("Not drawn. Fix this first:")
        for x in lines[:8]:
            print("- " + x[:400])
        if len(lines) > 8:
            print(f"- and {len(lines) - 8} more")
        return 2
    work, source, names = folder(scene), digest(scene), []
    for k, b in desk.pictures.items():
        part = "" if k == "main" else "-" + k
        if mode == "preview":
            (work / f"preview{part}.png").write_bytes(b)
            names.append(f"{WORK}/{scene.stem}/preview{part}.png")
        else:
            names.append(save(scene.with_name(scene.stem + part + ".png"), b, source).name)
    print(f"Drawn: {', '.join(names)} ({r['w']}x{r['h']}, {time.time() - start:.0f} s)")
    for n in r["notes"][:6]:
        print("- " + n)
    print("Now open the picture and look at it." if mode == "preview" else f"NEXT  look at it yourself, show it to the user, and wait for their yes. Only after it: draw.py clean {scene.name}")
    return 0


def doctor():
    exe = setup.find_browser()
    print(f"Python {platform.python_version()}: {'ok' if sys.version_info >= (3, 9) else 'too old, needs 3.9'}")
    print(f"Browser: {exe or setup.missing()}")
    print(f"Uses {workers()} of {os.cpu_count()} processor cores, at low priority. Objects: {len(library())}")
    if not exe:
        return 1
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "test.txt"
        f.write_text("size: 320x180\nobject: mug\n")
        code = draw("preview", f)
    print("Ready." if code == 0 else "The test picture failed.")
    return code


def main(a):
    if a[:1] == ["next"] and len(a) < 3:
        return show_next(Path(a[1] if len(a) > 1 else "."))
    if a[:1] == ["clean"] and len(a) > 1:
        everything = "--all" in a
        a = [x for x in a if x != "--all"]
        cut = a.index("--drop") if "--drop" in a else len(a)
        yes, no = a[1:cut], [x for x in a[cut:] if x != "--drop"]
        if yes or no:                              # none approved: they want none of them, and all of it goes
            return clean([Path(x) for x in yes], [Path(x) for x in no], everything)
        raise Stop("name the scene the user approved, such as: clean NAME.txt. They want none of them: clean --drop NAME.txt")
    flags, rest = {x for x in a if x.startswith("--")}, [x for x in a if not x.startswith("--")]
    bad = flags - {"--layers", "--page", "--serve", "--help"}
    if bad:
        raise Stop(f"unknown option {', '.join(sorted(bad))}. Use --layers, --page or --serve.")
    if rest[:1] == ["find"] and len(rest) > 1:
        return find(" ".join(rest[1:])) or 0
    if rest[:1] == ["doctor"]:
        return doctor()
    if rest[:1] and rest[0] in ("preview", "final") and len(rest) == 2:
        return draw(rest[0], Path(rest[1]), "--layers" in flags, "--page" in flags, "--serve" in flags)
    print(__doc__.strip())
    return 0 if not a or "--help" in flags else 1


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except Stop as e:
        print(f"Stopped: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        sys.exit(130)
