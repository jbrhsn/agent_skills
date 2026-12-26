"""Reads brand/DESIGN.md, fills what is missing and checks it. Standard library only."""
import difflib, json, os, re, shutil
from pathlib import Path
import colour, ttf

HERE = Path(__file__).resolve().parent
ASSETS, SHARED = HERE.parents[1] / "assets" / HERE.name, HERE.parents[1] / "assets/shared"
FONTS, LETTERS = SHARED / "fonts", ASSETS / "letters"
GROUND = ("surface", "on-surface", "muted", "line")
SECTIONS = ["Overview", "Colors", "Typography", "Layout", "Elevation & Depth", "Shapes", "Motion", "Voice & Content Strategy", "Components", "Do's and Don'ts"]
TOP = {"version", "name", "description", "colors", "typography", "rounded", "spacing", "components"}


class Stop(Exception):
    """A problem the user or agent must solve. The message says what to do next."""


def say(*a):
    try:
        print(*a, flush=True)
    except BrokenPipeError:                        # "| head" has read enough: the work goes on without it
        os.dup2(os.open(os.devnull, os.O_WRONLY), 1)


def in_range(cp, spec):
    for part in spec.replace("U+", "").split(","):
        a, _, b = part.strip().partition("-")
        if int(a, 16) <= cp <= int(b or a, 16):
            return True
    return False


# ---------- the file ----------
def find(given=None):
    """The brand folder: the given one, or brand/ here or in a folder above."""
    if given:
        p = Path(given)
        p = p.parent if p.name == "DESIGN.md" else p
        if not (p / "DESIGN.md").is_file():
            raise Stop(f"{p} has no DESIGN.md. Make one with: bk.py start {p} --name NAME --colours \"#...\" --fonts \"Headline, Body\"")
        return p
    here = Path.cwd()
    for d in (here, *here.parents):
        if (d / "brand/DESIGN.md").is_file():
            return d / "brand"
        if (d / "DESIGN.md").is_file() and ("brand" in (d.name, d.parent.name) or (d / "brand.css").is_file()):
            return d
    raise Stop("no brand/DESIGN.md here or in a folder above. Name it with --brand DIR, or make one with: bk.py start")


def yaml(text, faults, notes):
    """The small part of YAML this file needs: nested names, text values, comments."""
    root, stack = {}, [(-1, None)]
    stack = [(-1, root)]
    for n, line in enumerate(text.splitlines(), 2):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"( *)([\"']?)([\w.-]+)\2\s*:(?:\s+(.*))?$", line)
        if not m:
            faults.append(f"DESIGN.md line {n} cannot be read: {line.strip()[:60]!r}. Write it as `name: \"value\"`, indented with spaces.")
            continue
        depth, key, val = len(m[1]), m[3], (m[4] or "").strip()
        while stack[-1][0] >= depth:
            stack.pop()
        here = stack[-1][1]
        if key in here:
            faults.append(f"DESIGN.md line {n}: `{key}` is written twice in the same group. Keep one.")
            continue
        q = re.match(r"\"((?:[^\"\\]|\\.)*)\"|'((?:[^']|'')*)'", val)
        if q:
            here[key] = q[1].replace('\\"', '"') if q[1] is not None else q[2].replace("''", "'")
        elif re.match(r"#[0-9a-fA-F]{3,8}\b", val):
            here[key] = val.split()[0]
            notes.append(f"DESIGN.md line {n}: put quotes round the colour, `{key}: \"{val.split()[0]}\"`. Other tools read a bare # as a comment.")
        else:
            val = re.sub(r"\s+#.*$", "", val)
            val = "" if val.startswith("#") else val
            if val:
                here[key] = val
            else:
                here[key] = {}
                stack.append((depth, here[key]))
    return root


