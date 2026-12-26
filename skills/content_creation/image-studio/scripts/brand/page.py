"""Writes brand.css, the brand page and the comparison page. Standard library only."""
import base64, html, json, mimetypes, re
from pathlib import Path
import colour
import brandfile as bf

esc = html.escape
START, END = "/* brand-kit start */", "/* brand-kit end */"


def uri(p):
    kind = {".woff2": "font/woff2", ".svg": "image/svg+xml", ".ttf": "font/ttf"}.get(p.suffix.lower()) or mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    return f"data:{kind};base64,{base64.b64encode(p.read_bytes()).decode()}"


def ground_vars(b, g):
    c, v = b.c, lambda k: b.c[f"{g}.{k}"]
    return {"--ground": v("surface"), "--ink": v("on-surface"), "--quiet": v("muted"), "--line": v("line"), "--brand-text": v("brand-text"), "--brand-shape": v("brand-shape")}


def css(b, faces):
    c = b.c
    fixed = {"--brand": c["primary"], "--on-brand": c["on-primary"], "--second": c["secondary"], "--third": c["tertiary"]}
    fixed |= {f"--chart-{i}": x for i, x in enumerate(b.chart, 1)}
    known = {"primary", "on-primary", "secondary", "tertiary"}
    fixed |= {f"--{k}": v for k, v in c.items() if "." not in k and k not in known}
    fixed |= {f"--font-{r}": b.stack(r) for r in ("display", "body", "label")}
    fixed |= {"--display-weight": b.type.get("display", {}).get("weight", "700"), "--display-spacing": b.type.get("display", {}).get("spacing", "0")}
    sig = b.dir / "signature.svg"
    if sig.exists():
        fixed["--signature"] = f'url("{uri(sig)}")'
    rows = lambda d: "".join(f"  {k}: {v};\n" for k, v in d.items())
    return f"""{START}
/* Made from DESIGN.md by brand-kit. Change DESIGN.md, then run: bk.py make
   --brand: the signature colour. --brand-shape and --brand-text: the same colour, shifted only where it would be too faint for lines or small text.
   class="brand-dark" or class="brand-light" on any part of a page switches ground, ink and the rest. */
{chr(10).join(faces)}
:root, .brand-light {{
{rows(ground_vars(b, "light"))}}}
:root {{
  font-synthesis-weight: none;   /* a weight the font lacks is never faked */
{rows(fixed)}}}
.brand-dark {{
{rows(ground_vars(b, "dark"))}}}
.brand-light, .brand-dark {{ background-color: var(--ground); color: var(--ink); }}
.brand-signature {{ display: block; background-color: currentColor; -webkit-mask: var(--signature) center / contain no-repeat; mask: var(--signature) center / contain no-repeat; }}
{END}
"""


def inline(path, brand_dir=None):
    """A page with its local styles, fonts and pictures inside it. Scripts and network files are left out."""
    text = path.read_text(encoding="utf-8")

    def local(ref, base):
        if re.match(r"(?i)(https?:)?//|data:|#", ref):
            return None
        p = (base / ref.split("?")[0].split("#")[0]).resolve()
        return p if p.is_file() else None

    def urls(css_, base):
        def one(m):
            p = local(m[2], base)
            return f'url("{uri(p)}")' if p else m[0]
        return re.sub(r"url\(\s*([\"']?)([^\"')]+)\1\s*\)", one, css_)

    def link(m):
        h = re.search(r"href=[\"']([^\"']+)", m[0])
        p = local(h[1], path.parent) if h and "stylesheet" in m[0] else None
        return f"<style>{urls(p.read_text(encoding='utf-8'), p.parent)}</style>" if p else ""
    text = re.sub(r"(?s)(<style\b[^>]*>)(.*?)(</style>)", lambda m: m[1] + urls(m[2], path.parent) + m[3], text)
    text = re.sub(r"(\sstyle=\")([^\"]*)(\")", lambda m: m[1] + urls(m[2], path.parent).replace('"', "'") + m[3], text)
    text = re.sub(r"<link\b[^>]*>", link, text)
    text = re.sub(r"(<(?:img|image)\b[^>]*?\b(?:src|href)=)([\"'])(.*?)\2", lambda m: f'{m[1]}{m[2]}{uri(p)}{m[2]}' if (p := local(m[3], path.parent)) else m[0], text)
    return re.sub(r"(?s)<script\b.*?</script>", "", text)


def size_of(path):
    m = re.search(r"data-size=[\"'](\d+)\s*x\s*(\d+)", path.read_text(encoding="utf-8")[:3000])
    return (int(m[1]), int(m[2])) if m else (1200, 1200)


