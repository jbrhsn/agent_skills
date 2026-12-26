# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""brand-kit: one small brand folder that every image skill can follow.

  bk.py measure FILE|URL...                colours, fonts and logos of a logo, picture or website
  bk.py start DIR --name N --colours C --fonts F    the brand file, with every missing colour filled in
  bk.py logo [--mark M.svg] [--text T]     all logo versions, small-size tests, logo/proof.png
  bk.py make                               check everything; write brand.css, brand.json, brand.html
  bk.py check PAGE.html|PICTURE...         does a finished piece follow the brand?
  bk.py compare DIR                        directions side by side: DIR/a, DIR/b ... each with sample.html
  bk.py colours "#a" "#b"...               contrast, colour-blind views, the nearest tone that works
  bk.py fonts [--text T]                   bundled fonts; which of them have these letters
  bk.py next                               where things stand and what comes next
  bk.py clean                              only after the user's yes: remove what was needed on the way
  bk.py doctor                             is a browser installed?

The brand folder is brand/ here or in a folder above; --brand DIR names another.
Standard library only. Only `measure URL` uses the network.
Exit code: 0 clean, 1 something is wrong, 2 could not run.
"""
import argparse, html, platform, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "shared"))
import art, colour, look, page, measure, tidy
import browser_setup as setup
import brandfile as bf
import logo as lg
from brandfile import Stop, say

ROLES = {"primary", "on-primary", "secondary", "tertiary", *(f"{g}.{k}" for g in ("light", "dark") for k in bf.GROUND), *(f"chart.{i}" for i in range(1, 9))}
SHORT = {"brand": "primary", "signature": "primary", "second": "secondary", "third": "tertiary", "ground": "light.surface", "ink": "light.on-surface", "quiet": "light.muted",
         "light": "light.surface", "dark": "dark.surface", "light-ground": "light.surface", "dark-ground": "dark.surface"}


def report(bad, note, bad_word="WRONG"):
    say(f"\n{bad_word} {len(bad)}: fix these." if bad else "\nNothing wrong.")
    for i, x in enumerate(bad, 1):
        say(f" {i}. {x}")
    if note:
        say(f"\nNOTES {len(note)}: your call.")
        for x in dict.fromkeys(note):
            say(f" - {x}")


# ---------- commands ----------
def cmd_measure(a):
    for f in a.files:
        say(f"\n{f}")
        is_page = re.match(r"https?://", f) or Path(f).suffix.lower() in (".html", ".htm")
        if not is_page:
            if not Path(f).is_file():
                raise Stop(f"{f} does not exist.")
            cols = measure.from_file(f, Path(f).resolve().parent)
            for c, share in cols:
                say(f"  {c}  {share * 100:4.0f}%  {colour.describe(c)}")
            best = measure.pick(cols)
            say(f"  Likely signature colour: {best}" if best else "  No strong colour: this is a black, white or grey piece. The signature colour is yours to choose.")
            continue
        dest = Path(a.keep) if a.keep else tidy.work(Path.cwd(), "brand-found")
        s = measure.site(f, dest)
        say("  Colours, most used and strongest first: " + (", ".join(f"{c} ({colour.describe(c)})" for c in s["colours"]) or "none found"))
        say(f"  Page ground: {s['ground'] or 'not stated'}. Text: {s['ink'] or 'not stated'}. Browser bar: {s['theme'] or 'not stated'}.")
        have = bf.bundled()
        name = lambda x: x + ("" if x in have else " (not bundled)")
        say("  Headline font: " + (", ".join(map(name, s["headline"])) or "not clear") + ". All fonts: " + (", ".join(map(name, s["fonts"])) or "only system fonts") + ".")
        for p in s["logos"]:
            say(f"  Saved {p}")
        if s["lost"]:
            say(f"  UNSURE: {s['lost']} style file(s) did not load.")
        if s["thin"] or not s["colours"]:
            say("  UNSURE: this page builds its look with scripts, so little was readable. Take a screenshot with a browser tool and measure that picture too.")
    say("\nThese are measurements, not decisions. Look at the original, then name the roles yourself in `start`.")
    return 0


def colour_roles(items):
    out, order = {}, ["primary", "secondary", "tertiary"]
    for it in re.findall(r"[\w.-]+\s*=\s*(?:#?\w+|rgb\([^)]*\)|oklch\([^)]*\))|#[0-9a-fA-F]{3,8}|rgb\([^)]*\)|oklch\([^)]*\)|[A-Za-z]+", items):
        k, _, v = it.rpartition("=")
        k = k.strip().lower()
        c = colour.parse(v) or colour.parse("#" + v)
        if not c:
            raise Stop(f"{it!r} is not a colour. Use hex, such as \"#e4572e\" or \"primary=#e4572e ground=#f3efe4\".")
        if not k:
            k = next((r for r in order if r not in out), None)
            if not k:
                raise Stop("more than three colours: say what each is for, such as ground=#..., ink=#..., secondary=#...")
        k = SHORT.get(k, k)
        if k not in ROLES:
            raise Stop(f"{k!r} is not a role. Roles: {', '.join(sorted(SHORT))}, on-primary, light.line, dark.line, chart.1 to chart.8.")
        out[k] = c
    if "light.surface" in out and colour.luminance(out["light.surface"]) < .3 and "dark.surface" not in out:
        out["dark.surface"] = out.pop("light.surface")
    if "primary" not in out:
        raise Stop("name the signature colour: --colours \"primary=#...\"")
    return out


def cmd_start(a):
    d = Path(a.dir)
    if tidy.WORK in d.resolve().parts:
        tidy.work(d.resolve().parents[len(d.resolve().parts) - 1 - d.resolve().parts.index(tidy.WORK)], "brand-options")
    file = d / "DESIGN.md"
    if file.exists():
        raise Stop(f"{file} already exists. Edit it, or choose another folder. Nothing was changed.")
    have, type_ = bf.bundled(), {}
    if not a.fonts:
        raise Stop("choose the fonts: --fonts \"Headline Font 800, Body Font\". See them with: bk.py fonts")
    parts = [x.strip() for x in a.fonts.split(",") if x.strip()]
    for i, x in enumerate(parts):
        role, _, rest = x.rpartition("=")
        role = role.strip() or ("display", "body", "label", "native")[min(i, 3)]
        m = re.match(r"(.*?)[\s:]+(\d{3})$", rest)
        fam, w = (m[1].strip(), m[2]) if m else (rest.strip(), None)
        near = next((f for f in have if f.lower() == fam.lower()), fam)
        f = bf.font(near, d)
        if not w:
            top = max(x[1] for x in f["weights"]) if f else 700
            w = str(min(top, 800) if role == "display" else 400)
        type_[role] = (near, w)
    type_.setdefault("body", (type_["display"][0], "400"))
    c, guessed = bf.fill(colour_roles(a.colours))
    d.mkdir(parents=True, exist_ok=True)
    q = lambda s: '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'
    row = lambda k, key, pad: f'{pad}{k}: "{c[key]}"' + ("   # suggested by the tool, change it freely" if key in guessed else "")
    L = ["---", "version: alpha", f"name: {q(a.name)}", f"description: {q(a.about or '[write one line: for whom, about what]')}", "colors:"]
    L += [row(k, k, "  ") for k in ("primary", "on-primary", "secondary", "tertiary")]
    for g in ("light", "dark"):
        L += [f"  {g}:"] + [row(k, f"{g}.{k}", "    ") for k in bf.GROUND]
    L += ["  chart:"] + [row(k[6:], k, "    ") for k in sorted(k for k in c if k.startswith("chart."))]
    L += ["typography:"]
    for r, (fam, w) in type_.items():
        L += [f"  {r}:", f"    fontFamily: {q(fam)}", f"    fontWeight: {w}"]
    text = (bf.ASSETS / "DESIGN.template.md").read_text(encoding="utf-8")
    file.write_text("\n".join(L) + "\n---\n" + text.replace("__NAME__", a.name), encoding="utf-8")
    say(f"Created {file}.")
    b = bf.Brand(d)
    bad, note = bf.check_colours(b)
    x, y = bf.check_fonts(b)
    faults = [f for f in b.faults if "unfinished" not in f and "logo first" not in f]
    report(faults + bad + x, note + y)
    say(f"\nNext: 1. write the parts in [brackets] in {file}. 2. bk.py logo. 3. bk.py make")
    return 1 if faults + bad + x else 0


def cmd_logo(a):
    b = bf.Brand(bf.find(a.brand))
    if any("colour" in f or "fontFamily" in f for f in b.faults):
        report(b.faults, [])
        raise Stop("fix DESIGN.md first: the logo uses its colours and fonts.")
    bad, note, files = lg.make(b, a.full, a.mark, a.word, a.text, a.font, a.weight, a.spacing, a.colour, a.initials, a.dark, a.avatar)
    m = b.dir / "logo/mark-on-light.svg"
    tones = [c for x in re.findall(r"#[0-9a-fA-F]{3,8}\b", m.read_text(encoding="utf-8")) if (c := colour.parse(x)) and colour.lch(c)[1] > .05] if m.is_file() else []
    if tones and all(colour.gap(c, b.c[k]) > .05 for c in tones for k in ("primary", "light.brand-shape")):
        note.append(f"the mark is {tones[0]} but the signature colour is {b.c['primary']}. One of them should follow the other.")
    names = sorted({f.name.split("-on-")[0].split("-one-")[0].split("-white")[0].split("-black")[0] for f in files if f.name.endswith(".svg")})
    say(f"Wrote {len(files)} files in {b.dir / 'logo'}: {', '.join(names)}, each on-light, on-dark, one-colour (SVG) and white, black (PNG); avatar.png, favicon.png.")
    report(bad, note)
    say(f"\nLook at {b.dir / 'logo/proof.png'} now. To change letters by hand, edit logo/source/word.svg (one path per letter) and run: bk.py logo --word {b.dir / 'logo/source/word.svg'}")
    return 1 if bad else 0


def cmd_make(a):
    b = bf.Brand(bf.find(a.brand))
    bad, note = list(b.faults), list(b.notes)
    x, y = bf.check_colours(b)
    bad += x; note += y
    x, y = bf.check_fonts(b, a.text or "")
    bad += x; note += y
    sig = b.dir / "signature.svg"
    if sig.exists():
        s = lg.clean(sig.read_text(encoding="utf-8-sig"))
        try:
            w, h, px = art.draw(s, 240)
            if sum(px[3::4]) / 255 > .92 * w * h:
                bad.append("signature.svg is a filled block. brand.css uses its shape as a stencil, so leave the ground empty and draw only the detail.")
        except art.Fancy as e:
            note.append(f"signature.svg uses {e}; look at it in brand.html.")
        if "viewBox" not in s:
            bad.append("signature.svg needs a viewBox, or it cannot change size.")
    else:
        note.append("no signature.svg yet: one small drawn detail that returns in every piece (references/brand_directions.md). Optional, but it helps recognition most after the colour.")
    if not (b.dir / "logo").is_dir():
        note.append("no logo yet: bk.py logo")
    style = page.css(b, bf.copy_fonts(b))
    made = {"brand.css": style, "brand.json": page.data(b, tidy.digest(b.dir), len(bad)), "film-look.txt": page.video(b)}
    for n, t in made.items():
        (b.dir / n).write_text(t, encoding="utf-8")
    (b.dir / "brand.html").write_text(page.brand_page(b, style), encoding="utf-8")
    say(f"{b.name}: wrote brand.css, brand.json, film-look.txt, brand.html in {b.dir}")
    report(bad, note)
    say("\nOpen brand.html and look. " + ("Then fix the list above and run make again." if bad else "The other flows find this folder when they start something new. In a page that exists link it: <link rel=\"stylesheet\" href=\"brand/brand.css\">"))
    tidy.next_step(b.dir)
    return 1 if bad else 0


def cmd_compare(a):
    top = Path(a.dir)
    got, bad = [], []
    for d in sorted(p for p in top.iterdir() if (p / "DESIGN.md").is_file()) if top.is_dir() else []:
        b = bf.Brand(d)
        sample = d / "sample.html"
        x, _ = bf.check_colours(b)
        y, _ = bf.check_fonts(b)
        bad += [f"[{d.name}] {f}" for f in [f for f in b.faults if "unfinished" not in f and "logo first" not in f] + x + y]
        (d / "brand.css").write_text(page.css(b, bf.copy_fonts(b)), encoding="utf-8")
        if not sample.is_file():
            bad.append(f"[{d.name}] has no sample.html: the same real post in this direction, one page at 1200x1200 that links brand.css.")
        else:
            got.append((b, sample))
            if "brand.css" not in sample.read_text(encoding="utf-8"):
                bad.append(f"[{d.name}] sample.html does not link brand.css.")
    if not got:
        report(bad, [])
        raise Stop(f"{top} needs folders with DESIGN.md and sample.html: {top}/a, {top}/b, {top}/c. See references/brand_directions.md.")
    note = []
    plain_ = [b.dir.name for b, s in got if wordy(s.read_text(encoding="utf-8"))]
    if plain_:
        note.append(f"only words and boxes in {', '.join(plain_)}. One of three may be letters only; the others need a big drawn thing from their own world, or they look like one template in new paint.")
    words = {b.dir.name: page_words(s) for b, s in got}
    first = next(iter(words))
    odd = [n for n, w in words.items() if len(w & words[first]) < .35 * max(1, min(len(w), len(words[first])))]
    if odd:
        note.append(f"{', '.join(odd)} says something else than {first}. Use the same words in all, so the user compares the look and not the sentence.")
    for s, (x, y) in look.pages([s for _, s in got]).items():
        bad += [f"[{s.parent.name}] {f}" for f in x]
        note += [f"[{s.parent.name}] {f}" for f in y[:4]]
    for i, (p, _) in enumerate(got):
        for q, _ in got[:i]:
            same = []
            hp, hq = colour.lch(p.c["primary"]), colour.lch(q.c["primary"])
            if colour.gap(p.c["primary"], q.c["primary"]) < .12:
                same.append("signature colour")
            if p.type.get("display", {}).get("family") == q.type.get("display", {}).get("family"):
                same.append("headline font")
            if a.same_logo:
                same.clear()
            if colour.gap(ground_of(p), ground_of(q)) < .03:
                same.append("ground")
            shape = lambda b: re.findall(r"<(\w+)", re.sub(r"(?s)<style.*?</style>", "", (b.dir / "sample.html").read_text(encoding="utf-8")))
            if len(shape(p)) > 6 and shape(p) == shape(q):
                same.append("page structure")
            if len(same) >= 2 or "page structure" in same or a.same_logo and same:
                bad.append(f"{p.dir.name} and {q.dir.name} share the {' and the '.join(same)}. The user should choose between different ideas, not shades of one.")
    out = top / "compare.html"
    out.write_text(page.compare_page(got), encoding="utf-8")
    say(f"\nWrote {out} with {len(got)} directions.")
    look.picture(out.read_text(encoding="utf-8"), top / "compare.png", 600 * len(got) + 60, 960)
    report(bad, note)
    say("\nLook at it, then show it to the user and ask: which one, or which parts of which?")
    return 1 if bad else 0


def ground_of(b):
    t = (b.dir / "sample.html").read_text(encoding="utf-8")
    return b.c["primary"] if re.search(r"background(?:-color)?\s*:\s*var\(--brand\)", t) else b.c["dark.surface"] if "brand-dark" in t else b.c["light.surface"]


def cmd_colours(a):
    cs = []
    for x in a.colours:
        c = colour.parse(x) or colour.parse("#" + x)
        if not c:
            raise Stop(f"{x!r} is not a colour. Use \"#rrggbb\" in quotes.")
        cs.append(c)
    for c in cs:
        l, ch, h = colour.lch(c)
        say(f"{c}  {colour.describe(c)}  oklch({l:.2f} {ch:.3f} {h:.0f})  text on it: {colour.on(c)} ({colour.contrast(c, colour.on(c)):.1f}:1)")
    for i, x in enumerate(cs):
        for y in cs[i + 1:]:
            r = colour.contrast(x, y)
            g, who = bf.worst(x, y)
            say(f"\n{x} on {y}: {r:.1f}:1, " + ("fine for all text" if r >= 4.5 else "big words and shapes only" if r >= 3 else "too faint for text or lines") + (f"; {x} works as {colour.readable(x, y)}" if r < 4.5 else ""))
            if g < .06:
                say(f"  look the same to {who}")
    return 0


def cmd_fonts(a):
    for fam, info in bf.bundled().items():
        f = bf.font(fam)
        gone = bf.lacks(f, a.text) if a.text else []
        w = ", ".join(str(x) if x == y else f"{x}-{y}" for x, y in f["weights"])
        say(f"{fam:20} {w:9} {info['note']}" + (f"   LACKS {' '.join(gone[:12])}" if gone else "   has all these letters" if a.text else ""))
    say("\nTheir licences allow free use, also in products. Another font: put its .ttf and licence in brand/fonts and use its name.")
    say(f"See them all: {bf.ASSETS / 'fonts.png'}")
    return 0


def plain(text):
    """The page without the brand's own definitions and without data blocks."""
    text = re.sub(re.escape(page.START) + r".*?" + re.escape(page.END), "", text, flags=re.S)
    text = re.sub(r"(?s)<!--.*?-->|<script type=\"application/json\".*?</script>", "", text)
    return re.sub(r"data:[\w/+.-]+;base64,[A-Za-z0-9+/=]+", "", text)


