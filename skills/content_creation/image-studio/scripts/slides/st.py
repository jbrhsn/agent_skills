# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""slide-studio: build and check one interactive HTML page for a talk or a recorded video.

  st.py script SCRIPT.md                    number the sentences of a script
  st.py new NAME.html [--script SCRIPT.md]  blank stage, no design
  st.py make NAME.html [--map] [--shots]    build, walk every step and control, report faults
  st.py icons WORD...                       find icon names
  st.py things [WORD...]                    ready objects: phone, bank, person, tree...
  st.py fonts                               list the bundled fonts
  st.py doctor                              is a browser installed?

make writes next to NAME.html: NAME.final.html (the page to record) and NAME.sheet.png (all scenes).
No browser here? make --check-page writes NAME.check.html, to open with any browser tool.
It never changes NAME.html. Standard library only, no network.
Exit code: 0 clean, 1 faults found, 2 could not run.
"""
import argparse, base64, difflib, gzip, html, json, mimetypes, os, platform, re, math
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
TAG = r"""<(?:[^>"']|"[^"]*"|'[^']*')+>"""
MARK = "<!-- built by slide-studio -->"
SIZES = {"wide": (1920, 1080), "tall": (1080, 1920), "square": (1080, 1080), "4k": (3840, 2160)}


def say(*a):
    try:
        print(*a, flush=True)
    except BrokenPipeError:                        # "| head" has read enough: the work goes on without it
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)


# ---------- assets ----------
def load_icons():
    with gzip.open(SHARED / "icons/icons.json.gz", "rt", encoding="utf-8") as f:
        return json.load(f)


def load_things():
    """{name: {size, parts, about, body}} of the ready objects."""
    text = (SHARED / "things.svg").read_text(encoding="utf-8")
    found = {}
    for m in re.finditer(r'(?ms)^<g id="([\w-]+)" data-size="([^"]*)" data-parts="([^"]*)" data-about="([^"]*)">\n(.*?)</g>\n(?=\n|</svg>)', text):
        found[m[1]] = {"size": m[2], "parts": m[3], "about": m[4], "body": m[5].replace("\n", "")}
    return found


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
    m = re.fullmatch(r"(\d{3,5})\s*[x×]\s*(\d{3,5})", text)
    if not m:
        raise Stop(f'cannot read the size "{text}". Use one of {", ".join(SIZES)}, or WIDTHxHEIGHT such as 1920x1080.')
    return int(m[1]), int(m[2])


def data_uri(path):
    kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build(src):
    """Return (finished html, width, height, faults, notes)."""
    raw = src.read_text(encoding="utf-8")
    faults, notes = [], []
    if MARK in raw:
        raise Stop(f"{src.name} is a finished file. Run make on the source file instead.")
    if not re.search(r"<\w+[^>]*\bid=[\"']canvas[\"']", raw):
        raise Stop('the page needs one element with id="canvas" around the scenes: <main id="canvas"><section class="scene" id="hook">...</section></main>')
    m = re.search(r"<html[^>]*\bdata-size=[\"']([^\"']+)", raw)
    width, height = parse_size(m[1] if m else "wide")
    raw = add_words(raw, src, faults, notes)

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
            faults.append("the CSS uses @import from the internet. Remove it; bundled fonts load by name (see: st.py fonts).")
            page = page.replace(u, "")

    # ready objects: the drawing goes in first, what the author wrote inside stays on top
    if "data-thing" in page:
        things, count = load_things(), [0]

        def thing(m):
            name = m[2]
            if name not in things:
                near = difflib.get_close_matches(name, things, 3, .5)
                faults.append(f'thing "{name}" does not exist. ' + (f"Close: {', '.join(near)}. " if near else "") + "See: st.py things. Or draw it yourself (references/slides_drawing.md).")
                return m[0]
            count[0] += 1
            return f'{m[1]}>{things[name]["body"].replace("-@", f"-thing{count[0]}")}' + ("</g>" if m[3] else "")
        page = re.sub(r"""(<g\b(?:[^>"']|"[^"]*"|'[^']*')*?\bdata-thing=["']([\w-]+)["'](?:[^>"'/]|"[^"]*"|'[^']*')*)(/?)>""", thing, page)

    live = re.sub(r"(?s)<!--.*?-->", "", page)
    text = html.unescape(re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", "", live))

    # icons used by name
    icons, used = load_icons(), {}
    for name in dict.fromkeys(re.findall(r"\bdata-icon=[\"']([^\"']+)[\"']", live)):
        if name in icons:
            used[name] = icons[name][1:4]
        else:
            near = list(dict.fromkeys(difflib.get_close_matches(name, icons, 3, .7) + find_icons(name.split("-"), icons, 6)))[:6]
            faults.append(f'icon "{name}" does not exist. ' + (f"Close: {', '.join(near)}." if near else 'Search with: st.py icons WORD.'))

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

    read = lambda n: (HERE / n).read_text(encoding="utf-8")
    css = read("stage.css").replace("__W__", str(width)).replace("__H__", str(height))
    head = f'{MARK}<meta charset="utf-8"><style id="ig-base">{css}{"".join(faces)}</style><script>{read("stage.js")}</script>'
    page = re.sub(r"<head[^>]*>", lambda m: m[0] + head, page, count=1) if re.search(r"<head\b", page) else \
        re.sub(r"<html[^>]*>", lambda m: f"{m[0]}<head>{head}</head>", page, count=1) if re.search(r"<html\b", page) else f"<!doctype html><html><head>{head}</head>{page}</html>"
    blob = json.dumps(used, ensure_ascii=False).replace("</", "<\\/")
    tail = f'<script type="application/json" id="ig-icons">{blob}</script><script>{read("toolkit.js")}</script>'
    return before_end(page, tail), width, height, faults, notes


# ---------- the script ----------
def sentences(path):
    """Numbered lines: (number, text). Headings are kept as (None, text)."""
    if not path.is_file():
        raise Stop(f"the script {path} does not exist.")
    text = path.read_text(encoding="utf-8-sig")
    text = re.sub(r"(?s)\A---\n.*?\n---\n|<!--.*?-->", "", text)
    out, n = [], 0
    for part in re.split(r"\n\s*\n|\n(?=\s*(?:#|[-*] |\d+[.)] |\|))|(?<=[^\n])\n(?=\[)", text):
        part = part.strip()
        if not part or re.fullmatch(r"[-*_=\s|:]+", part):
            continue
        first, _, rest = part.partition("\n")
        if first.startswith("#"):
            out.append((None, first.lstrip("# ").strip()))
            part = rest.strip()
            if not part:
                continue
        part = re.sub(r"[*_`]{1,3}(?=\S)|(?<=\S)[*_`]{1,3}", "", re.sub(r"\s+", " ", re.sub(r"(?m)^\s*(?:[-*]|\d+[.)]) ", "", part)))
        hold = re.sub(r"\b(Mr|Mrs|Ms|Dr|Prof|vs|etc|e\.g|i\.e|No|St|Rs|approx)\. ", lambda m: m[0][:-1] + "\x00", part)
        for s in re.split(r"(?<=[.!?।…])[\"”’)]?\s+(?=[^a-z])", hold):
            s = s.replace("\x00", " ").strip()
            if s:
                n += 1
                out.append((n, s))
    return out


def add_words(raw, src, faults, notes):
    """Move the spoken words into data-say: from data-lines="1-3 | 4" and the script, or from <aside class="notes">."""
    m = re.search(r"<html[^>]*\bdata-script=[\"']([^\"']+)", raw)
    lines, order, seen = {}, [], []
    if m:
        lines = {n: s for n, s in sentences(src.parent / m[1]) if n}
    inside = TAG[1:]  # attributes may hold ">" as in data-vars="f=(x => 2*x)"
    heads = [h for h in re.finditer(r"<section\b" + inside, raw) if re.search(r"\sclass=[\"'][^\"']*\bscene\b", h[0])]
    if not heads:
        raise Stop('there is no scene. Write <section class="scene" id="hook">...</section> inside <main id="canvas">.')
    out, pos = [raw[:heads[0].start()]], None
    for i, h in enumerate(heads):
        body = raw[h.end():heads[i + 1].start() if i + 1 < len(heads) else len(raw)]
        tag, say_, name = h[0], None, (re.search(r"\bid=[\"']([^\"']+)", h[0]) or [0, f"scene {i + 1}"])[1]
        aside = re.search(r"(?s)<aside\b[^>]*class=[\"']notes[\"'][^>]*>(.*?)</aside>", body)
        if aside:
            parts = re.findall(r"(?s)<p\b[^>]*>(.*?)(?=</p>|<p\b|\Z)", aside[1]) or [aside[1]]
            say_ = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p))).strip() for p in parts]
            body = body[:aside.start()] + body[aside.end():]
        ref = re.search(r"\sdata-lines=[\"']([^\"']*)[\"']", tag)
        if ref:
            if not lines:
                faults.append(f'[{name}] data-lines needs the script: <html data-script="SCRIPT.md">.')
            say_ = []
            for group in ref[1].split("|"):
                words = []
                for a, b in re.findall(r"(\d+)(?:\s*-\s*(\d+))?", group):
                    for n in range(int(a), int(b or a) + 1):
                        if n in lines:
                            words.append(lines[n])
                            order.append((n, name))
                        elif lines:
                            faults.append(f"[{name}] data-lines names line {n}, but the script ends at line {max(lines)}.")
                say_.append(" ".join(words))
            tag = tag.replace(ref[0], "")
        if say_:
            tag = tag[:-1] + f' data-say="{html.escape(json.dumps(say_, ensure_ascii=False), quote=True)}">'
        out.append(tag + body)
    used = [n for n, _ in order]
    if lines:
        gone = [n for n in lines if n not in used]
        if gone:
            faults.append(f"script lines that no scene uses: {ranges(gone)}. First: \"{lines[gone[0]][:70]}\". Expected while scenes are still missing. In the end add them to a data-lines, or tell the user what you cut.")
        twice = sorted({n for n in used if used.count(n) > 1})
        if twice:
            notes.append(f"script lines used more than once: {ranges(twice)}.")
        back = next((b for a, b in zip(order, order[1:]) if b[0] < a[0]), None)
        if back:
            notes.append(f"the script order changes at line {back[0]} ({back[1]}). On purpose?")
        said = " ".join(lines.values())
        digits = lambda t: {x.replace(",", "").rstrip(".") for x in re.findall(r"\d[\d,]*(?:\.\d+)?", t)}
        shown = " ".join(re.sub(r"(?s)<(style|script|svg)\b.*?</\1>|<pre\b.*?</pre>|<!--.*?-->", " ", x) for x in out[1:])
        shown = html.unescape(" ".join(re.findall(r"data-values=\"([^\"]*)\"", shown)) + " " + re.sub(TAG, " ", shown))
        odd = sorted((x for x in digits(shown) - digits(said) if len(x) > 1), key=float)
        if odd:
            notes.append(f"numbers on screen that are not in the script: {', '.join(odd[:14])}. Check where each came from.")
    return "".join(out)


