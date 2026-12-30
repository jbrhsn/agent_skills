"""Plans, draws and checks a learning module of learning.md, examples.md and practice.md. Python 3.9 or newer, standard library only.

  chapter.py start FOLDER [--from FILE ...]   look at what is there, keep a copy, write visuals/plan.json to fill in
  chapter.py plan FOLDER                      check the plan and calculate its cases, before writing
  chapter.py draw FOLDER                      draw the visuals of the plan and one overview of all
  chapter.py seen FOLDER NUMBER               confirm that you looked at the overview: the number stands at its bottom
  chapter.py check FOLDER                     check the finished files, then lead through the second reader;
                                              at the end it prints what belongs in the reply
  chapter.py next FOLDER                      where things stand and what comes next
  chapter.py things WORD ...                  names of objects to draw
  chapter.py clean FOLDER                     after the user's yes: remove _work

FIX must go. CHECK needs a correction or a reason.
"""
import argparse
import ast
import glob
import hashlib
import html
import json
import keyword
import math
import operator
import os
import re
import shutil
import subprocess
import sys
import textwrap
import xml.dom.minidom

sys.dont_write_bytecode = True
if sys.version_info < (3, 9):
    sys.exit("ERROR: Python 3.9 or newer is needed")
import browser_setup  # noqa: E402
import pictures  # noqa: E402

FILES = ("learning.md", "examples.md", "practice.md")
ME = os.path.relpath(os.path.abspath(__file__))
if ME.startswith(".."):
    ME = os.path.abspath(__file__)
BLOCK = re.compile(r"<!-- (brief|task)\b.*?<!-- /\1 -->", re.S)
STALE = ("introduction", "overview", "summary", "conclusion", "core concepts", "key concepts", "background", "junior", "senior", "beginner", "advanced", "recap")


def die(t):
    sys.exit("ERROR: " + t)


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def write(p, t):
    os.makedirs(os.path.dirname(p) or ".", exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(t)


def digest(t):
    return hashlib.sha256(t.encode()).hexdigest()[:12]


LISTS = ("claims", "covers", "notes_answered", "facts", "replies", "stages", "cases", "examples", "practice", "visuals")


def shape(p):
    """Objects where objects belong, lists where lists belong. Everything after this may rely on it."""
    if not isinstance(p, dict):
        return ["the plan must be one object: { ... }"]
    out = []
    hint = lambda v: isinstance(v, str) and v.strip().startswith("<") and v.strip().endswith(">")

    def clean(v):
        """The hints of the template, <...>, count as not filled in; entries made of hints only are dropped."""
        if isinstance(v, dict):
            return {k: clean(x) for k, x in v.items() if not hint(x)}
        if isinstance(v, list):
            return [y for y in (clean(x) for x in v if not hint(x)) if not isinstance(y, dict) or any(z not in ("", None, [], {}) for z in y.values())]
        return v
    p.pop("skills", None)                                   # fields of older plans
    for t in p["practice"] if isinstance(p.get("practice"), list) else ():
        if isinstance(t, dict):
            t.pop("needs", None)
    for k in list(p):
        p[k] = "" if hint(p[k]) else clean(p[k])

    def plain(v):
        return v is None or isinstance(v, (str, int, float))
    for k in ("reader", "story", "hardest", "remember", "tables"):
        if p.get(k) is None:
            p[k] = {}
        elif not isinstance(p[k], dict):
            out.append(f"{k}: must be an object, {{ ... }}")
        elif k in ("reader", "story", "hardest"):
            out += [f"{k}.{a}: must be a text or a number" for a, v in p[k].items() if not plain(v)]
    objects = {k: p for k in LISTS}
    if isinstance(p.get("remember"), dict):
        objects["items"] = p["remember"]
        if not plain(p["remember"].get("picture")):
            out.append("remember.picture: must be the name of a visual")
    for k, where in objects.items():
        if where.get(k) in (None, ""):
            where[k] = []
        if not isinstance(where[k], list):
            out.append(f"{k}: must be a list, [ {{ ... }}, ... ]")
            continue
        for i, x in enumerate(where[k], 1):
            if not isinstance(x, dict):
                out.append(f"{k}, entry {i}: must be an object with fields, {{ ... }}")
                continue
            for a, v in x.items():
                if k == "visuals" and a not in ("name", "in", "shows", "alt"):
                    continue
                if a in ("trap", "traps"):
                    v = [v] if isinstance(v, dict) else v or []
                    if not isinstance(v, list) or not all(isinstance(q, dict) and all(plain(z) for z in q.values()) for q in v):
                        out.append(f'{k}, entry {i}: `traps` must be [{{"forgets": "...", "calc": "..."}}]')
                elif not plain(v):
                    out.append(f"{k}, entry {i}: `{a}` must be a text or a number")
                elif k in ("covers", "claims", "notes_answered", "visuals", "items") and v is not None and not isinstance(v, str):
                    x[a] = str(v)
    for k in ("added", "reader_runs", "tell_the_user"):
        if p.get(k) in (None, ""):
            p[k] = None if k == "added" else []
        elif not isinstance(p[k], list) or not all(isinstance(x, str) or isinstance(x, dict) and all(plain(q) for q in x.values()) for x in p[k]):
            out.append(f"{k}: must be a list of texts or of objects with texts")
    for k in ("goal", "claims_none", "cases_none"):
        if not plain(p.get(k)):
            out.append(f"{k}: must be a text")
    return out


class Job:
    def __init__(self, folder):
        self.dir = folder.rstrip("/")
        self.work = os.path.join(self.dir, "_work")
        self.plan_path = os.path.join(self.dir, "visuals", "plan.json")
        self.state_path = os.path.join(self.work, "state.json")

    def make_work(self):
        """The folder for work files. It ignores itself in Git."""
        write(os.path.join(self.work, ".gitignore"), "*\n")

    def path(self, *a):
        return os.path.join(self.dir, *a)

    def plan(self):
        if not os.path.exists(self.plan_path):
            die(f"there is no plan. Begin with: python3 {ME} start {self.dir}")
        try:
            p = json.loads(read(self.plan_path))
        except ValueError as e:
            die(f"{self.plan_path} is not valid JSON: {e}. A quotation mark inside a text must be written as \\\"")
        wrong = shape(p)
        if wrong:
            print("\n".join("FIX    " + w for w in wrong[:12]))
            die(f"the plan has another form than assets/plan.json expects. Correct {self.plan_path} and run the command again")
        for c in p["cases"]:            # one form for later: a list `traps`
            c["traps"] = [t for key in ("trap", "traps") for t in ([c[key]] if isinstance(c.get(key), dict) else c.get(key) or []) if t]
        for g, key in (("claims", "says"), ("examples", "title"), ("practice", "title"), ("covers", "item"), ("facts", "fact"), ("visuals", "name")):
            for x in p[g]:
                x.setdefault(key, "")
        return p

    @property
    def state(self):
        return json.loads(read(self.state_path)) if os.path.exists(self.state_path) else {}

    def save(self, **k):
        write(self.state_path, json.dumps({**self.state, **k}, indent=1, ensure_ascii=False))


# ---------- what is there ----------
FENCE = re.compile(r"^[ \t]*(`{3,}|~{3,})[^\n]*\n.*?^[ \t]*\1[`~]*[ \t]*$", re.S | re.M)


def no_code(t):
    return FENCE.sub(" ", t)


def strip_comments(t):
    return re.sub(r"<!--.*?-->", "", t, flags=re.S)


def learner_text(name, t):
    """Lines the learner wrote: they must survive word for word."""
    out = []
    m = re.search(r"^## My notes\s*$(.*?)(?=^## |^---\s*$|\Z)", t, re.S | re.M)
    if m:
        out += [l.strip() for l in strip_comments(m.group(1)).splitlines() if l.strip()]
    out += [l.strip().lstrip("> ") for l in t.splitlines() if re.match(r"^\s*>?\s*(my )?(note|question|remark)\b.*:", l, re.I)]
    for label in ("My result", "My annotation", "My answer", "My attempt", "What I actually did", "What broke", "What actually happened"):
        for m in re.finditer(rf"^\*\*{label}[^*\n]*\*\*(.*?)(?=^\*\*|^## |^---\s*$|^<|\Z)", t, re.S | re.M):
            out += [l.strip() for l in strip_comments(m.group(1)).splitlines() if l.strip()]
    return list(dict.fromkeys(out))


def units(t):
    """The single statements of an older chapter or of notes."""
    t = strip_comments(re.sub(r"\A---\n.*?\n---\n", "", t, flags=re.S))
    t = re.sub(r"^## (My notes|Sources).*?(?=^## |\Z)", "", t, flags=re.S | re.M)
    out = []
    for l in t.splitlines():
        l = l.strip()
        if not l or l.startswith("#") or l == "---" or re.match(r"^> .*(chapter \d+ of \d+|note:)", l, re.I):
            continue
        l = re.sub(r"^([-*+]|\d+\.)\s+", "", l)
        if len(l.split()) < 4 and not re.search(r"\d|[:=]", l):         # a heading without its mark
            continue
        out += [l] if len(l) < 170 else [x for x in re.split(r"(?<=[.!?])\s+(?=[A-Z])", l) if x]
    return out


def pretty(o):
    """One line for each entry, so that the plan stays short to read."""
    row = lambda v: json.dumps(v, ensure_ascii=False)
    return "{\n" + ",\n".join(f' {row(k)}: ' + ("[\n" + ",\n".join("  " + row(x) for x in v) + "\n ]" if isinstance(v, list) and v and isinstance(v[0], dict) else row(v)) for k, v in o.items()) + "\n}\n"


def start(job, sources, here=False):
    if os.path.exists(job.plan_path):
        die(f"{job.plan_path} exists already. Go on with: python3 {ME} next {job.dir}")
    before = {f: read(job.path(f)) for f in FILES if os.path.exists(job.path(f))}
    for s in sources:
        if not os.path.isfile(s):
            die(f"--from {s}: there is no such file")
        if not here and os.path.realpath(os.path.dirname(s) or ".") == os.path.realpath(job.dir):
            die(f"the module would lie beside {os.path.basename(s)}. Give the folder that the request names, such as {os.path.join(job.dir, 'NAME')}. Really this one: add --here")
    old = before.get("learning.md", "")
    brief = re.search(r"<!-- brief.*?-->\n(.*?)\n<!-- /brief -->", old, re.S)
    kind = "repository chapter" if brief or re.search(r"^## Brief", old, re.M) else "rewrite" if len(units(old)) > 3 else "new"
    covers, notes = [], [l for f, t in before.items() for l in learner_text(f, t)]
    if kind == "repository chapter":
        b = brief.group(1) if brief else old.split("## Brief", 1)[1]
        for l in b.splitlines():
            m = re.match(r"^\s*(?:[-*]|\d+\.)\s+\*\*(.+?)\*\*(.*)", l)
            if m and not re.match(r"(junior|senior|expert|architect)", m.group(1), re.I):
                covers.append({"item": (m.group(1) + m.group(2)).strip(), "from": "brief"})
            m = re.match(r"^\*\*(Typical mistake|You are done when|Completion check):\*\*\s*(.+)", l)
            if m:
                covers.append({"item": f"{m.group(1)}: {m.group(2)}", "from": "brief"})
    elif kind == "rewrite":
        covers = [{"item": u, "from": "old chapter"} for u in units(old)]
    for s in sources:
        covers += [{"item": u, "from": os.path.basename(s)} for u in units(read(s))]
    for i, c in enumerate(covers):
        c["in_lesson"] = "<after writing: some words of learning.md that teach it, copied exactly. Not needed: replace in_lesson by left_out with the reason>" if not i else ""
    job.make_work()
    for f, t in before.items():
        write(os.path.join(job.work, "before", f), t)
    base = json.loads(read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "plan.json")))
    base["covers"] = covers or base["covers"]
    base["notes_answered"] = [{"note": n, "in_lesson": "<after writing: the words of learning.md that answer it, copied exactly, or left_out with the reason>" if not i else ""} for i, n in enumerate(notes)]
    write(job.plan_path, pretty(base))
    front = re.match(r"---\n.*?\n---\n", old, re.S)
    job.save(kind=kind, notes=notes, before={f: digest(t) for f, t in before.items()}, front=front.group(0) if front else "", sources=[os.path.abspath(s) for s in sources])
    print(f"{job.dir}: {kind}. Copy of what was there: {job.work}/before/" if before else f"{job.dir}: new module")
    if notes:
        print("The learner wrote this. It stays word for word, and the lesson answers what is a question or a result:")
        print("\n".join("  " + n for n in notes))
    if kind == "repository chapter":
        print("The brief and the planned tasks between <!-- ... --> marks stay unchanged. Write around them (references/files.md).")
    if kind == "rewrite":
        print("Every statement of the old chapter is in `covers`. Doubt its figures and studies too: `claims`.")
    print(f"The three files belong into {os.path.abspath(job.dir)}/. Does the request name this folder?")
    print(f"\nNow fill in {job.plan_path} (each <...> is a hint: replace it, or leave it where it does not apply), then: python3 {ME} plan {job.dir}")


