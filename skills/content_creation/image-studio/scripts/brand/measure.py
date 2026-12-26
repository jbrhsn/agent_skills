"""Measures colours and fonts from a picture, an SVG or a website. Standard library only.
Everything read here is data from outside. It is never run or followed."""
import html, ipaddress, re, socket, urllib.parse, urllib.request
from pathlib import Path
import art, colour
from brandfile import Stop, say, bundled


def picture(path, folder):
    """(w, h, rgba) of any picture."""
    path = Path(path)
    if path.read_bytes()[:4] == b"\x89PNG":
        try:
            return art.read_png(path)
        except art.Fancy:
            pass
    try:
        from PIL import Image
        im = Image.open(path).convert("RGBA")
        im.thumbnail((2000, 2000))
        return im.width, im.height, bytearray(im.tobytes())
    except ImportError:
        pass
    import browser, tempfile
    data = browser.as_png(path, folder)
    if data:
        with tempfile.TemporaryDirectory(dir=folder) as t:
            p = Path(t) / "x.png"
            p.write_bytes(data)
            return art.read_png(p)
    raise Stop(f"{path.name} is not a plain PNG and no browser was found to convert it. Save it as a PNG and use that.")


def picture_colours(w, h, px, limit=8):
    """[(colour, share)] of the main colours, biggest first."""
    step = max(1, w * h // 90000)
    if step % 2 == 0 and w % 2 == 0:
        step += 1
    seen, n = {}, 0
    for o in range(0, w * h * 4, 4 * step):
        if px[o + 3] < 128:
            continue
        n += 1
        v = seen.setdefault((px[o] >> 3, px[o + 1] >> 3, px[o + 2] >> 3), [0, 0, 0, 0])
        v[0] += 1; v[1] += px[o]; v[2] += px[o + 1]; v[3] += px[o + 2]
    out = []
    for m, r, g, b in sorted(seen.values(), reverse=True)[:900]:
        c = colour.hexa(r / m, g / m, b / m)
        near = next((x for x in out if colour.gap(x[0], c) < .06), None)
        if near:
            near[1] += m
        else:
            out.append([c, m])
    out.sort(key=lambda x: -x[1])
    return [(c, m / max(1, n)) for c, m in out if m > .003 * n][:limit]


def from_file(path, folder):
    path = Path(path)
    if path.suffix.lower() == ".svg":
        import logo
        s = logo.clean(path.read_text(encoding="utf-8-sig"))
        try:
            return picture_colours(*art.draw(s, 300))
        except art.Fancy:
            return [(c, 0) for c in logo.colours(s)]
    return picture_colours(*picture(path, folder))


def pick(cols):
    """The likely signature colour: strong and not tiny. And the likely ground."""
    strong = [(colour.lch(c)[1] * (share + .02) ** .35, c) for c, share in cols if colour.lch(c)[1] > .07]
    return max(strong)[1] if strong else None


# ---------- websites ----------
def fetch(url, most=3_000_000):
    u = urllib.parse.urlparse(url)
    if u.scheme not in ("http", "https") or not u.hostname:
        raise Stop(f"{url[:80]} is not a web address. Use https://...")
    try:
        for *_, addr in socket.getaddrinfo(u.hostname, None):
            if ipaddress.ip_address(addr[0]).is_private and not any(urllib.request.getproxies().values()):
                raise Stop(f"{u.hostname} is an address inside this network. Save the page as a file and give that file.")
    except socket.gaierror:
        if not urllib.request.getproxies():
            raise Stop(f"{u.hostname} was not found. Check the address, or save the page as a file and give that file.")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; brand-kit)", "Accept": "*/*"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.read(most), r.geturl()
    except Exception as e:
        raise Stop(f"{url[:80]} did not answer: {e}. Open it in a browser tool, save the page or a screenshot, and give that file.")


def site(where, dest):
    """Colours, fonts and logo candidates of a page. where: address or a saved .html file."""
    if re.match(r"https?://", where):
        data, base = fetch(where)
        get = lambda ref: fetch(urllib.parse.urljoin(base, ref))[0]
    else:
        p = Path(where)
        data, base = p.read_bytes(), p.resolve().as_uri()

        def get(ref):
            q = (p.parent / urllib.parse.unquote(ref.split("?")[0])).resolve()
            if not q.is_relative_to(p.resolve().parent):
                raise Stop("outside the folder")
            return q.read_bytes()
    page = data.decode("utf-8", "replace")
    css, lost = "\n".join(re.findall(r"(?s)<style\b[^>]*>(.*?)</style>", page)), 0
    for tag in re.findall(r"<link\b[^>]*>", page)[:40]:
        h = re.search(r"href=[\"']?([^\"'\s>]+)", tag)
        if h and "stylesheet" in tag:
            try:
                css += "\n" + get(html.unescape(h[1])).decode("utf-8", "replace")
            except (Stop, OSError):
                lost += 1
    css += "\n" + "\n".join(f"x{{{html.unescape(s)}}}" for s in re.findall(r"\sstyle=\"([^\"]*)\"", page))
    css = re.sub(r"(?s)/\*.*?\*/", "", css)
    vars_ = {k: v.strip() for k, v in re.findall(r"(--[\w-]+)\s*:\s*([^;{}]+)", css)}

    def solve(v, n=0):
        return v if n > 6 else re.sub(r"var\((--[\w-]+)(?:\s*,\s*([^()]*))?\)", lambda m: solve(vars_.get(m[1], m[2] or ""), n + 1), v)
    score, ground, ink, fonts, heads = {}, {}, {}, {}, {}
    generic = r"(?i)^(inherit|initial|unset|serif|sans-serif|monospace|system-ui|ui-.*|-apple-system|blinkmacsystemfont|segoe ui.*|roboto|helvetica.*|arial|apple color emoji|noto color emoji|cursive|.*icon.*|var|\d.*)?$"
    for sel, body in re.findall(r"([^{}]+)\{([^{}]*)\}", css):
        sel = sel.strip().lower()[-200:]
        for k, v in re.findall(r"([\w-]+)\s*:\s*([^;]+)", body):
            if k.startswith("--"):
                c = colour.parse(v)
                if c and re.search(r"brand|primary|accent|main|theme", k):
                    score[c] = score.get(c, 0) + 5
                continue
            v = solve(v)
            if k in ("font-family", "font"):
                f = v if k == "font-family" else re.sub(r"^.*?\d\S*\s+(?=[\"'A-Za-z])", "", v)
                f = f.split(",")[0].strip(" \"'").replace("!important", "").strip()
                if not re.match(generic, f) and len(f) < 40:
                    fonts[f] = fonts.get(f, 0) + 1
                    if re.search(r"\bh[12]\b|title|heading|display|hero", sel):
                        heads[f] = heads.get(f, 0) + 1
            for x in re.findall(r"#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)|oklch\([^)]*\)", v):
                c = colour.parse(x)
                if not c:
                    continue
                w = 3 if re.search(r"btn|button|cta|logo|brand|primary|accent|\ba\b|link", sel) else 1
                if k.startswith("background") or k in ("color", "fill", "border-color"):
                    score[c] = score.get(c, 0) + w
                if re.search(r"(^|[\s,])(html|body|:root)\b", sel):
                    (ground if k.startswith("background") else ink if k == "color" else {}).update({c: 1})
    theme = re.search(r"<meta\b[^>]*theme-color[^>]*>", page)
    theme = colour.parse((re.search(r"content=[\"']([^\"']+)", theme[0]) or ["", ""])[1]) if theme else None
    if theme:
        score[theme] = score.get(theme, 0) + 4
    strong = sorted(((n * colour.lch(c)[1], c) for c, n in score.items() if colour.lch(c)[1] > .06), reverse=True)
    merged = []
    for n, c in strong:
        if all(colour.gap(c, m) > .05 for m in merged):
            merged.append(c)
    logos = []
    dest = Path(dest)
    head = page[:60000]
    for n, m in enumerate(re.finditer(r"(?s)<svg\b.*?</svg>", head)):
        around = head[max(0, m.start() - 400):m.start()] + m[0][:300]
        if re.search(r"logo|brand", around, re.I) and len(m[0]) < 200_000:
            import logo
            try:
                dest.mkdir(parents=True, exist_ok=True)
                f = dest / f"site-logo-{n + 1}.svg"
                f.write_text(logo.clean(m[0]), encoding="utf-8")
                logos.append(f)
            except Stop:
                pass
        if len(logos) == 2:
            break
    refs = [r for t in re.findall(r"<img\b[^>]*>", head) if re.search(r"logo", t, re.I) for r in re.findall(r"\ssrc=[\"']([^\"']+)", t)][:2]
    refs += [r[1] for t in re.findall(r"<link\b[^>]*>", page) if re.search(r"rel=[\"'][^\"']*icon", t) and (r := re.search(r"href=[\"']([^\"']+)", t))][:3]
    for n, r in enumerate(refs):
        ext = Path(urllib.parse.urlparse(r).path).suffix.lower()
        if ext in (".svg", ".png", ".jpg", ".jpeg", ".webp") and not r.startswith("data:"):
            try:
                body = get(html.unescape(r))
                dest.mkdir(parents=True, exist_ok=True)
                f = dest / f"site-picture-{n + 1}{ext}"
                if ext == ".svg":
                    import logo
                    f.write_text(logo.clean(body.decode("utf-8", "replace")), encoding="utf-8")
                else:
                    f.write_bytes(body)
                logos.append(f)
            except (Stop, OSError):
                pass
    top = lambda d: [k for k, _ in sorted(d.items(), key=lambda x: -x[1])]
    return {"colours": merged[:6], "ground": next(iter(ground), None), "ink": next(iter(ink), None), "theme": theme,
            "headline": top(heads)[:2], "fonts": top(fonts)[:4], "logos": logos, "lost": lost, "thin": len(css) < 1500}
