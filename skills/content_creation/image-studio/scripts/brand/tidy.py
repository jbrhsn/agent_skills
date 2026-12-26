"""What comes next, and the clean-up after the user's yes. All that was only needed on the way lies in _work/ beside brand/. Standard library only."""
import hashlib, json, shutil, time
from pathlib import Path
from brandfile import Stop, say

WORK = "_work"
PARTS = ("brand-options", "brand-found", "check")       # directions to choose from, logos read from a website, check pages


def work(top, part):
    """_work/PART in the project. It keeps itself out of Git."""
    d = Path(top).resolve() / WORK / part
    d.mkdir(parents=True, exist_ok=True)
    if not (d.parent / ".gitignore").exists():
        (d.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    return d


def digest(folder):
    """One value for all that the user or the agent decided: the brand file, the detail, the logo, the samples."""
    h = hashlib.sha256()
    for f in sorted([folder / "DESIGN.md", folder / "signature.svg", *(folder / "logo").glob("*.svg"), *(folder / "samples").glob("*.html")]):
        if f.is_file():
            h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:16]


def state(folder):
    try:
        d = json.loads((folder / "brand.json").read_text(encoding="utf-8"))
        return d.get("made_from"), d.get("wrong"), bool(d.get("approved"))
    except (OSError, ValueError):
        return None, None, False


def leftovers(folder):
    top = folder.resolve().parent / WORK
    return [p for p in [*(top / x for x in PARTS), folder / "logo" / "proof.png", *(folder / "logo" / "source").glob("word-shot.*")] if p.exists()]


def next_step(folder):
    options = [d for d in (Path.cwd() / WORK / "brand-options").glob("*") if (d / "DESIGN.md").is_file()]
    if folder is None:
        if not options:
            say("No brand folder here yet.\nNEXT  step 1 of flows/brand.md: what exists already, then three directions, or `bk.py start brand`")
        elif (Path.cwd() / WORK / "brand-options" / "compare.html").is_file():
            say(f"{len(options)} directions are drawn, none is chosen.\nNEXT  show the user _work/brand-options/compare.png and wait for the choice; then copy its DESIGN.md and signature.svg to brand/ (step 3)")
        else:
            say(f"{len(options)} direction(s) begun.\nNEXT  a sample.html in each of three, then: bk.py compare")
        return 0
    made, wrong, approved = state(folder)
    text = (folder / "DESIGN.md").read_text(encoding="utf-8")
    if "[write" in text:
        line, todo = "DESIGN.md still has [brackets]", "step 3: write them"
    elif not (folder / "logo").is_dir():
        line, todo = "no logo yet", "step 4: the logo and the signature detail"
    elif made is None:
        line, todo = "not made yet", "bk.py make"
    elif made != digest(folder):
        line, todo = "changed after the last make", "bk.py make"
    elif wrong:
        line, todo = f"{wrong} thing(s) wrong in the last make", "fix them, then: bk.py make"
    elif not list((folder / "samples").glob("*.html")) and not approved:
        line, todo = "made, not proven", "step 6: two samples on very different topics, then: bk.py make"
    elif approved and not leftovers(folder):
        line, todo = "finished, cleaned up", "nothing. For a change edit DESIGN.md, then: bk.py make"
    else:
        line, todo = "made and checked, not yet approved", "show the user brand.html and logo/proof.png, and wait for their yes. Only then: bk.py clean"
    say(f"{folder}: {line}\nNEXT  {todo}")
    return 0


def clean(folder, as_is=False, everything=False):
    """Only after the user's yes."""
    made, wrong, _ = state(folder)
    need = [n for n in ("DESIGN.md", "brand.css", "brand.json", "brand.html") if not (folder / n).is_file()]
    if need:
        raise Stop(f"nothing was removed: {', '.join(need)} missing in {folder}. Run bk.py make first.")
    if made != digest(folder):
        raise Stop("nothing was removed: the brand file, the logo or a sample changed after the last make. Run bk.py make, and show the user the result.")
    if wrong and not as_is:
        raise Stop(f"nothing was removed: the last make found {wrong} thing(s) wrong. If the user knows them and said yes all the same, add --as-is.")
    d = json.loads((folder / "brand.json").read_text(encoding="utf-8"))
    d["approved"] = True
    (folder / "brand.json").write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    gone = []
    for p in leftovers(folder):
        gone.append(p.name)
        for _ in range(5):
            shutil.rmtree(p, ignore_errors=True) if p.is_dir() else p.unlink()
            if not p.exists():
                break
            time.sleep(.3)
    top = folder.resolve().parent / WORK
    left = [x for x in top.iterdir() if x.name not in (".gitignore", ".DS_Store")] if top.is_dir() else []
    if everything:                                      # what the agent put there itself; pages of other skills keep theirs
        for x in [x for x in left if not (x / "made.json").is_file()]:
            shutil.rmtree(x, ignore_errors=True) if x.is_dir() else x.unlink()
            left.remove(x)
            gone.append(x.name)
    if top.is_dir() and not left:
        shutil.rmtree(top, ignore_errors=True)
    say(f"Removed: {', '.join(gone) or 'nothing'}. Kept: the whole {folder.name}/ folder with DESIGN.md, brand.html, brand.css, brand.json, fonts, logo and samples.")
    if left:
        say(f"Still in {WORK}/: {', '.join(x.name for x in left[:8])}. Files you made yourself on the way: bk.py clean --all. Files of the user: move them out first.")
    return 0