# ---------- calculated cases ----------
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.Pow: operator.pow, ast.USub: operator.neg, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod}
FUN = {"sqrt": math.sqrt, "round": round, "min": min, "max": max, "abs": abs, "log": math.log, "ceil": math.ceil, "floor": math.floor}


def calc(expr, tables):
    """A sum such as time(15 + 10) + 3 - 2, where `time` is a table of steps: [[20, 3], [45, 2], [null, 0]]."""
    def look(name, v):
        for row in tables[name]:
            if row[0] is None or v <= row[0]:
                return row[1]
        raise ValueError(f"{v:g} is above the last step of table {name}; end it with [null, ...]")

    def go(n):
        if isinstance(n, ast.Expression):
            return go(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)):
            return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            return OPS[type(n.op)](go(n.left), go(n.right))
        if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
            return OPS[type(n.op)](go(n.operand))
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Name):
            a = [go(x) for x in n.args]
            if n.func.id in tables:
                return look(n.func.id, a[0])
            if n.func.id in FUN:
                return FUN[n.func.id](*a)
            raise ValueError(f'"{n.func.id}" is neither a table nor one of {", ".join(FUN)}')
        raise ValueError("only numbers, + - * / **, brackets, tables and " + ", ".join(FUN))
    return go(ast.parse(str(expr), mode="eval"))


def same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= max(1e-9, abs(a) * .005)
    return str(a).strip().lower() == str(b).strip().lower()


def show(v):
    if isinstance(v, float):
        v = round(v, 9)
        if v == int(v):
            v = int(v)
        elif abs(v) >= 1000:
            return f"{v:,.1f}".replace(",", "")
    return f"{v:,.4g}" if isinstance(v, float) and v != int(v) else f"{int(v)}" if isinstance(v, (int, float)) else str(v)


def cases(p, fix, note):
    tables, lines = p.get("tables") or {}, []
    for n, t in tables.items():
        if not n.isidentifier() or keyword.iskeyword(n):
            fix.append(f'tables.{n}: this name can\'t be used in a sum. Take one plain word, such as {n.strip("_ -").split(" ")[0].split("-")[0]}_table')
            return lines
        if not isinstance(t, list) or not all(isinstance(r, list) and len(r) == 2 for r in t):
            fix.append(f"tables.{n}: a table is a list of [up to, result], the last one [null, result]")
            return lines
        if FUN.get(n):
            fix.append(f"tables.{n}: this name belongs to a function, choose another")
    cs = p.get("cases")
    if not cs:
        if not p.get("cases_none"):
            fix.append("cases: list every example and task whose result follows from numbers or rules, also those in the text. None at all: put the reason into `cases_none`")
        return lines
    for i, c in enumerate(cs, 1):
        n = c.get("name") or f"case {i}"
        if c.get("in") not in FILES:
            fix.append(f'case "{n}": `in` must be one of {", ".join(FILES)}')
        try:
            v = calc(c.get("calc", ""), tables)
        except (ValueError, SyntaxError, ZeroDivisionError, TypeError, KeyError) as e:
            fix.append(f'case "{n}": cannot calculate "{c.get("calc", "")}": {e}')
            continue
        r = v
        if c.get("then"):
            if c["then"] not in tables:
                fix.append(f'case "{n}": `then` names the table "{c["then"]}", which does not exist')
                continue
            r = calc(f'{c["then"]}({v!r})', tables)
        s = f"  {n}: {c['calc']} = {show(v)}" + (f" -> {r}" if c.get("then") else "")
        if "answer" not in c:
            fix.append(f'case "{n}": give the `answer` you will write. Calculated: {show(v)}')
        elif not same(c["answer"], v) and not same(c["answer"], r):
            fix.append(f'case "{n}": you say {c["answer"]}, the calculation says {show(v)}' + (f", that is {r}" if c.get("then") else ""))
        if c.get("then") and c.get("result") is not None and not same(c["result"], r):
            fix.append(f'case "{n}": you say {c["result"]}, the table says {r}')
        c["_wrong"] = []
        for t in c["traps"]:
            try:
                w = calc(t.get("calc", ""), tables)
                wr = calc(f'{c["then"]}({w!r})', tables) if c.get("then") else w
                c["_wrong"] += [w, wr]
                if w == v or isinstance(w, (int, float)) and isinstance(v, (int, float)) and abs(w - v) < 1e-9:
                    fix.append(f'case "{n}": forgetting "{t.get("forgets", "the rule")}" gives the same result, {show(v)}. The case does not show why the rule matters: choose other numbers')
                elif c.get("then") and same(wr, r):
                    note.append(f'case "{n}": the mistake changes {show(v)} to {show(w)}, but the outcome stays "{r}". Stronger numbers would change the outcome too')
                s += f"   | with the mistake: {show(w)}" + (f" -> {wr}" if c.get("then") else "")
            except (ValueError, SyntaxError, ZeroDivisionError, TypeError, KeyError) as e:
                fix.append(f'case "{n}", trap: cannot calculate "{t.get("calc", "")}": {e}')
        lines.append(s)
    if not any(c["traps"] for c in cs):
        note.append("cases: no case has a `trap`. If there is a rule that people forget, show one case where forgetting it changes the result")
    return lines