class Brand:
    def __init__(self, folder):
        self.dir, self.faults, self.notes = Path(folder), [], []
        self.text = (self.dir / "DESIGN.md").read_text(encoding="utf-8-sig")
        m = re.match(r"---\s*\n(.*?)\n---\s*(?:\n|$)", self.text, re.S)
        if not m:
            raise Stop("DESIGN.md must begin with a block between two lines of ---. See references/brand_colour.md, or look at a file made by bk.py start.")
        self.data = yaml(m[1], self.faults, self.notes)
        self.prose = self.text[m.end():]
        for k in self.data:
            if k not in TOP:
                near = difflib.get_close_matches(k, TOP, 1)
                self.notes.append(f"`{k}` is not part of the DESIGN.md format" + (f"; did you mean `{near[0]}`?" if near else "; other tools may ignore it."))
        text = lambda k: self.data.get(k) if isinstance(self.data.get(k), str) else ""
        self.name, self.about = text("name") or "", text("description") or ""
        if not self.name:
            self.faults.append("`name` is missing.")
        self._colours()
        self._fonts()
        self._prose()

    def _look(self, v, seen=()):
        """Follow {colors.primary}."""
        m = isinstance(v, str) and re.fullmatch(r"\{([\w.-]+)\}", v.strip())
        if not m:
            return v
        x = self.data
        for k in m[1].split("."):
            x = x.get(k) if isinstance(x, dict) else None
        return None if x is None or m[1] in seen else self._look(x, (*seen, m[1]))

    def _colours(self):
        src = self.data.get("colors") if isinstance(self.data.get("colors"), dict) else {}
        c = {}

        def take(group, key, need=True):
            box = src if group is None else src.get(group) if isinstance(src.get(group), dict) else {}
            name = key if group is None else f"{group}.{key}"
            raw = self._look(box.get(key))
            if raw in (None, {}):
                if need:
                    self.faults.append(f"the colour `{name}` is missing.")
                return
            got = colour.parse(raw)
            if not got:
                self.faults.append(f"`{name}` is {str(raw)[:40]!r}, which is not a colour. Use \"#rrggbb\".")
                return
            c[name] = got
        take(None, "primary")
        for k in ("on-primary", "secondary", "tertiary"):
            take(None, k, False)
        for g in ("light", "dark"):
            for k in GROUND:
                take(g, k)
        for k in (src.get("chart") if isinstance(src.get("chart"), dict) else {}):
            take("chart", k)
        for k, v in src.items():  # anything else the author named
            if isinstance(v, str) and k not in c and k not in ("primary", "on-primary", "secondary", "tertiary"):
                take(None, k, False)
        c.setdefault("primary", "#777777")
        c.setdefault("on-primary", colour.on(c["primary"]))
        for g, l in (("light", (.975, .2, .45, .87)), ("dark", (.19, .96, .74, .34))):
            for k, x in zip(GROUND, l):
                c.setdefault(f"{g}.{k}", colour.from_lch(x, .01, 0))
        c.setdefault("secondary", c["light.on-surface"])
        c.setdefault("tertiary", c["light.line"])
        self.c = c
        for g in ("light", "dark"):  # the signature colour, shifted only as far as needed for small text and for shapes
            c[f"{g}.brand-text"] = colour.readable(c["primary"], c[f"{g}.surface"], 4.5)
            c[f"{g}.brand-shape"] = colour.readable(c["primary"], c[f"{g}.surface"], 3)
        self.chart = [c[k] for k in sorted((k for k in c if k.startswith("chart.")), key=lambda k: (len(k), k))]

    def _fonts(self):
        src = self.data.get("typography") if isinstance(self.data.get("typography"), dict) else {}
        self.type = {}
        for role in ("display", "body", "label", "native"):
            t = src.get(role)
            if not isinstance(t, dict) or not t.get("fontFamily"):
                if role in ("display", "body"):
                    self.faults.append(f"`typography.{role}.fontFamily` is missing. See: bk.py fonts")
                continue
            fam = str(t["fontFamily"]).split(",")[0].strip(" \"'")
            weight = str(t.get("fontWeight", "400"))
            weight = {"normal": "400", "bold": "700"}.get(weight, weight)
            f = font(fam, self.dir)
            if not f:
                near = difflib.get_close_matches(fam, bundled(), 3, .5)
                self.faults.append(f"the {role} font \"{fam}\" is not bundled and not in {self.dir.name}/fonts." + (f" Close: {', '.join(near)}." if near else "") +
                                   " Choose one from `bk.py fonts`, or put its .ttf file (and licence) in that folder.")
            elif f["weights"] and not any(a <= int(weight) <= b for a, b in f["weights"]):
                have = ", ".join(str(a) if a == b else f"{a} to {b}" for a, b in f["weights"])
                self.faults.append(f"{fam} has weight {have}, not {weight} ({role}). Another weight would be faked by the browser.")
            self.type[role] = {"family": fam, "weight": weight, "spacing": str(t.get("letterSpacing", "0")), "font": f}

    def _prose(self):
        heads = [h.strip() for h in re.findall(r"(?m)^## +(.+?)\s*$", self.prose)]
        for h in {h for h in heads if heads.count(h) > 1}:
            self.faults.append(f"the heading `## {h}` appears twice. Keep one.")
        known = [h for h in heads if h in SECTIONS]
        if known != sorted(known, key=SECTIONS.index):
            self.notes.append("the DESIGN.md format wants the headings in this order: " + ", ".join(h for h in SECTIONS if h in known) + ".")
        for ref in dict.fromkeys(re.findall(r"`@([^`\s]+)`", self.prose)):
            p = (self.dir / ref).resolve()
            if not p.is_relative_to(self.dir.resolve()):
                self.faults.append(f"`@{ref}` points outside the brand folder. Copy the file into it.")
            elif not p.exists():
                self.faults.append(f"`@{ref}` does not exist." + (" Make the logo first: bk.py logo" if ref.startswith("logo/") else ""))
        body = re.sub(r"<!--.*?-->", "", self.prose, flags=re.S)
        if re.search(r"\bTODO\b|\bTBD\b|lorem ipsum|\[(?:fill|write|why)[^\]]*\]", body, re.I):
            self.faults.append("DESIGN.md still has unfinished text (TODO or [write ...]).")

    def stack(self, role):
        t = self.type.get(role) or self.type.get("body") or {"family": "sans-serif", "font": None}
        fams = [t["family"]] + ([self.type["native"]["family"]] if "native" in self.type else [])
        serif = re.search(r"serif|bitter|newsreader|gloock", t["family"], re.I)
        mono = re.search(r"mono|code", t["family"], re.I)
        return ", ".join(f"'{f}'" for f in dict.fromkeys(fams)) + (", monospace" if mono else ", serif" if serif else ", sans-serif")


