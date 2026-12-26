"""Keeps track of what was made from a page, says what comes next, and clears the working files after the user's yes.

NAME.html and its notes stay, the final files lie beside it, and everything else lies in _work/NAME/. Standard library only.
"""
import hashlib
import json
import re
import shutil
import tempfile
import time
from pathlib import Path

WORK = "_work"
REF = re.compile(r"""(?:=\s*["']|url\(\s*["']?)([^"'()<>\n]{1,300})""")
STAMP = re.compile(r"\n<!-- approved ([0-9a-f]{16}) (\[.*\]) -->\s*$")
# Runs before every other script of the page during the check, so that a script that stops is not taken for a page without faults.
TRAP = """<script>(()=>{const F=window.pageFaults=[],add=(n,m)=>{if(F.length<8)F.push([n||0,String(m)])};
addEventListener('error',e=>{if(e instanceof ErrorEvent)add(e.lineno,e.message)},true);
addEventListener('unhandledrejection',e=>add(0,e.reason&&e.reason.message||e.reason))})()</script>"""


class Stop(Exception):
    """A problem the user or agent must solve. The message says what to do next."""


# ---------- scripts of the page ----------
def trap(page):
    """The page with the trap as its first script, on the same lines as before."""
    m = re.search(r"<head\b[^>]*>", page, re.I) or re.search(r"<html\b[^>]*>", page, re.I) or re.search(r"<!doctype[^>]*>", page, re.I)
    at = m.end() if m else 0
    return page[:at] + TRAP.replace("\n", "") + page[at:]


def script_faults(rep, page):
    """What the trap caught, with the line it happened in."""
    rows, out = page.splitlines(), []
    for line, text in rep.get("scripts") or []:
        code = rows[line - 1].strip() if 0 < line <= len(rows) else ""
        code = f", at: {code[:90]}" if code and len(code) < 2000 else ""
        tip = " The browser owns names such as top, name, status, parent and event: put your script in { } or use another name." if "already been declared" in text else ""
        out.append(f"a script on the page stopped, so part of the page may be missing: {text.replace('Uncaught ', '')}{code}.{tip}")
    return list(dict.fromkeys(out))


# ---------- the working folder and the record ----------
def place_of(page):
    """_work/NAME/ beside the page; a page that already lies in _work/ gets no second _work/ in it."""
    page = Path(page).resolve()
    return (page.parent if page.parent.name == WORK else page.parent / WORK) / page.stem


def folder(page):
    """The working folder of a page. It keeps itself out of Git."""
    d = place_of(page)
    d.mkdir(parents=True, exist_ok=True)
    if not (d.parent / ".gitignore").exists():
        (d.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    return d


def scratch(page):
    """A folder for one run of the browser; whoever asks for it removes it with drop()."""
    return Path(tempfile.mkdtemp(prefix="tmp-", dir=folder(page)))


def drop(path):
    """Remove a folder. Chrome can hold its profile for a moment, so try again."""
    for _ in range(6):
        shutil.rmtree(path, ignore_errors=True)
        if not path.exists():
            return
        time.sleep(.3)


def digest(page, notes=()):
    """One value for the page, its notes and every local file it names. Dates do not count: a copy changes them."""
    page = Path(page).resolve()
    h = hashlib.sha256(page.read_bytes())
    seen = {page}
    for ref in REF.findall(page.read_text(encoding="utf-8", errors="replace")):
        ref = ref.strip().split("#")[0].split("?")[0]
        if not ref or re.match(r"[a-zA-Z][\w+.-]*:|//", ref):
            continue
        try:
            f = (page.parent / ref).resolve()
            if f not in seen and f.is_file():
                seen.add(f)
        except (OSError, ValueError):
            continue
    seen |= {Path(n).resolve() for n in notes if Path(n).is_file()}
    for f in sorted(seen - {page}, key=lambda f: f.name):
        h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:16]


def stamp(final, mark, names):
    """Write into the approved page what it was made from, so that a later change is noticed when _work/ is gone."""
    text = STAMP.sub("", final.read_text(encoding="utf-8")).rstrip()
    final.write_text(f"{text}\n<!-- approved {mark} {json.dumps(names)} -->\n", encoding="utf-8")


def stamp_of(page):
    final = page.with_name(page.stem + ".final.html")
    m = STAMP.search(final.read_text(encoding="utf-8", errors="replace")[-4000:]) if final.is_file() else None
    return {"source": m[1], "errors": 0, "files": json.loads(m[2]), "old": []} if m else None


