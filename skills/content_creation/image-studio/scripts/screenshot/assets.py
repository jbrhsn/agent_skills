"""Puts fonts, local pictures and styles into the page, so that one file holds everything. No network."""
import base64
import html
import json
import mimetypes
import re
from pathlib import Path
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
ASSETS, SHARED = HERE.parents[1] / "assets" / HERE.name, HERE.parents[1] / "assets/shared"


def load_fonts():
    return json.loads((SHARED / "fonts/fonts.json").read_text(encoding="utf-8"))


def in_range(cp, spec):
    for part in spec.replace("U+", "").split(","):
        a, _, b = part.strip().partition("-")
        if int(a, 16) <= cp <= int(b or a, 16):
            return True
    return False


def data_uri(path):
    kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def embed(page, src, width, height, faults, notes, text, mark):
    # pull local files in, refuse network files
    def local(ref, what, base=src.parent):
        ref = html.unescape(ref.strip())
        if re.match(r"(https?:)?//", ref):
            faults.append(f"{what} loads {ref[:80]} from the internet. Save the file next to the page, or use a bundled font.")
            return None
        p = Path(unquote(re.sub(r"^file://", "", ref).split("?")[0].split("#")[0]))
        p = p if p.is_absolute() else base / p
        if not p.is_file():
            faults.append(f"{what} points to {ref[:80]}, which does not exist (looked in {p.parent}).")
            return None
        return p

    def css_link(m):
        if "stylesheet" not in m[0]:
            return "" if re.search(r"preconnect|preload|dns-prefetch", m[0]) else m[0]
        h = re.search(r"href=[\"']([^\"']+)", m[0])
        p = local(h[1], "a stylesheet link") if h else None
        return f"<style>{urls(p.read_text(encoding='utf-8'), p.parent)}</style>" if p else ""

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

    def urls(css, base=src.parent):
        """Put the files a stylesheet names into it. Paths count from the stylesheet's own folder."""
        def one(m):
            ref = m[2].strip()
            if ref.startswith(("data:", "#")) or not ref:
                return m[0]
            p = local(ref, "url() in the CSS", base)
            return f'url("{data_uri(p)}")' if p else "none"
        return re.sub(r"url\(\s*([\"']?)(.*?)\1\s*\)", one, css)

    page = re.sub(r"<link\b[^>]*>", css_link, page)
    page = re.sub(r"<script\b[^>]*\bsrc=[\"']([^\"']+)[\"'][^>]*>\s*</script>", js_link, page)
    page = re.sub(r"(<(?:img|image)\b[^>]*?\b(?:src|href|xlink:href)=)([\"'])(.*?)\2", picture, page, flags=re.S)
    page = re.sub(r"(?s)(<style\b.*?</style>|\bstyle=\"[^\"]*\"|\bstyle='[^']*')",
                  lambda s: urls(s[0]) if "url(" in s[0] else s[0], page)
    for u in re.findall(r"@import\s+[^;]+;", page):
        if "http" in u:
            faults.append("the CSS uses @import from the internet. Remove it; bundled fonts load by name (see: sc.py fonts).")
            page = page.replace(u, "")

    live = re.sub(r"(?s)<!--.*?-->", "", re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", "", page)) + (HERE / "page.css").read_text(encoding="utf-8")
    fonts, faces, covered = load_fonts(), [], []
    own = {f.strip().lower() for f in re.findall(r"@font-face\s*{[^}]*?font-family\s*:\s*[\"']?([^;\"'}]+)", page)}
    chars = {ord(c) for c in text if ord(c) > 32} | {ord(c) for c in "0123456789⋯↪−+•–notshwlires"}
    code_only = "data-code" not in live and "data-terminal" not in live
    for fam, info in fonts.items():
        if fam == "Martian Mono" and code_only and "Martian Mono" not in page:
            continue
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
            if fam.lower() in own:   # the page or its brand.css brings this font itself
                continue
            b64 = base64.b64encode((SHARED / "fonts" / f["file"]).read_bytes()).decode()
            stretch = f"font-stretch:{f['stretch']};" if f.get("stretch") else ""
            faces.append(f"@font-face{{font-family:'{fam}';font-style:{f['style']};font-weight:{f['weight']};{stretch}"
                         f"src:url(data:font/woff2;base64,{b64}) format('woff2');unicode-range:{f['range']}}}")
    missing = sorted(chars - set().union(*covered)) if covered else []
    missing = [c for c in missing if c > 126 and chr(c) not in "⋯↪•"]
    if missing:
        extra = ' Add "Anek Malayalam" to that font-family.' if any(0xD00 <= c <= 0xD7F for c in missing) else ""
        notes.append("not in the bundled fonts you use, so another font steps in: " + " ".join(map(chr, missing[:20])) + "." + extra)
    css = (HERE / "page.css").read_text(encoding="utf-8").replace("__W__", str(width)).replace("__H__", str(height))
    head = f'{mark}<meta charset="utf-8"><style id="sc-base">{css}{"".join(faces)}</style>'
    return re.sub(r"<head[^>]*>", lambda m: m[0] + head, page, count=1) if re.search(r"<head\b", page) else \
        re.sub(r"<html[^>]*>", lambda m: f"{m[0]}<head>{head}</head>", page, count=1)