# ---------- fonts ----------
def bundled():
    return json.loads((FONTS / "fonts.json").read_text(encoding="utf-8"))


def own_fonts(folder):
    """Font files the user put in brand/fonts: {family: [(file, weight)]}"""
    out = {}
    d = Path(folder) / "fonts"
    names = {f["file"] for i in bundled().values() for f in i["faces"]}
    for p in sorted(d.glob("*")) if d.is_dir() else []:
        if p.name in names or p.suffix.lower() not in (".ttf", ".otf", ".woff", ".woff2"):
            continue
        fam, w = re.sub(r"[-_ ]?(thin|extralight|light|regular|medium|semibold|bold|extrabold|black|variable.*|italic|\d{3}|\[.*)$", "", p.stem, flags=re.I), 400
        if p.suffix.lower() == ".ttf":
            try:
                f = ttf.Font(p)
                fam, w = re.sub(r" (Thin|ExtraLight|Light|Regular|Medium|SemiBold|Bold|ExtraBold|Black)$", "", f.family), f.u16(f.at("OS/2") + 4)
                if "fvar" in f.tables:
                    v = f.at("fvar")
                    a = v + f.u16(v + 4)
                    for i in range(f.u16(v + 8)):
                        if f.data[a + 20 * i:a + 20 * i + 4] == b"wght":
                            w = (f.i16(a + 20 * i + 4), f.i16(a + 20 * i + 12))
            except (ValueError, KeyError) as e:
                raise Stop(f"{p.name}: {e}")
        else:
            m = re.search(r"(\d{3})", p.stem)
            w = int(m[1]) if m else next((n for k, n in (("extrabold", 800), ("semibold", 600), ("bold", 700), ("black", 900), ("medium", 500), ("light", 300)) if k in p.stem.lower()), 400)
        out.setdefault(fam, []).append((p, w))
    return out