def begin(page, notes=()):
    """The digest of what is about to be made. Remembers the approved files of an earlier round."""
    page = Path(page).resolve()
    was = None if load(page) else stamp_of(page)
    if was:
        (folder(page) / "made.json").write_text(json.dumps(was), encoding="utf-8")
    return digest(page, notes)


def load(page):
    f = place_of(page) / "made.json"
    try:
        return json.loads(f.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def record(page, mark, errors, files, notes=()):
    """Remember what was made. errors is None when nothing was measured."""
    page, was = Path(page).resolve(), load(page)
    names = [str(Path(f).resolve().relative_to(page.parent)) for f in files]
    old = []
    if was:
        rest = [f for f in was["files"] + was.get("old", []) if f not in names and (page.parent / f).is_file()]
        if was["source"] == mark:
            names += [f for f in rest if f in was["files"]]
            old = [f for f in rest if f not in was["files"]]
        else:
            old = rest
    (folder(page) / "made.json").write_text(json.dumps({"source": mark, "errors": errors, "files": names, "old": old,
                                                        "notes": [Path(n).name for n in notes if Path(n).is_file()]}, indent=1), encoding="utf-8")


# ---------- what comes next ----------
def status(page, tool, notes=()):
    """(finished?, one line about the page, what to do next)"""
    page, was = Path(page), load(page)
    now, name = digest(page, notes), page.name
    if not was:
        was = stamp_of(page)
        if not was:
            return False, "not made yet", f"finish the page, then: {tool} make {name}"
        if was["source"] == now:
            return True, "finished, cleaned up", "nothing. For a change edit the page, then make it again"
        return False, "changed after it was approved", f"{tool} make {name}"
    gone = [f for f in was["files"] if not (page.parent / f).is_file()]
    if was["source"] != now:
        return False, "changed after the last make", f"{tool} make {name}"
    if gone:
        return False, "missing: " + ", ".join(gone), f"{tool} make {name}"
    if was["errors"]:
        return False, f"{was['errors']} error(s) in the last make", f"fix them, then: {tool} make {name}"
    if was["errors"] is None:
        return False, "made, but nothing was measured", "open the check page with a browser tool, or set up a browser and make again"
    if was["old"]:
        return False, "from an earlier version: " + ", ".join(was["old"]), "make them again with the same options, or remove them with clean --drop FILE"
    return False, "made and checked, not yet approved", f"look at it, show the user {', '.join(f for f in was['files'])}, and wait for their yes. Only then: {tool} clean {name}"


def after(page, tool, faults, files, say):
    """The last lines of make: the final files, and the step that follows."""
    old = (load(page) or {}).get("old") or []
    if old:
        say(f"\nFrom an earlier version: {', '.join(old)}. Make them again with the same options, or remove them later with clean --drop FILE.")
    say("\nNEXT  " + ("fix the errors, then make again" if faults else
        f"look at it yourself, show the user {', '.join(Path(f).name for f in files)}, and wait for their yes. Only after it: {tool} clean {Path(page).name}"))


def pages_in(place):
    place = Path(place)
    if place.is_file():
        return [place]
    if not place.is_dir():
        raise Stop(f"{place} does not exist.")
    if (place / "SKILL.md").is_file():             # the folder of the skill itself holds no work of the user
        raise Stop("this is the folder of the skill. Name the folder of the user's work: next FOLDER")
    found = [f for d in (place, *sorted(x for x in place.iterdir() if x.is_dir() and x.name != WORK and not x.name.startswith("."))) for f in sorted(d.glob("*.html"))]
    return [f for f in found if not re.search(r"\.(final|check|scene|suggest)$", f.stem) and re.search(r"""id=["']?canvas\b|id=["']?sheet\b|class=["'][^"']*\bscene\b""", f.read_text(encoding="utf-8", errors="replace"))]


def cmd_next(place, tool, notes_of, say):
    pages = pages_in(place)
    if not pages:
        say(f"No page here yet.\nNEXT  the first step of the flow's guide, then: {tool} new NAME.html")
        return 0
    for p in pages[:12]:
        _, line, todo = status(p, tool, notes_of(p.resolve()))
        say(f"{p}: {line}\nNEXT  {todo}")
    return 0


def cmd_clean(places, tool, notes_of, say, dropped=(), as_is=False, everything=False):
    """Only after the user's yes: remove what was needed on the way, keep the final files and what a later change needs."""
    pages, why, gone = [Path(p).resolve() for p in places], [], []
    if not pages and not dropped:
        raise Stop(f"name the page the user approved, such as: {tool} clean NAME.html. They want none of them: {tool} clean --drop NAME.html")
    for p in pages:
        if not p.is_file():
            raise Stop(f"{p} does not exist. Name the page the user approved, such as NAME.html.")
        was = load(p)
        if not was:
            why += [f"{p.name}: {status(p, tool, notes_of(p))[1]}"] * (not status(p, tool, notes_of(p))[0])
            continue
        left = [f for f in was["files"] if not (p.parent / f).is_file()]
        if left or not was["files"]:
            why.append(f"{p.name}: the final files are not complete" + (f" ({', '.join(left)} missing)" if left else ""))
        elif was["source"] != digest(p, notes_of(p)):
            why.append(f"{p.name}: the page, its notes or a file it uses changed after the last make, so the final files are not what the page says now")
        elif was["errors"] is None and not as_is:
            why.append(f"{p.name}: nothing was measured. If the user saw it and said yes all the same, add --as-is")
        elif was["errors"] and not as_is:
            why.append(f"{p.name}: the last make had {was['errors']} error(s). If the user knows them and said yes all the same, add --as-is")
        stale = [f for f in was["old"] if (p.parent / f).resolve() not in {Path(d).resolve() for d in dropped}]
        if stale:
            why.append(f"{p.name}: {', '.join(stale)} come from an earlier version. Make them again with the same options, or name them with --drop")
    doomed = []
    for d in (Path(d).resolve() for d in dropped):
        if d in pages:
            raise Stop(f"{d.name} is both approved and dropped. Name it once.")
        was = load(d) if d.suffix.lower() in (".html", ".htm") else None
        if was:                                    # a version the user did not choose: the page and all that came from it
            doomed += [d, *(d.parent / f for f in was["files"] + was["old"]), *notes_of(d)]
            gone.append(place_of(d))
        elif any(d == (p.parent / f).resolve() for p in pages for f in (load(p) or {}).get("old", [])):
            doomed.append(d)
        else:
            why.append(f"{d.name}: {tool} did not make it, so it does not remove it")
    if why:
        raise Stop("nothing was removed.\n  " + "\n  ".join(why))
    kept = []
    for p in pages:
        was = load(p)
        final = p.with_name(p.stem + ".final.html")
        if was and final.is_file():
            stamp(final, was["source"], was["files"])
        kept += (was or stamp_of(p))["files"] + [p.name] + [n.name for n in notes_of(p) if n.is_file()]
        gone.append(place_of(p))
    left = []
    for f in doomed:
        if f.is_file():
            f.unlink()
    for d in gone:
        if d.is_dir():
            drop(d)
        w = d.parent
        if everything and w.name == WORK and w.is_dir():       # what the agent put there itself; pages still in work keep theirs
            for x in w.iterdir():
                if not (x / "made.json").is_file():
                    drop(x) if x.is_dir() else x.unlink()
        left += [x.name for x in w.iterdir() if x.name not in (".gitignore", ".DS_Store") and x.name not in {g.name for g in gone}] if w.is_dir() else []
        if w.name == WORK and w.is_dir() and not [x for x in w.iterdir() if x.name not in (".gitignore", ".DS_Store")]:
            drop(w)
    busy = [x for x in dict.fromkeys(left) if any((g.parent / x / "made.json").is_file() for g in gone)]
    left = [x for x in dict.fromkeys(left) if x not in busy]
    say(f"Removed the working files in {WORK}/" + (f", and {', '.join(Path(d).name for d in dropped)}" if dropped else "") + ". Kept: " + (", ".join(dict.fromkeys(kept)) or "none of these, as the user wanted"))
    if busy:
        say(f"Other pages are not approved yet and keep their files: {', '.join(busy[:8])}.")
    if left:
        say(f"Still in {WORK}/: {', '.join(left[:8])}. Files you made yourself on the way: run the same command with --all, which leaves pages still in work alone. Files of the user: move them out first.")
    return 0


def arguments(sub):
    """The two commands, the same in every tool."""
    s = sub.add_parser("next", help="where things stand and what comes next")
    s.add_argument("place", nargs="?", default=".", help="the page, or its folder")
    s = sub.add_parser("clean", help="only after the user's yes: remove the working files, keep the final files and the page")
    s.add_argument("files", nargs="*", help="the page or pages the user approved; none when they want none, then only --drop")
    s.add_argument("--drop", nargs="+", default=[], metavar="FILE", help="also remove versions the user did not choose, and all that came from them")
    s.add_argument("--all", action="store_true", dest="everything", help="also remove what you put into _work/ yourself: helper scripts, crops, tests")
    s.add_argument("--as-is", action="store_true", help="the user knows the errors that are left and approved it all the same")