def frame(path, width):
    w, h = size_of(path)
    k = width / w
    return f'<div class="shot" style="width:{width}px;height:{round(h * k)}px"><iframe sandbox title="{esc(path.stem)}" scrolling="no" srcdoc="{esc(inline(path))}" style="width:{w}px;height:{h}px;transform:scale({k:.4f})"></iframe></div>'


def pic(b, name, kind, style=""):
    p = b.dir / "logo" / f"{name}-{kind}.svg"
    if not p.exists():
        p = b.dir / "logo" / f"full-{kind}.svg"
    return f'<img alt="{esc(b.name)} logo" src="{uri(p)}" style="{style}">' if p.exists() else f'<span class="word">{esc(b.name)}</span>'


def markdown(text):
    """Headings, lists and paragraphs. Enough for DESIGN.md."""
    text = re.sub(r"(?s)<!--.*?-->", "", text)
    out, bullets = [], False
    flat = lambda s: " ".join(s.split())
    span = lambda s: re.sub(r"`([^`]+)`", r"<code>\1</code>", re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(s)))
    for block in re.split(r"\n\s*\n|\n(?=#)", text.strip()):
        for part in re.split(r"\n(?=\s*[-*] )", block.strip()):
            part = part.strip()
            m = re.match(r"(#+) +(.*)", part)
            if re.match(r"[-*] ", part):
                out.append(("" if bullets else "<ul>") + f"<li>{span(flat(part[2:]))}</li>")
                bullets = True
                continue
            if bullets:
                out.append("</ul>")
                bullets = False
            if m:
                first, _, rest = part.partition("\n")
                out.append(f"<h3>{span(m[2].splitlines()[0])}</h3>" + (f"<p>{span(rest)}</p>" if rest.strip() else ""))
            elif part:
                out.append(f"<p>{span(flat(part))}</p>")
    return "\n".join(out) + ("</ul>" if bullets else "")