def font(family, folder=None):
    key = lambda s: re.sub(r"[\s_-]", "", s).lower()
    if folder:
        for fam, files in own_fonts(folder).items():
            if key(fam) == key(family):
                return {"family": family, "own": files, "weights": [w if isinstance(w, tuple) else (w, w) for _, w in files]}
    for fam, info in bundled().items():
        if fam == family:
            ws = sorted({tuple(int(x) for x in (f["weight"].split() * 2)[:2]) for f in info["faces"]})
            return {"family": fam, "faces": info["faces"], "weights": ws, "note": info["note"]}
    return None


def lacks(f, text):
    """Letters of the text this font does not have; None when it cannot be read."""
    chars = [c for c in dict.fromkeys(text) if not c.isspace() and ord(c) not in (0x200C, 0x200D, 0xFE0F)]
    if "faces" in f:
        return [c for c in chars if not any(in_range(ord(c), x["range"]) for x in f["faces"])]
    maps = [ttf.Font(p).cmap for p, _ in f["own"] if p.suffix.lower() == ".ttf"]
    return [c for c in chars if not any(ord(c) in m for m in maps)] if maps else None


def letters(family, weight, folder=None):
    """A static font file whose outlines can be read, nearest to the weight: (path, weight) or None."""
    f = font(family, folder)
    if f and "own" in f:
        got = [(p, w) for p, w in f["own"] if p.suffix.lower() == ".ttf"]
        return min(((p, w if isinstance(w, int) else w[0]) for p, w in got), key=lambda x: abs(x[1] - weight)) if got else None
    slug = family.lower().replace(" ", "-")
    got = [(p, int(p.stem.rsplit("-", 1)[1])) for p in LETTERS.glob(slug + "-*.ttf") if p.stem.rsplit("-", 1)[0] == slug]
    return min(got, key=lambda x: abs(x[1] - weight)) if got else None


def copy_fonts(b):
    """Bundled files the brand uses go into brand/fonts with their licence. Returns the CSS."""
    css, dest = [], b.dir / "fonts"
    done = set()
    for t in b.type.values():
        f = t["font"]
        if not f or f["family"] in done:
            continue
        done.add(f["family"])
        if "faces" in f:
            dest.mkdir(exist_ok=True)
            for x in f["faces"]:
                shutil.copyfile(FONTS / x["file"], dest / x["file"])
                css.append(f"@font-face{{font-family:'{f['family']}';font-style:{x['style']};font-weight:{x['weight']};" + (f"font-stretch:{x['stretch']};" if x.get("stretch") else "") +
                           f"src:url(\"fonts/{x['file']}\") format('woff2');unicode-range:{x['range']}}}")
            slug = f["family"].lower().replace(" ", "-")
            for lic in FONTS.glob(f"LICENSE-{slug}*"):
                shutil.copyfile(lic, dest / lic.name)
        else:
            kinds = {".ttf": "truetype", ".otf": "opentype", ".woff": "woff", ".woff2": "woff2"}
            for p, w in f["own"]:
                css.append(f"@font-face{{font-family:'{t['family']}';font-weight:{w if isinstance(w, int) else f'{w[0]} {w[1]}'};src:url(\"fonts/{p.name}\") format('{kinds[p.suffix.lower()]}')}}")
    return css


# ---------- colours: fill and check ----------
def worst(a, b):
    """The smallest difference between two colours for normal, red-blind and green-blind viewers: (gap, who)."""
    return min([(colour.gap(a, b), "everyone")] + [(colour.gap(colour.seen(a, k), colour.seen(b, k)), k + " viewers") for k in ("red-blind", "green-blind")])


