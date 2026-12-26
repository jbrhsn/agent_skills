"""Compares a cheat sheet with its facts file: every command, number and link on the page must stand in the facts,
and every question must be answerable from the page. Standard library only."""
import ast, html, operator, re
from html.parser import HTMLParser
from pathlib import Path


class Stop(Exception):
    """The message says what to do next."""


SKIP = {"script", "style", "title", "defs", "desc", "head", "template"}
VOID = {"br", "img", "input", "hr", "meta", "link", "source", "wbr", "col"}
BLOCK = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "main", "header", "footer", "aside", "article", "figure", "figcaption",
         "dt", "dd", "dl", "ol", "ul", "table", "pre", "blockquote", "text", "svg", "br", "caption", "nav"}
CODE = {"code", "kbd", "pre", "samp"}


class Page(HTMLParser):
    """Collects pages of visible text, the code pieces, and the text blocks outside code."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.closed = False
        self.stack, self.pages, self.codes, self.blocks, self.links, self.free = [], [], [], [[]], [], []

    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}
        if self.closed and self.pages and tag not in VOID and not self._in("code"):   # <b>82</b><span>475</span> is two words
            self.pages[-1].append(" ")
        self.closed = False
        if tag == "section" and "page" in a.get("class", "").split():
            self.pages.append([])
        if tag in BLOCK:
            self._break("\n")
        if tag in ("td", "th"):
            self._break("   ", False)
        for k in ("data-values", "data-labels", "data-center"):
            if a.get(k) and "num" not in a.get("data-ok", ""):
                self.handle_data(a[k].replace("|", " | ").replace("*", ""), chart=True)
                self._break("\n")
        if tag == "a" and re.match(r"https?:|mailto:", a.get("href", "")):
            self.links.append(a["href"])
        if tag in VOID:
            return
        code = tag in CODE or "data-code" in a
        if code and not self._in("code"):
            self.codes.append("")
        self.stack.append((tag, {"code": code, "skip": tag in SKIP, "num": "num" in a.get("data-ok", "")}))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        self.closed = True
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        if tag in BLOCK:
            self._break("\n")
        elif tag in ("td", "th", "i", "b", "span", "strong", "em", "tspan"):
            self.free.append(None)

    def _in(self, what):
        return any(s[1][what] for s in self.stack)

    def _break(self, mark, block=True):
        if self.pages:
            self.pages[-1].append(mark)
        self.free.append(None)
        if block and self.blocks[-1]:
            self.blocks.append([])

    def handle_data(self, data, chart=False):
        self.closed = False
        if not self.pages or self._in("skip"):
            return
        self.pages[-1].append(data if self._in("code") else re.sub(r"\s+", " ", data))
        if self._in("code"):
            self.codes[-1] += data
            self.blocks[-1].append(" ")
            return
        self.blocks[-1].append(data)
        if not self._in("num"):
            self.free.append(data)


def parse(source):
    p = Page()
    p.feed(re.sub(r"(?s)<!--.*?-->", "", source))
    p.close()
    return p


def tidy(t):
    t = re.sub(r"[ \t\r\f\v\u00a0]+", " ", t)
    return re.sub(r" ?\n[ \n]*", "\n", t).strip()


def pages(source):
    return [tidy("".join(x)) for x in parse(source).pages]


def visible(source):
    p = parse(source)
    return "\n".join(tidy("".join(x)) for x in p.pages), p


# ---------- numbers ----------
NUM = re.compile(r"(?<![\w.,])(?:\d{1,3}(?:,\d{2,3})+|\d+)(?:\.\d+)?|(?<=[A-Za-z_/₹$€£~])\d+(?:\.\d+)?|(?<!\d)\.\d+")


def numbers(text):
    text = text.translate(str.maketrans("०१२३४५६७८९൦൧൨൩൪൫൬൭൮൯", "01234567890123456789"))
    return {norm(m[0]) for m in NUM.finditer(text)}


def norm(n):
    n = n.replace(",", "")
    if "." in n:
        n = n.rstrip("0").rstrip(".")
    n = n.lstrip("0")
    return "0" + n if not n or n[0] == "." else n


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow}


def calc(expr):
    def go(n):
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            a, b = go(n.left), go(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 20 or abs(a) > 1e6):
                raise ValueError
            return OPS[type(n.op)](a, b)
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub):
            return -go(n.operand)
        raise ValueError
    return go(ast.parse(expr, mode="eval").body)


def sums(text):
    """Written calculations that do not add up: [(as written, real result)]."""
    out = []
    t = text.replace("×", "*").replace("·", "*").replace("÷", "/").replace("−", "-").replace("–", "-").replace("²", "**2").replace("\u00a0", " ")
    t = re.sub(r"(?<=\d),(?=\d{2,3}\b)", "", t)
    t = re.sub(r"(?<=\d) ?x ?(?=\d)", " * ", t)
    for m in re.finditer(r"(?<![\w.*/+-])(?<![*/+-] )((?:\( ?)*\d[\d.()*/+\- ]*[\d)]) ?[=≈] ?(-?\d+(?:\.\d+)?)( ?%)?(?! ?[*/+\-(] ?[\d(]| ?\w)", t):
        expr, res, pct = m[1], m[2], bool(m[3])
        if not re.search(r"\d ?\)* ?(\*|/|\+|-) ?\(* ?\d", expr):
            continue
        try:
            v = calc(expr)
        except (ValueError, SyntaxError, ZeroDivisionError, OverflowError, TypeError):
            continue
        places = len(res.split(".")[1]) if "." in res else 0
        options = [v, v * 100] if pct else [v]
        if all(abs(x - float(res)) > .5001 * 10 ** -places + 1e-9 for x in options):
            out.append((m[0].strip(), f"{v:.6g}"))
    return out


# ---------- the facts file ----------
class Facts:
    def __init__(self):
        self.sources, self.facts, self.questions, self.raw, self.body = {}, {}, [], "", ""


def load(path):
    if not path.is_file():
        raise Stop(f"{path.name} is missing. The facts file stands beside the page; \"cs.py new\" creates both. Write the questions and facts first.")
    f, last, part, fence = Facts(), None, "", False
    f.raw = re.sub(r"(?s)<!--.*?-->", "", path.read_text(encoding="utf-8"))
    for line in f.raw.splitlines():
        t = line.strip()
        if t.startswith("```"):
            fence = not fence
            continue
        if t.startswith("#") and not fence:
            part, last = t.lstrip("# ").lower(), None
            continue
        if not t:
            continue
        if not fence:
            m = re.match(r"[-*\s]*\**(F\d+)\**\s*\[([^\]]*)\]\**\s*:?\s*(.*)", t)
            if m and not part.startswith("left"):
                last = m[1]
                if last in f.facts:
                    f.facts[last + " (twice)"] = f.facts[last]
                f.facts[last] = [[x.strip() for x in re.split(r"[,;+ ]+", m[2]) if x.strip()], m[3]]
                continue
            m = re.match(r"[-*\s]*\**(?:Q?\d+[.:)]*|Q\d*[.:)]*|(?<=[-*] ))\**\s*(.+?\S)\s*(?:->|=>|→|>|\|)\s*(F\d+(?:[\s,;+&]+F\d+)*)\W*$", t)
            if m and part.startswith("question"):
                f.questions.append((m[1].strip(), re.findall(r"F\d+", m[2])))
                continue
            if part.startswith("question"):
                f.questions.append((re.sub(r"^[-*\s]*(Q?\d+[.:)]*)?\s*", "", t), []))
                continue
            m = re.match(r"[-*\s]*\**(S\d+)\**\s*:?\s*(.+)", t)
            if m and part.startswith("source"):
                f.sources[m[1]] = m[2].strip().strip("`<>")
                continue
        if last and not part.startswith("left") and (line[:1].isspace() or fence):
            f.facts[last][1] += "\n" + line
    f.body = "\n".join(v[1] for v in f.facts.values())
    return f


def spans(text):
    """Code pieces of one fact: `inline` and fenced or indented lines after it."""
    first, *rest = text.split("\n")
    out = [a or b for a, b in re.findall(r"``(.+?)``|`([^`]+)`", text)]
    return [x.strip() for x in out if x.strip()] + [x.strip() for x in rest if x.strip() and "`" not in x]


squash = lambda t: re.sub(r"\s+", " ", t.replace("\u00a0", " ")).strip()
plain = lambda t: t.replace("\u2212", "-")        # a typeset minus and the one on the keyboard say the same to a reader
bare = lambda t: re.sub(r"\s+", "", t)


def inside(piece, hay):
    """piece stands in hay as whole words, so HEAD~1 is not found inside HEAD~10."""
    i = hay.find(piece)
    while i >= 0:
        before, after = hay[i - 1:i], hay[i + len(piece):i + len(piece) + 1]
        if not (before.isalnum() and piece[0].isalnum()) and not (after.isalnum() and piece[-1].isalnum()):
            return True
        i = hay.find(piece, i + 1)
    return False


short = lambda t, n=60: "`" + (t if len(t) <= n else t[:n - 1] + "…") + "`"


def pairs(t):
    """{(number, the word right after it)}, such as ("3", "rows"), without plural s"""
    return {(n.replace(",", ""), u.lower().rstrip("s") or u) for n, u in re.findall(r"(?<![\w.,/])(\d[\d,]*(?:\.\d+)?)[ \u00a0\u202f]?([^\W\d_]{2,14}|%|°C|°F)(?![\w])", t)}


def check(path, source, folder):
    """(errors, notes, lines to tell the user)"""
    f, bad, notes = load(path), [], []
    name = path.name
    if not f.facts:
        return [f"{name} has no facts. Write lines like: - F1 [S1] the fact, with `commands` in backticks."], [], []
    text, page = visible(source)
    hay, digits = squash(f.body.replace("`", "")), numbers(f.body)

    # the file itself
    for k, (tags, t) in f.facts.items():
        if k.endswith("(twice)"):
            bad.append(f"{name}: {k[:-8]} is used for two facts. Give each its own number.")
            continue
        if any("?" in x for x in tags):
            bad.append(f"{name}: {k} is marked unsure ({t[:50]}). Verify it, or move it to \"Left out\" and off the page.")
        if not tags:
            bad.append(f"{name}: {k} has no source. Use [S1] for a listed source, [K] for general knowledge, [calc] for your own sum.")
        for x in tags:
            x = x.rstrip("?")
            if x.upper() not in ("K", "CALC") and x not in f.sources:
                bad.append(f"{name}: {k} names the source {x}, which is not under Sources.")
        for wrong, right in sums(t):
            bad.append(f"{name}: {k} says {wrong}, but the result is {right}.")
    for s, where in f.sources.items():
        if re.match(r"https?:", where):
            continue
        p = folder / re.split(r"\s+\(|\s+-\s", where)[0]
        if not p.is_file() or p.suffix.lower() not in (".md", ".txt", ".html", ".csv", ".json", ".srt", ".vtt", ".tex", ".rst"):
            continue
        body = html.unescape(p.read_text(encoding="utf-8", errors="replace")).replace("`", "")
        sq, nums = squash(body), numbers(body)
        for k, (tags, t) in f.facts.items():
            if tags != [s]:
                continue
            for c in spans(t):
                if not inside(squash(c), sq):
                    bad.append(f"{name}: {k} has {short(c)} from {s}, but {p.name} does not contain it. Copy it exactly, or tag the fact with its real source.")
            for v in sorted(numbers(re.sub(r"`[^`]*`", " ", t)) - nums):
                bad.append(f"{name}: {k} has the number {v} from {s}, but {p.name} does not contain it. Correct it, or tag your own sum [{s} calc].")

    # page against facts
    seen = set()
    for c in page.codes:
        for line in filter(None, map(squash, c.split("\n"))):
            if line in seen:
                continue
            seen.add(line)
            said = re.match(r"(.*\S)\s+(?:--|#|//)\s+(.+)$", line)          # a correct line with a remark after it
            if said and inside(said[1], hay) and numbers(said[2]) <= digits:
                continue
            if re.search(r"[“”‘’–—…\u2212]", line) and line not in hay:
                bad.append(f"{short(line)} has typographic quotes or dashes. A reader who copies it gets an error. Use plain ' \" and -.")
            elif not inside(line, hay) and bare(line) not in bare(hay):
                near = close(line, f)
                bad.append(f"{short(line)} is on the page but not in {name}." + (f" The facts have {short(near)}." if near else " Add the fact with its source, or remove it."))
    chunks = []
    for x in page.free:                       # pieces of running text, split at every element
        if x is None:
            chunks.append("")
        elif chunks:
            chunks[-1] += x
        else:
            chunks.append(x)
    loose, odd = [], set()
    for c in chunks:
        c = c.strip()
        if not c or re.fullmatch(r"(?i)(?:(?:page|step|no\.?|#)\s*)?\d{1,2}\s*(?:(?:/|of|–|-)\s*\d{1,2})?[.):]?", c) and numbers(c) and max(map(float, numbers(c))) <= 12:
            loose += [n for n in numbers(c) if n not in digits] if c else []
            continue
        for n in numbers(c):
            if n not in digits and (n, c) not in odd:
                odd.add((n, c))
    for n, c in sorted(odd)[:12]:
        bad.append(f"the number {n} (\"{c[:46].strip()}\") is on the page but not in {name}. Correct it, or add the fact with its source.")
    if [n for n in loose if float(n) > 4 or n not in map(str, range(1, 13))]:
        notes.append(f"lone small numbers were taken as step or page numbers: {', '.join(sorted(set(loose), key=float))}. If one of them is a fact, add it to {name}.")
    # a true number beside the wrong unit: "9 rows" when the facts only know 2, 3 and 4 rows
    known, said = pairs(f.body.replace("`", "")), set()
    for b in page.blocks:
        for n, unit in pairs(tidy("".join(b))):
            twins = sorted(x for x, u in known if u == unit)
            if twins and n not in twins and n in digits and (n, unit) not in said:
                said.add((n, unit))
                notes.append(f"the page says \"{n} {unit}\", but {name} only has {', '.join(twins[:4])} with that word. Is it right?")
    for b in page.blocks:
        for wrong, right in sums(tidy("".join(b)).replace("\n", " ")):
            bad.append(f"the page says {wrong}, but the result is {right}.")
    everything = f.raw + text
    for u in dict.fromkeys(page.links):
        if u.rstrip("/") not in f.raw:
            bad.append(f"the link {u[:80]} is not in {name}. Never guess an address; add it with its source or remove it.")

    # questions against the page
    if not f.questions:
        bad.append(f"{name} has no questions. Write what readers will look up: - Q1 How do I ...? > F1 F2")
    used, words = set(), squash(text)
    shown, tight = numbers(text), plain(bare(words))
    for i, (q, ids) in enumerate(f.questions, 1):
        if not ids:
            bad.append(f"{name}: question {i} (\"{q[:50]}\") names no fact. Write > F1 after it, or drop the question.")
        for k in ids:
            used.add(k)
            if k not in f.facts:
                bad.append(f"{name}: question {i} needs {k}, which does not exist.")
                continue
            lost = [c for c in spans(f.facts[k][1]) if plain(bare(c)) not in tight]
            for c in lost[:]:                              # RANK() is on the page when RANK is; LAG(amount) nearly
                call = re.fullmatch(r"([A-Za-z_][\w.]*)\((.*)\)", c)
                if call and inside(call[1], words):
                    lost.remove(c)
                    if call[2]:
                        notes.append(f"question {i}: the page shows {call[1]}, {k} has {short(c)}. Can a reader use it without the part in brackets?")
            if lost and len(lost) == len(spans(f.facts[k][1])):
                bad.append(f"question {i} (\"{q[:50]}\") cannot be answered: {short(lost[0])} from {k} is not on the page.")
            elif lost:
                notes.append(f"question {i}: {k} also has {short(lost[0])}, which is not on the page. Needed?")
            gone = sorted(numbers(re.sub(r"`[^`]*`", " ", f.facts[k][1])) - shown)
            if gone:
                notes.append(f"question {i} (\"{q[:40]}\"): {k} has {', '.join(gone[:4])}, which the page does not show. Can it still be answered?")
    if 0 < len(f.questions) < 6:
        notes.append(f"only {len(f.questions)} questions. A sheet people keep usually answers 8 to 20. Is this one point? Then an infographic fits better.")
    idle = [k for k in f.facts if k not in used and "twice" not in k]
    if idle:
        notes.append(f"no question needs {', '.join(idle[:8])}. Cut them, or write the question they answer.")
    k = [x for x, (tags, _) in f.facts.items() if any(t.upper().startswith("K") for t in tags)]
    told = [f"Facts: {len(f.facts)}. Questions: {len(f.questions)}." + (f" From general knowledge, tell the user: {', '.join(k)}." if k else " All from the given sources.")]
    return bad, notes, told


def close(line, f):
    import difflib
    pool = [squash(c) for _, t in f.facts.values() for c in spans(t)]
    hit = difflib.get_close_matches(line, pool, 1, .6)
    return hit[0] if hit else None