# ---------- the plan ----------
def blank(v):
    return v in (None, "", [], {}) or (isinstance(v, str) and (v.strip().startswith("<") or not v.strip()))


def check_plan(job, p):
    fix, note = [], []
    st = job.state
    kinds = {v["name"]: {k for q in (v.get("panels") if isinstance(v.get("panels"), list) else [v]) if isinstance(q, dict) for k in pictures.KINDS if q.get(k)} for v in p["visuals"]}

    def fields(name, keys, why):
        d = p.get(name)
        if not isinstance(d, dict):
            fix.append(f"{name}: is missing")
            return
        for k in keys:
            if blank(d.get(k)):
                fix.append(f"{name}.{k}: {why.get(k, 'fill it in')}")
    fields("reader", ("who", "knows", "minutes"), {"who": "what the request says about this reader. Only if it says nothing: a curious 15-year-old", "knows": "what need not be explained", "minutes": "how long the lesson may take to read"})
    if blank(p.get("goal")):
        fix.append("goal: what can the reader do afterwards?")
    fields("story", ("who", "opening", "goes_wrong", "wrong_guess", "real_reason", "ending"),
           {"goes_wrong": "the mistake or riddle that is visible in the first scene", "wrong_guess": "what the person first believes is the cause. The reader should believe it too, until the lesson shows otherwise", "real_reason": "the ONE cause, hidden from the person at first: this is the main idea of the chapter", "ending": "what the same person DOES differently in the same situation, because of the idea"})
    fields("hardest", ("step", "small_case", "limit", "picture"), {"picture": "the `name` of the visual that shows the small case","step": "the step that most explanations only claim", "small_case": "a tiny version with small numbers or few things that the reader can solve by hand", "limit": "where the small case or the comparison stops being true"})
    cl = p.get("claims")
    if not cl and blank(p.get("claims_none")):
        fix.append("claims: list what the request, the notes, the brief or the old chapter states as a fact (figures, studies, \"as I understand it...\", limits). Nothing: say so in `claims_none`")
    for c in cl or []:
        if c.get("verdict") not in ("true", "wrong", "contradiction", "unchecked"):
            fix.append(f'claim "{str(c.get("says"))[:50]}": `verdict` is true, wrong, contradiction or unchecked')
        elif c["verdict"] in ("wrong", "contradiction") and blank(c.get("instead")):
            fix.append(f'claim "{str(c.get("says"))[:50]}": say in `instead` what the lesson says about it')
    if st.get("sources") and p.get("added") is None:
        fix.append("added: list every rule or fact that is not in the material you were given, [] if there is none")
    stages = p.get("stages") or []
    if len(stages) < 3:
        fix.append("stages: at least three, in the order in which the reader needs them")
    for i, s in enumerate(stages, 1):
        for k in ("question", "idea"):
            if blank(s.get(k)):
                fix.append(f"stage {i}: `{k}` is missing")
    if sum(not blank(s.get("guess")) for s in stages) < 2:
        fix.append("stages: at least two need a `guess`, a question the reader answers before you do")
    likes = [s["like"] for s in stages if not blank(s.get("like"))]
    if not likes:
        note.append("stages: no `like`. An abstract idea needs one comparison with something familiar")
    if len(likes) > 4:
        note.append(f"stages: {len(likes)} different comparisons compete for memory. Keep the two or three strongest")
    for x in p.get("reader_runs") or []:
        if not isinstance(x, dict) or blank(x.get("tried")):
            fix.append(f'reader_runs "{str(x.get("what") if isinstance(x, dict) else x)[:50]}": run the code on a small nasty sample (empty part, unusual start, nesting) and write into `tried` what came out. You can\'t run it: say so there, and in `tell_the_user`')
    r = p.get("remember") or {}
    items = r.get("items") or []
    if not 3 <= len(items) <= 5 or any(blank(x.get("word")) or blank(x.get("means")) for x in items):
        fix.append("remember.items: 3 to 5 pairs of `word` and `means`. They are the picture to remember and come back in all three files")
    vs = p.get("visuals") or []
    names = [v.get("name") for v in vs]
    if len(vs) < 4:
        fix.append(f"visuals: {len(vs)} so far. A module needs about one for each stage, and at least one in examples.md or practice.md")
    if r.get("picture") not in names:
        fix.append("remember.picture: the `name` of the visual that shows the items to remember")
    for v in vs:
        n = v.get("name") or "?"
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", n):
            fix.append(f'visual "{n}": `name` has only small letters, digits and hyphens')
        if names.count(n) > 1:
            fix.append(f'visual "{n}": this name is used twice')
        if v.get("in") not in FILES:
            fix.append(f'visual "{n}": `in` must be one of {", ".join(FILES)}')
        for k, w in (("shows", "what the reader sees here that the text alone does not give"), ("alt", "the content in one or two sentences, for a reader who cannot see it")):
            if blank(v.get(k)):
                fix.append(f'visual "{n}": `{k}` is missing: {w}')
    if vs and not any(v.get("in") in FILES[1:] for v in vs):
        fix.append("visuals: none is in examples.md or practice.md")
    cards = [v.get("name") for v in vs if any(k in q for q in (v.get("panels") or [v]) for k in ("steps", "ladder"))]
    if len(vs) >= 4 and len(cards) > len(vs) / 2:
        note.append(f"visuals: {', '.join(map(str, cards))} are cards with text. Show more of the thing itself: scene, plane, scale, sum, page, talk")
    if vs and not any("scene" in q or "plane" in q for v in vs for q in (v.get("panels") or [v])):
        note.append("visuals: no scene and no plane. The opening mistake or the comparison is usually worth one")
    h = p["hardest"].get("picture")
    if not blank(h):
        if h not in kinds:
            fix.append(f'hardest.picture: there is no visual "{h}"')
        elif kinds[h] and not kinds[h] - {"steps", "ladder", "talk"}:
            fix.append(f'hardest.picture: "{h}" is only cards with words. Show the small case itself: scene, plane, scale, sum, bars, page or grid')
    key = next((v for v in vs if v["name"] and v["name"] == r.get("picture")), None)
    if key and isinstance(key.get("steps"), list) and sum(isinstance(q, dict) and bool(q.get("draw")) for q in key["steps"]) < 2:
        fix.append(f'visual "{key["name"]}" is the picture to remember, but its cards are only symbols. At least two of them show what happens, with `draw` (references/pictures.md, steps)')
    if blank(r.get("forgotten")):
        fix.append("remember.forgotten: the step or condition that people forget most, in the words that stand in the picture to remember")
    elif key and flat(r["forgotten"]) not in flat(json.dumps({k: v for k, v in key.items() if k not in ("alt", "shows")}, ensure_ascii=False)):
        fix.append(f'remember.forgotten: "{r["forgotten"]}" does not stand in the visual "{key["name"]}". What people forget most must be in the picture they remember')
    if not p["facts"]:
        note.append("facts: empty. An invented case with a day, a time or a number? List it before you write, complete, one entry for each fact")
    for x in p["facts"]:
        if blank(x.get("fact")) or blank(x.get("words")):
            fix.append(f'facts "{str(x.get("fact"))[:50]}": needs `fact` (the whole truth, with its numbers) and `words` (names to find it by, such as "Sam, handover")')
    rep = p["replies"]
    if rep and (len(rep) < 4 or not any(x.get("reader_wrong") for x in rep)):
        fix.append('replies: at least four, one of them with "reader_wrong": true, where the other person is right and the reader was mistaken')
    ex, pr = p.get("examples") or [], p.get("practice") or []
    if len(ex) < 3:
        fix.append("examples: at least three, each with a side the lesson did not show")
    if ex and not any(e.get("goes_wrong") for e in ex):
        fix.append("examples: none has \"goes_wrong\": true. Show one where somebody makes the mistake or where the method meets its limit")
    for e in ex:
        if blank(e.get("new_side")):
            fix.append(f'example "{e.get("title")}": `new_side` says what it shows that the lesson does not')
    if len(pr) < 3 and st.get("kind") != "repository chapter":
        fix.append("practice: at least three tasks, the last one being the reader's own goal as a whole")
    for t in pr:
        for k, w in (("trains", "the rule or step of the lesson that this task trains"), ("new", "how it differs from every case in the lesson"), ("kind", "decide, predict, find the mistake, make, explain or for real")):
            if blank(t.get(k)):
                fix.append(f'task "{t.get("title")}": `{k}` is missing: {w}')
    if len({t.get("kind") for t in pr}) < min(2, len(pr)):
        note.append("practice: all tasks are of one kind. Mix deciding, finding a mistake, making, explaining")
    long = lambda v: set(re.findall(r"[^\W\d_]{4,}", flat(json.dumps(v, ensure_ascii=False))))
    if not blank(r.get("forgotten")) and pr and long(r["forgotten"]) and not any(long(r["forgotten"]) & long([t.get("trains"), t.get("title"), t.get("new")]) for t in pr):
        note.append(f'practice: no task `trains` "{r["forgotten"]}", which you say people forget most. Does one of them?')
    lines = cases(p, fix, note)
    num = lambda c: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", str(c.get("calc", "")))]
    for c in (c for c in p["cases"] if c.get("in") == "practice.md"):
        for o in (o for o in p["cases"] if o.get("in") == "learning.md"):
            a, b = num(c), num(o)
            if a and same(c.get("answer"), o.get("answer")) and sum(x in b for x in a) * 2 >= len(a):
                (note if p.get("tables") else fix).append(f'case "{c.get("name")}" has the answer of "{o.get("name")}" in the lesson, {c.get("answer")}, and nearly the same numbers. The reader can copy it: change the situation, not only a digit')
                break
    return fix, note, lines