def chart_set(primary, light, dark, count=5, keep=()):
    """Chart colours that stay apart for colour-blind viewers and show on both grounds. The first is the signature colour."""
    pool = [colour.from_lch(l, c, h) for l in (.5, .56, .62, .68, .74) for h in range(0, 360, 15) for c in (.08, .15)]
    show = lambda p: min(colour.contrast(p, light), colour.contrast(p, dark))
    best = None
    for need in (3, 2.6, 2.2, 1.8, 0):             # a middle ground leaves few colours: then rather fainter than alike
        some = [p for p in pool if show(p) >= need]
        if len(some) < 24 and need:
            continue
        out = [primary, *keep][:count]
        while len(out) < count:
            out.append(max(some, key=lambda p: min(worst(p, o)[0] for o in out)))
        apart = min([worst(p, o)[0] for i, p in enumerate(out) for o in out[:i]], default=1)
        if best is None or apart > best[0]:
            best = apart, out
        if apart >= .055:
            break
    return best[1]


def fill(given):
    """Every colour role from the ones that are known. {'primary': '#..', 'light.surface': ...} -> (all, names that were guessed)"""
    c = dict(given)
    _, ch, h = colour.lch(c["primary"])
    l = colour.lch(c["primary"])[0]
    t = min(ch, .012)
    want = {"light.surface": (.975, t, h), "light.on-surface": (.21, t * 1.6, h), "light.muted": (.47, t * 1.4, h), "light.line": (.87, t * 1.2, h),
            "dark.surface": (.19, t * 1.5, h), "dark.on-surface": (.96, t * .8, h), "dark.muted": (.74, t * 1.2, h), "dark.line": (.36, t * 1.6, h),
            "secondary": (.42 if l > .6 else .8, .08, h + 150), "tertiary": (.86, .07, h + 45)}
    if "light.surface" in c:  # neutrals follow the ground that was given
        _, gc, gh = colour.lch(c["light.surface"])
        for k in GROUND[1:]:
            want["light." + k] = (want["light." + k][0], min(gc, .03), gh)
    guessed = [k for k in want if k not in c]
    for k in guessed:
        c[k] = colour.from_lch(*want[k])
    for g in ("light", "dark"):
        for k, need in (("on-surface", 7), ("muted", 4.6)):
            if f"{g}.{k}" in guessed:
                c[f"{g}.{k}"] = colour.readable(c[f"{g}.{k}"], c[f"{g}.surface"], need)
    if "on-primary" not in c:
        c["on-primary"] = colour.on(c["primary"]); guessed.append("on-primary")
    if not any(k.startswith("chart.") for k in c):
        for i, x in enumerate(chart_set(c["primary"], c["light.surface"], c["dark.surface"]), 1):
            c[f"chart.{i}"] = x
            guessed.append(f"chart.{i}")
    return c, guessed


