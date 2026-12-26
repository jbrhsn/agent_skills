# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""infographic-studio: build, check and export an infographic written in HTML, CSS and SVG.

  ig.py new FILE.html [--size portrait]     blank canvas, no design
  ig.py make FILE.html [--pdf] [--map]      build, measure, report faults, write PNG
  ig.py icons WORD...                       find icon names
  ig.py fonts                               list the bundled fonts
  ig.py doctor                              is a browser installed?

make writes next to FILE.html: FILE.final.html (one self-contained file) and FILE.png.
No browser here? make --check-page writes _work/FILE/check.html, to open with any browser tool.
It never changes FILE.html. Standard library only, no network.
Exit code: 0 clean, 1 faults found, 2 could not run.
"""
import argparse, base64, difflib, gzip, html, json, mimetypes, os, platform, re
import shutil, struct, subprocess, sys, tempfile, time, zlib
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "shared"))
import job  # noqa: E402
import browser_setup as setup  # noqa: E402
from job import Stop  # noqa: E402
import brand  # noqa: E402

HERE = Path(__file__).resolve().parent
ASSETS, SHARED = HERE.parents[1] / "assets" / HERE.name, HERE.parents[1] / "assets/shared"
MARK = "<!-- built by infographic-studio -->"
SIZES = {"portrait": (1080, 1350), "square": (1080, 1080), "story": (1080, 1920), "wide": (1920, 1080),
         "long": (1080, None), "a4": (1240, 1754)}
BASE_CSS = """*,*::before,*::after{box-sizing:border-box}html,body{margin:0;padding:0}
body{-webkit-text-size-adjust:100%;text-rendering:geometricPrecision;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:where(#canvas){position:relative;overflow:hidden;width:__W__px;height:__H__;margin:0 auto}
:where(#canvas) :where(h1,h2,h3,p,figure,ol,ul,blockquote){margin:0}:where(#canvas) :where(ol,ul){padding:0;list-style:none}
:where(img,svg){max-width:none}:where(.ig-value){font-weight:700;font-variant-numeric:tabular-nums}
:where(.ig-axis){stroke-width:2}:where(.ig-guide){stroke-width:1.5}:where(.ig-big){font-weight:700}
@page{size:__W__px __P__px;margin:0}"""


def say(*a):
    try:
        print(*a, flush=True)
    except BrokenPipeError:                        # "| head" has read enough: the work goes on without it
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)


# ---------- assets ----------
def load_icons():
    with gzip.open(SHARED / "icons/icons.json.gz", "rt", encoding="utf-8") as f:
        return json.load(f)


def load_fonts():
    return json.loads((SHARED / "fonts/fonts.json").read_text(encoding="utf-8"))


def find_icons(words, icons, limit=24):
    out = []
    for name, (tags, *_) in icons.items():
        tags = tags if isinstance(tags, list) else re.split(r"[,\s]+", tags)
        tags, parts, score = [str(t).lower() for t in tags], name.split("-"), 0
        for w in words:
            w = w.lower()
            stem = w[:-1] if len(w) > 3 and w.endswith("s") else w
            score += max(10 if name in (w, stem) else 0, 6 if w in parts or stem in parts else 0,
                         4 if w in tags or stem in tags else 0,
                         2 if len(stem) > 3 and any(t.startswith(stem) for t in tags + parts) else 0)
        if score:
            out.append((-score, len(name), name))
    return [n for _, _, n in sorted(out)[:limit]]


def in_range(cp, spec):
    for part in spec.replace("U+", "").split(","):
        a, _, b = part.strip().partition("-")
        if int(a, 16) <= cp <= int(b or a, 16):
            return True
    return False


# ---------- build ----------
def parse_size(text):
    text = (text or "").strip().lower()
    if text in SIZES:
        return SIZES[text]
    m = re.fullmatch(r"(\d{3,5})\s*[x×]\s*(\d{3,5}|auto)", text)
    if not m:
        raise Stop(f'cannot read the size "{text}". Use one of {", ".join(SIZES)}, or WIDTHxHEIGHT such as 1200x1600 or 1080xauto.')
    return int(m[1]), None if m[2] == "auto" else int(m[2])


def data_uri(path):
    kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build(src):
    """Return (finished html, width, height or None, faults, notes)."""
    raw = src.read_text(encoding="utf-8")
    faults, notes = [], []
    if MARK in raw:
        raise Stop(f"{src.name} is a finished file. Run make on the source file instead.")
    if not re.search(r"<\w+[^>]*\bid=[\"']canvas[\"']", raw):
        raise Stop('the page needs one element with id="canvas" around the design: <main id="canvas">...</main>')
    m = re.search(r"<html[^>]*\bdata-size=[\"']([^\"']+)", raw)
    if not m:
        raise Stop('the page has no size. Write <html lang="en" data-size="1080x1350">, or start with "ig.py new".')
    width, height = parse_size(m[1])

    # pull local files in, refuse network files
    def local(ref, what):
        ref = html.unescape(ref.strip())
        if re.match(r"(https?:)?//", ref):
            faults.append(f"{what} loads {ref[:80]} from the internet. Save the file next to the page, or use a bundled font or icon.")
            return None
        p = Path(unquote(re.sub(r"^file://", "", ref).split("?")[0].split("#")[0]))
        p = p if p.is_absolute() else src.parent / p
        if not p.is_file():
            faults.append(f"{what} points to {ref[:80]}, which does not exist (looked in {p.parent}).")
            return None
        return p

    def css_link(m):
        if "stylesheet" not in m[0]:
            return "" if re.search(r"preconnect|preload|dns-prefetch", m[0]) else m[0]
        h = re.search(r"href=[\"']([^\"']+)", m[0])
        p = local(h[1], "a stylesheet link") if h else None
        if not p:
            return ""
        near = lambda u: u[0] if re.match(r"data:|#|/|https?:", u[2].strip()) else f"url({u[1]}{(p.parent / u[2].strip()).resolve().as_posix()}{u[1]})"
        css = re.sub(r"""url\(\s*(["']?)(.*?)\1\s*\)""", near, p.read_text(encoding="utf-8"))
        return f"<style>{css}</style>"

    def js_link(m):
        p = local(m[1], "a script tag")
        return f"<script>{p.read_text(encoding='utf-8')}</script>" if p else ""

    def picture(m):
        ref = m[3]
        if ref.startswith(("data:", "#")):
            return m[0]
        p = local(ref, "a picture")
        if p and p.stat().st_size > 4_000_000:
            notes.append(f"{p.name} is {p.stat().st_size / 1e6:.0f} MB; a smaller copy keeps the finished file light.")
        return f"{m[1]}{m[2]}{data_uri(p)}{m[2]}" if p else f"{m[1]}{m[2]}data:,{m[2]}"

    def css_url(m):
        ref = m[2].strip()
        if ref.startswith(("data:", "#")) or not ref:
            return m[0]
        p = local(ref, "url() in the CSS")
        return f'url("{data_uri(p)}")' if p else "none"

    page = re.sub(r"<link\b[^>]*>", css_link, raw)
    page = re.sub(r"<script\b[^>]*\bsrc=[\"']([^\"']+)[\"'][^>]*>\s*</script>", js_link, page)
    page = re.sub(r"(<(?:img|image)\b[^>]*?\b(?:src|href|xlink:href)=)([\"'])(.*?)\2", picture, page, flags=re.S)
    page = re.sub(r"(?s)(<style\b.*?</style>|\bstyle=\"[^\"]*\"|\bstyle='[^']*')",
                  lambda s: re.sub(r"url\(\s*([\"']?)(.*?)\1\s*\)", css_url, s[0]) if "url(" in s[0] else s[0], page)
    for u in re.findall(r"@import\s+[^;]+;", page):
        if "http" in u:
            faults.append("the CSS uses @import from the internet. Remove it; bundled fonts load by name (see: ig.py fonts).")
            page = page.replace(u, "")

    live = re.sub(r"(?s)<!--.*?-->", "", page)
    text = html.unescape(re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", "", live))

    # icons used by name
    icons, used = load_icons(), {}
    for name in dict.fromkeys(re.findall(r"\bdata-icon=[\"']([^\"']+)[\"']", live)):
        if name in icons:
            used[name] = icons[name][1:4]
        else:
            near = list(dict.fromkeys(difflib.get_close_matches(name, icons, 3, .7) + find_icons(name.split("-"), icons, 6)))[:6]
            faults.append(f'icon "{name}" does not exist. ' + (f"Close: {', '.join(near)}." if near else 'Search with: ig.py icons WORD.'))

    # fonts used by name, only the parts this text needs
    fonts, faces, covered = load_fonts(), [], []
    chars = {ord(c) for c in text if ord(c) > 32} | {0x2212}
    for fam, info in fonts.items():
        if not re.search(r"(?<![\w-])" + re.escape(fam) + r"(?![\w-])", live, re.I):
            continue
        italic = re.search(r"font-style\s*:\s*italic|<(?:em|i)\b(?![^>]*data-icon)|font:[^;\"]*italic", live)
        for f in info["faces"]:
            if f["style"] == "italic" and not italic:
                continue
            hit = {c for c in chars if in_range(c, f["range"])}
            if not hit:
                continue
            covered.append(hit)
            b64 = base64.b64encode((SHARED / "fonts" / f["file"]).read_bytes()).decode()
            stretch = f"font-stretch:{f['stretch']};" if f.get("stretch") else ""
            faces.append(f"@font-face{{font-family:'{fam}';font-style:{f['style']};font-weight:{f['weight']};{stretch}"
                         f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{f['range']}}}")
    missing = sorted(chars - set().union(*covered)) if covered else []
    visible = {ord(c) for c in re.sub(r"(?s)<(style|script)\b.*?</\1>|<[^>]+>", " ", text)} | {ord(c) for v in re.findall(r"data-(?:values|labels|unit|prefix|center)=\"([^\"]*)\"", text) for c in v}
    missing = [c for c in missing if c in visible]
    if missing:
        extra = ' Add "Anek Malayalam" to that font-family.' if any(0xD00 <= c <= 0xD7F for c in missing) else ""
        notes.append("not in the bundled fonts you use, so another font steps in: " + " ".join(map(chr, missing[:20])) + "." + extra)
    if re.search(r"lorem ipsum|\bTODO\b|\bTBD\b|\bXX+%?\b", re.sub(r"(?s)<(style|script)\b.*?</\1>", "", text), re.I):
        faults.append("placeholder text (lorem ipsum, TODO, TBD or XX) is still in the page.")

    css = BASE_CSS.replace("__W__", str(width)).replace("__H__", f"{height}px" if height else "auto").replace("__P__", str(height or 2000))
    head = f'{MARK}<meta charset="utf-8"><style id="ig-base">{css}{"".join(faces)}</style>'
    page = re.sub(r"<head[^>]*>", lambda m: m[0] + head, page, count=1) if re.search(r"<head\b", page) else \
        re.sub(r"<html[^>]*>", lambda m: f"{m[0]}<head>{head}</head>", page, count=1)
    blob = json.dumps(used, ensure_ascii=False).replace("</", "<\\/")
    tail = f'<script type="application/json" id="ig-icons">{blob}</script><script>{(HERE / "toolkit.js").read_text(encoding="utf-8")}</script>'
    return before_end(page, tail), width, height, faults, notes


def before_end(page, extra):
    i = page.lower().rfind("</body>")
    return page + extra if i < 0 else page[:i] + extra + page[i:]


# ---------- browser ----------
def find_browser():
    exe = setup.find_browser()
    if not exe and os.environ.get(setup.ENV):
        raise Stop(setup.missing())
    return exe


def run_browser(exe, work, args, page, finished, limit=75):
    """Start headless Chrome, stop as soon as the result is there. Chrome can stay open after it is done."""
    cmd = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", "--disable-background-networking", "--allow-file-access-from-files", "--force-color-profile=srgb",
           f"--user-data-dir={work / 'profile'}", "--virtual-time-budget=8000", *args, page.as_uri()]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        cmd.insert(1, "--no-sandbox")  # Chrome refuses to start as root without it; the page is a local file
    log = work / "log.txt"
    with open(work / "out.txt", "wb") as out, open(log, "wb") as err:
        p = subprocess.Popen(cmd, stdout=out, stderr=err, stdin=subprocess.DEVNULL)
        end = time.time() + limit
        try:
            while time.time() < end:
                if finished():
                    return
                if p.poll() is not None:
                    time.sleep(.2)
                    if finished():
                        return
                    break
                time.sleep(.15)
        finally:
            if p.poll() is None:
                p.terminate()
                try:
                    p.wait(5)
                except subprocess.TimeoutExpired:
                    p.kill()
                    p.wait()
    why = log.read_text(errors="replace").strip().splitlines()[-3:]
    raise Stop("the browser gave no result. " + (" / ".join(why) or "No message from it.") +
               "\nTry IMAGE_BROWSER=/path/to/another/chrome, or use the check page: ig.py make FILE.html --check-page")


def crop_png(data, width, height):
    """Keep the top-left width x height pixels. Chrome's window can be a little larger than the canvas."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise Stop("the browser wrote something that is not a PNG.")
    pos, idat, keep, head = 8, [], [], None
    while pos < len(data):
        n, = struct.unpack(">I", data[pos:pos + 4])
        kind, body = data[pos + 4:pos + 8], data[pos + 8:pos + 8 + n]
        pos += n + 12
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", body)
        elif kind == b"IDAT":
            idat.append(body)
        elif kind != b"IEND":
            keep.append((kind, body))
    w, h, depth, colour, _, _, lace = head
    if w < width or h < height:
        raise Stop(f"the picture came out {w}x{h}, smaller than the canvas {width}x{height}. Use --scale 1.")
    if (w, h) == (width, height):
        return data
    if depth != 8 or colour not in (2, 6) or lace:
        raise Stop("the browser wrote an unusual kind of PNG that cannot be cropped.")
    bpp = 3 if colour == 2 else 4
    raw, step = zlib.decompress(b"".join(idat)), w * bpp + 1
    rows = b"".join(raw[y * step:y * step + 1 + width * bpp] for y in range(height))
    chunk = lambda k, b: struct.pack(">I", len(b)) + k + b + struct.pack(">I", zlib.crc32(k + b))
    return data[:8] + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, depth, colour, 0, 0, 0)) + \
        b"".join(chunk(k, b) for k, b in keep) + chunk(b"IDAT", zlib.compress(rows, 7)) + chunk(b"IEND", b"")


def ours(path):
    return path.exists() and MARK in path.read_text(encoding="utf-8", errors="replace")[:20000]


def guard(path, allowed):
    if path.exists() and not allowed:
        raise Stop(f"{path.name} already exists and this tool did not make it. Rename your page, or move that file.")


# ---------- commands ----------
def cmd_new(a):
    dest = Path(a.file)
    if dest.suffix.lower() not in (".html", ".htm"):
        dest = dest.with_name(dest.name + ".html")
    if dest.exists():
        raise Stop(f"{dest} already exists. Choose another name; nothing was changed.")
    w, h = parse_size(a.size)
    dest.parent.mkdir(parents=True, exist_ok=True)
    page = (ASSETS / "starter.html").read_text(encoding="utf-8")
    css = brand.find(dest.parent, a.brand)
    if css:
        page = brand.link(page, css, dest.parent, say)
    dest.write_text(page.replace("__SIZE__", f"{w}x{h or 'auto'}"), encoding="utf-8")
    ex = ASSETS / "examples"
    say(f"Created {dest} ({w}x{h or 'auto'}).\n\nBefore you draw, open the finished piece nearest to your idea, the .png and the .html beside it."
        "\nIt shows the level of drawing to reach. Do not copy its layout or colours.")
    for name, what in (("kaappi", "an object cut open"), ("household-water", "data drawn as an object"), ("jump-height", "a comparison of sizes"),
                       ("ocean-depth", "a long scale to travel along"), ("india-moon", "a timeline"), ("open-book-rag", "an idea or a process")):
        say(f"  {what:29}{ex / name}.png")
    say(f"\nThen write the design and run: ig.py make {dest}")
    return 0


def cmd_make(a):
    src = Path(a.file).resolve()
    if not src.is_file():
        raise Stop(f"{a.file} does not exist. Start one with: ig.py new {a.file}")
    mark = job.begin(src, notes_of(src))
    page, w, h, faults, notes = build(src)
    final, png, pdf = (src.with_name(src.stem + x) for x in (".final.html", ".png", ".pdf"))
    mine = ours(final)
    guard(final, mine)
    guard(png, mine or a.no_png or a.check_page)
    if a.pdf:
        guard(pdf, mine)
    if (w, h) == SIZES["a4"]:                        # 1240 px = 210 mm, so that it prints at 100 %
        page = before_end(page, "<style>@page{size:210mm 297mm;margin:0}@media print{html{zoom:.64}}</style>")
    audit = f"<script>{(HERE / 'audit.js').read_text(encoding='utf-8')}</script>"
    probe = before_end(page, "<style>#canvas{margin:0!important}</style>" + audit)
    probe = job.trap(probe)
    exe = None if a.check_page else find_browser()
    if not exe:
        check = job.folder(src) / "check.html"
        final.write_text(page, encoding="utf-8")
        check.write_text(probe, encoding="utf-8")
        job.record(src, mark, None, [final])
        for x in faults:
            say("ERROR", x)
        say(f"Wrote {final}\nWrote {check}")
        say("NOT CHECKED YET: nothing has been measured or seen." if a.check_page else
            "NOT CHECKED YET: no Chrome, Edge or Chromium found, so there is no PNG and nothing was measured.")
        say(f"With any browser tool: open the check page at {w}x{h or 'its full'} px, wait a second, read window.igReport "
            "(errors, notes, map), and take the screenshot there." + ("" if a.check_page else "\nOr: " + setup.missing()))
        return 1 if faults else 2 if not a.check_page else 0

    work = job.scratch(src)
    made, extra = [], []
    try:
        tmp = work / "page.html"
        tmp.write_text(probe, encoding="utf-8")
        out, found = work / "out.txt", re.compile(rb"IGREPORT([A-Za-z0-9+/=]+)IGEND")
        run_browser(exe, work, [f"--window-size={w},{(h or 2400) + 200}", "--dump-dom"], tmp, lambda: found.search(out.read_bytes()))
        rep = json.loads(base64.b64decode(found.search(out.read_bytes())[1]))
        faults += job.script_faults(rep, probe)
        faults += [x for x in rep["errors"] if not (x.startswith("data-icon") and x.endswith("is unknown"))]  # already named above
        notes += rep["notes"]
        w, h = rep.get("width", w), rep.get("height", h or 2000)
        if a.pdf and "@page" in page:
            page = re.sub(r"@page\{size:\d+px \d+px", f"@page{{size:{w}px {h}px", page, count=1)
        final.write_text(page, encoding="utf-8")
        made.append(final)
        tmp.write_text(before_end(page, "<style>#canvas{margin:0!important}</style>"), encoding="utf-8")
        if not a.no_png:
            scale = a.scale
            while scale > 1 and (h + 200) * scale > 16000:
                scale -= .5
            if scale != a.scale:
                extra.append(f"The page is very tall, so the PNG is at {scale}x, not {a.scale}x.")
            shot = work / "shot.png"
            run_browser(exe, work, [f"--window-size={max(w, 500)},{h + 200}", f"--force-device-scale-factor={scale}", f"--screenshot={shot}"], tmp,
                        lambda: shot.exists() and shot.read_bytes()[-8:-4] == b"IEND")
            png.write_bytes(crop_png(shot.read_bytes(), round(w * scale), round(h * scale)))
            made.append(png)
        if a.pdf:
            doc = work / "doc.pdf"
            run_browser(exe, work, ["--no-pdf-header-footer", f"--print-to-pdf={doc}"], tmp,
                        lambda: doc.exists() and b"%%EOF" in doc.read_bytes()[-64:])
            pdf.write_bytes(doc.read_bytes())
            made.append(pdf)
    finally:
        job.drop(work)

    say(f"{src.name}  {w}x{h}  {rep.get('words', 0)} words")
    if faults:
        say(f"\nERRORS {len(faults)}: a reader would notice these. Fix them.")
        for i, x in enumerate(faults[:25], 1):
            say(f" {i}. {x}")
        if len(faults) > 25:
            say(f" ... and {len(faults) - 25} more. Fix the first ones; many have the same cause.")
    else:
        say("\nNo errors.")
    if notes:
        say(f"\nNOTES {len(notes)}: your call. Keep what is deliberate.")
        for x in notes[:12]:
            say(f" - {x}")
        if len(notes) > 12:
            say(f" - ... and {len(notes) - 12} smaller ones.")
    if a.map and rep.get("map"):
        say("\nMAP (dots are empty, # is drawing)\n" + rep["map"] + "\n" + "\n".join(rep["legend"]))
    say("\n" + "\n".join(["Wrote " + str(p) for p in made] + extra))
    if png in made:
        say("\nNow look at the PNG. The report cannot see a small or crude drawing, a dull page or a weak idea.")
    job.record(src, mark, len(faults), made)
    job.after(src, "ig.py", faults, made, say)
    return 1 if faults else 0


def cmd_icons(a):
    icons = load_icons()
    hits = find_icons(a.words, icons)
    if not hits:
        raise Stop(f"nothing for {' '.join(a.words)}. Try a plainer word for the object (car, leaf, coin), or draw it (references/infographic_drawing.md).")
    say(", ".join(hits))
    say('Use: <i data-icon="NAME"></i>, with data-look="fill" or "duotone" if you like.')
    return 0


def cmd_fonts(_):
    for fam, info in load_fonts().items():
        f = info["faces"][0]
        say(f"{fam:20} weight {f['weight']:8} {'width ' + f['stretch'].replace(' ', '-') if f.get('stretch') else '':18} {info['note']}")
    say("\nUse the name in font-family; make puts the font in the file. Widths: font-stretch: 75%.\nA font from the computer also works, but only the PNG and PDF then look the same everywhere.")
    return 0


def cmd_doctor(_):
    exe = find_browser()
    say(f"Python {platform.python_version()}: {'fine' if sys.version_info >= (3, 9) else 'too old, 3.9 or newer is needed'}")
    say(f"Browser: {exe}" if exe else "Browser: " + setup.missing())
    say(f"Icons: {len(load_icons())}. Fonts: {len(load_fonts())}.")
    return 0 if exe else 2


def notes_of(src):
    """The notes that belong to a page and stay with it."""
    return []


def cmd_next(a):
    return job.cmd_next(a.place, "ig.py", notes_of, say)


def cmd_clean(a):
    return job.cmd_clean(a.files, "ig.py", notes_of, say, a.drop, a.as_is, a.everything)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="ig.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new", help="blank canvas")
    s.add_argument("--brand", help="folder with brand.css; without this, brand/ is found by itself; none switches it off")
    s.add_argument("file")
    s.add_argument("--size", default="portrait", help=f"{', '.join(SIZES)}, or WIDTHxHEIGHT (height can be auto)")
    s = sub.add_parser("make", help="build, check, export")
    s.add_argument("file")
    s.add_argument("--scale", type=float, default=2, help="PNG pixels per CSS pixel, default 2")
    s.add_argument("--pdf", action="store_true", help="also write a PDF")
    s.add_argument("--no-png", action="store_true", help="only check")
    s.add_argument("--map", action="store_true", help="print the layout as text, for models that cannot see images")
    s.add_argument("--check-page", action="store_true", help="write _work/FILE/check.html for another browser tool; do not start Chrome")
    s = sub.add_parser("icons", help="find icon names")
    s.add_argument("words", nargs="+")
    sub.add_parser("fonts", help="list bundled fonts")
    sub.add_parser("doctor", help="check this computer")
    job.arguments(sub)
    a = p.parse_args()
    try:
        return {"new": cmd_new, "make": cmd_make, "icons": cmd_icons, "fonts": cmd_fonts, "doctor": cmd_doctor, "next": cmd_next, "clean": cmd_clean}[a.cmd](a)
    except (Stop, brand.NoBrand) as e:
        say(f"STOPPED: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