def ranges(ns):
    out, ns = [], sorted(ns)
    for n in ns:
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out)


def before_end(page, extra):
    i = page.lower().rfind("</body>")
    return page + extra if i < 0 else page[:i] + extra + page[i:]


# ---------- browser ----------
def find_browser():
    exe = setup.find_browser()
    if not exe and os.environ.get(setup.ENV):
        raise Stop(setup.missing())
    return exe


def run_browser(exe, work, args, page, finished, limit=75, place="", budget=8000):
    """Start headless Chrome, stop as soon as the result is there. Chrome can stay open after it is done."""
    cmd = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", "--disable-background-networking", "--allow-file-access-from-files", "--force-color-profile=srgb",
           f"--user-data-dir={work / 'profile'}", f"--virtual-time-budget={budget}", *args, page.as_uri() + place]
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
               "\nTry IMAGE_BROWSER=/path/to/another/chrome, or use the check page: st.py make NAME.html --check-page")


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
def length(minutes):
    return f"{round(minutes * 60 / 5) * 5} s" if minutes < 2 else f"{minutes:.0f} min"


def cmd_script(a):
    path = Path(a.file)
    rows = sentences(path)
    count = sum(1 for n, _ in rows if n)
    words = sum(len(s.split()) for n, s in rows if n)
    for n, s in rows:
        say(f"\n## {s}" if n is None else f"{n:3}  {s}")
    say(f"\n{count} lines, {words} words, about {length(words / 140)} spoken without a break at 140 words a minute, about {length(words / 105)} when things are dragged in between.")
    say('Use the numbers in the page: <section class="scene" id="hook" data-lines="1-2 | 3 | 4-5">. Each | is one click. make fills in the words.')
    return 0