def check_colours(b):
    c, bad, note = b.c, [], []

    def pair(front, back, need, what):
        r = colour.contrast(c[front], c[back])
        if r < need:
            fix = colour.readable(c[front], c[back], need)
            bad.append(f"{what}: `{front}` {c[front]} on `{back}` {c[back]} is {r:.1f}:1, needs {need}:1. Nearest that works: `{front}: \"{fix}\"`.")
    for g in ("light", "dark"):
        pair(f"{g}.on-surface", f"{g}.surface", 7, f"text on the {g} ground is hard to read")
        pair(f"{g}.muted", f"{g}.surface", 4.5, f"quiet text on the {g} ground is hard to read")
    if colour.luminance(c["light.surface"]) < colour.luminance(c["dark.surface"]):
        bad.append("`light.surface` is darker than `dark.surface`. Swap them.")
    r = colour.contrast(c["on-primary"], c["primary"])
    if r < 4.5:
        fix = colour.on(c["primary"])
        best = colour.contrast(fix, c["primary"])
        bad.append(f"text on the signature colour is hard to read: `on-primary` {c['on-primary']} on {c['primary']} is {r:.1f}:1, needs 4.5:1. Use `on-primary: \"{fix}\"` ({best:.1f}:1).")
    for g in ("light", "dark"):
        r, gap_ = colour.contrast(c["primary"], c[f"{g}.surface"]), colour.gap(c["primary"], c[f"{g}.surface"])
        if gap_ < .12:
            bad.append(f"the signature colour {c['primary']} nearly disappears on the {g} ground {c[f'{g}.surface']}. Change that ground.")
        elif r < 3:
            note.append(f"on the {g} ground the signature colour is {r:.1f}:1. Use it there for big areas behind text. For lines and icons brand.css gives {c[f'{g}.brand-shape']} (--brand-shape), for text {c[f'{g}.brand-text']} (--brand-text).")
        elif r < 4.5:
            note.append(f"on the {g} ground the signature colour is {r:.1f}:1: fine for big words and shapes. For small text use --brand-text, {c[f'{g}.brand-text']}.")
    if colour.lch(c["primary"])[1] < .04:
        note.append("the signature colour is almost a grey. It works only if shape and font do the recognising.")
    for k in ("secondary", "tertiary"):
        g, who = worst(c["primary"], c[k])
        if g < .06:
            note.append(f"`{k}` {c[k]} looks like the signature colour to {who}. Never let only the colour tell them apart.")
    if "secondary" in c and colour.contrast(c["primary"], c["secondary"]) < 2:
        r = colour.contrast(c["primary"], c["secondary"])
        note.append(f"`secondary` {c['secondary']} on the signature colour is only {r:.1f}:1. On that ground use it for big solid shapes, never for text, lines or the signature detail (those take --on-brand). Write this into DESIGN.md, and tell the user when they chose the colour.")
    ch = b.chart
    twins = [(i, j, *worst(ch[i], ch[j])) for i in range(len(ch)) for j in range(i) if worst(ch[i], ch[j])[0] < .055]
    if twins:
        new = chart_set(ch[0], c["light.surface"], c["dark.surface"], len(ch))
        for i, j, g, who in twins[:3]:
            bad.append(f"chart colours {j + 1} {ch[j]} and {i + 1} {ch[i]} look the same to {who}.")
        bad.append("a chart set that stays apart: " + ", ".join(f'{n}: "{x}"' for n, x in enumerate(new, 1)))
    for i, x in enumerate(ch[1:], 2):
        for g in ("light", "dark"):
            r = colour.contrast(x, c[f"{g}.surface"])
            if r < 2:
                note.append(f"chart colour {i} {x} is faint on the {g} ground ({r:.1f}:1). Give it an outline there.")
    return bad, note


def check_fonts(b, text=""):
    bad, note, rupee = [], [], []
    need = b.name + b.about + "0123456789₹%&?!" + text
    native = "".join(c for c in need if ord(c) > 0x900 and c not in "₹" and ord(c) < 0x2000)
    for role, t in b.type.items():
        f = t["font"]
        if not f:
            continue
        gone = lacks(f, need)
        if gone is None:
            note.append(f"the letters inside {t['family']} cannot be listed (woff2 or otf). Add the .ttf file, or look at brand.html.")
            continue
        gone = [c for c in gone if c not in native] if role != "native" else [c for c in gone if c in native]
        if "₹" in gone and role != "native":
            gone.remove("₹")
            rupee.append(t["family"])
        if gone:
            bad.append(f"{t['family']} ({role}) does not have: {' '.join(gone[:20])}")
    if rupee:
        note.append(f"only if you write prices: {' and '.join(dict.fromkeys(rupee))} {'have' if len(set(rupee)) > 1 else 'has'} no ₹ sign, so another font draws it.")
    if native and "native" not in b.type and any(t["font"] and set(lacks(t["font"], native) or []) for t in b.type.values()):
        script = "Malayalam" if any(0xD00 <= ord(c) <= 0xD7F for c in native) else "this script"
        bad.append(f"the brand uses {script} letters but has no `typography.native` font." + (" Bundled: Anek Malayalam, Baloo Chettan 2, Manjari." if script == "Malayalam" else " Put its .ttf file in brand/fonts and name it there."))
    if "display" in b.type and "body" in b.type and b.type["display"]["family"] == b.type["body"]["family"] and abs(int(b.type["display"]["weight"]) - int(b.type["body"]["weight"])) < 200:
        note.append("headline and body use the same font at nearly the same weight. Make the headline clearly heavier or choose another font.")
    return bad, note