def brand_page(b, style):
    c = b.c
    style = re.sub(r"url\(\"(fonts/[^\"]+)\"\)", lambda m: f'url("{uri(b.dir / m[1])}")', style)
    r = lambda a, g: f"{colour.contrast(a, g):.1f}:1"
    on = colour.on

    def swatch(name, hexa_, use, grow):
        return f'<div class="sw" style="background:{hexa_};color:{on(hexa_)};flex:{grow}"><b>{esc(name)}</b><span>{hexa_}</span><small>{esc(use)}</small></div>'
    lights = [("Light ground", c["light.surface"], "light.surface", 5), ("Ink", c["light.on-surface"], f"text, {r(c['light.on-surface'], c['light.surface'])}", 2.4), ("Quiet", c["light.muted"], f"small print, {r(c['light.muted'], c['light.surface'])}", 1.4), ("Line", c["light.line"], "rules and edges", 1)]
    darks = [("Dark ground", c["dark.surface"], "dark.surface", 5), ("Ink", c["dark.on-surface"], f"text, {r(c['dark.on-surface'], c['dark.surface'])}", 2.4), ("Quiet", c["dark.muted"], f"small print, {r(c['dark.muted'], c['dark.surface'])}", 1.4), ("Line", c["dark.line"], "rules and edges", 1)]
    mains = [("Signature", c["primary"], "in every piece", 5), ("Second", c["secondary"], "supporting", 2), *([("Third", c["tertiary"], "supporting", 2)] if c["tertiary"] != c["light.line"] else [])]
    vals = [92, 74, 58, 45, 33, 26, 20, 15]
    bars = lambda f: "".join(f'<i style="height:{vals[i % 8]}%;background:{f(x)}"></i>' for i, x in enumerate(b.chart))
    views = [("Everyone", lambda x: x), ("Red-blind", lambda x: colour.seen(x, "red-blind")), ("Green-blind", lambda x: colour.seen(x, "green-blind")), ("Blue-blind", lambda x: colour.seen(x, "blue-blind"))]
    t = b.type
    line = b.about or b.name
    native = "".join(re.findall(r"[^\x00-\u0590]+", b.name + " " + b.about)) if "native" in t else ""
    native = native if re.search(r"[\u0900-\u109f]", native) else "അറിവ് പങ്കുവെക്കാം" if "native" in t and not bf.lacks(t["native"]["font"], "അ") else ""
    fonts = f'<p class="cap">Headline: {esc(t["display"]["family"])} {t["display"]["weight"]}</p>' if "display" in t else ""
    samples = sorted((b.dir / "samples").glob("*.html")) if (b.dir / "samples").is_dir() else []
    sig = (b.dir / "signature.svg").exists()
    shots = "".join(frame(p, 520) for p in samples)
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>{esc(b.name)}: brand</title><style>{style}
*{{box-sizing:border-box;margin:0}}body{{background:var(--ground);color:var(--ink);font:400 19px/1.55 var(--font-body)}}
h1,h2,h3,.word{{font-family:var(--font-display);font-weight:var(--display-weight);letter-spacing:var(--display-spacing);line-height:1.08;text-wrap:balance}}
.in{{max-width:1480px;margin:auto;padding:0 56px}}.top{{background:var(--brand);color:var(--on-brand);padding:88px 0 72px;position:relative;overflow:hidden}}
.top h1{{font-size:clamp(48px,8.4vw,136px);max-width:14ch;overflow-wrap:anywhere}}.top p{{font-size:26px;max-width:44ch;margin-top:26px}}.top .brand-signature{{position:absolute;right:56px;bottom:56px;width:210px;height:150px}}
section{{padding:76px 0 0}}h2{{font-size:46px;margin-bottom:26px}}.row{{display:flex;gap:0;flex-wrap:wrap}}.sw{{min-width:150px;min-height:148px;padding:18px 20px;display:flex;flex-direction:column;justify-content:flex-end;line-height:1.3}}.sw small{{font-size:15px}}.sw span{{font-size:16px;font-variant-numeric:tabular-nums}}
.logos{{display:grid;grid-template-columns:repeat(3,1fr);gap:0}}.logos div{{height:270px;display:grid;place-items:center;font-size:40px}}.logos img{{max-width:68%;max-height:58%}}
.big{{font-family:var(--font-display);font-weight:var(--display-weight);letter-spacing:var(--display-spacing);font-size:clamp(40px,6vw,96px);line-height:1.04;margin-bottom:22px;max-width:18ch}}.cap{{color:var(--quiet);font-size:16px;margin-bottom:10px}}.two{{display:grid;grid-template-columns:1.5fr 1fr;gap:64px}}
.views{{display:grid;grid-template-columns:repeat(4,1fr);gap:36px}}.bars{{height:170px;display:flex;align-items:flex-end;gap:8px;border-bottom:2px solid var(--line);margin-bottom:8px}}.bars i{{flex:1}}
.text{{columns:2;column-gap:64px}}.text h3{{font-size:24px;margin:22px 0 8px;break-after:avoid}}.text h3:first-child{{margin-top:0}}.text ul{{padding-left:22px}}.text li,.text p{{margin-bottom:8px}}code{{font-size:.9em;background:var(--line);padding:1px 6px}}
.shots{{display:flex;flex-wrap:wrap;gap:32px;align-items:flex-start}}.shot{{overflow:hidden;position:relative}}.shot iframe{{border:0;transform-origin:0 0;position:absolute;left:0;top:0}}footer{{padding:80px 0 48px;color:var(--quiet);font-size:16px}}
@media(max-width:820px){{.in{{padding:0 22px}}.two,.logos{{grid-template-columns:1fr}}.views{{grid-template-columns:1fr 1fr}}.text{{columns:1}}.top .brand-signature{{position:static;margin-top:32px}}}}
</style></head><body>
<header class="top"><div class="in"><h1>{esc(b.name)}</h1><p>{esc(b.about)}</p></div>{'<span class="brand-signature"></span>' if sig else ''}</header>
<div class="in">
<section><h2>Logo</h2><div class="logos"><div style="background:{c['light.surface']};outline:1px solid {c['light.line']}">{pic(b, 'full', 'on-light')}</div><div style="background:{c['dark.surface']};color:{c['dark.on-surface']}">{pic(b, 'full', 'on-dark')}</div><div style="background:{c['primary']}">{f'<img alt="round picture" src="{uri(b.dir / "logo/avatar.png")}" style="width:190px;height:190px;max-height:none;border-radius:50%;outline:3px solid {c["on-primary"]}">' if (b.dir / "logo/avatar.png").exists() else ''}</div></div></section>
<section><h2>Colour</h2><div class="row">{''.join(swatch(*x) for x in mains)}</div><div class="row">{''.join(swatch(*x) for x in lights)}</div><div class="row">{''.join(swatch(*x) for x in darks)}</div></section>
<section class="two"><div>{fonts}<p class="big">{esc(b.name)} 0123456789 ₹&amp;?</p>{f'<p class="big" lang="ml" style="font-family:{esc(b.stack("native"))};font-size:56px;line-height:1.35">{esc(native)}</p>' if native else ''}</div>
<div><p class="cap">Text: {esc(t.get('body', {}).get('family', ''))}</p><p style="font-size:24px">{esc(line)}</p><p style="margin-top:18px">Size, weight and place are free. The headline font is what stays, so a viewer recognises the voice before reading the name.</p></div></section>
<section><h2>Charts</h2><div class="views">{''.join(f'<div><div class="bars">{bars(f)}</div><p class="cap">{n}</p></div>' for n, f in views)}</div></section>
{f'<section><h2>In use</h2><div class="shots">{shots}</div></section>' if shots else ''}
<section><h2>Why and how</h2><div class="text">{markdown(b.prose)}</div></section>
<footer>Made from DESIGN.md. Change that file, then run make again.</footer></div></body></html>"""


def compare_page(folders):
    """Directions side by side, each on the same real post."""
    cols = []
    for n, (b, sample) in enumerate(folders):
        style = "".join(f'<i style="flex:{f};background:{b.c[k]}"></i>' for k, f in (("primary", 4), ("secondary", 2), ("tertiary", 2), ("light.surface", 3), ("dark.surface", 2)))
        disp = b.type.get("display", {}).get("family", "")
        over = re.search(r"(?ms)^## Overview\s*\n(.*?)(?=^## |\Z)", b.prose)
        over = re.sub(r"\s+", " ", re.sub(r"(?s)<!--.*?-->|[*_`#]", "", over[1])).strip() if over else ""
        words = re.split(r"(?<=[.!?]) ", over)
        cols.append(f'<article><h2>{"ABCDEF"[n]}. {esc(b.dir.name if len(b.dir.name) > 2 else b.about or b.name)}</h2>{frame(sample, 560)}<div class="strip">{style}</div><p>{esc(" ".join(words[:2]))}</p><p class="q">{esc(disp)} with {esc(b.type.get("body", {}).get("family", ""))}</p></article>')
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{esc(folders[0][0].name)}: choose a direction</title><style>
*{{box-sizing:border-box;margin:0}}body{{background:#ececee;color:#1d1d20;font:19px/1.5 system-ui,"Segoe UI",sans-serif;padding:44px 40px}}main{{display:flex;gap:40px;justify-content:center;flex-wrap:wrap}}article{{width:560px}}h2{{font-size:25px;line-height:1.25;margin-bottom:16px;min-height:62px;display:flex;align-items:flex-end}}
.shot{{overflow:hidden;position:relative}}iframe{{border:0;transform-origin:0 0;position:absolute;left:0;top:0}}.strip{{display:flex;height:34px;margin-bottom:16px}}.strip i{{display:block}}.q{{color:#5a5a62;font-size:16px;margin-top:6px}}</style></head><body><main>{''.join(cols)}</main></body></html>"""