def report(fix, note):
    for f in fix:
        print("FIX    " + f)
    for n in note:
        print("CHECK  " + n)


# ---------- drawing ----------
SEE = """
const out=[];const root=document.querySelector('svg');const R=root.getBoundingClientRect();
const T=[...root.querySelectorAll('text')].filter(t=>t.textContent.trim());const b=T.map(t=>t.getBoundingClientRect());
const q=t=>'"'+t.textContent.trim().replace(/\\s+/g,' ').slice(0,40)+'"';const k=R.width/((root.viewBox.baseVal&&root.viewBox.baseVal.width)||R.width);
T.forEach((t,i)=>{const r=b[i];
if(r.left<R.left-1||r.right>R.right+1||r.top<R.top-2||r.bottom>R.bottom+2)out.push('text is cut off at the edge: '+q(t));
const f=parseFloat(getComputedStyle(t).fontSize)*k;if(f<12.5)out.push('text is too small ('+f.toFixed(0)+' px, at least 13 at a width of 760): '+q(t));
for(let j=i+1;j<T.length;j++){const o=b[j];const w=Math.min(r.right,o.right)-Math.max(r.left,o.left),h=Math.min(r.bottom,o.bottom)-Math.max(r.top,o.top);
if(w>3&&h>Math.min(r.height,o.height)*.35)out.push('texts lie on each other: '+q(t)+' and '+q(T[j]))}});
if(OWN){root.querySelectorAll('path,line,polyline,circle').forEach(e=>{const s=getComputedStyle(e);if(s.stroke==='none'||!e.getTotalLength)return;let m;try{m=e.getScreenCTM()}catch(_){return}
const L=e.getTotalLength();for(let d=0;d<=L;d+=6){const p=e.getPointAtLength(d).matrixTransform(m);for(let i=0;i<T.length;i++){const r=b[i];
if(p.x>r.left+3&&p.x<r.right-3&&p.y>r.top+4&&p.y<r.bottom-4&&(e.compareDocumentPosition(T[i])&2)){out.push('a line runs through the text '+q(T[i]));d=L;break}}}});
root.querySelectorAll('rect').forEach(e=>{const c=e.getBoundingClientRect();T.forEach((t,i)=>{const r=b[i],cy=(r.top+r.bottom)/2;if(c.width>30&&cy>c.top&&cy<c.bottom&&r.left<c.right-2&&r.right>c.left+2&&(r.left<c.left-1||r.right>c.right+1))out.push('text sticks out of its box: '+q(t))})})}
document.getElementById('o').textContent=JSON.stringify([...new Set(out)]);
"""


def browser():
    b = browser_setup.find_browser()
    if not b:
        die("the visuals cannot be looked at: " + browser_setup.missing())
    return b


def chrome(*a):
    return subprocess.run([browser(), "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", "--allow-file-access-from-files", *a], capture_output=True, text=True, timeout=120).stdout


def look(job, path, own):
    """What a browser sees: overlaps, cut-off and small text."""
    raw = read(path)
    try:
        xml.dom.minidom.parseString(raw.encode())
    except Exception as e:
        return [f"is not a valid SVG file: {e}"]
    raw = re.sub(r"<\?xml.*?\?>|<!DOCTYPE.*?>", "", raw, flags=re.S)
    page = os.path.join(job.work, "_look.html")
    write(page, f'<meta charset="utf-8"><style>body{{margin:0}}svg{{width:760px;height:auto;display:block}}</style>{raw}<pre id="o"></pre><script>const OWN={"true" if own else "false"};{SEE}</script>')
    m = re.search(r'<pre id="o">(.*?)</pre>', chrome("--dump-dom", "file://" + os.path.abspath(page)), re.S)
    os.remove(page)
    return json.loads(html.unescape(m.group(1))) if m and m.group(1) else ["could not be measured"]


def height(path):
    m = re.search(r'viewBox="[\d.\-]+[ ,]+[\d.\-]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', read(path))
    return 760 * float(m.group(2)) / float(m.group(1)) if m else 480


def visuals_hash(job):
    return digest("".join(os.path.basename(f) + read(f) for f in sorted(glob.glob(job.path("visuals", "*.svg")))))


def overview(job, files):
    """All visuals in one picture of at most about 1540 px, with a number at the bottom that proves it was opened."""
    n = str(int(visuals_hash(job), 16) % 9000 + 1000)
    cols, tall = [[], []] if len(files) > 2 else [[]], [0] * (2 if len(files) > 2 else 1)
    for f in files:
        i = tall.index(min(tall))
        cols[i].append(f)
        tall[i] += height(f) * .97 + 34
    page, png = os.path.join(job.work, "_all.html"), os.path.join(job.work, "overview.png")
    write(page, '<meta charset="utf-8"><body style="margin:8px;background:#fff;font:700 15px sans-serif"><div style="display:flex;gap:12px">' + "".join(
        "<div>" + "".join(f'<div style="padding:4px 0">{html.escape(os.path.basename(f))}</div><img width="737" style="display:block;margin-bottom:4px" src="file://{html.escape(os.path.abspath(f))}">' for f in c) + "</div>" for c in cols)
        + f'</div><div style="padding:10px;font-size:20px">number of this overview: {n}</div>')
    if os.path.exists(png):
        os.remove(png)
    chrome(f"--screenshot={os.path.abspath(png)}", f"--window-size={16 + 749 * len(cols)},{int(max(tall)) + 70}", "file://" + os.path.abspath(page))
    os.remove(page)
    if not os.path.exists(png):
        die("the browser made no picture. Run the command again; if it fails again, tell the user that the visuals were not looked at")
    return png


