"""Where things live in the repo, and whether models are complete. Standard library only."""
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
NEEDS = SCRIPTS / "needs.json"
LOOKS = SCRIPTS.parent / "assets" / "looks"
INDIC = "\u0900-\u0963\u0966-\u0dff\u200c\u200d"     # letters and vowel signs of the Indian scripts, for a regex class: \w leaves the signs out and cuts words apart
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "tools", "site-packages", "__pycache__"}


def repo_root(explicit=None):
    if explicit or os.environ.get("SKILLS_REPO_ROOT"):
        return Path(explicit or os.environ["SKILLS_REPO_ROOT"]).resolve()
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip()).resolve()
    except FileNotFoundError:
        pass
    # Not a git repo: use the nearest project folder, so running from a subfolder does not install a second copy.
    here, home = Path.cwd().resolve(), Path.home().resolve()
    for d in (here, *here.parents):
        if d == home:  # ~/.claude is the user's settings, not a project
            break
        if (d / "assets" / "tools" / "uv").is_dir() or (d / ".claude").is_dir():
            return d
    return here


def ffmpeg_path(root):
    return root / "assets" / "tools" / "ffmpeg" / ("ffmpeg.exe" if os.name == "nt" else "ffmpeg")


def uv_path(root):
    return root / "assets" / "tools" / "uv" / ("uv.exe" if os.name == "nt" else "uv")


def ffprobe_path(root):
    return ffmpeg_path(root).with_name("ffprobe.exe" if os.name == "nt" else "ffprobe")


def node_path(root):
    """Node comes from the Python package nodejs-wheel-binaries, so it lives in the shared venv."""
    venv = root / "assets" / "tools" / "venv"
    found = sorted(venv.glob("**/site-packages/nodejs_wheel/node.exe" if os.name == "nt" else "lib/python*/site-packages/nodejs_wheel/bin/node"))
    return found[0] if found else None


def npm_folder(root, spec):
    return root / "assets" / "tools" / spec["folder"]


def chrome_path(root):
    name = "chrome-headless-shell" + (".exe" if os.name == "nt" else "")
    found = sorted((root / "assets" / "tools" / "chrome").glob(f"chrome-headless-shell/*/*/{name}"))
    return found[-1] if found else None


def needs():
    return json.loads(NEEDS.read_text(encoding="utf-8"))


def flow_needs(names):
    """What these flows need together, with the flows they build on: {packages, imports, tools, npm, always, languages, models}; a model wanted only for some languages has `for`."""
    every, todo, seen = needs(), list(names), []
    out = {"packages": [], "imports": [], "tools": [], "npm": None, "always": "", "models": []}
    always, some = set(), {}
    while todo:
        name = todo.pop(0)
        if name in seen:
            continue
        seen.append(name)
        flow = every["flows"][name]
        todo += flow.get("with", [])
        for k in ("packages", "imports", "tools"):
            out[k] += [x for x in flow[k] if x not in out[k]]
        out["npm"] = every["npm"] if flow.get("npm") else out["npm"]
        out["always"] = flow.get("always") or out["always"]
        always |= set(flow["models"])
        for language, folders in flow.get("languages", {}).items():
            for f in folders:
                some.setdefault(f, []).append(language)
    out["models"] = [m if m["folder"] in always else {**m, "for": some[m["folder"]]} for m in every["models"] if m["folder"] in always or m["folder"] in some]
    out["languages"] = sorted({l for ls in some.values() for l in ls})
    return out


def model_spec(name):
    return next(m for m in needs()["models"] if m["folder"] == name)


def safetensors_ok(path):
    """True if the file is as long as its own header says (catches partial downloads and LFS pointers)."""
    try:
        size = path.stat().st_size
        with open(path, "rb") as f:
            n = struct.unpack("<Q", f.read(8))[0]
            if n > 100_000_000 or n + 8 > size:
                return False
            header = json.loads(f.read(n))
        end = max(v["data_offsets"][1] for k, v in header.items() if k != "__metadata__")
        return size == 8 + n + end
    except (OSError, ValueError, struct.error):
        return False


def model_problems(folder, spec):
    bad = [f"missing {f}" for f in spec["files"] if not (folder / f).is_file()]
    bad += [f"incomplete {f}" for f in spec["files"]
            if f.endswith(".safetensors") and (folder / f).is_file() and not safetensors_ok(folder / f)]
    return bad


def _matches(config, wanted):
    try:
        c = json.loads(config.read_text(encoding="utf-8"))
        return all(c.get(k) == v for k, v in wanted.items())
    except (OSError, ValueError, AttributeError):
        return False


def find_model(root, spec):
    """Return a complete copy of the model anywhere in the repo, usual places first, or None."""
    for base in ("assets/models", "asset/models"):
        d = root / base / spec["folder"]
        if d.is_dir() and not model_problems(d, spec):
            return d
    for cur, dirs, files in os.walk(root):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        d = Path(cur)
        if spec.get("match") and "config.json" in files and "model.safetensors" in files and _matches(d / "config.json", spec["match"]) \
                and not model_problems(d, spec):
            return d
    return None


def hub_cache():
    if os.environ.get("HF_HUB_CACHE"):
        return Path(os.environ["HF_HUB_CACHE"])
    return Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"


def find_cached(spec):
    """Return a complete copy in the user's Hugging Face cache, or None."""
    snaps = hub_cache() / ("models--" + spec["id"].replace("/", "--")) / "snapshots"
    if snaps.is_dir():
        for d in snaps.iterdir():
            if spec.get("revision", d.name) == d.name and not model_problems(d, spec):
                return d
    return None


