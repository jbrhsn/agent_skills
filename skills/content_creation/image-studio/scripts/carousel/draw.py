"""Slides as pictures: writes them all into one HTML page, which headless Chrome measures and photographs. Also reads finished pictures."""
import hashlib
import html
import json
import re
import subprocess
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

import parts
from setup import chrome_path, die, tools_dir

HERE = Path(__file__).resolve().parent
NUMBERS, COLOURS, WORDS = {"size", "weight", "radius", "max", "bend"}, {"fill", "stroke", "accent"}, {"font", "align", "dir", "face"}
FONTS = {"whiteboard": ("Patrick Hand", "Patrick Hand"), "paper": ("Montserrat", "Nunito"), "editorial": ("Playfair Display", "Inter")}      # headline and body, if the settings name none
SMALL = 2.7                                                    # % of the height: 36 of 1350 px
FILTERS = {
    # Slightly uneven lines, as from a marker.
    "whiteboard": '<filter id="rough" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency=".018" numOctaves="2" seed="4"/>'
                  '<feDisplacementMap in="SourceGraphic" scale="7" xChannelSelector="R" yChannelSelector="G"/></filter>',
    # A cut-out: uneven edge, a white border round pictures, a soft shadow.
    "paper": '<filter id="cut" x="-10%" y="-10%" width="120%" height="125%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="7" result="n"/>'
             '<feMorphology in="SourceAlpha" operator="dilate" radius="6"/><feDisplacementMap in2="n" scale="6" xChannelSelector="R" yChannelSelector="G" result="e"/>'
             '<feFlood flood-color="#FFFFFF"/><feComposite in2="e" operator="in" result="p"/><feMerge result="all"><feMergeNode in="p"/><feMergeNode in="SourceGraphic"/></feMerge>'
             '<feDropShadow in="all" dx="2" dy="5" stdDeviation="5" flood-color="#000" flood-opacity=".28"/></filter>'
             '<filter id="sheet" x="-5%" y="-5%" width="110%" height="115%"><feTurbulence type="fractalNoise" baseFrequency=".03" numOctaves="2" seed="3" result="n"/>'
             '<feDisplacementMap in="SourceGraphic" in2="n" scale="6" xChannelSelector="R" yChannelSelector="G"/><feDropShadow dx="2" dy="5" stdDeviation="5" flood-color="#000" flood-opacity=".28"/></filter>',
}


# ---------- reading a layer ----------

def understand(row, palette):
    """[name, kind, content, box, style] as a dict, and what is wrong with it."""
    name, kind, content, box, text = row
    bad, style = [], {}
    for part in filter(None, (x.strip() for x in text.split(";"))):
        k, _, v = (x.strip() for x in part.partition("="))
        if k in COLOURS and v != "none" and v not in palette:
            bad.append(f"colour `{v}` is not in the settings ({', '.join(palette)})")
        elif k in NUMBERS and not re.fullmatch(r"-?\d+(\.\d+)?", v):
            bad.append(f"style {k} needs a number, not `{v}`")
        elif k not in NUMBERS | COLOURS | WORDS:
            bad.append(f"unknown style `{part}`; use {', '.join(sorted(NUMBERS | COLOURS | WORDS))}")
        else:
            style[k] = float(v) if k in NUMBERS else v
    place = [float(v) for v in re.findall(r"-?\d+(?:\.\d+)?", box)]
    if len(place) != 4 or min(place[2:]) <= 0:
        bad.append(f"the box `{box}` needs four numbers, x y width height in % of the slide")
    style.setdefault("size", 5 if kind == "text" else 3.2)
    style.setdefault("fill", {"figure": "paper", "arrow": "none"}.get(kind, "ink"))
    if kind in parts.KINDS and (wrong := parts.check(kind, content, style, palette)):
        bad.append(wrong)
    if kind in ("text", "bars", "trend", "chat") and style["size"] < SMALL:
        bad.append(f"CHECK size {style['size']:g} is too small to read on a phone; {SMALL:g} is the smallest")
    return {"name": name, "kind": kind, "content": content.strip('"“”') if kind == "text" else content, "box": place, "style": style}, bad


# ---------- the page ----------

