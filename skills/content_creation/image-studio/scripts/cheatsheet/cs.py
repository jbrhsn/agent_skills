# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""cheat-sheet-studio: build, check and export a 1 to 4 page cheat sheet written in HTML, CSS and SVG.

  cs.py new NAME.html [--size share|a4]     blank pages and an empty facts file
  cs.py make NAME.html [--map]              build, check facts and layout, write PDF and PNGs
  cs.py lookup NAME.html [--answers]        print the sheet's words and the reader's questions
  cs.py icons WORD...                       find icon names
  cs.py fonts                               list the bundled fonts
  cs.py doctor                              is a browser installed?

make writes next to NAME.html: NAME.final.html, NAME.pdf and NAME-1.png, NAME-2.png ...
No browser here? make --check-page writes NAME.check.html, to open with any browser tool.
It never changes NAME.html or NAME-facts.md. Standard library only, no network.
Exit code: 0 clean, 1 faults found, 2 could not run.
"""
import argparse, base64, difflib, gzip, html, json, mimetypes, os, platform, random, re
import shutil, struct, subprocess, sys, tempfile, time, zlib
from pathlib import Path
from urllib.parse import unquote

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "shared"))
import facts as fx
import job
import browser_setup as setup
from job import Stop
import brand as shared
import pdfcheck

HERE = Path(__file__).resolve().parent
ASSETS, SHARED = HERE.parents[1] / "assets" / HERE.name, HERE.parents[1] / "assets/shared"
MARK = "<!-- built by cheat-sheet-studio -->"
SIZES = {"share": (1080, 1350), "a4": (794, 1122), "a4-wide": (1122, 794), "screen": (1920, 1080)}
BASE_CSS = """*,*::before,*::after{box-sizing:border-box}html,body{margin:0;padding:0}
body{-webkit-text-size-adjust:100%;text-rendering:geometricPrecision;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:where(.page){position:relative;overflow:hidden;width:__W__px;height:__H__px;margin:0 auto;font-size:__M__px;line-height:1.35}
:where(.page) :where(h1,h2,h3,h4,p,figure,ol,ul,dl,dd,pre,blockquote){margin:0}:where(.page) :where(ol,ul){padding:0;list-style:none}
:where(.page) :where(ol){list-style:decimal;padding-left:1.3em}.page pre code{white-space:inherit}
:where(.page) :where(code,kbd,pre,samp){font-family:"Martian Mono",monospace;font-size:.88em;font-stretch:75%;font-variant-ligatures:none}:where(.page pre code){font-size:1em}
:where(.page) :where(table){border-collapse:collapse}:where(.page) :where(th,td){text-align:left;vertical-align:top;padding:0}
:where(img,svg){max-width:none}:where(a){color:inherit}
@media screen{:where(.page + .page){margin-top:24px}}
@media print{.page{margin:0!important;break-after:page;break-inside:avoid}.page:last-of-type{break-after:auto}}
@page{size:__W__px __H__px;margin:0}"""
FLAT = "<style>.page{margin:0!important}</style>"   # pages directly under each other, for measuring and pictures


def say(*a):
    try: print(*a, flush=True)
    except BrokenPipeError: sys.stdout = open(os.devnull, 'w')  # the reader closed early, as `| head` does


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
    m = re.fullmatch(r"(\d{3,4})\s*[x×]\s*(\d{3,4})", text)
    if not m:
        raise Stop(f'cannot read the size "{text}". Use share, a4, a4-wide, screen, or WIDTHxHEIGHT such as 1080x1440.')
    return int(m[1]), int(m[2])


def floors(w, h):
    """Smallest label and smallest main text in px. A4 pages are read on paper, all others on a phone."""
    return (12, 14.5) if (w, h) in (SIZES["a4"], SIZES["a4-wide"]) else (round(min(w, h) * .0222, 1), round(min(w, h) * .0259, 1))


def data_uri(path):
    kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build(src):
    """Return (finished html, width, height, number of pages, faults, notes)."""
    raw = src.read_text(encoding="utf-8")
    faults, notes = [], []
    if MARK in raw:
        raise Stop(f"{src.name} is a finished file. Run make on the source file instead.")
    pages = len(re.findall(r"<section\b[^>]*\bclass=[\"'][^\"']*\bpage\b", re.sub(r"(?s)<!--.*?-->|<(script|style)\b.*?</\1>", "", raw)))
    if not pages or not re.search(r"<\w+[^>]*\bid=[\"']sheet[\"']", raw):
        raise Stop('the file needs <main id="sheet"> with one <section class="page"> ... </section> for each page.')
    if pages > 4:
        faults.append(f"{pages} pages. A cheat sheet has 1 to 4. Cut what is looked up least, or split the topic into two sheets.")
    m = re.search(r"<html[^>]*\bdata-size=[\"']([^\"']+)", raw)
    if not m:
        raise Stop('the file has no size. Write <html lang="en" data-size="share">, or start with "cs.py new".')
    width, height = parse_size(m[1])
    if not re.search(r"<title>\s*(?!Untitled)\S", raw):
        faults.append("the <title> is empty. It becomes the name people see on the PDF.")

    blank = re.findall(r"(?m)^[ \t]*([^\n]+?):[ \t]*\?[ \t]*$", (re.search(r"(?s)<!-- PLAN\..*?-->", raw) or [""])[0])
    if blank:
        faults.append(f"the PLAN at the top of the file still has {len(blank)} open lines ({'; '.join(b[:40] for b in blank[:3])}). Decide them first; the pages follow from them.")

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
        near = lambda u: u[0] if re.match(r"(data:|#|https?:|/|file:)", u[2]) else f'url("{(p.parent / u[2]).as_posix()}")'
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
            faults.append("the CSS uses @import from the internet. Remove it; bundled fonts load by name (see: cs.py fonts).")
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
            faults.append(f'icon "{name}" does not exist. ' + (f"Close: {', '.join(near)}." if near else 'Search with: cs.py icons WORD.'))

    # fonts used by name, only the parts this text needs
    fonts, faces, covered = load_fonts(), [], []
    own = {f.lower() for f in re.findall(r"@font-face\s*{[^}]*?font-family\s*:\s*[\"']?([^\"';}]+)", live)}
    chars = {ord(c) for c in text if ord(c) > 32} | {0x2212}
    for fam, info in fonts.items():
        code = fam == "Martian Mono" and re.search(r"<(?:code|kbd|pre|samp)\b", live)   # the default for code
        if not code and not re.search(r"(?<![\w-])" + re.escape(fam) + r"(?![\w-])", live, re.I):
            continue
        italic = re.search(r"font-style\s*:\s*italic|<(?:em|i)\b(?![^>]*data-icon)|font:[^;\"]*italic", live)
        for f in info["faces"]:
            if f["style"] == "italic" and not italic:
                continue
            hit = {c for c in chars if in_range(c, f["range"])}
            if not hit:
                continue
            covered.append(hit)
            if fam.lower() in own:   # the page or its brand.css brings this font itself
                continue
            b64 = base64.b64encode((SHARED / "fonts" / f["file"]).read_bytes()).decode()
            stretch = f"font-stretch:{f['stretch']};" if f.get("stretch") else ""
            faces.append(f"@font-face{{font-family:'{fam}';font-style:{f['style']};font-weight:{f['weight']};{stretch}"
                         f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{f['range']}}}")
    missing = sorted(chars - set().union(*covered)) if covered and own <= {f.lower() for f in fonts} else []
    visible = {ord(c) for c in re.sub(r"(?s)<(style|script)\b.*?</\1>|<[^>]+>", " ", text)} | {ord(c) for v in re.findall(r"data-(?:values|labels|unit|prefix|center)=\"([^\"]*)\"", text) for c in v}
    missing = [c for c in missing if c in visible]
    if missing:
        extra = ' Add "Anek Malayalam" to that font-family.' if any(0xD00 <= c <= 0xD7F for c in missing) else ""
        notes.append("not in the bundled fonts you use, so another font steps in: " + " ".join(map(chr, missing[:20])) + "." + extra)
    if re.search(r"lorem ipsum|\bTODO\b|\bTBD\b|\bXX+%?\b", re.sub(r"(?s)<(style|script)\b.*?</\1>", "", text), re.I):
        faults.append("placeholder text (lorem ipsum, TODO, TBD or XX) is still in the page.")

    low, main = floors(width, height)
    css = BASE_CSS.replace("__W__", str(width)).replace("__H__", str(height)).replace("__M__", f"{main:g}")
    head = f'{MARK}<meta charset="utf-8"><style id="cs-base">{css}{"".join(faces)}</style>'
    page = re.sub(r"<head[^>]*>", lambda m: m[0] + head, page, count=1) if re.search(r"<head\b", page) else \
        re.sub(r"<html[^>]*>", lambda m: f"{m[0]}<head>{head}</head>", page, count=1)
    blob = json.dumps(used, ensure_ascii=False).replace("</", "<\\/")
    tail = f'<script type="application/json" id="ig-icons">{blob}</script><script>{(HERE / "toolkit.js").read_text(encoding="utf-8")}</script>'
    return before_end(page, tail), width, height, pages, faults, notes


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
               "\nTry IMAGE_BROWSER=/path/to/another/chrome, or use the check page: cs.py make FILE.html --check-page")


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
        raise Stop(f"the picture came out {w}x{h}, smaller than the page {width}x{height}. Use --scale 1.")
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
def facts_path(src):
    return src.with_name(src.stem + "-facts.md")


TITLES = (("Archivo", "font-weight:900; font-stretch:125%"), ("Archivo", "font-weight:900; font-stretch:62%"), ("Big Shoulders", "font-weight:900"),
          ("Bricolage Grotesque", "font-weight:800"), ("Bitter", "font-weight:900"), ("Gloock", "font-weight:400"), ("Newsreader", "font-weight:800; font-style:italic"))


def draw_look(paper, dark=False):
    """Colours and a title face by lot, so that sheets do not all come out cream and black."""
    kind = "dark" if dark else "pale" if paper else random.choice(("strong", "strong", "deep", "pale"))
    hue = random.choice((15, 45, 90, 125, 155, 190, 225, 260, 300, 345) if kind != "pale" else (140, 165, 195, 230, 265, 310, 350))
    ground, ink, second = {
        "strong": (f"oklch(.8 .13 {hue})", f"oklch(.2 .04 {hue})", f"oklch(.93 .05 {hue})"),
        "deep": (f"oklch(.33 .09 {hue})", f"oklch(.96 .03 {hue})", f"oklch(.8 .13 {(hue + 150) % 360})"),
        "dark": (f"oklch(.21 .035 {hue})", f"oklch(.95 .015 {hue})", f"oklch(.83 .13 {(hue + 60) % 360})"),
        "pale": (f"oklch(.93 .045 {hue})", f"oklch(.27 .09 {hue})", f"oklch(.72 .15 {(hue + 180) % 360})")}[kind]
    face, how = random.choice(TITLES)
    return f"""
  /* Drawn by lot for this sheet, so that no two look alike. Does the topic bring its own colours (wine, a road
     sign, a leaf)? Put those here. If not, keep these. Do not go back to cream with black. */
  :root {{ --ground:{ground}; --ink:{ink}; --second:{second}; }}
  .page {{ background:var(--ground); color:var(--ink); font:500 {{MAIN}}px/1.25 "Hanken Grotesk"; }}
  h1 {{ font-family:"{face}"; {how}; line-height:.95; }}
  [data-warn] {{ background:var(--ink); color:var(--ground); padding:.1em .4em; font-weight:700; }}"""


def cmd_new(a):
    dest = Path(a.file)
    if dest.suffix.lower() not in (".html", ".htm"):
        dest = dest.with_name(dest.name + ".html")
    facts = facts_path(dest)
    for p in (dest, facts):
        if p.exists():
            raise Stop(f"{p} already exists. Choose another name; nothing was changed.")
    w, h = parse_size(a.size)
    low, main = floors(w, h)
    dest.parent.mkdir(parents=True, exist_ok=True)
    page = (ASSETS / "starter.html").read_text(encoding="utf-8")
    one = '<section class="page" id="p{0}">\n\n</section>'
    page = page.replace("__SIZE__", a.size.strip().lower()).replace("__PAGES__", "\n".join(one.format(i + 1) for i in range(a.pages)))
    brand = shared.find(dest.parent, a.brand)
    if brand:
        page = shared.link(page, brand, dest.parent, say)
    page = page.replace("__LOOK__", "" if brand else draw_look(a.size.strip().lower().startswith("a4"), a.dark).replace("{MAIN}", f"{main:g}").strip("\n"))
    page = page.replace("__W__", str(w)).replace("__H__", str(h)).replace("__MAIN__", f"{main:g}").replace("__LOW__", f"{low:g}")
    dest.write_text(page, encoding="utf-8")
    facts.write_text((ASSETS / "facts.md").read_text(encoding="utf-8"), encoding="utf-8")
    say(f"Created {facts}\nCreated {dest}  ({a.pages} page{'s' * (a.pages > 1)}, {w}x{h} px, main text {main:g} px or more, labels {low:g} px or more)")
    say(f"\nSee the level first: open one .png and .html in {ASSETS / 'examples'} (not to copy).")
    say(f"\n1. Fill the facts file first: questions, then facts with their source.\n2. Fill the PLAN lines at the top of the HTML, then design the pages. The first page needs one large drawing that carries answers.\n3. Run: cs.py make {dest}")
    return 0


def cmd_make(a):
    src = Path(a.file).resolve()
    if not src.is_file():
        raise Stop(f"{a.file} does not exist. Start one with: cs.py new {a.file}")
    mark = job.begin(src, notes_of(src))
    page, w, h, n, faults, notes = build(src)
    f2, n2, told = fx.check(facts_path(src), src.read_text(encoding="utf-8"), src.parent)
    final, pdf = (src.with_name(src.stem + x) for x in (".final.html", ".pdf"))
    shots = [src.with_name(f"{src.stem}-{i + 1}.png") for i in range(n)]
    mine = ours(final)
    for p in (final, pdf, *shots):
        guard(p, mine)
    low, main = floors(w, h)
    spec = f"<script>window.csSpec={json.dumps(dict(low=low, main=main, w=w, h=h))}</script>"
    audit = f"{spec}<script>{(HERE / 'audit.js').read_text(encoding='utf-8')}</script>"
    probe = before_end(page, FLAT + audit)
    probe = job.trap(probe)
    exe = None if a.check_page else find_browser()
    if not exe:
        check = job.folder(src) / "check.html"
        final.write_text(page, encoding="utf-8")
        check.write_text(probe, encoding="utf-8")
        job.record(src, mark, None, [final], notes_of(src))
        report(src, w, h, n, None, faults + f2, notes + n2, told, a.map)
        say(f"\nWrote {final}\nWrote {check}")
        say("LAYOUT NOT CHECKED YET: nothing has been measured or seen." if a.check_page else
            "LAYOUT NOT CHECKED YET: no Chrome, Edge or Chromium found, so there is no PDF or PNG and nothing was measured.")
        say(f"With any browser tool: open the check page at {w}x{h * n} px, wait a second, read window.igReport (errors, notes, pages), "
            "and take the screenshot there." + ("" if a.check_page else "\nOr: " + setup.missing()))
        return 1 if faults or f2 else 2 if not a.check_page else 0

    work = job.scratch(src)
    made = []
    try:
        tmp = work / "page.html"
        tmp.write_text(probe, encoding="utf-8")
        out, found = work / "out.txt", re.compile(rb"IGREPORT([A-Za-z0-9+/=]+)IGEND")
        run_browser(exe, work, [f"--window-size={w},{h * n + 200}", "--dump-dom"], tmp, lambda: found.search(out.read_bytes()))
        rep = json.loads(base64.b64decode(found.search(out.read_bytes())[1]))
        faults += job.script_faults(rep, probe)
        faults += [x for x in rep["errors"] if not (x.startswith("data-icon") and x.endswith("is unknown"))]  # already named above
        notes += rep["notes"]
        final.write_text(page, encoding="utf-8")
        made.append(final)
        for i, png in enumerate(shots):
            tmp.write_text(before_end(page, FLAT + f"<style>#sheet{{margin-top:-{i * h}px!important}}</style>"), encoding="utf-8")
            shot = work / f"shot{i}.png"
            run_browser(exe, work, [f"--window-size={max(w, 500)},{h + 200}", f"--force-device-scale-factor={a.scale}", f"--screenshot={shot}"], tmp,
                        lambda: shot.exists() and shot.read_bytes()[-8:-4] == b"IEND")
            png.write_bytes(crop_png(shot.read_bytes(), round(w * a.scale), round(h * a.scale)))
            made.append(png)
        # Some page heights round up by a hair in print and push out an empty page, so shave a pixel when that happens.
        for shave in range(4):
            extra = f"<style>@media print{{.page{{height:{h - shave}px!important}}}}</style>" if shave else ""
            tmp.write_text(before_end(page, extra), encoding="utf-8")
            doc = work / f"doc{shave}.pdf"
            run_browser(exe, work, ["--no-pdf-header-footer", f"--print-to-pdf={doc}"], tmp,
                        lambda: doc.exists() and b"%%EOF" in doc.read_bytes()[-64:])
            data = doc.read_bytes()
            if len(pdfcheck.read(data)) == n:
                break
        pdf.write_bytes(data)
        made.append(pdf)
        bad, words = check_pdf(data, n, w, h, src.read_text(encoding="utf-8"))
        faults += bad
    finally:
        job.drop(work)

    report(src, w, h, n, rep, faults + f2, notes + n2, told, a.map)
    say("\n" + "\n".join("Wrote " + str(p) for p in made))
    if not bad:
        say(f"PDF read back: {n} page{'s' * (n > 1)}, equal sizes, {words} words that can be selected and searched, {len(data) / 1e6:.1f} MB.")
    say("\nNow look at every PNG. The report cannot see a dull page, a crude drawing or a confusing order.")
    job.record(src, mark, len(faults + f2), made, notes_of(src))
    job.after(src, "cs.py", faults + f2, made, say)
    return 1 if faults or f2 else 0


def check_pdf(data, n, w, h, source):
    """Faults in the finished PDF, and how many words it holds."""
    pages, bad = pdfcheck.read(data), []
    if len(pages) != n:
        bad.append(f"the PDF has {len(pages)} pages, not {n}. Something sticks out of a page when printed; look for a large margin or a tall element.")
    if any(abs(pw - w * .75) > 2 or abs(ph - h * .75) > 2 for pw, ph, _ in pages):
        bad.append("the PDF pages do not have the size of the design. LinkedIn needs all pages equal. Remove @page rules from the CSS.")
    for i, (_, _, t) in enumerate(pages, 1):
        if not t.strip():
            bad.append(f"page {i} of the PDF has no text that can be selected. It is empty or only a picture.")
    have = re.sub(r"\s+", "", "".join(t for *_, t in pages)).casefold()
    want = {x.casefold() for x in re.findall(r"[A-Za-z]{4,}", fx.visible(source)[0])}
    lost = sorted(x for x in want if x not in have)
    if want and len(lost) > max(2, len(want) * .06):
        bad.append(f"{len(lost)} words of the page are missing from the PDF text, such as {', '.join(lost[:6])}.")
    return bad, sum(len(t.split()) for *_, t in pages)


def report(src, w, h, n, rep, faults, notes, told, show_map):
    size = " + ".join(str(p.get("words", 0)) for p in rep["pages"]) if rep and rep.get("pages") else "?"
    say(f"{src.name}  {n} page{'s' * (n > 1)}, {w}x{h} px, words: {size}")
    for x in told:
        say(x)
    if faults:
        say(f"\nERRORS {len(faults)}: a reader would be stopped or misled by these. Fix them.")
        for i, x in enumerate(faults[:25], 1):
            say(f" {i}. {x}")
        if len(faults) > 25:
            say(f" ... and {len(faults) - 25} more. Fix the first ones; many have the same cause.")
    else:
        say("\nNo errors." if rep else "\nNo errors in the facts. The layout was not measured.")
    if notes:
        say(f"\nNOTES {len(notes)}: your call. Keep what is deliberate.")
        for x in notes[:14]:
            say(f" - {x}")
        if len(notes) > 14:
            say(f" - ... and {len(notes) - 14} smaller ones.")
    if show_map and rep:
        for i, p in enumerate(rep.get("pages", []), 1):
            say(f"\nMAP of page {i} (dots are empty, # is drawing)\n" + p["map"] + "\n" + "\n".join(p["legend"]))


def cmd_lookup(a):
    src = Path(a.file).resolve()
    if not src.is_file():
        raise Stop(f"{a.file} does not exist.")
    f = fx.load(facts_path(src))
    if not f.questions:
        raise Stop("the facts file has no questions.")
    if a.answers:
        for i, (q, ids) in enumerate(f.questions, 1):
            say(f"{i}. {q}")
            for k in ids:
                say(f"     {k}: {f.facts[k][1]}" if k in f.facts else f"     {k}: MISSING")
        return 0
    say("READER TEST. Forget what you know about this topic. Answer each question using only the sheet's words below."
        "\nWrite NOT ON THE SHEET when it is not there, and say which words gave you the answer.\n")
    for i, t in enumerate(fx.pages(src.read_text(encoding="utf-8")), 1):
        say(f"--- PAGE {i}\n{t}\n")
    say("--- QUESTIONS")
    for i, (q, _) in enumerate(f.questions, 1):
        say(f"{i}. {q}")
    say(f"\nThen compare with: cs.py lookup {a.file} --answers")
    return 0


def cmd_icons(a):
    icons = load_icons()
    hits = find_icons(a.words, icons)
    if not hits:
        raise Stop(f"nothing for {' '.join(a.words)}. Try a plainer word for the object (car, leaf, coin), or draw it.")
    say(", ".join(hits))
    say('Use: <i data-icon="NAME"></i>, with data-look="fill" or "duotone" if you like.')
    return 0


def cmd_fonts(_):
    for fam, info in load_fonts().items():
        f = info["faces"][0]
        say(f"{fam:20} weight {f['weight']:8} {'width ' + f['stretch'].replace(' ', '-') if f.get('stretch') else '':18} {info['note']}")
    say("\nUse the name in font-family; make puts the font in the file. Widths: font-stretch: 75%.\nA font from the computer also works, but only the PNGs and the PDF then look the same everywhere.")
    return 0


def cmd_doctor(_):
    exe = find_browser()
    say(f"Python {platform.python_version()}: {'fine' if sys.version_info >= (3, 9) else 'too old, 3.9 or newer is needed'}")
    say(f"Browser: {exe}" if exe else "Browser: " + setup.missing())
    say(f"Icons: {len(load_icons())}. Fonts: {len(load_fonts())}.")
    return 0 if exe else 2


def notes_of(src):
    """The notes that belong to a page and stay with it."""
    return [facts_path(src)]


def cmd_next(a):
    return job.cmd_next(a.place, "cs.py", notes_of, say)


def cmd_clean(a):
    return job.cmd_clean(a.files, "cs.py", notes_of, say, a.drop, a.as_is, a.everything)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="cs.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("new", help="blank pages and an empty facts file")
    s.add_argument("file")
    s.add_argument("--size", default="share", help="share (1080x1350, default), a4, a4-wide, screen (1920x1080), or WIDTHxHEIGHT")
    s.add_argument("--dark", action="store_true", help="a dark ground, when the user asks for one")
    s.add_argument("--pages", type=int, default=1, choices=(1, 2, 3, 4))
    s.add_argument("--brand", help="folder with brand.css; without this, brand/ is found by itself; none switches it off")
    s = sub.add_parser("make", help="build, check, export")
    s.add_argument("file")
    s.add_argument("--scale", type=float, default=2, help="PNG pixels per CSS pixel, default 2")
    s.add_argument("--map", action="store_true", help="print each page's layout as text, for models that cannot see images")
    s.add_argument("--check-page", action="store_true", help="write _work/NAME/check.html for another browser tool; do not start Chrome")
    s = sub.add_parser("lookup", help="the reader test: the sheet's words and the questions")
    s.add_argument("file")
    s.add_argument("--answers", action="store_true", help="print the expected answers instead")
    s = sub.add_parser("icons", help="find icon names")
    s.add_argument("words", nargs="+")
    sub.add_parser("fonts", help="list bundled fonts")
    sub.add_parser("doctor", help="check this computer")
    job.arguments(sub)
    a = p.parse_args()
    try:
        return {"new": cmd_new, "make": cmd_make, "lookup": cmd_lookup, "icons": cmd_icons, "fonts": cmd_fonts, "doctor": cmd_doctor, "next": cmd_next, "clean": cmd_clean}[a.cmd](a)
    except (Stop, fx.Stop, shared.NoBrand) as e:
        say(f"STOPPED: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
