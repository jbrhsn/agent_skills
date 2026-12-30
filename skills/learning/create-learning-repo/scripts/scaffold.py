# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check a learning plan and turn it into a repository or a single plan file.

    uv run scaffold.py plan.json --out REPO --dry-run      # check only: hours, order, gaps
    uv run scaffold.py plan.json --out REPO                # write the repository
    uv run scaffold.py plan.json --out PLAN.md --plan-only # one plan file, no repository
    uv run scaffold.py plan.json --out REPO --update       # the plan changed: keep the learner's work
    uv run scaffold.py plan.json --check-links             # do the links answer? (uses the internet)

Without uv, `python3 scaffold.py ...` does the same. FIX lines must go before anything is written;
CHECK lines need a correction or a reason.
"""

import argparse
import hashlib
import json
import os
import re
import sys

sys.dont_write_bytecode = True

MAX_TIERS = 4
DEFAULT_FILES = ["learning", "practice"]
KINDS = ("building", "exam", "interview", "craft", "habit", "curiosity")
STATUS = ("active", "ending", "gone", "unchecked")
WORDS = {w: i for i, w in enumerate("one two three four five six seven eight nine ten".split(), 1)}
COUNT = r"(\d+|" + "|".join(WORDS) + ")"
VAGUE = re.compile(r"^\s*(understand|know|learn|be familiar|get familiar|grasp|appreciate)\b", re.I)

# ---------- optional ladders ----------
# Only used when the plan names a `profile`. Labels for the optional files come with it.

PROFILES = {
    "technical": {
        "tiers": [
            ("Junior", "You use it correctly when someone tells you to."),
            ("Senior", "You choose it under real constraints and know what it costs."),
            ("Architect", "You place it in a whole system and defend the trade-off."),
            ("Expert", "You know where the consensus is wrong, and can show why."),
        ],
    },
    "craft": {
        "tiers": [
            ("Beginner", "You follow the form and produce something competent."),
            ("Practitioner", "You make deliberate choices and can justify each one."),
            ("Voice", "The work is recognisably yours and still serves the reader."),
            ("Authority", "You shift how other practitioners think about the form."),
        ],
        "files": {
            "examples": {"item": "Specimen",
                         "framing": "Work by people better than you. Study it before you imitate it."},
            "practice": {"item": "Exercise"},
            "interview": {"title": "Hard Questions",
                          "framing": "What a sharp editor or peer would push back on."},
        },
    },
    "practice": {
        "tiers": [
            ("Aware", "You can name the mechanism and spot it in your own week."),
            ("Consistent", "You run it reliably without needing motivation."),
            ("Adaptive", "You adjust it when your context breaks the default."),
            ("Designer", "You build systems others can run, and know their failure modes."),
        ],
        "files": {
            "examples": {"item": "Case",
                         "framing": "Real systems - yours or other people's - seen close up."},
            "practice": {"item": "Experiment", "count": 2,
                         "slots": ["Hypothesis", "Setup", "Run for", "What actually happened",
                                   "Keep, adjust, or drop"],
                         "framing": "You cannot read your way to a habit. Run it and record what happened."},
            "interview": {"title": "Hard Questions", "count": 3,
                          "framing": "What someone would challenge your system with - "
                                     "including you, three months in, when it stops working."},
        },
    },
    "exam": {
        "tiers": [
            ("Recall", "You state it cold, under time pressure."),
            ("Applied", "You use it on a clean, well-posed question."),
            ("Scenario", "You find it inside a messy, multi-step problem."),
            ("Edge", "You handle the distractors and boundary cases examiners actually use."),
        ],
        "files": {
            "practice": {"item": "Drill", "count": 3,
                         "slots": ["Question type", "My attempt", "Where I lost time", "Fix"],
                         "framing": "Timed drills in the exam's own question format."},
            "interview": {"title": "Examiner Questions", "count": 3,
                          "framing": "Questions in the exam's phrasing, including the ones "
                                     "designed to catch you out."},
            "quizzies": {"count": 5},
            "thought_leadership": {"count": 2,
                                   "framing": "Optional for an exam goal - fill it only if you "
                                              "intend to write publicly. Teaching a topic is still "
                                              "the fastest way to find the holes in it."},
        },
    },
}


# ---------- optional files ----------
# learning.md and practice.md are filled from the plan. These four stay forms, so they are only made on request.

FILES = [
    {"stem": "learning"},
    {"stem": "practice", "title": "Practice"},
    {"stem": "examples", "title": "Examples", "item": "Example", "count": 2,
     "slots": ["Source", "Why it works", "What to take from it", "My annotation"],
     "framing": "Worked examples to study, each with its source."},
    {"stem": "interview", "title": "Interview Questions", "item": "Q", "count": 3,
     "slots": ["Question", "Type", "Answer", "Follow-up they'd ask"],
     "framing": "Questions someone else puts to you, at your target level."},
    {"stem": "thought_leadership", "title": "Thought Leadership", "item": "Idea", "count": 1,
     "slots": ["Angle", "Hook", "Audience", "Platform", "Evidence I have"],
     "framing": "Public-writing angles. Use only what you have done or verified."},
    {"stem": "quizzies", "title": "Quizzies", "item": "Q", "count": 3,
     "slots": ["Question", "My answer, from memory", "Verified?", "Revisit on"],
     "framing": "Self-assessment. Write the questions early, answer them later with the notes closed."},
]

ARTICLE_PROMPT = ("A full lesson can be written here, above the brief, as one flowing article. "
                  "Until then, work from the brief: read, then do the first task.")


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def text(v):
    return " ".join(str(v).split()) if v not in (None, "") else ""


def num(v):
    """A number, or None. Booleans and text are not numbers."""
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def fmt(n):
    return f"{n:.2f}".rstrip("0").rstrip(".")


def slug(value):
    s = re.sub(r"[&/]+", " and ", str(value).lower().strip())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "untitled"


def uniquify(name, used):
    base, n = name, 2
    while name in used:
        name, n = f"{base}-{n}", n + 1
    used.add(name)
    return name


# ---------- loading ----------

def load_plan(path):
    if not os.path.isfile(path):
        die(f"plan file not found: {path}")
    with open(path, encoding="utf-8") as f:
        raw = f.read()
    if path.endswith((".yaml", ".yml")):
        try:
            import yaml
        except ImportError:
            die("a YAML plan needs PyYAML. From the project root run: uv run --cache-dir assets/tools/cache "
                "--with pyyaml <this script> <plan.yaml> ..., or write the plan as JSON, which needs nothing.")
        try:
            plan = yaml.safe_load(raw)
        except yaml.YAMLError as e:
            die(f"{path} is not valid YAML: {e}")
    else:
        try:
            plan = json.loads(raw)
        except json.JSONDecodeError as e:
            die(f"{path} is not valid JSON, line {e.lineno} column {e.colno}: {e.msg}")
    if not isinstance(plan, dict):
        die("the plan must be a mapping at the top level")
    return plan


def groups(plan):
    """(section, module, chapters) for both shapes: a flat `chapters` list, or sections > modules."""
    if plan.get("chapters") is not None:
        return [({}, {}, plan["chapters"])]
    return [(s, m, m.get("chapters") or []) for s in plan.get("sections") or [] for m in s.get("modules") or []]


# ---------- checking ----------

def structure_errors(plan):
    """What the script cannot work with at all."""
    errs = []

    def need(obj, key, loc):
        v = obj.get(key)
        if not isinstance(v, str) or not v.strip():
            hint = " (YAML read it as a non-text value: quote it)" if key in obj and not isinstance(v, str) else ""
            errs.append(f"{loc}: `{key}` must be a nonempty string{hint}")

    def maps(obj, key, loc):
        v = obj.get(key)
        if not isinstance(v, list) or not v or any(not isinstance(x, dict) for x in v):
            errs.append(f"{loc}: `{key}` must be a nonempty list of mappings")
            return []
        return v

    def strings(obj, key, loc):
        v = obj.get(key)
        if v is not None and (not isinstance(v, list) or any(not isinstance(x, str) for x in v)):
            errs.append(f"{loc}: `{key}` must be a list of strings")

    def number(obj, key, loc):
        if obj.get(key) is not None and (num(obj[key]) is None or num(obj[key]) <= 0):
            errs.append(f"{loc}: `{key}` must be a number above 0, such as 1.5, not {obj[key]!r}")

    need(plan, "repo_name", "plan")
    need(plan, "goal", "plan")
    for k in ("excluded", "assumptions", "research_notes"):
        strings(plan, k, "plan")
    for k in ("weeks", "hours_per_week", "session_minutes"):
        number(plan, k, "plan")
    kind = plan.get("kind")
    if kind is not None and kind not in KINDS:
        errs.append(f"plan: `kind` must be one of {', '.join(KINDS)}, not {kind!r}")
    if plan.get("practice_source") is not None:
        need(plan, "practice_source", "plan")
    services = plan.get("services")
    if services is not None:
        if not isinstance(services, list) or any(not isinstance(x, dict) for x in services):
            errs.append("plan: `services` must be a list of mappings with name, status, source; [] when the plan depends on none")
        else:
            for i, x in enumerate(services, 1):
                need(x, "name", f"services {i}")
                if x.get("status") not in STATUS:
                    errs.append(f"services {i}: `status` must be one of {', '.join(STATUS)}")
    claims = plan.get("claims_checked")
    if claims is not None:
        if not isinstance(claims, list) or any(not isinstance(c, dict) for c in claims):
            errs.append("plan: `claims_checked` must be a list of mappings with claim, finding, source; [] when there are none")
        else:
            for i, c in enumerate(claims, 1):
                for k in ("claim", "finding", "source"):
                    need(c, k, f"claims_checked {i}")
    for k, keys in (("early", ("first_result", "first_measure")), ("decision_point", ("after", "rule"))):
        if plan.get(k) is not None:
            if not isinstance(plan[k], dict):
                errs.append(f"plan: `{k}` must be a mapping with {' and '.join(keys)}")
            else:
                for kk in keys:
                    need(plan[k], kk, k)
                if k == "early" and plan[k].get("first_audience") is not None:
                    need(plan[k], "first_audience", k)

    if (plan.get("chapters") is None) == (plan.get("sections") is None):
        errs.append("plan: give either `chapters` (a flat list, up to about 12) or `sections` with `modules`, not both")
        chapters = []
    elif plan.get("chapters") is not None:
        chapters = maps(plan, "chapters", "plan")
    else:
        chapters = []
        for si, sec in enumerate(maps(plan, "sections", "plan"), 1):
            need(sec, "name", f"section {si}")
            for mi, mod in enumerate(maps(sec, "modules", f"section {si}"), 1):
                need(mod, "name", f"section {si}/module {mi}")
                chapters += maps(mod, "chapters", f"section {si}/module {mi}")

    seen = {}
    for i, ch in enumerate(chapters, 1):
        loc = f"chapter {i} ({text(ch.get('name')) or '?'})"
        need(ch, "name", loc)
        need(ch, "purpose", loc)
        number(ch, "hours", loc)
        if isinstance(ch.get("name"), str):
            if ch["name"] in seen:
                errs.append(f"{loc}: the name is used twice; chapter names must differ")
            seen[ch["name"]] = i
        topics = ch.get("topics")
        if not isinstance(topics, list) or not topics:
            errs.append(f"{loc}: `topics` must be a nonempty list")
        else:
            for t in topics:
                if isinstance(t, dict):
                    need(t, "name", f"{loc}/topic")
                    strings(t, "covers", f"{loc}/topic")
                elif not isinstance(t, str) or not t.strip():
                    errs.append(f"{loc}: each topic is a name, or a mapping with name, covers, depth")
        if ch.get("tiers") is not None and not isinstance(ch["tiers"], dict):
            errs.append(f"{loc}: `tiers` must be a mapping of level name to scope")
        for field, keys in (("tasks", ("title", "do", "done_when")), ("resources", ("title",))):
            items = ch.get(field)
            if items is None:
                continue
            if not isinstance(items, list) or any(not isinstance(x, dict) for x in items):
                errs.append(f"{loc}: `{field}` must be a list of mappings")
                continue
            titles = set()
            for j, x in enumerate(items, 1):
                for k in keys:
                    need(x, k, f"{loc}/{field} {j}")
                number(x, "minutes", f"{loc}/{field} {j}")
                key = slug(x.get("title"))
                if key in titles:
                    errs.append(f"{loc}/{field} {j}: the title is used twice in this chapter")
                titles.add(key)
                url = x.get("url")
                if url is not None and (not isinstance(url, str) or not re.match(r"https?://\S+$", url)):
                    errs.append(f"{loc}/{field} {j}: `url` must start with http:// or https://; for a book or manual leave it out")
        for field in ("builds_on", "enables"):
            strings(ch, field, loc)
    if errs:
        return errs

    order = {ch["name"]: i for i, ch in enumerate(chapters)}
    for i, ch in enumerate(chapters):
        for field in ("builds_on", "enables"):
            for name in ch.get(field) or []:
                if name not in order:
                    errs.append(f"{ch['name']}: `{field}` names a chapter that does not exist: {name!r}")
                elif (field == "builds_on") != (order[name] < i) or order[name] == i:
                    errs.append(f"{ch['name']}: `{field}` must name {'an earlier' if field == 'builds_on' else 'a later'} "
                                f"chapter, but {name!r} is not. Reorder the chapters or drop the entry")
    for k, kk in (("early", "first_result"), ("early", "first_measure"), ("early", "first_audience"), ("decision_point", "after")):
        name = (plan.get(k) or {}).get(kk)
        if name and name not in order:
            errs.append(f"{k}: `{kk}` must be the exact name of a chapter, not {name!r}")
    return errs


def budget(plan):
    w, h = num(plan.get("weeks")), num(plan.get("hours_per_week"))
    return w * h if w and h else None


def count(word):
    return WORDS.get(word.lower()) or int(word)


def named_minutes(s):
    """All minutes that a text names: "three 20-minute talks" is 60, "ten questions, 2 minutes each" is 20."""
    total, unit = 0, r"[ -]?(minutes?|mins?|hours?|h)\b"
    for m in re.finditer(r"(?<![\d.,])(\d+(?:\.\d+)?)" + unit, s, re.I):
        if m.group(2).lower().startswith("h") and float(m.group(1)) >= 12:
            continue
        n = float(m.group(1)) * (60 if m.group(2).lower().startswith("h") else 1)
        before, after = s[:m.start()], s[m.end():]
        if re.match(r"\s+(before|after|later|earlier|from now|away|old)\b", after, re.I) or re.search(r"\b(after|every|under)\s+$", before, re.I):
            continue
        direct = re.search(r"\b" + COUNT + r"\s+(?:x\s+|(?!to\b|or\b|and\b|in\b|for\b|at\b)[a-z]+\s+(?:of\s+)?)?$", before, re.I)
        each = re.match(r"\s+(each|per|for each)\b", after, re.I) and re.findall(r"\b" + COUNT + r"\b(?![ -]?(?:min|hour|h\b))", before.split(".")[-1], re.I)
        total += n * (count(direct.group(1)) if direct else count(each[-1]) if each else 1)
    return total


def question_gaps(plan, chapters):
    """Stretches of an exam plan without practice questions."""
    has = {(c["chapter"], t["title"]) for c in chapters for t in c["tasks"] if num(t.get("questions"))}
    session, pw = num(plan.get("session_minutes")), num(plan.get("hours_per_week"))
    if not session or not pw:
        return [f"chapter \"{c['chapter']}\"" for c in chapters if not any((c["chapter"], t["title"]) in has for t in c["tasks"])]
    per = max(1, int(round(pw * 60 / session)))
    limit, word = (3, "days") if per >= 5 else (per, "sessions")
    gaps, start, days = [], 1, pack(chapters, session)
    for i, d in enumerate(days + [None], 1):
        if d is None or any((chap, title) in has for chap, title, _ in d):
            if i - start > limit:
                gaps.append(f"{word} {start} to {i - 1}")
            start = i + 1
    return gaps


def review(plan, chapters):
    """FIX: must go before files are written. CHECK: correct it or have a reason."""
    fix, check = [], []
    if not text(plan.get("goal_check")):
        fix.append("plan: no `goal_check`. How will the learner prove the whole goal, with a number or a finished thing?")
    if plan.get("claims_checked") is None:
        fix.append("plan: no `claims_checked`. List what the request takes for granted (methods, versions, exam codes, "
                   "\"you have to...\") and what you found; [] only when it claims nothing")
    else:
        for c in plan["claims_checked"]:
            if not re.search(r"https?://", c["source"]):
                check.append(f"claim \"{text(c['claim'])[:60]}\": source is no link. Open an official page, or say in the reply that it is unchecked")
            elif c.get("checked") is not True:
                check.append(f"claim \"{text(c['claim'])[:60]}\": did you open the page itself? Then set \"checked\": true. A search result alone is not opened: say so")
    kind = plan.get("kind")
    if not kind:
        fix.append(f"plan: no `kind` ({', '.join(KINDS)}). Read its section in references/goal-types.md")
    services = plan.get("services")
    if services is None:
        fix.append("plan: no `services`. List everything outside that the plan depends on and that can be changed or switched off: each API, "
                   "tool, package, platform, exam. Name the function you use (\"X: fine-tuning\"), not only the vendor. Open its page of changes or deprecations")
    else:
        if not services and kind == "exam":
            fix.append("services: empty, but the exam itself belongs in: its current version and the page that says so")
        elif not services and kind == "building":
            check.append("services: empty. Does it really use no API, package, tool or host?")
        for x in services:
            name = text(x["name"])
            if x["status"] == "gone":
                fix.append(f"service \"{name}\": gone, so nothing may build on it. Change the chapters, list here what replaces it, and tell the user "
                           "(`claims_checked` if the request named it)")
            elif x["status"] in ("active", "ending") and not re.search(r"https?://", text(x.get("source"))):
                fix.append(f"service \"{name}\": {x['status']} without a link. Give the page you opened, or set the status to \"unchecked\"")
            elif x["status"] == "ending":
                check.append(f"service \"{name}\": will end. Does it live until the learner has finished? The reply must name the date")
            elif x["status"] == "unchecked":
                check.append(f"service \"{name}\": unchecked. Open its page now, or say in the reply that it is unchecked")
    if kind == "exam":
        if not text(plan.get("practice_source")):
            fix.append("plan: no `practice_source`. Which practice questions, where, free or paid? If you found none: \"none found\", and what the learner should look for")
        for g in question_gaps(plan, chapters):
            check.append(f"exam: no practice questions in {g}. Add a short set, with `questions` as their number in the task")
    total_known = all(c["hours"] for c in chapters)
    total = sum(c["hours"] or 0 for c in chapters)
    avail = budget(plan)
    early = plan.get("early")
    if not early:
        fix.append("plan: no `early`. Name the chapter with the `first_result` (something crude works) and with the `first_measure`")
    if avail is None:
        check.append("plan: no `weeks` and `hours_per_week`. Fine only if the user gave no time at all")
    elif not text(plan.get("verdict")):
        fix.append("plan: no `verdict`. Say honestly in one or two sentences whether the time is enough for the goal")
    if text(plan.get("deadline")) and not plan.get("decision_point"):
        fix.append("plan: a `deadline` but no `decision_point`. After which chapter, and at what result, is the date moved or the goal cut?")
    if not plan.get("excluded"):
        check.append("plan: nothing in `excluded`. What did you leave out, and why?")

    if early and kind in ("craft", "interview") and not early.get("first_audience"):
        fix.append("early: no `first_audience`. In which chapter does another person see, hear or judge it for the first time?")

    session = num(plan.get("session_minutes"))
    share = max(1 / 3, 1.75 / len(chapters))
    for c in chapters:
        n = c["chapter"]
        if total_known and len(chapters) > 2 and c["hours"] > total * share + 0.01:
            check.append(f"{n}: takes {fmt(c['hours'])} of {fmt(total)} h ({round(100 * c['hours'] / total)}%). Split it, or give the time to what the final test asks most")
        if not c["hours"]:
            fix.append(f"{n}: no `hours` (a number, study plus practice)")
        if not c["completion_check"]:
            fix.append(f"{n}: no `completion_check`")
        elif VAGUE.match(c["completion_check"]):
            fix.append(f"{n}: the completion check starts with a word nobody can observe. What does the learner do or show?")
        elif not re.search(r"\d|\b(one|two|three|four|five|six|seven|eight|nine|ten|every|all|each|no|none|both)\b", c["completion_check"], re.I):
            check.append(f"{n}: no number in the completion check. When is it good enough?")
        if not c["leaves"]:
            fix.append(f"{n}: no `leaves`. Which piece of the learner's own project exists afterwards?")
        if not c["tasks"]:
            fix.append(f"{n}: no `tasks`. Give at least one that can be started today: title, do, use, done_when, minutes")
        if not c["resources"]:
            check.append(f"{n}: no `resources`. Fine only if the tasks can be done without reading anything")
        listed = 0
        for t in c["tasks"]:
            m = num(t.get("minutes"))
            if not m:
                fix.append(f"{n} / {t['title']}: no `minutes`")
                continue
            listed += m
            named = max(named_minutes(text(t["do"])), named_minutes(text(t["done_when"])))
            if named > m + 0.01:
                check.append(f"{n} / {t['title']}: its text names {fmt(named)} min, but `minutes` is {fmt(m)}. Correct one of them; fine only if the text means another time")
            elif named and named > m - 0.01 and re.search(r"\b(then|afterwards)\b", text(t["do"]), re.I):
                check.append(f"{n} / {t['title']}: {fmt(named)} of {fmt(m)} min are gone before the part after \"then\". Give that part its own time")
            if session and m > session and not t.get("long"):
                fix.append(f"{n} / {t['title']}: {fmt(m)} min does not fit a session of {fmt(session)} min. Split it, or set "
                           "\"long\": true and tell the learner to keep a longer block free")
            elif session and m > session:
                check.append(f"{n} / {t['title']}: needs a block of {fmt(m)} min. The reply must say so")
        for r in c["resources"]:
            listed += num(r.get("minutes")) or 0
            if r.get("checked") is not True:
                check.append(f"{n}: \"{r['title']}\" was not opened. Open it and set \"checked\": true, or leave it marked as unopened")
        if c["hours"] and listed > c["hours"] * 60 + 1:
            fix.append(f"{n}: reading and tasks add up to {fmt(listed / 60)} h, but `hours` is {fmt(c['hours'])}")
        elif c["hours"] and session and listed < c["hours"] * 60 * 0.75:
            check.append(f"{n}: reading and tasks fill only {fmt(listed / 60)} of {fmt(c['hours'])} h, so the days cannot be planned. Add the missing tasks")

    if avail and total_known:
        if total > avail + 0.01:
            fix.append(f"hours: {fmt(total)} planned, {fmt(avail)} available. Cut {fmt(total - avail)} h by name and list it in `excluded`")
        elif total > avail * 0.92:
            check.append(f"hours: only {fmt(avail - total)} of {fmt(avail)} h are spare. One chapter always overruns: keep about 10 to 15% free")
        elif total < avail * 0.7:
            check.append(f"hours: {fmt(avail - total)} of {fmt(avail)} h are not planned. Fine only if the goal needs no more")
    if avail and session:
        packed, places = pack(chapters, session), int(round(avail * 60 / session))
        if len(packed) > places:
            fix.append(f"sessions: the work needs {len(packed)} sessions of {fmt(session)} min, there are {places}. Cut or shorten tasks")
    if early and total_known:
        for key, limit, first, what in (("first_result", 0.25, 1, "something crude works"), ("first_measure", 0.35, 2, "the learner can measure"),
                                        ("first_audience", 0.35, 1, "another person sees or hears it")):
            if not early.get(key):
                continue
            idx = next(i for i, c in enumerate(chapters) if c["chapter"] == early[key])
            done = sum(c["hours"] for c in chapters[:idx + 1])
            if idx + 1 > first and done > total * limit:
                check.append(f"early: {what} only after {fmt(done)} of {fmt(total)} h ({round(100 * done / total)}%). "
                             f"Move it into the first {round(limit * 100)}%, in a cruder form")
    return fix, check


# ---------- schedule ----------

def pack(chapters, session):
    """Put reading and tasks into sessions, in order. A long item takes a session of its own."""
    days, cur, used = [], [], 0
    for c in chapters:
        items = [("Read: " + r["title"], num(r.get("minutes")) or 0, r) for r in c["resources"]]
        items += [(t["title"], num(t.get("minutes")) or 0, t) for t in c["tasks"]]
        for title, m, _ in items:
            part = 0
            while m > session and title.startswith("Read: "):
                if cur:
                    days.append(cur)
                    cur, used = [], 0
                part += 1
                days.append([(c["chapter"], f"{title} (part {part})", session)])
                m -= session
            if part:
                title = f"{title} (part {part + 1})"
            if cur and used + m > session + 0.01:
                days.append(cur)
                cur, used = [], 0
            cur.append((c["chapter"], title, m))
            used += m
    if cur:
        days.append(cur)
    return days


def weeks_of(chapters, per_week, weeks):
    """Fill the weeks in order; a chapter may run over into the next one."""
    rows, week, room = [], 1, per_week
    parts, ends = [], []
    for c in chapters:
        left = c["hours"]
        while left > 0.001:
            if room < 0.001:
                rows.append((week, parts, ends))
                week, room, parts, ends = week + 1, per_week, [], []
            h = min(left, room)
            left, room = left - h, room - h
            parts.append((c, h))
        ends.append(c)
    rows.append((week, parts, ends))
    return rows


def cell(v):
    return text(v).replace("|", "&#124;")


def schedule(plan, chapters):
    pw, w = num(plan.get("hours_per_week")), num(plan.get("weeks"))
    session = num(plan.get("session_minutes"))
    if not pw or not w or not all(c["hours"] for c in chapters):
        return ""
    out = "\n## Schedule\n\n"
    total = sum(c["hours"] for c in chapters)
    if session and all(num(t.get("minutes")) for c in chapters for t in c["tasks"]) and all(c["tasks"] for c in chapters):
        days = pack(chapters, session)
        places = int(round(w * pw * 60 / session))
        per = max(1, int(round(pw * 60 / session)))
        word = "Day" if per == 7 else "Session"
        out += f"| Week | {word} | Work | Minutes |\n|---|---|---|---|\n"
        for i, d in enumerate(days):
            work, last = [], None
            for chap, title, _ in d:
                work.append(title if chap == last else f"**{chap}:** {title}")
                last = chap
            out += f"| {i // per + 1} | {i + 1} | {cell('; '.join(work))} | {fmt(sum(x[2] for x in d))} |\n"
        if places > len(days):
            out += f"| | {len(days) + 1} to {places} | Spare: repeat what went badly | |\n" if places > len(days) + 1 else \
                   f"| | {places} | Spare: repeat what went badly | |\n"
        return out
    out += "| Week | Work | Hours | Finished by the end |\n|---|---|---|---|\n"
    for week, parts, ends in weeks_of(chapters, pw, w):
        work = "; ".join(f"{c['n']}. {c['chapter']}" + (f" ({fmt(h)} of {fmt(c['hours'])} h)" if h < c["hours"] - 0.001 else "") for c, h in parts)
        out += f"| {week} | {cell(work)} | {fmt(sum(h for _, h in parts))} | {cell('; '.join(c['leaves'] for c in ends if c['leaves']))} |\n"
    if w * pw > total + 0.01:
        out += f"\nSpare: {fmt(w * pw - total)} of {fmt(w * pw)} hours. Use them for the chapter that overruns.\n"
    return out


# ---------- rendering ----------

def yq(v):
    if isinstance(v, (list, tuple)):
        return "[" + ", ".join(yq(str(i)) for i in v) + "]"
    return '"' + str(v).replace("\\", "\\\\").replace('"', '\\"') + '"'


def mark(kind, body):
    """Generated text between markers with its own hash, so --update sees whether someone edited it."""
    return f"<!-- {kind} {digest(body)} -->\n{body}\n<!-- /{kind.split()[0]} -->"


def digest(body):
    return hashlib.sha256(body.strip().encode()).hexdigest()[:10]


def resource_line(r):
    name = f"[{r['title']}]({r['url']})" if r.get("url") else r["title"]
    line = f"- {name}"
    if text(r.get("read")):
        line += f": {text(r['read'])}"
    if num(r.get("minutes")):
        line += f" ({fmt(num(r['minutes']))} min)"
    return line + ("" if r.get("checked") is True else " *(not opened while planning)*")


def task_body(t):
    lines = [f"**Do:** {text(t['do'])}"]
    if text(t.get("use")):
        lines.append(f"**Use:** {text(t['use'])}")
    lines.append(f"**Done when:** {text(t['done_when'])}")
    if num(t.get("minutes")):
        lines.append(f"**Time:** {fmt(num(t['minutes']))} min" + (" in one block" if t.get("long") else ""))
    return "\n\n".join(lines)


def topic_lines(c):
    out = []
    for t in c["topics"]:
        line = f"- **{t['name']}**" + (": " + ", ".join(t["covers"]) if t["covers"] else "")
        out.append(line + (f". *Depth:* {t['depth']}" if t["depth"] else ""))
    return "\n".join(out)


def brief(c):
    paras = [f"**Why this chapter:** {c['purpose']}"]
    for label, v in (("Leaves behind", c["leaves"]), ("You are done when", c["completion_check"]),
                     ("Time", f"{fmt(c['hours'])} h" if c["hours"] else c["effort"]),
                     ("Builds on", ", ".join(c["builds_on"])), ("How deep", c["depth"]),
                     ("Typical mistake", c["pitfall"]), ("Style", c["style"])):
        if v:
            paras.append(f"**{label}:** {v}")
    if c["resources"]:
        paras.append("**Read first:**\n\n" + "\n".join(resource_line(r) for r in c["resources"]))
    if c["tasks"]:
        paras.append(f"**Then start:** [{c['tasks'][0]['title']}](practice.md)")
    paras.append("**Topics:**\n\n" + topic_lines(c))
    if c["levels"]:
        rows = []
        for name, definition in c["levels"]:
            scope = c["tier_scope"].get(name.lower(), "")
            rows.append(f"- **{name}**" + (f": {definition}" if definition else "") + (f" *Here:* {scope}" if scope else ""))
        paras.append("**Levels:**\n\n" + "\n".join(rows))
    return "\n\n".join(paras)


def crumb(c):
    where = " › ".join(x for x in (c["section"], c["module"]) if x)
    lines = [f"> {where or c['repo']} · chapter {c['pos']} of {c['pos_total']}"]
    lines += [f"> {a}" for a in (c["section_arc"], c["module_arc"]) if a]
    return "\n>\n".join(lines)


def nav(c, stem):
    sibs = " · ".join(f"[{f['stem'].replace('_', ' ')}]({f['stem']}.md)" for f in c["files"] if f["stem"] != stem)
    parts = [f"**This chapter:** {sibs}"] if sibs else []
    for label, other in (("Previous", c["prev"]), ("Next", c["next"])):
        if other:
            parts.append(f"**{label}:** [{other['chapter']}]({os.path.relpath(os.path.join(other['path'], 'learning.md'), c['path'])})")
    return "\n\n".join(parts)


def learning_file(c):
    front = [("title", yq(c["chapter"])), ("position", yq(f"{c['pos']} of {c['pos_total']}")),
             ("builds_on", yq(c["builds_on"])), ("prev", yq(c["prev"]["chapter"] if c["prev"] else "")),
             ("next", yq(c["next"]["chapter"] if c["next"] else "")), ("status", yq("todo"))]
    if c["levels"]:
        front.append(("tier_reached", yq("none")))
    return ("---\n" + "\n".join(f"{k}: {v}" for k, v in front) + f"\n---\n\n# {c['chapter']}\n\n{crumb(c)}\n\n"
            f"<!-- {ARTICLE_PROMPT} -->\n\n## Brief\n\n{mark('brief', brief(c))}\n\n"
            "## My notes\n\n<!-- Your own notes and questions. Nobody else changes this section. -->\n\n"
            f"## Sources\n\n<!-- What you actually read. -->\n\n---\n\n{nav(c, 'learning')}\n")


def task_block(t):
    return f"## {t['title']}\n\n{mark('task ' + slug(t['title']), task_body(t))}\n\n**My result:**\n"


def practice_file(c):
    if c["tasks"]:
        body = "\n".join(task_block(t) for t in c["tasks"])
    else:
        body = "## Task 1\n\n**Do:**\n\n**Done when:**\n\n**My result:**\n"
    return (f"# Practice: {c['chapter']}\n\nWhy and what to read first: [the brief](learning.md#brief).\n\n"
            f"{body}\n---\n\n{nav(c, 'practice')}\n")


def form_file(c, spec):
    count = c["counts"][spec["stem"]]
    blocks = "\n\n".join(f"## {spec['item']} {i}\n\n" + "\n\n".join(f"**{s}:**" for s in spec["slots"]) for i in range(1, count + 1))
    return (f"# {spec['title']}: {c['chapter']}\n\n{spec['framing']} Assignment: [the brief](learning.md#brief).\n\n"
            f"{blocks}\n\n---\n\n{nav(c, spec['stem'])}\n")


def bullets(title, items):
    return f"\n## {title}\n\n" + "".join(f"- {text(i)}\n" for i in items) if items else ""


def plan_md(plan, chapters, out, links):
    s = f"# {text(plan.get('title')) or text(plan['repo_name'])}\n\n{text(plan['goal'])}\n\n"
    s += f"**Final test:** {text(plan.get('goal_check')) or 'not defined yet'}\n"
    if text(plan.get("verdict")):
        s += f"\n**Is the time enough?** {text(plan['verdict'])}\n"
    dp = plan.get("decision_point")
    if dp:
        s += f"\n**Decide after \"{dp['after']}\":** {text(dp['rule'])}\n"
    if plan.get("claims_checked"):
        s += "\n## What the request took for granted\n\n"
        for c in plan["claims_checked"]:
            s += f"- **\"{text(c['claim'])}\"** {text(c['finding'])} *Source: {text(c['source'])}{'' if c.get('checked') is True else ' (page not opened)'}*\n"
    if plan.get("services"):
        s += "\n## What it depends on\n\n"
        for x in plan["services"]:
            line = ". ".join(y.rstrip(".") for y in (text(x.get("finding")), text(x.get("source"))) if y)
            s += f"- **{text(x['name'])}:** {x['status']}" + (f". {line}" if line else "") + "\n"
    for label, k in (("Target", "target"), ("Starting level", "level"), ("Deadline", "deadline"), ("Practice questions", "practice_source"), ("Horizon", "horizon")):
        if text(plan.get(k)):
            s += f"\n**{label}:** {text(plan[k])}\n"
    s += schedule(plan, chapters)
    s += "\n## Chapters\n"
    last = None
    for c in chapters:
        group = " › ".join(x for x in (c["section"], c["module"]) if x)
        if group and group != last:
            s += f"\n### {group}\n"
            last = group
        head = f"[{c['chapter']}]({os.path.relpath(os.path.join(c['path'], 'learning.md'), out)})" if links else c["chapter"]
        hours = f" ({fmt(c['hours'])} h)" if c["hours"] else (f" ({c['effort']})" if c["effort"] else "")
        s += f"\n{'####' if group else '###'} {c['n']}. {head}{hours}\n\n{c['purpose']}\n\n"
        if c["leaves"]:
            s += f"- **Leaves behind:** {c['leaves']}\n"
        s += f"- **Done when:** {c['completion_check'] or 'not defined yet'}\n"
        s += "- **Topics:** " + "; ".join(t["name"] + (f" ({', '.join(t['covers'])})" if t["covers"] else "") for t in c["topics"]) + "\n"
        if c["builds_on"]:
            s += f"- **Builds on:** {', '.join(c['builds_on'])}\n"
        if not links:
            if c["pitfall"]:
                s += f"- **Typical mistake:** {c['pitfall']}\n"
            if c["resources"]:
                s += "\nRead first:\n\n" + "\n".join(resource_line(r) for r in c["resources"]) + "\n"
            for t in c["tasks"]:
                s += f"\n**{t['title']}**" + (f" ({fmt(num(t['minutes']))} min)" if num(t.get("minutes")) else "") + f"\n\n- Do: {text(t['do'])}\n"
                if text(t.get("use")):
                    s += f"- Use: {text(t['use'])}\n"
                s += f"- Done when: {text(t['done_when'])}\n"
    s += bullets("Left out", plan.get("excluded")) + bullets("Assumptions", plan.get("assumptions"))
    s += bullets("Looked up", plan.get("research_notes"))
    return s


def readme(plan, chapters, out, plan_path):
    first = chapters[0]
    link = f"{os.path.basename(first['path'])}/learning.md" if not first["section"] else \
        "/".join(first["path"].split(os.sep)[-3:]) + "/learning.md"
    s = f"# {text(plan.get('title')) or text(plan['repo_name'])}\n\n{text(plan['goal'])}\n\n"
    if text(plan.get("goal_check")):
        s += f"**Final test:** {text(plan['goal_check'])}\n\n"
    s += (f"**Start here:** [{first['chapter']}]({link}). The whole path with the schedule is in [PLAN.md](PLAN.md); "
          "tick off your work in [progress.md](progress.md).\n\n"
          "In each chapter, `learning.md` says why, what to read and when you are done; `practice.md` has the tasks, "
          "with room for your results. Move on when you pass \"You are done when\", not when you have read everything.\n")
    levels = first["levels"]
    if levels:
        s += "\n**Levels:** " + " → ".join(n for n, _ in levels) + "\n"
    script, home = os.path.abspath(__file__), os.path.expanduser("~")
    if script.startswith(home + os.sep):
        script = "~" + script[len(home):]
    s += (f"\nTo change the path, edit the plan file and run this here; your notes, results and ticks stay:\n\n"
          f"```bash\npython3 {script.replace(' ', chr(92) + ' ')} \"{os.path.relpath(os.path.abspath(plan_path), os.path.abspath(out))}\" --out . --update\n```\n")
    return s


def progress_md(chapters):
    levels = bool(chapters[0]["levels"])
    head = ["Chapter", "Hours", "Status"] + (["Tier reached"] if levels else [])
    s = "# Progress\n\nStatus: `todo`, `learning` or `done`. A chapter is done when you pass its check.\n\n"
    s += "| " + " | ".join(head) + " |\n|" + "---|" * len(head) + "\n"
    for c in chapters:
        row = [cell(c["chapter"]), fmt(c["hours"]) if c["hours"] else "", "todo"] + (["none"] if levels else [])
        s += "| " + " | ".join(row) + " |\n"
    for c in chapters:
        s += f"\n## {c['chapter']}\n\n"
        s += "".join(f"- [ ] {t['title']}\n" for t in c["tasks"])
        s += f"- [ ] Check passed: {c['completion_check'] or 'define it first'}\n"
    return s


# ---------- updating ----------

FRONT_KEYS = ("title", "position", "builds_on", "prev", "next")
CRUMB = re.compile(r"^> .* · chapter \d+ of \d+$", re.M)
FOOTER = ("**This chapter:**", "**Previous:**", "**Next:**")
BRIEF = re.compile(r"<!-- brief (\w+) -->\n(.*?)\n<!-- /brief -->", re.S)
TASK = re.compile(r"<!-- task ([\w-]+) (\w+) -->\n(.*?)\n<!-- /task -->", re.S)


def refresh_footer(old, new):
    head, sep, foot = old.rpartition("\n---\n")
    if not sep or any(x.strip() and not x.startswith(FOOTER) for x in foot.splitlines()):
        return old, ["the links at the bottom"]
    return head + sep + new.rpartition("\n---\n")[2], []


def refresh_learning(old, new):
    out, left = refresh_footer(old, new)
    front = re.match(r"---\n.*?\n---\n", out, re.S)
    if front:
        block = front.group(0)
        for k in FRONT_KEYS:
            line = re.search(rf"^{k}: .*$", new, re.M).group(0)
            block = re.sub(rf"^{k}: .*$", lambda _: line, block, count=1, flags=re.M)
        out = block + out[front.end():]
    c = CRUMB.search(new).group(0)
    out = CRUMB.sub(lambda _: c, out, count=1)
    a, b = BRIEF.search(out), BRIEF.search(new)
    if not a:
        left.append("the brief (made by an older version or removed)")
    elif a.group(2).strip() != b.group(2).strip():
        if digest(a.group(2)) != a.group(1):
            left.append("the brief (edited by hand)")
        else:
            out = out[:a.start()] + b.group(0) + out[a.end():]
    return out, left


def refresh_practice(old, new):
    out, left = refresh_footer(old, new)
    have = {m.group(1) for m in TASK.finditer(out)}
    if not have:
        return out, left + (["the tasks (made by an older version or removed)"] if TASK.search(new) else [])
    want = {m.group(1): m for m in TASK.finditer(new)}

    def swap(m):
        n = want.get(m.group(1))
        if n is None:
            left.append(f"task \"{m.group(1)}\" (no longer in the plan)")
        elif digest(m.group(3)) != m.group(2):
            if n.group(3).strip() != m.group(3).strip():
                left.append(f"task \"{m.group(1)}\" (edited by hand)")
        else:
            return n.group(0)
        return m.group(0)

    out = TASK.sub(swap, out)
    added = [b for b in re.findall(r"^## .*?(?=^## |^---$)", new, re.S | re.M) if TASK.search(b) and TASK.search(b).group(1) not in have]
    if added:
        head, sep, foot = out.rpartition("\n---\n")
        if not sep:
            left += [f"task \"{TASK.search(b).group(1)}\" (new, could not be added)" for b in added]
        else:
            out = head.rstrip("\n") + "\n\n" + "\n".join(added).rstrip("\n") + "\n" + sep + foot
    return out, left


def refresh_form(old, new):
    return refresh_footer(old, new)


def read_table(s):
    """Rows of the progress table by chapter name; also reads the wider table of older versions."""
    rows, head = {}, None
    for line in s.splitlines():
        if not line.startswith("|"):
            if rows:
                break
            continue
        cells = [x.strip() for x in line.strip().strip("|").split("|")]
        if head is None:
            head = cells
        elif len(cells) == len(head) and "Chapter" in head and not set("".join(cells)) <= set("-: "):
            row = dict(zip(head, cells))
            rows[row["Chapter"]] = row
    return rows


def merge_progress(old, new):
    kept, head, lines = read_table(old), None, []
    table, _, body = new.partition("\n## ")
    for line in table.splitlines():
        if line.startswith("|"):
            cells = [x.strip() for x in line.strip().strip("|").split("|")]
            if head is None:
                head = cells
            elif cells[0] in kept:
                row = dict(zip(head, cells))
                for k in ("Status", "Tier reached"):
                    if k in row and kept[cells[0]].get(k):
                        row[k] = kept[cells[0]][k]
                line = "| " + " | ".join(row[h] for h in head) + " |"
        lines.append(line)

    def parts(s):
        out = {}
        for b in re.split(r"^#{2,3} ", s, flags=re.M)[1:]:
            name, _, rest = b.partition("\n")
            out[name.split(" › ")[-1].strip()] = rest
        return out

    before, blocks = parts(old), []
    for b in ("\n## " + body).split("\n## ")[1:]:
        name, _, rest = b.partition("\n")
        prev = before.pop(name.strip(), "")
        ticked = {m.strip() for m in re.findall(r"^- \[[xX]\] (.*)$", prev, re.M)}
        fresh = {m.strip() for m in re.findall(r"^- \[ \] (.*)$", rest, re.M)}
        rest = re.sub(r"^- \[ \] (.*)$", lambda m: f"- [x] {m.group(1)}" if m.group(1).strip() in ticked else m.group(0), rest, flags=re.M)
        extra = [f"- [x] {t} (before the plan changed)" if not t.endswith("(before the plan changed)") else f"- [x] {t}"
                 for t in sorted(ticked - fresh)]
        extra += [x for x in prev.splitlines() if x.strip() and not x.startswith(("- [", "<details", "</details"))]
        blocks.append(f"{name}\n{rest.rstrip()}\n" + ("\n" + "\n".join(extra) + "\n" if extra else ""))
    return "\n".join(lines) + "\n\n## " + "\n## ".join(blocks), []


class Writer:
    def __init__(self, dry, force, update):
        self.dry, self.force, self.update = dry, force, update
        self.new, self.skipped, self.changed, self.left = [], [], [], []

    def write(self, path, content, refresher):
        if os.path.exists(path) and not self.force:
            if not self.update:
                self.skipped.append(path)
                return
            with open(path, encoding="utf-8") as f:
                old = f.read()
            content, left = refresher(old, content)
            self.left += [(path, x) for x in left]
            if content == old:
                return
            self.changed.append(path)
        else:
            self.new.append(path)
        if not self.dry:
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)


# ---------- putting it together ----------

def clamp(v, lo, hi, default):
    try:
        return max(lo, min(hi, int(v)))
    except (TypeError, ValueError):
        return default


def ladder(plan):
    """Levels only when the plan asks for them with `profile`."""
    name = text(plan.get("profile")).lower()
    if not name:
        return [], {}
    if name == "custom":
        tiers = [(str(t[0]), str(t[1])) for t in plan.get("tiers") or [] if isinstance(t, (list, tuple)) and len(t) >= 2]
        if not 1 <= len(tiers) <= MAX_TIERS or any(not a.strip() or not b.strip() for a, b in tiers):
            die("profile custom needs 1 to 4 `tiers`, each [name, one-line test]")
        return tiers[:clamp(plan.get("tier_count"), 1, MAX_TIERS, len(tiers))], {}
    if name not in PROFILES:
        die(f"unknown profile: {name}. Known: {', '.join(sorted(PROFILES))}, custom. Or leave it out: no levels")
    p = PROFILES[name]
    return p["tiers"][:clamp(plan.get("tier_count"), 1, MAX_TIERS, 2)], p.get("files") or {}


def chosen_files(plan, overrides):
    want = plan.get("chapter_files", DEFAULT_FILES)
    known = [f["stem"] for f in FILES]
    if not isinstance(want, list) or any(w not in known for w in want) or len(set(want)) != len(want) or "learning" not in want:
        die(f"`chapter_files` must be a list with learning in it; choose from {', '.join(known)}")
    if "practice" not in want:
        die("`chapter_files` needs practice: that is where the tasks go")
    return [dict(f, **({} if f["stem"] == "practice" else overrides.get(f["stem"], {}))) for f in FILES if f["stem"] in want]


def topic(t):
    if isinstance(t, dict):
        return {"name": text(t.get("name")), "covers": [text(x) for x in t.get("covers") or []], "depth": text(t.get("depth"))}
    return {"name": text(t), "covers": [], "depth": ""}


def collect(plan, out, files, levels):
    chapters, counts = [], plan.get("counts") if isinstance(plan.get("counts"), dict) else {}
    dirs, used = {}, {}
    flat = plan.get("chapters") is not None
    for sec, mod, chaps in groups(plan):
        if flat:
            base = out
        else:
            if id(sec) not in dirs:
                dirs[id(sec)] = [f"{len(dirs) + 1:02d}-{slug(sec['name'])}", 0]
            d = dirs[id(sec)]
            d[1] += 1
            base = os.path.join(out, d[0], f"{d[1]:02d}-{slug(mod['name'])}")
        for i, ch in enumerate(chaps, 1):
            name = uniquify(slug(ch["name"]), used.setdefault(base, set()))
            chapters.append({
                "n": len(chapters) + 1, "repo": text(plan.get("title")) or text(plan["repo_name"]),
                "section": text(sec.get("name")), "module": text(mod.get("name")),
                "section_arc": text(sec.get("arc")), "module_arc": text(mod.get("arc")),
                "chapter": text(ch["name"]), "path": os.path.join(base, f"{i:02d}-{name}" if flat else name),
                "pos": i, "pos_total": len(chaps), "hours": num(ch.get("hours")),
                "tasks": ch.get("tasks") or [], "resources": ch.get("resources") or [],
                "builds_on": ch.get("builds_on") or [], "topics": [topic(t) for t in ch["topics"]],
                "tier_scope": {str(k).lower(): text(v) for k, v in (ch.get("tiers") or {}).items()},
                "levels": levels, "files": files,
                "counts": {f["stem"]: clamp(counts.get(f["stem"]), 1, 20, f["count"]) for f in files if "count" in f},
                **{k: text(ch.get(k)) for k in ("purpose", "depth", "style", "leaves", "completion_check", "effort", "pitfall")},
            })
    for i, c in enumerate(chapters):
        c["prev"] = chapters[i - 1] if i else None
        c["next"] = chapters[i + 1] if i + 1 < len(chapters) else None
    return chapters


def existing_dirs(plan, chapters, out):
    """Flat repos: a chapter keeps its folder number when one is inserted before it, so links and work stay.
    The new one gets the next free number; the order is in PLAN.md and in the links."""
    if plan.get("chapters") is None or not os.path.isdir(out):
        return
    have = {re.sub(r"^\d+-", "", d): d for d in os.listdir(out) if re.match(r"^\d+-", d) and os.path.isdir(os.path.join(out, d))}
    for c in chapters:
        d = have.get(re.sub(r"^\d+-", "", os.path.basename(c["path"])))
        if d:
            c["path"] = os.path.join(out, d)
    taken = {os.path.basename(c["path"]).split("-")[0] for c in chapters if os.path.isdir(c["path"])}
    for c in chapters:
        base = os.path.basename(c["path"])
        if not os.path.isdir(c["path"]) and base.split("-")[0] in taken:
            number = max(int(x) for x in taken) + 1
            c["path"] = os.path.join(out, f"{number:02d}-{base.split('-', 1)[1]}")
            taken.add(os.path.basename(c["path"]).split("-")[0])


def check_links(chapters, plan):
    import urllib.error
    import urllib.request
    urls = []
    for c in chapters:
        urls += [r["url"] for r in c["resources"] if r.get("url")] + re.findall(r"https?://[^\s)\"]+", " ".join(text(t.get("use")) + " " + text(t["do"]) for t in c["tasks"]))
    for c in plan.get("claims_checked") or []:
        urls += re.findall(r"https?://[^\s)\"]+", c["source"])
    for s in [x.get("source") for x in plan.get("services") or []] + [plan.get("practice_source")]:
        urls += re.findall(r"https?://[^\s)\"]+", text(s))
    bad = 0
    for u in dict.fromkeys(x.rstrip(".,;") for x in urls):
        try:
            req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (link check)"})
            with urllib.request.urlopen(req, timeout=15) as r:
                moved = r.geturl().rstrip("/") != u.rstrip("/")
                print(f"  ok     {u}" + (f"  -> now {r.geturl()}" if moved else ""))
        except urllib.error.HTTPError as e:
            if e.code in (404, 410):
                bad += 1
                print(f"  FIX    {u}: does not exist ({e.code}). Replace or remove it")
            else:
                print(f"  CHECK  {u}: refuses automatic requests ({e.code}), so this says nothing")
        except Exception as e:
            bad += 1
            print(f"  FIX    {u}: no answer ({e.__class__.__name__}). Wrong address, or no internet")
    print(f"{len(set(urls))} link(s). An answer does not prove that the page fits: open it.")
    sys.exit(2 if bad else 0)


def walk(chapters):
    """Tasks with what they use, for the reading that no script can do."""
    print("\nWalk through it. For each thing under `uses`: does the learner have it, or which earlier task makes it?")
    for c in chapters:
        for i, t in enumerate(c["tasks"], 1):
            again = re.search(r"\b" + COUNT + r" times\b", text(t["do"]), re.I)
            m = num(t.get("minutes")) or 0
            each = f", {again.group(0)}: {fmt(round(m / count(again.group(1))))} min each" if again and count(again.group(1)) > 1 else ""
            print(f"  {c['n']}.{i} {t['title']} ({fmt(m)} min{each}) uses: {text(t.get('use')) or 'nothing named'}")
        print(f"      leaves: {c['leaves']}")


def summary(plan, chapters, out, plan_only):
    """The figures for the reply, so that reply and files agree."""
    print("\nFor the reply (use these figures):")
    total, avail = sum(c["hours"] or 0 for c in chapters), budget(plan)
    line = f"  {len(chapters)} chapters, {fmt(total)} h"
    if avail:
        line += f" of {fmt(avail)} h, {fmt(avail - total)} h spare"
    print(line)
    early = plan.get("early")
    if early:
        for key, label in (("first_result", "first result"), ("first_measure", "first measurement"), ("first_audience", "first other person")):
            if not early.get(key):
                continue
            i = next(i for i, c in enumerate(chapters) if c["chapter"] == early[key])
            print(f"  {label}: chapter {i + 1}, done after {fmt(sum(c['hours'] or 0 for c in chapters[:i + 1]))} h")
    pw = num(plan.get("hours_per_week"))
    if pw and avail and all(c["hours"] for c in chapters):
        for week, parts, _ in weeks_of(chapters, pw, None):
            print(f"  week {week}: " + "; ".join(f"{c['n']}. {c['chapter']}" for c, _ in parts))
    if chapters[0]["tasks"]:
        print(f"  first task: {chapters[0]['tasks'][0]['title']}")
    print(f"  open first: {out if plan_only else os.path.join(out, 'README.md')}")


def main():
    ap = argparse.ArgumentParser(description="Check a learning plan and write it as a repository or one plan file.")
    ap.add_argument("plan")
    ap.add_argument("--out", help="folder of the repository, or the .md file with --plan-only")
    ap.add_argument("--dry-run", action="store_true", help="check only, write nothing")
    ap.add_argument("--plan-only", action="store_true", help="write one plan file, no repository")
    ap.add_argument("--check-links", action="store_true", help="ask every link whether it exists, then stop")
    ap.add_argument("--allow-gaps", action="store_true", help="write although FIX lines are left")
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--update", action="store_true", help="the plan changed: refresh generated text, keep the learner's work")
    mode.add_argument("--force", action="store_true", help="overwrite everything, the learner's work too")
    a = ap.parse_args()

    plan = load_plan(a.plan)
    errs = structure_errors(plan)
    if errs:
        die("the plan cannot be read as it is:\n  - " + "\n  - ".join(errs))
    levels, overrides = ladder(plan)
    files = chosen_files(plan, overrides)
    out = a.out or (f"{slug(plan['repo_name'])}.md" if a.plan_only else os.path.join(".", slug(plan["repo_name"])))
    if a.plan_only and not out.endswith(".md"):
        die("--plan-only writes one file: give --out NAME.md")
    if not a.plan_only and out.endswith(".md"):
        die("--out ends in .md: add --plan-only for a single plan file, or name a folder")
    chapters = collect(plan, out, files, levels)
    if a.check_links:
        check_links(chapters, plan)
    if a.update and not a.plan_only:
        existing_dirs(plan, chapters, out)

    fix, check = review(plan, chapters)
    for label, items in (("FIX", fix), ("CHECK", check)):
        for x in items:
            print(f"{label}  {x}")
    if not fix and not check:
        print("no gaps found")
    if not a.plan_only and os.path.relpath(os.path.abspath(a.plan), os.path.abspath(out)).startswith(".."):
        print(f"CHECK  the plan file lies outside the repository. Save it as {os.path.join(out, 'plan.json')}, so that the learner can change the path later")
    if a.dry_run and not fix:
        walk(chapters)
    if fix and not (a.dry_run or a.allow_gaps or a.update):
        die(f"nothing written: {len(fix)} FIX line(s) above. Correct the plan file and run again")

    w = Writer(a.dry_run, a.force, a.update)
    whole = lambda _old, new: (new, [])
    if a.plan_only:
        w.write(out, plan_md(plan, chapters, os.path.dirname(out) or ".", False), whole)
    else:
        for c in chapters:
            for f in files:
                p = os.path.join(c["path"], f["stem"] + ".md")
                if f["stem"] == "learning":
                    w.write(p, learning_file(c), refresh_learning)
                elif f["stem"] == "practice":
                    w.write(p, practice_file(c), refresh_practice)
                else:
                    w.write(p, form_file(c, f), refresh_form)
        w.write(os.path.join(out, "README.md"), readme(plan, chapters, out, a.plan), whole)
        w.write(os.path.join(out, "PLAN.md"), plan_md(plan, chapters, out, True), whole)
        w.write(os.path.join(out, "progress.md"), progress_md(chapters), merge_progress)

    would = "would be " if a.dry_run else ""
    print(f"\n{len(w.new)} file(s) {would}written, {len(w.changed)} {would}updated: {out}")
    for p in w.changed:
        print(f"  updated  {p}")
    if w.skipped:
        print(f"{len(w.skipped)} file(s) exist already and were left alone. If the plan changed, run again with --update")
    if w.left:
        print("left as they are, change by hand where needed:")
        for p, why in w.left:
            print(f"  {p}: {why}")
    if a.update and not a.plan_only and os.path.isdir(out):
        mine = {os.path.abspath(c["path"]) for c in chapters}
        for root, _, names in os.walk(out):
            if "learning.md" in names and os.path.abspath(root) not in mine:
                print(f"  {root}: no longer in the plan, kept")
    summary(plan, chapters, out, a.plan_only)


if __name__ == "__main__":
    main()
