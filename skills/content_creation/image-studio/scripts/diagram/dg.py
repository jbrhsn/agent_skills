# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""diagram-studio: build, check and export a diagram written in HTML, CSS and SVG.

  dg.py new NAME.html [--size landscape]    blank canvas and an empty facts list
  dg.py suggest NAME.facts                  places with few crossing lines, several arrangements
  dg.py check NAME.html [--map]             compare the drawing with the facts, measure lines, words and steps
  dg.py make NAME.html [--map]              check, then one offline HTML file, PNG, one PNG per step
  dg.py scene NAME.html                     the diagram as a scene for a page of the slides flow
  dg.py things | icons WORD... | fonts | doctor

The facts list NAME.facts (or .mmd, Mermaid text) sits beside the page and is found by its name.
No browser here? make --check-page writes NAME.check.html, to open with any browser tool.
It never changes your page. Standard library only, no network.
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
MARK = "<!-- built by diagram-studio -->"
SIZES = {"landscape": (1920, 1080), "wide": (1920, 1080), "square": (1080, 1080), "portrait": (1080, 1350), "story": (1080, 1920),
         "a4": (1240, 1754), "a4-landscape": (1754, 1240)}
A4_PRINT = "<style>@page{size:%s;margin:0}@media print{html{zoom:.64}}</style>"      # 1240 px = 210 mm
BASE_CSS = """*,*::before,*::after{box-sizing:border-box}html,body{margin:0;padding:0}
body{-webkit-text-size-adjust:100%;text-rendering:geometricPrecision;-webkit-print-color-adjust:exact;print-color-adjust:exact}
:where(#canvas){position:relative;overflow:hidden;width:__W__px;height:__H__;margin:0 auto}
:where(#canvas) :where(h1,h2,h3,p,figure,ol,ul,blockquote){margin:0}:where(#canvas) :where(ol,ul){padding:0;list-style:none}
:where(img,svg){max-width:none}:where(.ig-value){font-weight:700;font-variant-numeric:tabular-nums}
:where(.ig-axis){stroke-width:2}:where(.ig-guide){stroke-width:1.5}:where(.ig-big){font-weight:700}
.dg-off,.dg-off *{visibility:hidden!important}.dg-off{opacity:0!important}
[data-is],.ig-link,.dg-say,.dg-hand,.dg-hand-head,[data-step],[data-callout]{transition:opacity .4s}.dg-dim{opacity:.2!important}
.dg-still *,.dg-still *::before,.dg-still *::after{transition:none!important;animation:none!important}.dg-still .dg-dot{display:none}
@media (prefers-reduced-motion:reduce){.dg-dot{display:none}*{transition:none!important}}
:where(.dg-say){font-size:var(--dg-px);color:var(--dg-ink);max-width:11em;line-height:1.2;text-align:center;text-wrap:balance;font-weight:600}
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
        raise Stop('the page has no size. Write <html lang="en" data-size="1080x1350">, or start with "dg.py new".')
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
            faults.append("the CSS uses @import from the internet. Remove it; bundled fonts load by name (see: dg.py fonts).")
            page = page.replace(u, "")

    # an HTML tag inside <svg> makes the browser end the drawing there: move the lines out, name the rest
    def lift(m):
        if "<foreignObject" in m[0] or "<!--" in m[1]:
            return m[0]
        out = []
        body = re.sub(r"""<i\b(?=[^>]*\bdata-link=)(?:[^>"']|"[^"]*"|'[^']*')*>\s*</i>""", lambda i: out.append(i[0]) or "", m[2])
        for t in dict.fromkeys(re.findall(r"<(div|p|span|b|i|em|strong|h[1-6]|img|br|ul|small)\b", body)):
            faults.append(f"<{t}> stands inside an <svg>. The browser ends the drawing there and everything after it breaks. Use <text> or <tspan>, or put it after </svg>.")
        return m[1] + body + m[3] + "".join(out)
    page = re.sub(r"(?s)(<svg\b[^>]*>)((?:(?!<svg\b).)*?)(</svg>)", lift, page)

    # ready objects: the drawing goes in first, what the author wrote inside stays on top
    if "data-thing" in page:
        things, count = load_things(), [0]

        def thing(m):
            name = m[2]
            if name not in things:
                near = difflib.get_close_matches(name, things, 3, .5)
                faults.append(f'thing "{name}" does not exist. ' + (f"Close: {', '.join(near)}. " if near else "") + "See: dg.py things. Or draw it yourself (references/diagram_drawing.md).")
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
            faults.append(f'icon "{name}" does not exist. ' + (f"Close: {', '.join(near)}." if near else 'Search with: dg.py icons WORD.'))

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
    # Malayalam: every bundled font in use borrows the letters, so no text goes blank
    if any(0xD00 <= c <= 0xD7F for c in chars):
        mal = next(f for f in fonts["Anek Malayalam"]["faces"] if "D00" in f["range"])
        b64 = base64.b64encode((SHARED / "fonts" / mal["file"]).read_bytes()).decode()
        # the browser joins font files only when style, weight and width are written exactly alike
        for look in dict.fromkeys(re.match(r"@font-face\{(.*?)src:", x)[1] for x in faces if "'Anek Malayalam'" not in x):
            faces.append(f"@font-face{{{look}src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:U+D00-D7F,U+200B-200D,U+25CC}}")
            covered.append({c for c in chars if 0xD00 <= c <= 0xD7F or 0x200B <= c <= 0x200D})
    if not faces and "@font-face" not in live:
        faults.append("no bundled font is used, so the text looks different on every computer and may not fit. Name one in font-family; see: dg.py fonts")
    missing = sorted(chars - set().union(*covered)) if covered else []
    visible = {ord(c) for c in re.sub(r"(?s)<(style|script)\b.*?</\1>|<[^>]+>", " ", text)} | {ord(c) for v in re.findall(r"data-(?:values|labels|unit|prefix|center)=\"([^\"]*)\"", text) for c in v}
    missing = [c for c in missing if c in visible]
    if missing:
        extra = ' Add "Anek Malayalam" to that font-family.' if any(0xD00 <= c <= 0xD7F for c in missing) else ""
        notes.append("not in the bundled fonts you use, so another font steps in: " + " ".join(map(chr, missing[:20])) + "." + extra)
    if re.search(r"lorem ipsum|\bTODO\b|\bTBD\b|\bXX+%?\b", re.sub(r"(?s)<(style|script)\b.*?</\1>", "", text), re.I):
        faults.append("placeholder text (lorem ipsum, TODO, TBD or XX) is still in the page.")

    css = BASE_CSS.replace("__W__", str(width)).replace("__H__", f"{height}px" if height else "auto").replace("__P__", str(height or 2000))
    head = f'{MARK}<meta charset="utf-8"><style id="dg-base">{css}{"".join(faces)}</style>'
    page = re.sub(r"<head[^>]*>", lambda m: m[0] + head, page, count=1) if re.search(r"<head\b", page) else \
        re.sub(r"<html[^>]*>", lambda m: f"{m[0]}<head>{head}</head>", page, count=1)
    blob = json.dumps(used, ensure_ascii=False).replace("</", "<\\/")
    facts, wrong = facts_beside(src)
    faults += wrong
    code = lambda n: f"<script>{(HERE / n).read_text(encoding='utf-8')}</script>"
    tail = f'<script type="application/json" id="ig-icons">{blob}</script>'
    if facts:
        tail += '<script type="application/json" id="dg-facts">' + json.dumps(facts, ensure_ascii=False).replace("</", "<\\/") + "</script>"
    tail += (code("dagre.min.js") if "data-arrange" in live else "") + code("layout.js") + code("toolkit.js")
    return before_end(page, tail), width, height, faults, notes


def before_end(page, extra):
    i = page.lower().rfind("</body>")
    return page + extra if i < 0 else page[:i] + extra + page[i:]


# ---------- facts ----------
ARROW = re.compile(r"^(.+?)\s*(<->|<>|->|→|>|\s-\s|—)\s*(.+)$")


def slug(s):
    return re.sub(r"[\W_]+", "-", s.strip().lower().translate({0x200c: None, 0x200d: None})).strip("-")


def read_facts(text, name="facts"):
    """Return (facts, faults). Lines: question, thing, a > b : words | source, step N: names "sentence"."""
    if re.search(r"(?m)^\s*(graph|flowchart|sequenceDiagram|stateDiagram(-v2)?)\b", text):
        text = from_mermaid(text)
    f, bad = {"question": "", "things": [], "links": [], "steps": []}, []

    def thing(n, label=None, declared=False):
        n = n.strip().strip('"')
        old = next((t for t in f["things"] if slug(t["name"]) == slug(n)), None)
        if not old:
            f["things"].append(old := {"name": n, "label": None})
        if label:
            old["label"] = label
        return old["name"]

    def link(s, no):
        m = ARROW.match(s.strip())
        if not m:
            return None
        a, op, b = m[1].strip(), m[2].strip(), m[3].strip()
        return {"a": a, "b": b, "two": op in ("<>", "<->"), "plain": op in ("-", "—")}

    todo = []
    for no, raw in enumerate(text.splitlines(), 1):
        line = re.sub(r"\s{2,}#\s.*$", "", raw).strip()
        if not line or line.startswith(("#", "//")):
            continue
        if m := re.match(r"(?i)question\s*:\s*(.*)", line):
            f["question"] = m[1]
            continue
        if m := re.match(r"(?i)step\s+(\d+)\s*:?\s*(.*)", line):
            if int(m[1]) != len(todo) + 1:
                bad.append(f"{name} line {no}: this is step {m[1]}, but the next one should be step {len(todo) + 1}. Number them 1, 2, 3 with no gap.")
            say = re.search(r'["“](.*)["”]\s*$', m[2])
            todo.append((no, (m[2][:say.start()] if say else m[2]).strip().rstrip(",:"), say[1] if say else ""))
            continue
        unsure = line.startswith("?")
        body, _, source = line.lstrip("? ").partition("|")
        if m := re.match(r"(?i)things?\s*:\s*(.*)", body):
            for part in re.split(r"\s*,\s*", m[1].strip()):
                n, _, lab = part.partition("=")
                if n.strip():
                    thing(n, lab.strip())
            continue
        left, _, words = body.partition(" : ") if " : " in body else body.partition(":")
        l = link(left, no)
        if l:
            l.update(a=thing(l["a"]), b=thing(l["b"]), say=words.strip(), source=source.strip(), unsure=unsure)
            f["links"].append(l)
        elif "=" in body and re.match(r"^[^=]+=[^=]+$", body):
            n, _, lab = body.partition("=")
            thing(n, lab.strip())
        elif unsure:
            f.setdefault("open", []).append(line.lstrip("? "))
        else:
            bad.append(f'{name} line {no}: cannot read "{line[:60]}". Write "first > second : words | source", "thing: name", "name = words on the page", or step 1: names "sentence".')
    for no, names, say in todo:
        st = {"names": [], "links": [], "text": say}
        for part in filter(None, re.split(r"\s*,\s*", names)):
            known = lambda n: next((t["name"] for t in f["things"] if slug(t["name"]) == slug(n)), None)
            if known(part):
                st["names"].append(known(part))
                continue
            left, _, words = part.partition(" : ")
            l = link(left, no)
            hit = l and [k for k in f["links"] if slug(k["a"]) == slug(l["a"]) and slug(k["b"]) == slug(l["b"]) and (not words or slug(k["say"]) == slug(words))]
            if hit:
                st["links"].append({"a": hit[0]["a"], "b": hit[0]["b"], "say": words.strip()})
            else:
                bad.append(f'{name} line {no}: step names "{part}", which is not in the list above. Use the same names.')
        f["steps"].append(st)
    if not f["things"]:
        bad.append(f"{name} has no things in it yet. Write one link per line: first > second : words | source")
    return f, bad


def from_mermaid(text):
    """Mermaid flowchart, sequence or state text as a facts list. Only facts are read, never the look."""
    out, names, state = [], {}, "stateDiagram" in text
    node = r"([\w.-]+|\[\*\])(?:\s*(?:\(\[|\[\[|\[\(|\(\(|\{\{|\[/|\[|\(|\{|>)\"?(.*?)\"?(?:\]\)|\]\]|\)\]|\)\)|\}\}|/\]|\]|\)|\}))?(?::::\w+)?"
    seen = {}

    def nm(i, label=None):
        if i == "[*]":
            return "start"
        if label:
            names[i] = re.sub(r"<br\s*/?>", " ", label).strip()
        return i

    for line in text.splitlines():
        s = line.strip().rstrip(";")
        if not s or s.startswith("%%") or re.match(r"(graph|flowchart|sequenceDiagram|stateDiagram|classDef|class |style |linkStyle|direction|end$|autonumber|note |activate|deactivate|subgraph|(?:loop|alt|else|opt|par|and|rect)\b)", s, re.I):
            continue
        if m := re.match(r"(?:participant|actor)\s+(\S+)(?:\s+as\s+(.+))?", s):
            nm(m[1], m[2])
            seen[m[1]] = 1
            continue
        if m := re.match(r"(\w+)\s*(-?->>?\+?-?|--?[x)])\s*(\w+)\s*:\s*(.*)", s):
            out.append((m[1], ">", m[3], m[4]))
            continue
        pos, prev, m = 0, None, re.match(node, s)
        while m:
            cur = nm(m[1], m[2])
            seen[cur] = 1
            if prev:
                out.append((prev[0], prev[1], cur, prev[2]))
            pos += m.end()
            rest = s[pos:]
            k = re.match(r"\s*(<?)(?:--|==|-\.)\s*(?:\"?([^-=.|>][^|>]*?)\"?\s*(?:--|==|\.-))?-*=*(>?)\s*(?:\|\"?(.*?)\"?\|)?\s*", rest)
            if not k or not k.end():
                tail = re.match(r"\s*:\s*(.+)", rest)
                if state and tail and out and prev:
                    a, op, b, _ = out.pop()
                    out.append((a, op, b, tail[1]))
                break
            prev = (cur, "<>" if k[1] and k[3] else ">" if k[3] else "-", (k[4] or k[2] or "").strip())
            pos += k.end()
            m = re.match(node, s[pos:])
    lab = lambda i: names.get(i, i)
    return "\n".join([f"thing: {lab(i)}" for i in seen] + [f"{lab(a)} {op} {lab(b)}" + (f" : {w}" if w else "") + " | Mermaid source" for a, op, b, w in out])


def facts_beside(src):
    for ext in (".facts", ".facts.txt", ".mmd"):
        p = src.with_name(src.stem + ext)
        if p.is_file():
            return read_facts(p.read_text(encoding="utf-8"), p.name)
    return None, []


# ---------- browser ----------
def find_browser():
    exe = setup.find_browser()
    if not exe and os.environ.get(setup.ENV):
        raise Stop(setup.missing())
    return exe


def run_browser(exe, work, args, page, finished, limit=75, mark=''):
    """Start headless Chrome, stop as soon as the result is there. Chrome can stay open after it is done."""
    cmd = [exe, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run", "--no-default-browser-check",
           "--disable-extensions", "--disable-background-networking", "--allow-file-access-from-files", "--force-color-profile=srgb",
           f"--user-data-dir={work / 'profile'}", "--virtual-time-budget=8000", *args, page.as_uri() + mark]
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
               "\nTry IMAGE_BROWSER=/path/to/another/chrome, or use the check page: dg.py make FILE.html --check-page")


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
STARTER_FACTS = """# One link per line:  first > second : words on the arrow | where this fact comes from
# <> both ways,  - no direction,  ? at the start when it is not known,  thing: a part without links
# name = words on the page, when the page shows other words than the name used here
question:

# Decide these three in words before you draw. Keep the # in front: they are notes, and the check does not read them.
# picture:   what the reader sees with all words removed
# ground:    the colour of the largest area, and which real thing it comes from
# type:      one bundled font, and why this subject

# step 1: first            "One spoken sentence for each step. Leave the steps out for a still picture."
"""


def cmd_new(a):
    dest = Path(a.file)
    if dest.suffix.lower() not in (".html", ".htm"):
        dest = dest.with_name(dest.name + ".html")
    facts = dest.with_suffix(".facts")
    if dest.exists():
        raise Stop(f"{dest} already exists. Choose another name; nothing was changed.")
    w, h = parse_size(a.size)
    if not h:
        raise Stop("a diagram needs a fixed height, such as 1200x1600.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    page = (ASSETS / "starter.html").read_text(encoding="utf-8").replace("__SIZE__", f"{w}x{h}")
    css = brand.find(dest.parent, a.brand)
    if css:
        page = brand.link(page, css, dest.parent, say)
    dest.write_text(page, encoding="utf-8")
    say(f"Created {dest} ({w}x{h}).")
    if facts.exists():
        say(f"Found the facts list {facts}; it stays as it is.")
    else:
        facts.write_text(STARTER_FACTS, encoding="utf-8")
        say(f"Created {facts}. Write the facts there first.")
    ex = ASSETS / "examples"
    say("\nBefore you draw, open the finished piece nearest to your idea, .png and .html. Take its level, not its layout or colours.")
    for name, what in EXAMPLES:
        say(f"  {what:34}{ex / name}.png")
    return 0


EXAMPLES = (("ask-your-documents", "a system: what passes to what"), ("upi-payment", "back and forth between parties"), ("western-ghats-rain", "a loop in a real place"),
            ("order-life", "changing states"), ("pressure-cooker", "parts of an object"), ("which-database", "a decision"))


def cmd_suggest(a):
    p = Path(a.file)
    p = next((q for q in (p, p.with_suffix(".facts"), p.with_suffix(".mmd")) if q.is_file() and q.suffix.lower() not in (".html", ".htm")), None)
    if not p:
        raise Stop(f"no facts list found for {a.file}.")
    f, bad = read_facts(p.read_text(encoding="utf-8"), p.name)
    for x in bad:
        say("ERROR", x)
    if not f["things"]:
        return 1
    w, h = parse_size(a.size)
    w, h = round(w * .9), round((h or w) * .74)
    nodes = [{"id": t["name"], "w": max(200, min(420, len(t["label"] or t["name"]) * 15 + 70)), "h": 130} for t in f["things"]]
    links = [[l["a"], l["b"], min(len(l["say"]) * 14, 300), 40 if l["say"] else 0] for l in f["links"]]
    call = f"JSON.stringify(DGL.all({json.dumps(nodes)},{json.dumps(links)},{w},{h}))"
    js = "\n".join((HERE / n).read_text(encoding="utf-8") for n in ("dagre.min.js", "layout.js"))
    node, exe, res = shutil.which("node"), None, None
    if node and not a.check_page:
        r = subprocess.run([node, "-"], input=f"globalThis.window=globalThis;{js.replace('var dagre=', 'globalThis.dagre=', 1)}\nconsole.log({call})", capture_output=True, text=True, encoding="utf-8")
        res = json.loads(r.stdout) if r.returncode == 0 else None
    if res is None:
        page = f"<!doctype html>{MARK}<meta charset='utf-8'><body><script>{js}</script><script>window.igReport={call};document.body.append('IGREPORT'+btoa(unescape(encodeURIComponent(window.igReport)))+'IGEND')</script>"
        exe = None if a.check_page else find_browser()
        if not exe:
            out = job.folder(p) / "suggest.html"
            out.write_text(page, encoding="utf-8")
            say(f"No node or browser to run the placing here, so nothing is suggested. You do not need this step: data-arrange on the page does the same."
                f"\nOr open {out} with a browser tool and read window.igReport.")
            return 2
        with tempfile.TemporaryDirectory(prefix="tmp-", dir=job.folder(p)) as t:
            (Path(t) / "page.html").write_text(page, encoding="utf-8")
            out, found = Path(t) / "out.txt", re.compile(rb"IGREPORT([A-Za-z0-9+/=]+)IGEND")
            run_browser(exe, Path(t), ["--dump-dom"], Path(t) / "page.html", lambda: found.search(out.read_bytes()))
            res = json.loads(base64.b64decode(found.search(out.read_bytes())[1]))
    say(f"{len(nodes)} things, {len(links)} lines, area {w}x{h}. Best first. Numbers are the middle of each thing, in percent of the area.")
    for r in res:
        say(f"\n{r['kind']}: {r['crossings']} crossings, {r['through']} lines behind a thing" + ("" if r["fits"] else ", TOO TIGHT for this size"))
        say("  " + "   ".join(f"{k} {v[0] / w * 100:.0f} {v[1] / h * 100:.0f}" for k, v in r["pos"].items()))
    say(f'\nUse one as it is:  <div data-arrange="{res[0]["kind"]}" style="position:absolute; left:5%; top:20%; width:90%; height:74%"> things </div>'
        '\nMove one thing:    data-put="50 20" (percent) or data-nudge="0 -40" (px)\nOr ignore all this and place things where they are in real life.')
    if len(nodes) > 9:
        say(f"\n{len(nodes)} things is a lot for one view. Can it be two pictures, or can some be grouped into one?")
    return 1 if bad else 0


def cmd_make(a):
    src = Path(a.file).resolve()
    if not src.is_file():
        raise Stop(f"{a.file} does not exist. Start one with: dg.py new {a.file}")
    mark = job.begin(src, notes_of(src))
    page, w, h, faults, notes = build(src)
    if not h:
        raise Stop("a diagram needs a fixed height, such as data-size=\"1200x1600\".")
    only = a.cmd == "check"
    final, png, scene, pdf = (src.with_name(src.stem + x) for x in (".final.html", ".png", ".scene.html", ".pdf"))
    paper = {SIZES["a4"]: "210mm 297mm", SIZES["a4-landscape"]: "297mm 210mm"}.get((w, h))
    if paper:
        page = before_end(page, A4_PRINT % paper)
    step_png = lambda n: src.with_name(f"{src.stem}.step-{n:02}.png")
    mine = ours(final)
    if not only:
        guard(final, mine)
        guard(png, mine or a.check_page)
        if a.pdf:
            guard(pdf, mine)
    code = lambda n: f"<script>{(HERE / n).read_text(encoding='utf-8')}</script>"
    extra = "" if "var dagre=" in page else code("dagre.min.js")
    probe = before_end(page, "<style>#canvas{margin:0!important}</style>" + extra + code("audit.js") + code("scene.js"))
    probe = job.trap(probe)
    exe = None if a.check_page else find_browser()
    if not exe:
        check = job.folder(src) / "check.html"
        if not only:
            final.write_text(page, encoding="utf-8")
        check.write_text(probe, encoding="utf-8")
        if not only:
            job.record(src, mark, None, [final], notes_of(src))
        for x in faults:
            say("ERROR", x)
        say(f"Wrote {check}" + ("" if only else f"\nWrote {final}"))
        say("NOT CHECKED YET: nothing has been measured or seen." if a.check_page else
            "NOT CHECKED YET: no Chrome, Edge or Chromium found, so there is no PNG and nothing was measured.")
        say(f"With any browser tool: open the check page at {w}x{h} px, wait a second, read window.igReport (errors, notes, map) and take the screenshot. "
            f"For step N: DG.go(N)." + ("" if a.check_page else "\nOr: " + setup.missing()))
        return 1 if faults else 0 if a.check_page else 2

    work = job.scratch(src)
    made, overview = [], None
    try:
        tmp = work / "page.html"
        tmp.write_text(probe, encoding="utf-8")
        out, found = work / "out.txt", re.compile(rb"IGREPORT([A-Za-z0-9+/=]+)IGEND")
        run_browser(exe, work, [f"--window-size={w},{h + 200}", "--dump-dom"], tmp, lambda: found.search(out.read_bytes()))
        rep = json.loads(base64.b64decode(found.search(out.read_bytes())[1]))
        faults += job.script_faults(rep, probe)
        faults += [x for x in rep["errors"] if not (x.startswith("data-icon") and x.endswith("is unknown"))]  # already named above
        notes += rep["notes"]
        if a.cmd == "scene":
            guard(scene, ours(scene))
            scene.write_text(f"{MARK}\n{rep['scene']}\n", encoding="utf-8")
            made.append(scene)
        elif not only:
            final.write_text(page, encoding="utf-8")
            made.append(final)
            tmp.write_text(before_end(page, "<style>#canvas{margin:0!important}</style>"), encoding="utf-8")
            steps = rep.get("steps") or 0
            old = [p for p in src.parent.glob(src.stem + ".step-*.png") if re.fullmatch(re.escape(src.stem) + r"\.step-\d\d\.png", p.name)]
            if old and not mine:
                raise Stop(f"{old[0].name} already exists and this tool did not make it. Rename your page, or move that file.")
            for n in [0, *range(1, steps + 1)]:
                shot = work / f"shot{n}.png"
                run_browser(exe, work, [f"--window-size={max(w, 500)},{h + 200}", f"--force-device-scale-factor={a.scale}", f"--screenshot={shot}"], tmp,
                            lambda: shot.exists() and shot.read_bytes()[-8:-4] == b"IEND", mark="#still" + (f"&step={n}" if n else ""))
                dest = step_png(n) if n else png
                dest.write_bytes(crop_png(shot.read_bytes(), round(w * a.scale), round(h * a.scale)))
                made.append(dest)
            if steps:                                   # all steps in one picture, to look at them for the price of one
                wide = 2 if w > h * 1.2 else 4
                tw = (1540 - 8 * (wide - 1)) // wide
                th = round(tw * h / w)
                rows = -(-steps // wide)
                board = work / "steps.html"
                board.write_text("<style>*{margin:0}body{background:#888}img{position:absolute;width:%dpx;height:%dpx}</style>" % (tw, th) + "".join(
                    f'<img src="{step_png(n).resolve().as_uri()}" style="left:{(n - 1) % wide * (tw + 8)}px;top:{(n - 1) // wide * (th + 8)}px">' for n in range(1, steps + 1)), encoding="utf-8")
                shot = work / "steps.png"
                run_browser(exe, work, [f"--window-size=1540,{rows * (th + 8) + 200}", f"--screenshot={shot}"], board,
                            lambda: shot.exists() and shot.read_bytes()[-8:-4] == b"IEND")
                overview = job.folder(src) / "steps.png"
                overview.write_bytes(crop_png(shot.read_bytes(), 1540, rows * (th + 8) - 8))
            if a.pdf:
                doc = work / "doc.pdf"
                run_browser(exe, work, ["--no-pdf-header-footer", f"--print-to-pdf={doc}"], tmp,
                            lambda: doc.exists() and b"%%EOF" in doc.read_bytes()[-64:], mark="#still")
                pdf.write_bytes(doc.read_bytes())
                made.append(pdf)
            for p in old:
                if p not in made:
                    p.unlink()  # a step picture from an earlier run of this page that has no step any more
    finally:
        job.drop(work)

    say(f"{src.name}  {w}x{h}  {rep.get('words', 0)} words" + (f"  {rep['steps']} steps" if rep.get("steps") else ""))
    if rep.get("facts"):
        say(f"Facts: {rep['facts']}. Lines crossing: {rep.get('crossings', 0)}.")
    if faults:
        say(f"\nERRORS {len(faults)}: a reader would notice these, or learn something wrong. Fix them.")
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
    say("\n" + "\n".join("Wrote " + str(p) for p in made))
    if png in made:
        say(f"\nNow look at the PNG{f' and at all steps together in {overview}' if overview else ''}. The report cannot see a dull picture, a crude drawing or a weak idea.")
    if png in made:
        job.record(src, mark, len(faults), made, notes_of(src))
        job.after(src, "dg.py", faults, made, say)
    return 1 if faults else 0


def cmd_icons(a):
    icons = load_icons()
    hits = find_icons(a.words, icons)
    if not hits:
        raise Stop(f"nothing for {' '.join(a.words)}. Try a plainer word for the object (car, leaf, coin), or draw it (references/diagram_drawing.md).")
    say(", ".join(hits))
    say('Use: <i data-icon="NAME"></i>, with data-look="fill" or "duotone" if you like.')
    return 0


def cmd_things(a):
    for name, t in load_things().items():
        if not a.words or any(w.lower() in f"{name} {t['about']}".lower() for w in a.words):
            say(f"{name} ({t['size']}): {t['about']}." + (f" Parts: {', '.join('.' + p for p in t['parts'].split())}." if t["parts"] else ""))
    say('\nUse inside an svg: <g data-thing="NAME" transform="translate(X Y) scale(S)" style="--t1:#c30">your own shapes or text on top</g>')
    say("X,Y is the middle of the ground line unless it says centred. Anything not listed: draw it, see references/diagram_drawing.md.")
    return 0


def cmd_fonts(_):
    for fam, info in load_fonts().items():
        f = info["faces"][0]
        say(f"{fam:20} weight {f['weight']:8} {'width ' + f['stretch'].replace(' ', '-') if f.get('stretch') else '':18} {info['note']}")
    say("\nUse the name in font-family; make puts the font in the file. Widths: font-stretch: 75%.\nA font from the computer also works, but only the PNG then looks the same everywhere.")
    return 0


def cmd_doctor(_):
    exe = find_browser()
    say(f"Python {platform.python_version()}: {'fine' if sys.version_info >= (3, 9) else 'too old, 3.9 or newer is needed'}")
    say(f"Browser: {exe}" if exe else "Browser: " + setup.missing())
    say(f"Icons: {len(load_icons())}. Fonts: {len(load_fonts())}.")
    return 0 if exe else 2


def notes_of(src):
    """The notes that belong to a page and stay with it."""
    return [src.with_suffix(".facts")]


def cmd_next(a):
    return job.cmd_next(a.place, "dg.py", notes_of, say)


def cmd_clean(a):
    return job.cmd_clean(a.files, "dg.py", notes_of, say, a.drop, a.as_is, a.everything)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="dg.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    sizes = f"{', '.join(SIZES)}, or WIDTHxHEIGHT"
    s = sub.add_parser("new", help="blank canvas and an empty facts list")
    s.add_argument("--brand", help="folder with brand.css; without this, brand/ is found by itself; none switches it off")
    s.add_argument("file")
    s.add_argument("--size", default="landscape", help=sizes)
    s = sub.add_parser("suggest", help="places with few crossing lines")
    s.add_argument("file")
    s.add_argument("--size", default="landscape", help=sizes)
    s.add_argument("--check-page", action="store_true", help="write a page for another browser tool instead of running it here")
    for name, what in (("check", "report only"), ("make", "check and export"), ("scene", "export for a page of the slides flow")):
        s = sub.add_parser(name, help=what)
        s.add_argument("file")
        s.add_argument("--scale", type=float, default=2, help="PNG pixels per CSS pixel, default 2")
        s.add_argument("--pdf", action="store_true", help="also write a PDF, for print")
        s.add_argument("--map", action="store_true", help="print the layout as text, for models that cannot see images")
        s.add_argument("--check-page", action="store_true", help="write _work/NAME/check.html for another browser tool; do not start Chrome")
    s = sub.add_parser("things", help="ready objects to place and recolour")
    s.add_argument("words", nargs="*")
    s = sub.add_parser("icons", help="find icon names")
    s.add_argument("words", nargs="+")
    sub.add_parser("fonts", help="list bundled fonts")
    sub.add_parser("doctor", help="check this computer")
    job.arguments(sub)
    a = p.parse_args()
    try:
        return {"new": cmd_new, "suggest": cmd_suggest, "make": cmd_make, "check": cmd_make, "scene": cmd_make, "things": cmd_things,
                "icons": cmd_icons, "fonts": cmd_fonts, "doctor": cmd_doctor, "next": cmd_next, "clean": cmd_clean}[a.cmd](a)
    except (Stop, brand.NoBrand) as e:
        say(f"STOPPED: {e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