def copy_file(src, dst):
    """Copy, sharing disk blocks where the file system can (APFS), so a reused model takes no extra space."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    src = Path(src).resolve()
    if sys.platform == "darwin" and subprocess.run(["cp", "-c", str(src), str(dst)], capture_output=True).returncode == 0:
        return
    shutil.copy2(src, dst)


def keep_out_of_git(folder):
    """Make a generated folder ignore itself, so the repo's own .gitignore stays untouched."""
    folder.mkdir(parents=True, exist_ok=True)
    gi = folder / ".gitignore"
    if not gi.exists():
        gi.write_text("*\n", encoding="utf-8")


def die(msg):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(1)


def neighbour(script, *args, quiet=False):
    """Run a command of another flow. Its output goes straight to the reader, or with `quiet` into the result."""
    sys.stdout.flush()
    r = subprocess.run([sys.executable, str(SCRIPTS / script), *map(str, args)], capture_output=quiet, text=True, encoding="utf-8", errors="replace")
    return r if quiet else r.returncode


def video_facts(folder):
    """What the user settled for this video, from the optional video.json in its folder: {names, private, music_level, look, kit}. {} without one."""
    here = Path(folder).resolve()
    file = next((d / "video.json" for d in (here, *here.parents[:3]) if (d / "video.json").is_file()), None)
    if not file:
        return {}
    kinds = {"names": list, "private": list, "music_level": str, "look": str, "kit": str}
    try:
        facts = json.loads(file.read_text(encoding="utf-8"))
    except ValueError as x:
        die(f"{file} is not valid JSON: {x}")
    if not isinstance(facts, dict):
        die(f"{file} must be an object such as {{\"names\": [\"Evenrow\"], \"music_level\": \"2%\"}}")
    for k, v in facts.items():
        if k not in kinds:
            die(f"{file}: unknown field `{k}`; use {', '.join(kinds)}")
        if not isinstance(v, kinds[k]) or kinds[k] is list and not all(isinstance(x, str) and x.strip() for x in v):
            die(f"{file}: `{k}` must be " + ("a list of words in quotes" if kinds[k] is list else "text in quotes, such as \"2%\""))
    return facts


def spoken_of(word, text):
    """Does the text contain this word or phrase, whatever its capitals and signs?"""
    plain = lambda s: " " + " ".join("".join(c.lower() if c.isalnum() or re.match(f"[{INDIC}]", c) else " " for c in s).split()) + " "
    return plain(word) in plain(text)


class Job:
    """A long command that says how far it is, for `next` in another terminal or conversation: `with Job(work, "drawing clips", 300) as job: job.at(20)`.
    expect: seconds it will probably take, for work that cannot count its own steps. The file is touched while the command lives, so a dead one is noticed."""

    def __init__(self, folder, what, total=0, expect=0):
        self.file, self.data = Path(folder) / "progress.json", {"what": what, "total": total, "done": 0, "began": time.time(), "expect": expect}
        self.over = threading.Event()

    def at(self, done):
        self.data["done"] = done
        tmp = self.file.with_suffix(".part")
        tmp.write_text(json.dumps(self.data), encoding="utf-8")
        tmp.replace(self.file)

    def __enter__(self):
        self.file.parent.mkdir(parents=True, exist_ok=True)
        self.at(0)

        def alive():
            while not self.over.wait(4):
                try:
                    os.utime(self.file)
                except OSError:
                    pass
        threading.Thread(target=alive, daemon=True).start()
        return self

    def __exit__(self, kind, *_):
        self.over.set()
        if kind is None or kind is SystemExit:            # it said itself what is wrong
            self.file.unlink(missing_ok=True)


def running(folder):
    """(is it alive, a line about it) for the job in this folder, or None."""
    file = Path(folder) / "progress.json"
    try:
        d, age = json.loads(file.read_text(encoding="utf-8")), time.time() - file.stat().st_mtime
    except (OSError, ValueError):
        return None
    share = d["done"] / d["total"] if d["total"] else 0
    spent = time.time() - d["began"]
    far = f", {share:.0%} done" if share else ""
    if age > 15:
        return False, f"STOPPED before it was finished: {d['what']}{far}. Run the same command again; what is done is kept"
    left = spent / share - spent if share > 0.05 else d["expect"] - spent
    return True, f"RUNNING: {d['what']}{far}, " + (f"about {max(1, round(left / 60))} min left" if left > 45 else "nearly done" if left > 0 else f"for {spent / 60:.0f} min so far") + ". Wait for its own message"


def clean_up(items, yes):
    """items: [(path, what making it again costs)]. Lists what is there with its size; deletes it only with yes.
    A page links to the footage instead of copying it, so those files are not counted twice."""
    def size(p):
        return sum(f.stat().st_size for f in p.rglob("*") if f.is_file() and (p.name != "page" or f.stat().st_nlink < 2)) if p.is_dir() else p.stat().st_size
    there = [(p, size(p), cost) for p, cost in items if p.exists()]
    for p, n, cost in there:
        print(f"{n / 1e6:7.0f} MB  {p}: {cost}")
        if yes:
            shutil.rmtree(p) if p.is_dir() else p.unlink()
    total = sum(n for _, n, _ in there) / 1e6
    print(f"{total:.0f} MB deleted." if yes and there else f"{total:.0f} MB could go. Show the user this list; after their yes run it again with --yes." if there else "Nothing to clean up.")