def font_css(fonts, pictures, slanted):
    """@font-face rules that point to the installed files, or to font_name.woff2 beside the pictures."""
    css, folder = [], tools_dir() / "fontsource"
    for name in dict.fromkeys(fonts):
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        own, pack = sorted(pictures.glob(f"font_{slug.replace('-', '_')}*")), folder / slug
        for f in own:
            weight = re.search(r"_(\d{3})\.", f.name)
            css.append(f"@font-face{{font-family:'{name}';src:url({f.as_uri()});font-weight:{weight[1] if weight else '100 1000'}}}")
        if own:
            continue
        if not pack.is_dir():
            die(f"font `{name}` is not there. Use one of: {', '.join(sorted(p.name for p in folder.glob('*') if p.is_dir())) or 'none, run setup.py'}; or save the font file as "
                f"font_{slug.replace('-', '_')}.woff2 (add _400, _700 ... for single weights) in {pictures}")
        rules = "".join((pack / f).read_text(encoding="utf-8") for f in ("index.css", *["wght-italic.css"] * slanted) if (pack / f).is_file())
        for block in re.findall(r"@font-face\s*\{.*?\}", rules, re.S):
            file = pack / "files" / re.search(r"url\(\./files/([^)]+\.woff2)\)", block)[1]
            block = re.sub(r"font-family:[^;]+;", f"font-family:'{name}';", block)
            css.append(re.sub(r"src:[^;]+;", f"src:url({file.as_uri()}) format('woff2');", block))
    return "\n".join(css)


def inline_svg(path, prefix):
    """SVG put straight into the page, so that it is drawn as sharp as the words; None if its rules would leak into the page."""
    s = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>|<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S).strip()
    if "<style" in s or "<script" in s or "viewBox" not in s[:s.find(">")]:
        return None
    for name in set(re.findall(r'\bid="([^"]+)"', s)):
        s = s.replace(f'id="{name}"', f'id="{prefix}{name}"').replace(f"url(#{name})", f"url(#{prefix}{name})").replace(f'href="#{name}"', f'href="#{prefix}{name}"')
    head, rest = s.split(">", 1)
    return re.sub(r'\s(width|height)="[^"]*"', "", head) + ' width="100%" height="100%">' + rest


def layer_html(l, n, size, palette, look, pictures):
    (W, H), st, kind = size, l["style"], l["kind"]
    x, y, w, h = (v * s / 100 for v, s in zip(l["box"], (W, H) * 2))
    colour = lambda c: palette.get(c, "transparent")
    css, inner = [], ""
    border = f"border:{0.004 * min(size):.2f}px solid {colour(st['stroke'])}" if st.get("stroke", "none") != "none" else ""
    if kind == "text":
        css = [f"font-size:{st['size'] * H / 100:.2f}px", f"color:{colour(st['fill'])}", f"font-weight:{st.get('weight', 600):g}", f"font-family:var(--font-{st.get('font', 'body')})",
               f"justify-items:{ {'left': 'flex-start', 'right': 'flex-end'}.get(st.get('align'), 'center')}", f"text-align:{st.get('align', 'center')}", border]
        if st.get("accent"):
            css.append(f"--accent:{colour(st['accent'])}")
        words = "<br>".join(re.sub(r"\*(.+?)\*", r"<em>\1</em>", html.escape(line)) for line in l["content"].split("<br>"))
        inner = f"<span>{words}</span>"
    elif kind in ("rect", "circle", "line"):
        css = [f"background-color:{colour(st['fill'])}", "border-radius:" + ("50%" if kind == "circle" else f"{st.get('radius', 0) * H / 100:.2f}px"), border]
    elif kind == "image":
        path = pictures / l["content"]
        inner = (inline_svg(path, f"s{n}-{l['name']}-") if path.suffix == ".svg" else None) or f'<img src="{path.as_uri()}" alt="">'
        if look == "paper":                                    # laid down by hand; the same every time
            chance = hashlib.sha1((json.dumps(l["name"]) + json.dumps(l["content"])).encode()).hexdigest()
            css = [f"transform:rotate({int(chance[:4], 16) / 65535 * 3 - 1.5:.2f}deg)"]
    else:
        inner = parts.draw(kind, l["content"], st, w, h, size, palette, look)
    return (f'<div class="layer" data-name="{html.escape(l["name"])}" style="left:{x:.2f}px;top:{y:.2f}px;width:{w:.2f}px;height:{h:.2f}px">'
            f'<div class="{kind}" style="{";".join(c for c in css if c)}">{inner}</div></div>')