def draw(job, p):
    fix, note, made = [], [], []
    for v in p.get("visuals") or []:
        n, f = v.get("name"), job.path("visuals", f"{v.get('name')}.svg")
        if not n:
            fix.append("a visual has no `name`")
            continue
        own = bool(v.get("own_svg"))
        if own:
            if not os.path.exists(f):
                fix.append(f'visual "{n}": "own_svg" is set, but {f} does not exist')
                continue
        else:
            try:
                s, ns = pictures.picture(v)
            except pictures.Bad as e:
                fix.append(f'visual "{n}": {e}')
                continue
            except (KeyError, TypeError, ValueError, IndexError, AttributeError, ZeroDivisionError) as e:
                fix.append(f'visual "{n}": a field is missing or has the wrong form ({type(e).__name__}: {e}). Compare with the example of this kind in references/pictures.md')
                continue
            write(f, s)
            fix += [f'visual "{n}": {x}' for x in ns]
            drawn = flat(re.sub(r"<[^>]*>", " ", html.unescape(re.sub(r"<title>.*?</title>", "", s, flags=re.S))))
            for q in re.findall(r'["\u201c]([^"\u201d]{3,80})["\u201d]', str(v.get("alt"))):
                if letters(q) not in letters(drawn):
                    fix.append(f'visual "{n}": the description quotes "{q}", but the picture does not show these words. Draw it, or take it out of `alt`')
        fix += [f'visual "{n}": {x}' for x in look(job, f, own)]
        made.append(f)
    if fix:
        report(fix, note)
        print(f"\n{len(made)} drawn. Correct the plan, then run draw again. The overview comes when nothing is left to fix.")
        return False
    png = overview(job, made)
    job.save(drawn=digest(json.dumps(p["visuals"], sort_keys=True)))
    print(f"{len(made)} visuals drawn into {job.path('visuals')}/\n\nOpen this picture now and look at every visual: {os.path.abspath(png)}")
    for v in p["visuals"]:
        print(f"  {v['name']}: does it show \"{v.get('shows')}\"?")
    print("Also: does each agree with the text (names, numbers, who does what)? Would it still say something without its words?")
    print(f"If one of them is wrong, change the plan and draw again. If all are good: python3 {ME} seen {job.dir} NUMBER   (it stands at the bottom of the picture)")
    return True


# ---------- the finished files ----------
def prose(t):
    """What a reader reads: no comments, no pictures, no file links."""
    t = strip_comments(re.sub(r"\A---\n.*?\n---\n", "", t, flags=re.S))
    return re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)


def flat(t):
    t = re.sub(r"[*_`>#|]", " ", str(t)).replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"').replace("\u2212", "-").replace("\u2013", "-")
    return " ".join(t.split()).lower()


def letters(t):
    """Only letters, digits and signs, so that bold marks, full stops and line ends do not matter."""
    return " " + " ".join(re.sub(r"[^\w<=+/%-]", " ", flat(t)).split()) + " "


