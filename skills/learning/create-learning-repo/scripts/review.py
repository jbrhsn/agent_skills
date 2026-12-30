# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Check the review of somebody's study plan before it is sent. Writes nothing.

    uv run review.py review.json

review.json is your own working sheet; its fields are in references/review.md. The script finds what
stands before the thing it needs, adds up the hours, and names every difference between the plan and
your better version that no finding explains. Without uv, `python3 review.py ...` does the same.
"""

import json
import sys

sys.dont_write_bytecode = True

POINTS = ("relevance", "missing", "proof", "early_result", "strengths")


def die(msg):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(1)


def num(v):
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def fmt(n):
    return f"{n:.2f}".rstrip("0").rstrip(".")


def filled(v):
    return isinstance(v, str) and bool(v.strip())


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
    except OSError as e:
        die(f"{path}: {e.strerror}")
    except json.JSONDecodeError as e:
        die(f"{path} is not valid JSON, line {e.lineno} column {e.colno}: {e.msg}")
    if not isinstance(d, dict):
        die("the sheet must be a mapping at the top level")
    errs = []
    for k in ("weeks", "hours_per_week"):
        if d.get(k) is not None and not num(d[k]):
            errs.append(f"`{k}` must be a number above 0; leave it out if the user gave none")
    for part in ("plan", "better"):
        rows = d.get(part)
        if rows is None and part == "better":
            continue
        if not isinstance(rows, list) or not rows or any(not isinstance(x, dict) for x in rows):
            errs.append(f"`{part}` must be a nonempty list of mappings with item, week, hours, needs")
            continue
        seen = set()
        for i, x in enumerate(rows, 1):
            if not filled(x.get("item")):
                errs.append(f"{part} {i}: `item` must be a text")
                continue
            if x["item"] in seen:
                errs.append(f"{part} {i}: \"{x['item']}\" is used twice")
            seen.add(x["item"])
            for k in ("week", "hours"):
                if x.get(k) is not None and num(x[k]) is None:
                    errs.append(f"{part} {i}: `{k}` must be a number")
            for k in ("needs", "from"):
                v = x.get(k, [] if k == "from" else None)
                if not isinstance(v, list) or any(not isinstance(y, str) for y in v):
                    errs.append(f"{part} {i} ({x['item']}): `{k}` must be a list of texts" + ("; [] if a beginner can start with it" if k == "needs" else ""))
    for k, keys in (("findings", ("wrong", "effect", "instead")), ("facts", ("statement", "finding", "source"))):
        rows = d.get(k)
        if not isinstance(rows, list) or any(not isinstance(x, dict) for x in rows):
            errs.append(f"`{k}` must be a list of mappings with {', '.join(keys)}" + ("; [] if the plan states none" if k == "facts" else ""))
            continue
        for i, x in enumerate(rows, 1):
            errs += [f"{k} {i}: `{kk}` must be a text" for kk in keys if not filled(x.get(kk))]
            if k == "facts" and not isinstance(x.get("right"), bool):
                errs.append(f"facts {i}: `right` must be true or false: is the statement in the plan right?")
            if k == "findings" and (not isinstance(x.get("about"), list) or not x["about"] or any(not isinstance(y, str) for y in x["about"])):
                errs.append(f"findings {i}: `about` must list the exact items it is about, or [\"whole plan\"]")
    if errs:
        die("the sheet cannot be read as it is:\n  - " + "\n  - ".join(errs))
    return d


def ordered(rows):
    last, out = 0, []
    for i, x in enumerate(rows):
        last = num(x.get("week")) if num(x.get("week")) is not None else last
        out.append((last, i, x))
    return [x for _, _, x in sorted(out, key=lambda t: t[:2])]


def order_faults(rows, part, errs):
    """(item, need) where the need comes later; (item, need) where it is nowhere in the plan."""
    pos = {x["item"]: i for i, x in enumerate(ordered(rows))}
    late, absent = [], []
    for x in rows:
        for n in x["needs"]:
            if n.startswith("missing:"):
                absent.append((x["item"], n[8:].strip()))
            elif n not in pos:
                errs.append(f"{part}, \"{x['item']}\": needs \"{n}\", which is no item. Use the exact name, or \"missing: {n}\" if the plan never "
                            "teaches it. Leave out what this person already knows")
            elif pos[n] > pos[x["item"]]:
                late.append((x["item"], n))
    return late, absent


def main():
    if len(sys.argv) != 2 or sys.argv[1].startswith("-"):
        print(__doc__)
        sys.exit(0 if "-h" in sys.argv or "--help" in sys.argv else 1)
    d = load(sys.argv[1])
    fix, check, plan, better = [], [], d["plan"], d.get("better")
    about = {a.strip().lower() for f in d["findings"] for a in f["about"]}

    def told(*names):
        return any(n.strip().lower() in about for n in names)

    late, absent = order_faults(plan, "plan", fix)
    for item, need in late:
        if not told(item, need):
            fix.append(f"order: \"{item}\" needs \"{need}\", which comes later. No finding says so: add one, with both names in `about`")
    for item, need in absent:
        if not told(need, item):
            fix.append(f"missing: \"{item}\" needs \"{need}\", which the plan never teaches. No finding says so")
    if not any(x["needs"] for x in plan) and len(plan) > 3:
        fix.append("plan: no item needs anything. Ask for each one: what must I already be able to do for this?")
    points = d.get("points") if isinstance(d.get("points"), dict) else {}
    for p in POINTS:
        if not filled(points.get(p)):
            fix.append(f"points: `{p}` is empty. See its point in references/review.md; write \"fine\" only with the reason")
    for f in d["facts"]:
        if "http" not in f["source"]:
            check.append(f"fact \"{f['statement'][:60]}\": no link. Look it up, or say in the reply that it is unchecked")
        if not f["right"] and not told(f["statement"]):
            fix.append(f"fact \"{f['statement'][:60]}\" is wrong, but no finding has this statement in `about`")
    if len(d["findings"]) > 8:
        check.append(f"{len(d['findings'])} findings. Join those with one cause; put small ones into one closing line")

    pw, w = num(d.get("hours_per_week")), num(d.get("weeks"))
    avail = pw * w if pw and w else None

    def hours(rows):
        total, weeks = sum(num(x.get("hours")) or 0 for x in rows), {}
        for x in rows:
            if num(x.get("week")) is not None:
                weeks[num(x["week"])] = weeks.get(num(x["week"]), 0) + (num(x.get("hours")) or 0)
        return total, {k: v for k, v in sorted(weeks.items()) if pw and v > pw + 0.01}

    total, over = hours(plan)
    if better:
        kept = {x["item"]: [x["item"]] + x.get("from", []) for x in better}
        old = [x["item"] for x in ordered(plan)]
        for name, src in kept.items():
            for s in src[1:]:
                if s not in old:
                    fix.append(f"better, \"{name}\": `from` names \"{s}\", which is no item of the plan")
        seq = {}
        for i, x in enumerate(ordered(better)):
            for s in kept[x["item"]]:
                if s in old:
                    seq.setdefault(s, i)
        for o in old:
            if o not in seq and not told(o):
                fix.append(f"better: \"{o}\" is gone and no finding says why. Add it to a finding, or bring it back (`from` if it is part of another item)")
        for name, src in kept.items():
            if not any(s in old for s in src) and not told(name):
                fix.append(f"better: \"{name}\" is new and no finding says why. Put its name in the `about` of the finding that asks for it")
        inside = [o for o in old if o in seq]
        for i, a in enumerate(inside):
            for b in inside[i + 1:]:
                if seq[b] < seq[a] and not told(a, b):
                    fix.append(f"better: \"{b}\" now comes before \"{a}\", and no finding says that the order was wrong")
        for item, need in order_faults(better, "better", fix)[0]:
            fix.append(f"better: \"{item}\" still stands before \"{need}\", which it needs")
        btotal, bover = hours(better)
        if avail and btotal > avail * 0.92:
            fix.append(f"better: {fmt(btotal)} of {fmt(avail)} h are planned. Keep 10 to 15% free: at most {fmt(avail * 0.9)} h")
        for k, v in bover.items():
            fix.append(f"better, week {fmt(k)}: {fmt(v)} h, but a week has {fmt(pw)}")
        if w and any((num(x.get("week")) or 0) > w for x in better):
            fix.append(f"better: goes beyond week {fmt(w)}")
    elif late or (avail and total > avail):
        check.append("order or hours are wrong, but there is no `better` version. Fine only if two sentences are enough to correct it")

    for label, items in (("FIX", fix), ("CHECK", check)):
        for x in items:
            print(f"{label}  {x}")
    print("\nFor the reply (use these figures):")
    line = f"  the plan: {fmt(total)} h"
    if avail:
        line += f", available: {fmt(w)} weeks x {fmt(pw)} h = {fmt(avail)} h" + (f", {fmt(total - avail)} h too many" if total > avail else "")
    print(line)
    if over:
        print("  weeks over the limit: " + ", ".join(f"{fmt(k)} ({fmt(v)} h)" for k, v in over.items()))
    print("  what stands before the thing it needs:" + (" nothing" if not late else ""))
    for item, need in late:
        print(f"    {item}  <-  {need}")
    if better:
        print(f"  better version: {fmt(btotal)} h" + (f", {fmt(avail - btotal)} h spare" if avail else "") + "\n")
        print("| Week | What | Hours |\n|---|---|---|")
        for x in ordered(better):
            wk = fmt(num(x["week"])) if num(x.get("week")) is not None else ""
            print(f"| {wk} | {x['item']} | {fmt(num(x['hours'])) if num(x.get('hours')) else ''} |")
    if fix:
        print(f"\n{len(fix)} FIX line(s): correct the sheet, run again, then write the reply from it")
        sys.exit(2)


if __name__ == "__main__":
    main()