def page_words(path):
    raw = re.sub(r"(?s)<(style|script|title|head)\b.*?</\1>|<!--.*?-->|<[^>]+>", " ", path.read_text(encoding="utf-8", errors="replace"))
    return set(re.findall(r"\w{3,}", html.unescape(raw).lower()))


def wordy(raw):
    """True when a page has letters and boxes but nothing drawn. Logo and signature do not count."""
    drawn = re.sub(r"(?s)<(style|script|defs)\b.*?</\1>|@font-face\s*\{[^}]*\}", "", raw)
    if re.search(r"<(?:img|image)\b(?![^>]*(?:logo/|signature))", drawn):
        return False
    return len(re.findall(r"<(?:path|circle|rect|polygon|ellipse|line|polyline|use|canvas)\b|data-(?:thing|chart)=", drawn)) < 3


def check_html(b, path):
    raw = path.read_text(encoding="utf-8", errors="replace")
    text, bad, note, c = plain(raw), [], [], b.c
    linked = page.START in raw or re.search(r"<link\b[^>]*brand\.css", raw)
    body = re.sub(r"(?s)<style id=\"ig-base\">.*?</style>|@font-face\s*\{[^}]*\}", "", text)
    mine = {c["primary"], c["light.brand-shape"], c["light.brand-text"], c["dark.brand-shape"], c["dark.brand-text"]}
    by_name = bool(re.search(r"var\(--brand(?:-text|-shape)?\s*[,)]", body))
    found = {}
    for x in re.findall(r"#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b|rgba?\([^)]*\)", body):
        k = colour.parse(x)
        if k:
            found[k] = found.get(k, 0) + 1
    if by_name and not linked and "--brand:" not in body:
        bad.append("the page uses var(--brand) but brand.css is not linked, so the colour is empty.")
    if not by_name and not mine & set(found):
        near = [x for x in found if colour.gap(x, c["primary"]) < .07 and colour.lch(x)[1] > .04]
        bad.append(f"the signature colour {c['primary']} is not used." + (f" {near[0]} is almost your colour: replace it with var(--brand)." if near else " Use var(--brand) for one thing people notice."))
    else:
        every = set(c.values()) | mine
        near = [x for x in found if .012 < colour.gap(x, c["primary"]) < .045 and x not in every]
        if near:
            note.append(f"almost the signature colour: {', '.join(near[:4])}. If it is meant to be the signature, use var(--brand) ({c['primary']}).")
    disp = b.type.get("display", {}).get("family", "")
    uses = bool(re.search(r"var\(--font-display\s*[,)]", body)) or bool(re.search(r"(?i)(?<![\w-])" + re.escape(disp) + r"(?![\w-])", body))
    faces = {f.lower() for f in re.findall(r"@font-face\s*\{[^}]*?font-family:\s*[\"']?([^\"';}]+)", raw)}
    if not uses:
        bad.append(f"the headline font {disp} is not used. Set font-family: var(--font-display) on the headlines.")
    elif disp.lower() not in faces and not linked:
        if re.search(r"built by (slide|infographic)-studio", raw[:20000]) or path.name.endswith(".final.html"):
            bad.append(f"{disp} is named but not inside the file, so other computers show another font.")
        else:
            note.append(f"{disp} is named; the font must come from brand.css or from the skill's own build.")
    if by_name and "background" not in body and "fill" not in body:
        note.append("the signature colour is only used for text or lines.")
    if wordy(raw):
        note.append("this piece has words and no picture. The brand gives colour and letters; the topic still needs something to look at.")
    fams = {f.split(",")[0].strip(" \"'") for f in re.findall(r"font-family\s*[:=]\s*[\"']?([^;}{>\"]+)", body)}
    extra = {f for f in fams if f and not f.startswith("var(") and f.lower() not in {t["family"].lower() for t in b.type.values()} | {"inherit", "serif", "sans-serif", "monospace", "system-ui", "ui-monospace", "initial"}}
    if extra:
        note.append(f"other fonts than the brand's: {', '.join(sorted(extra)[:4])}. Fine for a deliberate reason such as a drawn sign.")
    for m in re.finditer(r"<(?:img|image)\b[^>]*[\"'/]logo/[^>]*>", raw):
        ref = re.search(r"(?:src|href)=[\"']([^\"']+)", m[0])
        f = path.parent / ref[1].split("?")[0].split("#")[0] if ref else path
        if ref and not re.match(r"(?i)(https?:)?//", ref[1]) and not f.is_file():
            bad.append(f"the logo file {ref[1]} does not exist. Look in {b.dir / 'logo'}.")
            continue
        size = [re.search(rf"[\s;\"']{k}(?:=[\"']?|\s*:\s*)(\d+(?:\.\d+)?)(?:px)?[\s;\"'>/]", m[0]) for k in ("width", "height")]
        if all(size) and "object-fit" not in m[0] and m[0].startswith("<img"):
            box = re.search(r"viewBox=\"[\d. -]*? ([\d.]+) ([\d.]+)\"", f.read_text(encoding="utf-8")) if f.suffix == ".svg" else None
            w, h = (float(x[1]) for x in size)
            if box and h and abs(w / h / (float(box[1]) / float(box[2])) - 1) > .04:
                bad.append(f"the logo is stretched to {w:g}x{h:g}. Give only the width or the height.")
        if re.search(r"filter\s*:\s*(?!none|drop-shadow)|rotate\(|skew", m[0]):
            bad.append(f"the logo {f.name} is recoloured or tilted by CSS. Use the version made for that ground, unchanged.")
    return bad, note