def numbers(t):
    return {x.replace(",", "") for x in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?", t)}


def check(job):
    p = job.plan()
    st = job.state
    fix, note, lines = check_plan(job, p)
    if fix:
        print("The plan itself has open points:")
        report(fix, [])
        return False
    here = {f: read(job.path(f)) for f in FILES if os.path.exists(job.path(f))}
    for f in FILES:
        if f not in here:
            fix.append(f"{f} is missing")
    if "learning.md" not in here:
        report(fix, note)
        return False
    repo = st.get("kind") == "repository chapter"
    lesson = here["learning.md"]
    article = lesson
    if repo:
        article = re.split(r"^## Brief\s*$", lesson, flags=re.M)[0]
    article = re.split(r"^## (?:My notes|Sources)\s*$", article, flags=re.M)[0]
    body = letters(prose(article))

    def there(words):
        return letters(words) in body

    # the learner's text, the marked blocks
    everything = "\n".join(here.values())
    for n in st.get("notes", []):
        if n not in everything:
            fix.append(f'the learner wrote "{n[:70]}". It is gone or changed: put it back word for word (copy in {job.work}/before/)')
    for f in st.get("before", {}):
        old = read(os.path.join(job.work, "before", f))
        for m in BLOCK.finditer(old):
            if m.group(0) not in here.get(f, ""):
                fix.append(f"{f}: the block \"{m.group(0).splitlines()[0]}\" was changed. Copy it back from {job.work}/before/{f} and write around it, or the repository can no longer refresh it")
        if f == "learning.md" and st.get("front") and not lesson.startswith(st["front"]):
            fix.append("learning.md: the part between --- at the top was changed. Its status records the learner's progress, leave it as it was")
        foot = old.rpartition("\n---\n")[2].strip()
        if repo and foot.startswith("**") and foot not in here.get(f, ""):
            fix.append(f"{f}: the links below the last --- were changed")
        for h in re.findall(r"^## .+$", old, re.M):
            if repo and f == "practice.md" and h not in here.get(f, ""):
                fix.append(f'practice.md: the heading "{h}" was changed or removed')
    if re.search(r"<!--[^>]*(lesson|chapter) (can be written )?here", lesson, re.I):
        fix.append("learning.md: the writing prompt in <!-- --> is still there, remove it")

    # links and visuals
    used = {}
    for f, t in here.items():
        bare = no_code(t)
        for l in re.findall(r"\]\(([^)\s]+)\)", bare):
            q = l.split("#")[0]
            if q and not re.match(r"\w+:", q) and not os.path.exists(job.path(q)):
                fix.append(f"{f}: the link {l} leads nowhere")
        if "<svg" in bare:
            fix.append(f"{f}: SVG code in the text. Many viewers remove it: keep it as a file in visuals/ and show it with ![description](visuals/name.svg)")
        for a, l in re.findall(r"!\[([^\]]*)\]\(([^)\s]+)\)", bare):
            used.setdefault(os.path.basename(l), []).append(f)
            if len(a) < 15:
                fix.append(f"{f}: {l} needs a description of its content in the square brackets")
        for o in FILES:
            if o != f and o in here and f"]({o}" not in t:
                (fix if f == "learning.md" or o == "learning.md" else note).append(f"{f} has no link to {o}")
    for v in p["visuals"]:
        n = f"{v['name']}.svg"
        if not os.path.exists(job.path("visuals", n)):
            fix.append(f"visuals/{n} is not drawn yet: chapter.py draw")
        elif n not in used:
            fix.append(f"visuals/{n} is not shown anywhere. The plan puts it into {v['in']}")
        elif v["in"] not in used[n]:
            note.append(f"visuals/{n} stands in {', '.join(used[n])}, the plan says {v['in']}")
    if st.get("drawn") and st["drawn"] != digest(json.dumps(p["visuals"], sort_keys=True)):
        fix.append(f"the plan of the visuals changed after they were drawn: chapter.py draw {job.dir}, look, then `seen`")
    for q in sorted(glob.glob(job.path("visuals", "*.svg"))):
        if os.path.basename(q)[:-4] not in [v["name"] for v in p["visuals"]]:
            note.append(f"visuals/{os.path.basename(q)} is not in the plan. If it is a picture you dropped, delete it")
    run = 0
    for part in re.split(r"!\[[^\]]*\]\([^)]*\)", no_code(article)):
        run = max(run, len(part.split()))
    if run > 750:
        note.append(f"learning.md: {run} words in a row without a visual. Is there a place in between where one helps?")
    if st.get("seen") != visuals_hash(job):
        fix.append(f"the visuals as they are now were not looked at: chapter.py draw {job.dir}, open the overview, then `seen`")

    # the words
    first = next((l.strip() for l in prose(article).splitlines() if l.strip() and not l.startswith(("#", ">"))), "")
    if re.match(r"(in this (chapter|lesson|module|guide)|imagine|welcome|this (chapter|lesson|module)|have you ever)", first, re.I):
        fix.append(f'learning.md begins with "{first[:50]}...". Begin inside the scene of the plan')
    for f, t in here.items():
        for h in re.findall(r"^#{2,3} (.+)$", no_code(t), re.M):
            if re.sub(r"[^a-z ]", "", h.lower()).strip() in STALE:
                fix.append(f'{f}: the heading "{h}" is a label. Write the reader\'s question or what happens')
        labels = [] if repo and "**Tier:**" in read_before(job, "practice.md") else re.findall(r"\*\*(Tier|What broke|What done looks like|What I actually did):?\*\*", t)
        if labels:
            fix.append(f"{f}: \"{labels[0]}\" is a field of old learning repositories. The reader of this module does not need it")
    for f, t in here.items():
        clean_t = re.split(r"^## (?:My notes|Sources)\s*$", strip_comments(BLOCK.sub("", no_code(t))), flags=re.M)[0]
        for m in re.finditer(r"\bthe (?:notes|brief|request|plan|source|old (?:chapter|text)) (?:say|give|leave|list|use|do not|does not|don't|doesn't|name|ask|mention|promise)\w*|\b(?:the|this) (?:chapter|lesson|module) (?:should|must|has to)\b", clean_t, re.I):
            words = " ".join(clean_t[max(0, m.start() - 20):m.end() + 25].split())
            fix.append(f'{f}: "{words}" talks about how the text was made. The reader has no notes and no brief: say it as the thing itself ("Our rule...", "This is not settled yet: ask...")')
    fix += wrong_answers(p, here)
    words = len(no_code(prose(article)).split())
    try:
        if words / 200 > float(p["reader"]["minutes"]) * 1.15:
            note.append(f"learning.md: {words} words are about {words / 200:.0f} minutes, the plan allows {p['reader']['minutes']}. Cut what does not serve the goal, or say in the reply how long it takes")
    except (TypeError, ValueError):
        fix.append("reader.minutes must be a number")
    if words < 900:
        note.append(f"learning.md has only {words} words. Is every stage really explained, not only stated?")

    # what was promised
    for c in p.get("covers") or []:
        it = str(c.get("item", ""))[:70]
        if blank(c.get("item")):
            continue
        if not blank(c.get("left_out")):
            continue
        if blank(c.get("in_lesson")):
            fix.append(f'covers "{it}": copy into `in_lesson` some words of learning.md that teach it, or give the reason in `left_out`')
        elif not there(c["in_lesson"]):
            fix.append(f'covers "{it}": "{c["in_lesson"][:60]}" does not stand in the text of learning.md (a picture or its description does not count)')
        lost = sorted(n for n in numbers(it if len(str(c["item"])) < 70 else str(c["item"])) if n not in numbers(prose(article)))
        if lost and c.get("from") not in ("brief",):
            note.append(f'covers "{it}": {", ".join(lost)} never stands in the text of learning.md. A value the reader needs must be there, not only in a picture or another file')
    for group, key, ask in (("notes_answered", "note", "the words of the lesson that answer it, or `left_out` with the reason"),):
        for c in p.get(group) or []:
            if blank(c.get("left_out")) and (blank(c.get("in_lesson")) or not there(c["in_lesson"])):
                fix.append(f'{group} "{str(c.get(key))[:60]}": give in `in_lesson` {ask}')
    for c in p.get("claims") or []:
        if c.get("verdict") in ("wrong", "contradiction") and blank(c.get("left_out")) and (blank(c.get("in_lesson")) or not there(c["in_lesson"])):
            fix.append(f'claim "{str(c.get("says"))[:60]}" is {c["verdict"]}: if the reader believes it, the lesson corrects it: copy those words into `in_lesson`. If it is only a bad figure of the old text that you removed: `left_out` with the reason, and the reply says it')
    code = flat(" ".join(m.group(0) for m in FENCE.finditer(article)))
    for c in p.get("reader_runs") or []:
        w = c.get("code") if isinstance(c, dict) else None
        if blank(w) or flat(w) not in code:
            fix.append(f'reader_runs "{str(c.get("what") if isinstance(c, dict) else c)[:60]}": copy into `code` a line of its code block in learning.md. If there is no such block, write it')
    if code.strip() and not p["reader_runs"]:
        note.append("reader_runs: empty, but learning.md has a block of code. Must the reader be able to run it? Then run it yourself first and list it")
    for f, t in here.items():
        for m in re.finditer(r"^[ \t]*(`{3,})(?:python|py)\b[^\n]*\n(.*?)^[ \t]*\1", t, re.S | re.M):
            try:
                ast.parse(textwrap.dedent(m.group(2)))
            except SyntaxError as e:
                fix.append(f'{f}: the Python block with "{(e.text or "").strip()[:60]}" is broken, line {e.lineno}: {e.msg}')
    for x in (p.get("remember") or {}).get("items") or []:
        for f, t in here.items():
            if f != "examples.md" and flat(x["word"]) not in flat(t):
                fix.append(f'the word to remember "{x["word"]}" is missing in {f}')
    for title, f in [(e.get("title"), "examples.md") for e in p["examples"]] + [(t.get("title"), "practice.md") for t in p.get("practice") or []]:
        if f in here and not any(flat(str(title)) in flat(h) for h in re.findall(r"^#{2,3} .+$", here[f], re.M)):
            fix.append(f'{f}: no heading "{title}", as the plan says')
    pr = here.get("practice.md", "")
    if pr:
        for part in re.split(r"^(?=## )", pr, flags=re.M)[1:]:
            h = part.splitlines()[0][3:].strip()
            t = next((t for t in p.get("practice") or [] if flat(str(t.get("title"))) in flat(h)), None)
            if t and "<details" not in part and not re.search(r"for real", str(t.get("kind")), re.I):
                fix.append(f'practice.md "{h}": no folded answer or way to check the result (<details>)')
    for c in p.get("cases") or []:
        t = here.get(c.get("in"), "")
        want = [c.get("answer")] + ([c.get("result")] if c.get("result") is not None else [])
        for w in want:
            s = show(w) if isinstance(w, (int, float)) else str(w)
            near = isinstance(w, (int, float)) and any(abs(float(x) - w) <= abs(w) * .02 and float(x) in (round(w), round(w, 1), round(w, 2)) for x in numbers(t))
            if flat(s).replace(",", "") not in flat(t).replace(",", "") and not near:
                fix.append(f'case "{c.get("name")}": its answer "{s}" does not stand in {c.get("in")}')
        if c.get("in") == "practice.md":
            open_text = flat(re.sub(r"<details.*?</details>", " ", BLOCK.sub(" ", t), flags=re.S))
            if re.search(r"= ?" + re.escape(str(show(c["answer"])).lower()) + r"(?![\d.])", open_text):
                note.append(f'case "{c.get("name")}": "= {show(c["answer"])}" is readable before the answer is unfolded')
    fix += answer_first(p, here, article)
    note += twice(here)
    for a in p.get("added") or []:
        a = a if isinstance(a, str) else str(a.get("what"))
        lost = sorted(numbers(a) - numbers(" ".join(prose(t) for t in here.values())))
        if lost:
            fix.append(f'added "{a[:70]}": {", ".join(lost)} stands in none of the three files, but the reply would say that it does. Correct the entry')
    report(fix, note)
    if fix:
        print(f"\n{len(fix)} to fix, then check again. A CHECK that you keep needs nothing more.")
        return False
    if not second_look(job, p, here):
        return False
    job.save(checked=digest("".join(here.values()) + visuals_hash(job) + read(job.plan_path)))
    print(f"\nEverything measurable is in order: {words} words, {len(p['visuals'])} visuals, {len(p.get('practice') or [])} tasks.")
    print("\nFor the reply, short and in this order; put together what is said twice:")
    print(f"  the result: {job.dir}/learning.md first, then examples.md and practice.md; keep visuals/ beside them")
    for c in p.get("claims") or []:
        if c["verdict"] != "true":
            print(f"  {c['verdict']}: \"{c['says']}\"" + (f" -> {c.get('instead')}" if c.get("instead") else ""))
    for a in p.get("added") or []:
        print(f"  added, not in the material: {a if isinstance(a, str) else a.get('what')}")
    for c in p.get("covers") or []:
        if not blank(c.get("left_out")):
            print(f"  left out: {c['item'][:80]} ({c['left_out']})")
    for x in p.get("tell_the_user") or []:
        print(f"  {x}")
    print(f"  the picture to remember: {p['remember']['picture']} ({', '.join(x['word'] for x in p['remember']['items'])})")
    print(f"  what is there: {len(p['visuals'])} pictures, {len(p['examples'])} examples, {len(p['practice'])} tasks. Every other number in the reply must stand in the files")
    print(f"\nThen wait for the user's yes. Only after it: python3 {ME} clean {job.dir}")
    return True


# ---------- answers, repeats and the second reader ----------
GOT = re.compile(r"You (?:got|said|have|came to|found|wrote|answered|chose|tagged it) [\"\u201c']?(-?\d[\d,.]*|[A-Za-z]+)[^.?!]*\?[\"\u201d]?[^.?!]*[.?!]")
def sections(t):
    return re.split(r"^(?=## )", strip_comments(BLOCK.sub("", no_code(t))), flags=re.M)


def wrong_answers(p, here):
    """"You got 6? Then you forgot the box": the mistake must really lead to 6."""
    fix = []
    results = {str(r[1]).lower() for t in (p.get("tables") or {}).values() if isinstance(t, list) for r in t if isinstance(r, list) and isinstance(r[1], str)}
    for f, t in here.items():
        cs = [c for c in p["cases"] if c.get("in") == f]
        for part in sections(t):
            mine = [c for c in cs if any(w is not None and re.search(r"(?<![\w.])" + re.escape(flat(show(w))) + r"(?![\w.]*\w)", flat(part)) for w in [c.get("result") if c.get("result") is not None else c.get("answer")]) and re.search(r"(?<![\w.])" + re.escape(show(c.get("answer"))) + r"(?![\w.]*\w)", flat(part))]
            for m in GOT.finditer(re.sub(r"[*_`]", "", part)) if mine else ():
                x = m.group(1).rstrip(".,").replace(",", "").lower()
                try:
                    x = float(x)
                except ValueError:
                    if x not in results:
                        continue
                if not any(same(x, w) for c in mine for w in c.get("_wrong", [])):
                    fix.append(f'{f}: "{" ".join(m.group(0).split())[:110]}" Which mistake leads to {show(x)} here? Give it to the case as another entry of `traps`, with its `calc`, so that it is calculated; or remove the sentence')
    return fix


FOLD = re.compile(r"<details.*?</details>", re.S)
WORDS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve".split())}


def home(c, t):
    """The heading of the one task that this case belongs to, None if that is not clear."""
    words = {flat(w) for w in re.findall(r"[^\W\d_]{4,}", str(c.get("name")))} - {"with", "without", "from", "case", "task"}
    best = []
    for part in sections(t)[1:]:
        if str(show(c["answer"])).replace(",", "") in numbers(" ".join(FOLD.findall(part))):
            best.append((len(words & set(re.findall(r"\w+", flat(part)))), part.splitlines()[0][3:].strip()))
    best.sort(reverse=True)
    return best[0][1] if best and best[0][0] * 2 >= max(1, len(words)) and (len(best) == 1 or best[0][0] > best[1][0]) else None


def answer_first(p, here, article):
    """The answer belongs into the fold, and everything needed for it does not."""
    fix = []
    known = numbers(prose(article)) | {WORDS[w] for w in re.findall(r"[a-z]+", article.lower()) if w in WORDS} | {"0", "1", "2", "10", "60", "100", "1000"}
    for f in ("learning.md", "practice.md"):
        for part in sections(here.get(f, ""))[1:]:
            if "<details" not in part:
                continue
            h, free = part.splitlines()[0][3:].strip(), FOLD.sub(" ", part)
            m = re.search(r"complete answer[^.\n]*", re.sub(r"[*_]", "", free), re.I)
            if m and f == "practice.md":
                fix.append(f'{f} "{h}": "{" ".join(m.group(0).split())[:90]}" stands above the fold and tells the reader what to find. Above it say only the form ("Write down one number and one sentence with the reason"); what a complete answer contains goes to the top of the folded part')
            for c in p["cases"]:
                if f != "practice.md" or c.get("in") != f or blank(c.get("answer")) or home(c, here[f]) != h:
                    continue
                given = numbers(re.sub(r"!\[|\]\(\S+\)", " ", free)) | {WORDS[w] for w in re.findall(r"[a-z]+", free.lower()) if w in WORDS}
                have = {float(y) for y in given | known}
                lost = sorted(x for x in numbers(str(c.get("calc"))) if not any(abs(float(x) * k - y) < 1e-9 for k in (1, 100, 1000, .01, .001) for y in have) and not any(abs((float(x) - 1) * 100 - y) < 1e-6 for y in have))
                if lost:
                    fix.append(f'{f} "{h}": the case "{c.get("name")}" needs {", ".join(lost)}, but the reader finds this neither in the task nor in the lesson. Write it there, or how to get it')
    return fix


def twice(here):
    """Sentences that say the same thing again, usually left behind by a repair."""
    out = []
    for f, t in here.items():
        t = re.split(r"^## (?:My notes|Sources)\s*$", t, flags=re.M)[0]
        for part in sections(prose(FOLD.sub(" ", t))):
            seen = []
            for q in re.split(r"(?<=[.!?])\s+", " ".join(part.split())):
                w = set(re.findall(r"[^\W_]{4,}|\d+", q.lower()))
                if len(w) < 7:
                    continue
                for o, u in seen:
                    if len(w & u) / min(len(w), len(u)) >= .75:
                        out.append(f'{f}: says nearly the same twice: "{o[:80]}" and "{q[:80]}"')
                        break
                seen.append((q, w))
    return out[:6]


def places(p, here, words):
    """Every sentence and picture text that tells something countable about these names."""
    ws = [w.strip().lower() for w in str(words).split(",") if w.strip()]
    when = re.compile(r"\d|\b(two|three|four|five|six|seven|eight|nine|ten|twice|both|half|(?:mon|tues|wednes|thurs|fri|satur|sun)day|week|month|yesterday|today|tomorrow|morning|noon|evening)", re.I)
    out = []
    for v in p["visuals"]:
        q = json.dumps({k: x for k, x in v.items() if k not in ("name", "in", "shows")}, ensure_ascii=False)
        if any(w in q.lower() for w in ws):
            texts = re.findall(r'"(?:alt|title|label|says|word|line|what|when|text|heading|note|caption|ask|exit|columns|rows|cells)": ("[^"]*"|\[.*?\](?=[,}]))', q)
            out.append(f"picture {v['name']}: " + " / ".join(x.strip('"') for x in texts)[:400])
    for f, t in here.items():
        for q in re.split(r"(?<=[.!?])\s+|\n+", re.sub(r"[*_`>]", "", prose(no_code(t)))):
            if any(re.search(r"\b" + re.escape(w), q, re.I) for w in ws) and when.search(q):
                out.append(f"{f}: {' '.join(q.split())[:200]}")
    return list(dict.fromkeys(out))[:40]


def load(path):
    try:
        return json.loads(read(path))
    except ValueError as e:
        die(f"{path} is not valid JSON: {e}. A quotation mark inside a text must be written as \\\"")


def said(v, n=12):
    return isinstance(v, str) and len(v.strip()) >= n and not v.strip().startswith("<")


def second_look(job, p, here):
    """A reader who knows nothing of the plan. Returns True when the findings are settled."""
    room = os.path.join(job.work, "review")
    form = os.path.join(room, "review.json")
    if not os.path.exists(form):
        make_review(job, p, here, room, form)
        print("\nThe files are in order. Now somebody who has not written them reads them. If you can start another agent, start one (a model like yourself or a stronger one) with exactly this task:")
        print(f'  "Read {os.path.abspath(os.path.join(room, "READER.md"))} and do what it says. Look at nothing outside that folder."')
        print("If you cannot, do it yourself, in that folder, as a stranger: slowly, solving each task before you open its answer.")
        print(f"When {form} is filled in: python3 {ME} check {job.dir}")
        return False
    v = load(form)
    open_ = []
    ask = lambda where, x, keys: open_.extend(f"{where}: `{k}` is empty" for k in keys if not said(x.get(k), 2))
    try:
        ask("review", v, ("read_by",))
        for t in v["tasks"]:
            ask(f'task "{t["task"]}"', t, ("my_answer_before_opening", "folded_answer_is_right", "agrees_with_the_lesson", "wrong_answer_hints_are_true"))
        for t in v["pictures"]:
            ask(f'picture "{t["picture"]}"', t, ("i_see", "promised_but_not_drawn", "agree"))
        for t in v["facts"]:
            ask(f'fact "{t["fact"][:40]}"', t, ("all_places_agree",))
        ask("hard_step", v["hard_step"], ("in_my_own_words", "only_claimed_not_shown"))
        ask("story", v["story"], ("cause_explains_every_event",))
        ask("rules", v, ("rule_that_no_task_trains",))
        found = [x for x in v["findings"] if said(x.get("wrong"), 5)]
    except (KeyError, TypeError, AttributeError) as e:
        die(f"{form} lost a part of its form ({type(e).__name__}: {e}). Delete the folder {room} and run check again for a new one")
    if len(found) < 6:
        open_.append(f"findings: {len(found)}, at least 6 are needed. There is no text without six weak places")
    if open_:
        print(f"\nThe reader is not finished with {form}:")
        print("\n".join("  " + o for o in open_[:20]))
        return False
    fix, was = [], letters(" ".join(read(os.path.join(room, f)) for f in (*FILES, "answers.md") if os.path.exists(os.path.join(room, f))))
    now = letters(" ".join(here.values()))
    for i, x in enumerate(found, 1):
        d, q = str(x.get("done") or ""), str(x.get("quote") or "")
        if not said(d) or not re.match(r"(changed|extended|kept)", d.strip(), re.I):
            fix.append(f'finding {i}, {x.get("where")}: "{str(x["wrong"])[:140]}"\n         `done` must begin with "changed:" (the quoted words are gone), "extended:" (they stay, and what you added makes them right) or "kept:" (why the reader is mistaken)')
        elif re.search(r"\bnot (?:been |yet )?(?:fixed|repaired|redrawn|done|solved)\b|\bkept,? (?:open|in part)|still open|redraw needed|needs? redrawing", d, re.I):
            fix.append(f'finding {i}, {x.get("where")}: `done` says "{d[:80]}". A known fault is repaired, not delivered: correct the text, or the plan and draw again')
        elif d.lower().startswith("changed") and len(q.split()) > 3 and letters(q) in was and letters(q) in now:
            fix.append(f'finding {i}: `done` says changed, but "{q[:80]}" still stands in the text. Remove it there, or write "extended:" if it is right now')
    if fix:
        print(f"\nThe reader is done. Check each finding yourself: right ones are repaired in the text, in every place, or in the plan and drawn again. A reader can be mistaken too: then keep the text and say why. Write it into `done` in {form}. After the repair read the changed paragraphs once more from the top: does each still flow, without saying the same twice?")
        report(fix, [])
        return False
    return True


def make_review(job, p, here, room, form):
    shutil.rmtree(room, ignore_errors=True)
    answers = []

    def hide(m):
        answers.append(m.group(0))
        return f"(The answer is number {len(answers)} in answers.md.)"
    for f in FILES:
        if f in here:
            write(os.path.join(room, f), FOLD.sub(hide, here[f]))
    write(os.path.join(room, "answers.md"), "\n\n".join(f"## {i}\n\n{a}" for i, a in enumerate(answers, 1)) + "\n")
    shutil.copytree(job.path("visuals"), os.path.join(room, "visuals"), ignore=shutil.ignore_patterns("plan.json"))
    if os.path.exists(os.path.join(job.work, "overview.png")):
        shutil.copy(os.path.join(job.work, "overview.png"), room)
    tasks = [h for f in ("learning.md", "practice.md") for part in sections(here.get(f, "")) if "<details" in part or f == "practice.md" for h in re.findall(r"^## (.+)$", part, re.M)[:1]]
    write(form, json.dumps({
        "read_by": "<another agent, or: the author>",
        "tasks": [{"task": h, "my_answer_before_opening": "", "folded_answer_is_right": "", "agrees_with_the_lesson": "", "wrong_answer_hints_are_true": ""} for h in tasks],
        "pictures": [{"picture": v["name"], "stands_in": v["in"], "i_see": "", "promised_but_not_drawn": "", "agree": ""} for v in p["visuals"]],
        "facts": [{"fact": x["fact"], "places": places(p, here, x["words"]), "all_places_agree": ""} for x in p["facts"]],
        "story": {"goes_wrong": p["story"]["goes_wrong"], "cause": p["story"]["real_reason"], "cause_explains_every_event": ""},
        "rule_that_no_task_trains": "",
        "hard_step": {"step": p["hardest"]["step"], "in_my_own_words": "", "only_claimed_not_shown": ""},
        "findings": [{"where": "", "quote": "", "wrong": "", "how_i_know": "", "better": "", "done": ""} for _ in range(6)],
    }, indent=1, ensure_ascii=False) + "\n")
    who = f'{p["reader"]["who"]}. Knows already: {p["reader"]["knows"]}. Should be able to do afterwards: {p["goal"]}'
    write(os.path.join(room, "READER.md"), read(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "reader.md")).replace("{{READER}}", who))


