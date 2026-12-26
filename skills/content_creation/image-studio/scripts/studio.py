"""image-studio: one door to all flows. Any Python 3.9 or newer, standard library only.

  studio.py setup --for FLOW [FLOW ...] [--install] [-- EXTRA]   what is missing for these flows; --install also gets it (EXTRA goes to the flow's own setup)
  studio.py next [FOLDER]                                         where every piece of work in a project stands, and which guide to read
"""
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "shared"))
import browser_setup  # noqa: E402

FLOWS = "brand logo thumbnail carousel infographic cheatsheet diagram slides photo screenshot drawing prompt".split()
OWN = {"logo", "thumbnail", "carousel", "photo", "screenshot"}          # these need packages; the others only a browser
FREE = {"prompt"}                                                       # only writes text, so there is nothing to install
SKIP = {"_work", "node_modules", "assets", "brand"}
MOST = 25


def setup(args):
    extra = args[args.index("--") + 1:] if "--" in args else []
    args = args[:args.index("--")] if "--" in args else args
    install = "--install" in args
    flows = [a for a in args if a not in ("--for", "--install", "--check")]
    unknown = [f for f in flows if f not in FLOWS]
    if unknown or not flows:
        sys.exit(f"Name the flows after --for: {', '.join(FLOWS)}")
    code, done = 0, set()
    for f in flows:
        if f in FREE:
            print(f"[{f}] needs no setup", flush=True)
            continue
        script = HERE / f / "setup.py" if f in OWN else HERE / "shared" / "browser_setup.py"
        if script in done:
            continue
        done.add(script)
        print(f"[{f if f in OWN else 'browser'}]", flush=True)
        code |= subprocess.run([sys.executable, str(script), *([] if install else ["--check"]), *(extra if f in OWN else [])]).returncode
    return 1 if code else 0


def kind_of(page):
    """The flow a page belongs to, by the marks its flow puts into it; None for a page of somebody else."""
    t = page.read_text(encoding="utf-8", errors="replace")
    if re.search(r"""id=["']?sheet\b""", t):
        return "cheatsheet"
    if not re.search(r"""id=["']?canvas\b""", t):
        return None
    if re.search(r"""class=["'][^"']*\bscene\b""", t):
        return "slides"
    if page.with_suffix(".facts").is_file():
        return "diagram"
    return "screenshot" if re.search(r"\bdata-(shot|code|terminal|table|diff)=", t) else "infographic"


def python_of(flow):
    root = browser_setup.repo_root()
    folder = {"photo": "photo-studio/venv", "logo": "venv", "thumbnail": "venv", "carousel": "venv"}.get(flow)
    own = root / "assets/tools" / folder / ("Scripts/python.exe" if os.name == "nt" else "bin/python") if folder else None
    return str(own) if own and own.is_file() else sys.executable


def works_in(place):
    """[(flow, file or folder, command)] of everything below a folder, four levels deep."""
    out, edits = [], set()
    for at, folders, files in os.walk(place):
        here = Path(at)
        deep = len(here.relative_to(place).parts)
        if (here / "DESIGN.md").is_file():
            out.append(("brand", here, ["brand/bk.py", "next", "--brand", str(here)]))
        if deep >= 4:
            folders[:] = []
        folders[:] = sorted(d for d in folders if d not in SKIP and not d.startswith("."))
        if (here / "brand" / "DESIGN.md").is_file():
            out.append(("brand", here / "brand", ["brand/bk.py", "next", "--brand", str(here / "brand")]))
        for name, mark, script in (("carousel", "slides.md", "carousel/carousel.py"), ("logo", "brief.md", "logo/logo.py"), ("thumbnail", "brief.md", "thumbnail/thumb.py")):
            if here.name == name and (here / mark).is_file():
                out.append((name, here, [script, "next", "--dir", str(here.parent)]))
        if here.name == "edits" and any(here.rglob("*.json")) and here not in edits:
            edits.add(here)
            out.append(("photo", here, ["photo/photo.py", "next", str(here)]))
            folders[:] = []
        for f in sorted(files):
            p = here / f
            if p.suffix in (".html", ".htm") and not re.search(r"\.(final|check|scene|suggest)$", p.stem):
                flow = kind_of(p)
                if flow:
                    tool = {"cheatsheet": "cs", "slides": "st", "diagram": "dg", "screenshot": "sc", "infographic": "ig"}[flow]
                    out.append((flow, p, [f"{flow}/{tool}.py", "next", str(p)]))
        if here.name == "drawing" and any(f.endswith(".txt") for f in files):
            out.append(("drawing", here, ["drawing/draw.py", "next", str(here)]))
    return out


def next_(args):
    place = Path(args[0] if args else ".").resolve()
    if not place.is_dir():
        sys.exit(f"{place} is not a folder. Name the folder of the project.")
    found = works_in(place)
    if not found:
        print(f"No work of image-studio in {place}.\nNEXT  choose the flow in SKILL.md and read its guide")
        return 0
    for flow, what, command in found[:MOST]:
        r = subprocess.run([python_of(flow), str(HERE / command[0]), *command[1:]], capture_output=True, text=True, encoding="utf-8", errors="replace")
        said = "\n".join(l for l in (r.stdout + ("" if r.stdout.strip() else r.stderr)).splitlines() if l.strip())
        print(f"[{flow}] {what.relative_to(place) if what != place else '.'}   guide: flows/{flow}.md\n{said}\n")
    if len(found) > MOST:
        print(f"... and {len(found) - MOST} more; name a smaller folder")
    print("Read the guide of the work you go on with before you run its commands.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2 or sys.argv[1] not in ("setup", "next"):
        sys.exit(__doc__)
    sys.exit({"setup": setup, "next": next_}[sys.argv[1]](sys.argv[2:]))
