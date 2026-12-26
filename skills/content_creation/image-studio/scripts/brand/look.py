"""Measures a drawn page in a browser: hidden, faint, cut off or overlapping text. Also takes the picture."""
import base64, json, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import browser, page, tidy
from brandfile import say

MARK = "<!-- brand-kit check page -->"


def static(path):
    """A page this check can judge: a fixed size and no scripts of its own."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    return path.suffix.lower() in (".html", ".htm") and "data-size=" in raw[:3000] and not re.search(r"<script\b(?![^>]*json)", raw)


def size(raw):
    m = re.search(r"data-size=[\"'](\d+)x(\d+)", raw)
    return (int(m[1]), int(m[2])) if m else (1200, 1200)


def _one(path):
    raw, js = page.inline(path), (Path(__file__).parent / "layout.js").read_text(encoding="utf-8")
    w, h = size(raw)
    cut = raw.lower().rfind("</body>")
    probe = lambda show: MARK + raw[:cut if cut > 0 else None] + f"<script>{'window.bkShow=1;' if show else ''}{js}</script></body></html>"
    probe_ = lambda show: re.sub(r"(?is)^(<!-- .*? -->)(<!doctype[^>]*>)", r"\2\1", probe(show))      # the doctype must come first
    found = re.compile(rb"IGREPORT([A-Za-z0-9+/=]+)IGEND")

    def done(work):
        m = found.search((work / "out.txt").read_bytes())
        return json.loads(base64.b64decode(m[1])) if m else None
    rep = browser._run(probe_(False), path.parent, [f"--window-size={w},{h + 200}", "--dump-dom"], done) if browser.find_browser() else None
    out = None
    if rep is None:
        top = next((d.parent for d in path.resolve().parents if d.name in ("brand", tidy.WORK)), path.resolve().parent)
        out = tidy.work(top, "check") / f"{path.resolve().parent.name}-{path.stem}.html"
        out.write_text(probe_(True), encoding="utf-8")
    return rep, out, (w, h)


def pages(paths):
    """{path: (wrong, notes)}; pages nobody could measure are named, with what to do."""
    paths, res, open_ = list(paths), {}, []
    with ThreadPoolExecutor(3) as pool:
        for p, (rep, out, (w, h)) in zip(paths, pool.map(_one, paths)):
            if rep is None:
                open_.append((out, w, h))
            else:
                res[p] = rep["errors"], rep["notes"]
    if open_:
        say("\nLAYOUT NOT CHECKED: no Chrome, Edge or Chromium answered. Text can still be hidden, faint or cut off in:")
        for out, w, h in open_:
            say(f"  {out}  ({w}x{h})")
        say("With any browser tool: open each one at its size, wait a second, look at it, and read window.igReport or the list under the picture.\n"
            "Without one: say in your answer that nobody has seen these pages yet.")
    return res


def picture(html_, target, w, h):
    data = browser.shot(html_, target.parent, w, h)
    if data:
        target.write_bytes(data)
        say(f"Wrote {target}: look at it.")
    return bool(data)