def read_before(job, f):
    q = os.path.join(job.work, "before", f)
    return read(q) if os.path.exists(q) else ""


def done_hash(job):
    return digest("".join(read(job.path(f)) for f in FILES if os.path.exists(job.path(f))) + visuals_hash(job) + read(job.plan_path))


def nxt(job):
    d = job.dir
    if not os.path.exists(job.plan_path):
        print(f"Nothing begun. python3 {ME} start {d}")
        return
    if not os.path.isdir(job.work):
        print(f"Finished and cleaned. For a change: edit the texts, or visuals/plan.json and then `draw`. To check again a full `start` is not needed for small changes.")
        return
    p, st = job.plan(), job.state
    fix, _, _ = check_plan(job, p)
    if fix:
        print(f"The plan has {len(fix)} open points: python3 {ME} plan {d}")
    elif st.get("seen") != visuals_hash(job) or not glob.glob(job.path("visuals", "*.svg")):
        print(f"The plan stands. Next: python3 {ME} draw {d}, open the overview, then `seen`. Kinds: references/pictures.md")
    elif st.get("checked") == done_hash(job):
        print(f"Checked and complete. Send the reply and wait for the user's yes, then: python3 {ME} clean {d}")
    elif os.path.exists(os.path.join(job.work, "review", "review.json")):
        print(f"The second reader has the text, or has finished. Next: python3 {ME} check {d}")
    else:
        gone = [f for f in FILES if not os.path.exists(job.path(f)) or digest(read(job.path(f))) == st.get("before", {}).get(f)]
        print(("The plan stands and the pictures are looked at. Read both, then write " + ", ".join(gone) + " (SKILL.md, step 4)") if gone else f"Next: python3 {ME} check {d}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("start", "plan", "draw", "seen", "check", "next", "things", "clean"))
    ap.add_argument("what", nargs="+")
    ap.add_argument("--from", dest="sources", action="append", default=[], help="notes or another text the module is made from")
    ap.add_argument("--here", action="store_true", help="the module really belongs beside the file given with --from")
    a = ap.parse_args()
    if a.command == "things":
        for w in a.what:
            print(f"{w}: {', '.join(pictures.find(w, 14)) or 'nothing. Try a simpler word, or use a card with a word'}")
        return
    job = Job(a.what[0])
    if a.command == "start":
        return start(job, a.sources, a.here)
    if a.command == "next":
        return nxt(job)
    if a.command == "clean":
        if not os.path.isdir(job.work):
            print("Nothing to remove.")
            return
        if job.state.get("checked") != done_hash(job):
            die(f"the files changed since the last check, or were never checked. First: python3 {ME} check {job.dir}")
        shutil.rmtree(job.work)
        print(f"Removed {job.work}. Kept: the three texts, the visuals, and visuals/plan.json for later changes.")
        return
    p = job.plan()
    if not os.path.isdir(job.work):
        job.make_work()
        job.save(kind="new")
    if a.command == "plan":
        fix, note, lines = check_plan(job, p)
        report(fix, note)
        if lines:
            print("Calculated. Use exactly these results in the texts:\n" + "\n".join(lines))
        print(f"\n{len(fix)} to fix, then run plan again." if fix else f"\nThe plan stands. Next: python3 {ME} draw {job.dir}")
        sys.exit(1 if fix else 0)
    if a.command == "draw":
        sys.exit(0 if draw(job, p) else 1)
    if a.command == "seen":
        if len(a.what) < 2:
            die("give the number from the bottom of the overview")
        if not os.path.exists(os.path.join(job.work, "overview.png")):
            die("there is no overview yet: draw first")
        if a.what[1] != str(int(visuals_hash(job), 16) % 9000 + 1000):
            die("this is not the number of the present overview. Open _work/overview.png and read it at the bottom")
        job.save(seen=visuals_hash(job))
        print("Noted. Next: " + (f"python3 {ME} check {job.dir}. Do the texts still agree with the pictures?" if job.state.get("kind") and all(os.path.exists(job.path(f)) and digest(read(job.path(f))) != job.state.get("before", {}).get(f) for f in FILES) else "write the three texts (SKILL.md, step 4), then check"))
        return
    sys.exit(0 if check(job) else 1)


if __name__ == "__main__":
    main()