def cmd_new(a):
    dest = Path(a.file)
    if dest.suffix.lower() not in (".html", ".htm"):
        dest = dest.with_name(dest.name + ".html")
    if dest.exists():
        raise Stop(f"{dest} already exists. Choose another name; nothing was changed.")
    w, h = parse_size(a.size)
    dest.parent.mkdir(parents=True, exist_ok=True)
    link = ""
    if a.script:
        sentences(Path(a.script))
        link = f' data-script="{html.escape(os.path.relpath(Path(a.script).resolve(), dest.parent.resolve()))}"'
    page = (ASSETS / "starter.html").read_text(encoding="utf-8")
    css = brand.find(dest.parent, a.brand)
    if css:
        page = brand.link(page, css, dest.parent, say)
    dest.write_text(page.replace("__SIZE__", f"{w}x{h}").replace("__SCRIPT__", link), encoding="utf-8")
    say(f"Created {dest} ({w}x{h}). It has no design: that part is yours.")
    say(f"See the level first: {ASSETS / 'examples'} holds a finished page (.html) and its picture (.png).\nThen build, and run: st.py make {dest}")
    return 0


def cmd_make(a):
    src = Path(a.file).resolve()
    if not src.is_file():
        raise Stop(f"{a.file} does not exist. Start one with: st.py new {a.file}")
    mark = job.begin(src, notes_of(src))
    page, w, h, faults, notes = build(src)
    final, sheet = src.with_name(src.stem + ".final.html"), job.folder(src) / "sheet.png"
    mine = ours(final)
    guard(final, mine)
    js = lambda n: f"<script>{(HERE / n).read_text(encoding='utf-8')}</script>"
    probe = re.sub(r"<html\b", "<html data-check", before_end(page, js("audit.js") + js("check.js")), count=1)
    probe = job.trap(probe)
    exe = None if a.check_page else find_browser()
    if not exe:
        check = job.folder(src) / "check.html"
        final.write_text(page, encoding="utf-8")
        check.write_text(probe, encoding="utf-8")
        job.record(src, mark, None, [final])
        for x in faults:
            say("ERROR", x)
        for x in notes:
            say("NOTE", x)
        say(f"Wrote {final} ({final.stat().st_size / 1e6:.1f} MB)\nWrote {check}")
        say("NOT CHECKED YET: nothing has been measured or seen." if a.check_page else
            "NOT CHECKED YET: no Chrome, Edge or Chromium found, so nothing was measured.")
        say(f"With any browser tool: open the check page at {w}x{h} px, wait until window.igReport exists, and read it (errors, notes, maps)."
            f"\nThen open {final.name}#sheet for a picture of all scenes, or #SCENE.STEP for one state." + ("" if a.check_page else "\nOr: " + setup.missing()))
        return 1 if faults else 2 if not a.check_page else 0

    work = job.scratch(src)
    made = []
    try:
        tmp = work / "page.html"
        tmp.write_text(probe, encoding="utf-8")
        out, found = work / "out.txt", re.compile(rb"IGREPORT([A-Za-z0-9+/=]+)IGEND")
        run_browser(exe, work, [f"--window-size={w},{h + 200}", "--dump-dom"], tmp, lambda: found.search(out.read_bytes()), 180, budget=60000)
        rep = json.loads(base64.b64decode(found.search(out.read_bytes())[1]))
        faults += job.script_faults(rep, probe)
        faults += [x for x in rep["errors"] if not ("data-icon" in x and x.endswith("is unknown"))]  # already named above
        notes += rep["notes"]
        final.write_text(page, encoding="utf-8")
        made.append(final)
        tmp.write_text(page, encoding="utf-8")

        def shoot(place, dest, scale=1, cut=None):
            shot = work / "shot.png"
            shot.unlink(missing_ok=True)
            run_browser(exe, work, [f"--window-size={max(w, 500)},{h + 200}", f"--force-device-scale-factor={scale}", f"--screenshot={shot}"], page=tmp, place="#" + place + "~still",
                        finished=lambda: shot.exists() and shot.read_bytes()[-8:-4] == b"IEND")
            dest.write_bytes(crop_png(shot.read_bytes(), round(w * scale), round((cut or h) * scale)))
            made.append(dest)
        if rep.get("scenes"):
            count = len(rep["scenes"])
            wide = math.ceil(math.sqrt(count))
            rows = math.ceil(count / wide)
            tile = h * min((w - 36 * (wide + 1)) / wide / w, (h - 36 * (rows + 1)) / rows / h)
            shoot("sheet", sheet, 1.35 if h > w else 1.5, min(h, math.ceil(36 + rows * (tile + 36))) if h > w else None)   # a tall page: without the empty part below
            if a.shots:
                folder = job.folder(src) / "shots"
                shutil.rmtree(folder, ignore_errors=True)     # pictures of an earlier version would mislead
                folder.mkdir()
                for s in rep["scenes"]:
                    for n in range(s["steps"] + 1):
                        if a.shots == "all" or f"{s['id']}.{n}" in a.shots.split(",") or s["id"] in a.shots.split(","):
                            shoot(f"{s['id']}.{n}", folder / f"{s['id']}.{n}.png")
    finally:
        job.drop(work)
    report(src, w, h, rep, faults, notes, a.map)
    say("\n" + "\n".join("Wrote " + str(p) for p in made))
    say("\nNow look at the sheet. The report cannot see a crude drawing, a dull page or a weak idea.")
    job.record(src, mark, len(faults), [final])
    job.after(src, "st.py", faults, [final], say)
    return 1 if faults else 0