def chrome(page, where, size, *more):
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        r = subprocess.run([str(chrome_path(tools_dir()) or die("headless Chrome is missing; run setup.py")), f"--user-data-dir={profile}", f"--window-size={size[0]},{size[1]}",
                            "--allow-file-access-from-files", "--host-resolver-rules=MAP * ~NOTFOUND", "--hide-scrollbars", "--force-color-profile=srgb", "--force-device-scale-factor=1",
                            "--font-render-hinting=none", "--no-first-run", "--virtual-time-budget=10000", *more, f"{page.as_uri()}#{where}"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    if r.returncode:
        die("Chrome could not draw the page: " + r.stderr[-600:])
    return r.stdout


def draw(slides, size, settings, pictures, work):
    """One picture of each slide. slides: [(name, rows)]. Returns (the layers of each slide, its FIX and CHECK lines, the pictures)."""
    palette = {k[6:]: v for k, v in settings.items() if k.startswith("color-")}
    look, found, layers = settings.get("look", "line"), [], []
    if look != "line" and look not in FONTS:
        die(f"FIX    unknown look `{look}`; use {', '.join(FONTS)} or line")
    for name, rows in slides:
        layers.append([])
        for row in rows:
            layer, bad = understand(row, palette)
            layers[-1].append(layer)
            found += [f"CHECK {name}, `{row[0]}`: {b[6:]}" if b.startswith("CHECK ") else f"FIX   {name}, `{row[0]}`: {b}" for b in bad]
            if layer["kind"] == "image" and layer["content"].endswith(".svg") and re.search(r"""(href=["']|url\(["']?)https?:""", (pictures / layer["content"]).read_text(encoding="utf-8")):
                found.append(f"FIX   {name}, `{row[0]}`: {layer['content']} wants something from the internet; put it into the file")
    if any(f.startswith("FIX") for f in found):
        die("\n".join(found))
    fonts = [settings.get(k) or d for k, d in zip(("font-display", "font-body"), FONTS.get(look, ("Inter", settings.get("font-display") or "Inter")))]
    faces = font_css(fonts, pictures, any("*" in l["content"] for s in layers for l in s if l["kind"] == "text"))
    sections = "\n".join(f'<section class="slide" id="s{n}" style="background:{palette["ground"]}">\n' + "\n".join(layer_html(l, n, size, palette, look, pictures) for l in s) + "\n</section>"
                         for n, s in enumerate(layers, 1))
    defs = f'<svg width="0" height="0" style="position:absolute"><defs>{FILTERS[look]}</defs></svg>' if look in FILTERS else ""
    work.mkdir(parents=True, exist_ok=True)
    page = work / "page.html"
    page.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Slides</title><style>
{faces}
:root{{--font-display:'{fonts[0]}',sans-serif;--font-body:'{fonts[1]}',sans-serif}}
{(HERE / 'slide.css').read_text(encoding='utf-8')}</style></head><body class="look-{look}">
{defs}{sections}
<script id="found" type="application/json"></script>
<script>{(HERE / 'measure.js').read_text(encoding='utf-8')}</script>
</body></html>
""", encoding="utf-8")
    files = [work / f"slide_{n:02d}.png" for n in range(1, len(slides) + 1)]
    for f in files:
        f.unlink(missing_ok=True)
    with ThreadPoolExecutor(4) as pool:
        said = pool.submit(chrome, page, "measure", size, "--dump-dom")
        list(pool.map(lambda x: chrome(page, x[0], size, f"--screenshot={x[1]}"), enumerate(files, 1)))
    measured = re.search(r'<script id="found"[^>]*>(\[.*?\])</script>', said.result(), re.S)
    if not measured or not all(f.is_file() for f in files):
        die("Chrome did not finish the page; run it again")
    found += [f"{x['level']:5} {slides[x['slide'] - 1][0]}, `{x['layer']}`: {x['text']}" for x in json.loads(measured[1])]
    return layers, found, [Image.open(f).convert("RGB") for f in files]


# ---------- reading finished pictures ----------

def light(c):
    c = np.asarray(c, float) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return c @ np.array([0.2126, 0.7152, 0.0722])


def rgb(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def stands_out(colour, ground):
    """How strongly a colour stands out from the pixels behind it, as a ratio; the weakest places count."""
    a, b = light(colour), light(ground)
    return np.percentile((np.maximum(a, b) + 0.05) / (np.minimum(a, b) + 0.05), 15)


def words_at(im, box, colour):
    """Where the letters really stand in their box, and the ground around them, from the finished picture."""
    x, y, w, h = (round(v * s / 100) for v, s in zip(box, (im.width, im.height) * 2))
    part = np.asarray(im.crop((x, y, x + w, y + h)), int)
    ink = np.abs(part - np.array(colour)).max(-1) < 40
    if not ink.any():
        return None, None
    ys, xs = np.where(ink)
    near = ndimage.binary_dilation(ink, iterations=max(2, im.height // 150)) & ~ndimage.binary_dilation(ink, iterations=max(1, im.height // 700))
    place = [100 * (x + xs.min()) / im.width, 100 * (y + ys.min()) / im.height, 100 * (xs.max() - xs.min()) / im.width, 100 * (ys.max() - ys.min()) / im.height]
    return place, part[near] if near.any() else None