def data(b, made_from=None, wrong=0):
    rel = lambda p: p.relative_to(b.dir).as_posix()
    logos = {}
    for p in sorted((b.dir / "logo").glob("*.*")) if (b.dir / "logo").is_dir() else []:
        if p.name != "proof.png":
            logos[p.name] = rel(p)
    return json.dumps({"name": b.name, "description": b.about, "colors": b.c, "chart": b.chart,
                       "fonts": {r: {"family": t["family"], "weight": t["weight"], "stack": b.stack(r)} for r, t in b.type.items()},
                       "logo": logos, "signature": "signature.svg" if (b.dir / "signature.svg").exists() else None,
                       "made_from": made_from, "wrong": wrong}, ensure_ascii=False, indent=2) + "\n"


def video(b):
    c, t = b.c, b.type
    fam = lambda r: t.get(r, {}).get("family", "")
    return f"""The look of the brand for a film: typefaces and colours by role. Take one block, for the settings of a storyboard or an editor. The font files are in brand/fonts.

light
font-display: {fam('display')}
font-body: {fam('body')}
color-ground: "{c['light.surface']}"
color-ink: "{c['light.on-surface']}"
color-accent: "{c['light.brand-shape']}"
color-quiet: "{c['light.muted']}"
color-paper: "{colour.from_lch(min(1, colour.lch(c['light.surface'])[0] + .03), *colour.lch(c['light.surface'])[1:])}"

dark
font-display: {fam('display')}
font-body: {fam('body')}
color-ground: "{c['dark.surface']}"
color-ink: "{c['dark.on-surface']}"
color-accent: "{c['dark.brand-shape']}"
color-quiet: "{c['dark.muted']}"
color-paper: "{colour.from_lch(colour.lch(c['dark.surface'])[0] + .06, *colour.lch(c['dark.surface'])[1:])}"
"""