def report(src, w, h, rep, faults, notes, show_map=False):
    scenes = rep.get("scenes", [])
    say(f"{src.name}  {w}x{h}  {len(scenes)} scenes, {sum(s['steps'] + 1 for s in scenes)} states, {rep.get('controls', 0)} controls tried")
    for s in scenes:
        say(f"  {s['id']:18} {s['steps'] + 1} states  {s['controls']} controls  {s['words']} words at the end")
    say(f"\nERRORS {len(faults)}: a viewer would notice these. Fix them." if faults else "\nNo errors.")
    for i, x in enumerate(faults[:25], 1):
        say(f" {i}. {x}")
    if len(faults) > 25:
        say(f" ... and {len(faults) - 25} more. Fix the first ones; many have the same cause.")
    if notes:
        say(f"\nNOTES {len(notes)}: your call. Keep what is deliberate.")
        for x in notes[:16]:
            say(f" - {x}")
        if len(notes) > 16:
            say(f" - ... and {len(notes) - 16} smaller ones.")
    if show_map:
        for m in rep.get("maps", []):
            say(f"\nMAP of {m['id']} at its last step (dots are empty, # is drawing)\n{m['map']}\n" + "\n".join(m["legend"]))


def cmd_icons(a):
    hits = find_icons(a.words, load_icons())
    if not hits:
        raise Stop(f"nothing for {' '.join(a.words)}. Try a plainer word for the object (car, leaf, coin), or draw it (references/slides_drawing.md).")
    say(", ".join(hits))
    say('Use: <i data-icon="NAME"></i>, with data-look="fill" or "duotone" if you like.')
    return 0