def check_picture(b, path):
    w, h, px = measure.picture(path, path.resolve().parent)
    p, step, hit, near, n = colour.lab(b.c["primary"]), max(1, w * h // 120000) | 1, 0, {}, 0
    tones = [colour.lab(x) for x in {b.c["primary"], b.c["light.brand-shape"], b.c["dark.brand-shape"], b.c["light.brand-text"], b.c["dark.brand-text"]}]
    memo = {}
    for o in range(0, w * h * 4, 4 * step):
        k = (px[o] >> 2, px[o + 1] >> 2, px[o + 2] >> 2)
        n += 1
        if k not in memo:
            v = colour.lab_of(*(colour.lin(4 * x + 2) for x in k))
            d = min(sum((s - t) ** 2 for s, t in zip(v, q)) ** .5 for q in tones)
            chroma = (v[1] ** 2 + v[2] ** 2) ** .5
            memo[k] = 1 if d < .025 else 2 if d < .08 and chroma > .04 else 0
        if memo[k] == 1:
            hit += 1
        elif memo[k] == 2:
            near[k] = near.get(k, 0) + 1
    bad, note, share = [], [], hit / max(1, n)
    if share < .0015:
        top = max(near, key=near.get) if near else None
        close = f" {colour.hexa(*(4 * x + 2 for x in top))} is almost your colour, on {sum(near.values()) / n * 100:.0f}% of the picture: use {b.c['primary']} itself." if top and sum(near.values()) / n > .004 else " Give one thing people notice this colour."
        bad.append(f"the signature colour {b.c['primary']} is not in the picture." + close)
    else:
        say(f"  signature colour on {share * 100:.1f}% of the picture")
        if share < .006:
            note.append("the signature colour is very small here. At thumbnail size nobody will see it.")
    note.append("fonts and logo cannot be read from a picture: look at them, or check the source page.")
    return bad, note


def cmd_check(a):
    b = bf.Brand(bf.find(a.brand))
    worst_ = 0
    for f in a.files:
        p = Path(f)
        if not p.is_file():
            raise Stop(f"{f} does not exist.")
        say(f"\n{p.name} against {b.name}")
        bad, note = check_html(b, p) if p.suffix.lower() in (".html", ".htm", ".svg") else check_picture(b, p)
        if p.suffix.lower() in (".html", ".htm", ".svg"):
            say("  looked at: signature colour, headline font, logo files, other fonts, whether there is a picture." + ("" if look.static(p) else " Not at the layout: use the check of the skill that made it, and your eyes."))
            for x, y in look.pages([p] if look.static(p) else []).values():
                say("  measured: hidden, faint, cut off and overlapping text")
                bad, note = bad + x, note + y[:6]
        report(bad, note)
        worst_ = max(worst_, bool(bad))
    say("\nOnly fixed things (signature colour, headline font, logo) and text nobody can read are wrong. If the user wants an exception, that decides.")
    return int(worst_)


def cmd_picture(a):
    """PNG of finished pages, to look at them; with --pdf also the file for the printer."""
    import browser, page
    for f in a.files:
        p = Path(f)
        if not p.is_file() or p.suffix.lower() not in (".html", ".htm"):
            raise Stop(f"{f} is not a page. Name an .html file.")
        raw = page.inline(p)
        w, h = look.size(raw) if "data-size=" in raw else (1400, 2400)
        top = next((d.parent for d in p.resolve().parents if d.name in ("brand", tidy.WORK)), p.resolve().parent)
        out = tidy.work(top, "check") / f"{p.stem}.png"
        data = browser.shot(raw, out.parent, w, h)
        if not data:
            raise Stop("no picture: " + setup.missing())
        out.write_bytes(data)
        say(f"Wrote {out} ({w}x{h}): look at it.")
        if a.pdf:
            sheet = {(1240, 1754): "210mm 297mm", (1754, 1240): "297mm 210mm"}.get((w, h))
            css = f"<style>@page{{size:{sheet or f'{w}px {h}px'};margin:0}}@media print{{html{{print-color-adjust:exact;-webkit-print-color-adjust:exact{';zoom:.64' if sheet else ''}}}}}</style>"
            cut = raw.lower().rfind("</body>")

            def done(work):
                f = work / "page.pdf"
                return f.read_bytes() if f.exists() and b"%%EOF" in f.read_bytes()[-64:] else None
            data = browser._run(raw[:cut if cut > 0 else None] + css + "</body></html>", out.parent, ["--no-pdf-header-footer", "--print-to-pdf=@/page.pdf"], done)
            if not data:
                raise Stop("no PDF came out. Try once more.")
            p.with_suffix(".pdf").write_bytes(data)
            say(f"Wrote {p.with_suffix('.pdf')}" + (": true A4." if sheet else "."))
    return 0


def cmd_doctor(_):
    import browser
    exe = browser.find_browser()
    say(f"Python {platform.python_version()}: {'fine' if sys.version_info >= (3, 9) else 'too old, 3.9 or newer is needed'}\nFonts: {len(bf.bundled())}, as shapes for logos: {len(list(bf.LETTERS.glob('*.ttf')))}")
    say(f"Browser: {exe} (found, not started; compare and check say so if it does not answer)" if exe else "Browser: " + setup.missing() + " Without one nobody measures whether text is hidden or cut off in directions and samples. Also needed for logos in joined scripts such as Malayalam, and for JPG or WebP pictures.")
    return 0


def cmd_next(a):
    try:
        folder = bf.find(a.brand)
    except Stop:
        folder = None
    return tidy.next_step(folder)


def cmd_clean(a):
    return tidy.clean(bf.find(a.brand), a.as_is, a.everything)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="bk.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("measure"); s.add_argument("files", nargs="+"); s.add_argument("--keep", help="folder for logos found on a website (default _work/brand-found)")
    s = sub.add_parser("start"); s.add_argument("dir", nargs="?", default="brand"); s.add_argument("--name", required=True); s.add_argument("--about", default="", help="one line: for whom, about what")
    s.add_argument("--colours", "--colors", required=True, help='"#e4572e" or "primary=#e4572e ground=#f3efe4 dark=#1b1512 secondary=#..."')
    s.add_argument("--fonts", help='"Syne 800, Hanken Grotesk, native=Manjari"')
    s = sub.add_parser("logo"); s.add_argument("--brand"); s.add_argument("--full", help="a finished logo, SVG or picture"); s.add_argument("--mark", help="the small symbol, SVG or picture")
    s.add_argument("--dark", help="their own version of --full for dark ground: used as it is"); s.add_argument("--avatar", help="their own profile picture, PNG or JPG: used as it is")
    s.add_argument("--word", help="an edited or finished wordmark"); s.add_argument("--text", help='the name; | starts a new line: "DATA|DIARY"'); s.add_argument("--font"); s.add_argument("--weight", type=int)
    s.add_argument("--spacing", type=float, default=0, help="between letters, in em: -0.03 tight, 0.1 wide"); s.add_argument("--colour", "--color", choices=("ink", "brand"), default="ink"); s.add_argument("--initials", help="letters for small places when there is no mark")
    s = sub.add_parser("make"); s.add_argument("--brand"); s.add_argument("--text", help="more letters the fonts must have")
    s = sub.add_parser("check"); s.add_argument("files", nargs="+"); s.add_argument("--brand")
    s = sub.add_parser("compare"); s.add_argument("dir", nargs="?", default="_work/brand-options"); s.add_argument("--same-logo", action="store_true", help="the user has a logo already, so its colour and headline font are the same in all directions on purpose")
    s = sub.add_parser("colours", aliases=["colors"]); s.add_argument("colours", nargs="+")
    s = sub.add_parser("fonts"); s.add_argument("--text")
    s = sub.add_parser("next"); s.add_argument("--brand")
    s = sub.add_parser("picture"); s.add_argument("files", nargs="+"); s.add_argument("--pdf", action="store_true", help="also a PDF beside the page, for print")
    s = sub.add_parser("clean"); s.add_argument("--brand"); s.add_argument("--all", action="store_true", dest="everything", help="also remove what you put into _work/ yourself"); s.add_argument("--as-is", action="store_true", help="the user knows what is still wrong and approved it all the same")
    sub.add_parser("doctor")
    a = p.parse_args()
    try:
        return {"measure": cmd_measure, "start": cmd_start, "logo": cmd_logo, "make": cmd_make, "check": cmd_check, "picture": cmd_picture, "compare": cmd_compare, "colours": cmd_colours, "colors": cmd_colours, "fonts": cmd_fonts, "doctor": cmd_doctor, "next": cmd_next, "clean": cmd_clean}[a.cmd](a)
    except (Stop, art.Fancy) as e:
        say(f"STOPPED: {e}")
        return 2
    except BrokenPipeError:  # the reader, such as head, had enough
        sys.stdout = None
        return 0


if __name__ == "__main__":
    sys.exit(main())