def cmd_things(a):
    for name, t in load_things().items():
        if not a.words or any(w.lower() in f"{name} {t['about']}".lower() for w in a.words):
            say(f"{name} ({t['size']}): {t['about']}." + (f" Parts: {', '.join('.' + p for p in t['parts'].split())}." if t["parts"] else ""))
    say('\nUse inside an svg: <g data-thing="NAME" transform="translate(X Y) scale(S)" style="--t1:#c30">your own shapes or text on top</g>')
    say("X,Y is the middle of the ground line unless it says centred. Anything not listed: draw it, see references/slides_drawing.md.")
    return 0


def cmd_fonts(_):
    for fam, info in load_fonts().items():
        f = info["faces"][0]
        say(f"{fam:20} weight {f['weight']:8} {'width ' + f['stretch'].replace(' ', '-') if f.get('stretch') else '':18} {info['note']}")
    say("\nUse the name in font-family; make puts the font in the file. Widths: font-stretch: 75%.")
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
    return job.cmd_next(a.place, "st.py", notes_of, say)


def cmd_clean(a):
    return job.cmd_clean(a.files, "st.py", notes_of, say, a.drop, a.as_is, a.everything)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="st.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("script", help="number the sentences of a script")
    s.add_argument("file")
    s = sub.add_parser("new", help="blank stage")
    s.add_argument("--brand", help="folder with brand.css; without this, brand/ is found by itself; none switches it off")
    s.add_argument("file")
    s.add_argument("--script", help="the script file; its lines can then be used by number")
    s.add_argument("--size", default="wide", help=f"{', '.join(SIZES)}, or WIDTHxHEIGHT")
    s = sub.add_parser("make", help="build and check")
    s.add_argument("file")
    s.add_argument("--map", action="store_true", help="print each layout as text, for models that cannot see images")
    s.add_argument("--shots", nargs="?", const="all", help="also a picture of every step, or of the named ones: hook,model.2")
    s.add_argument("--check-page", action="store_true", help="write _work/NAME/check.html for another browser tool; do not start Chrome")
    s = sub.add_parser("things", help="ready objects to place, recolour and animate")
    s.add_argument("words", nargs="*")
    s = sub.add_parser("icons", help="find icon names")
    s.add_argument("words", nargs="+")
    sub.add_parser("fonts", help="list bundled fonts")
    sub.add_parser("doctor", help="check this computer")
    job.arguments(sub)
    a = p.parse_args()
    try:
        return {"script": cmd_script, "new": cmd_new, "make": cmd_make, "icons": cmd_icons, "things": cmd_things, "fonts": cmd_fonts, "doctor": cmd_doctor, "next": cmd_next, "clean": cmd_clean}[a.cmd](a)
    except (Stop, brand.NoBrand) as e:
        say(f"STOPPED: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
