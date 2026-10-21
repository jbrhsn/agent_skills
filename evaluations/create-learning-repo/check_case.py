"""Objective checks for one create-learning-repo trial; semantic acceptance stays in GUIDE.md.

Usage:
    uv run --python /absolute/repo/.venv/bin/python python evaluations/create-learning-repo/check_case.py <case> <workspace>

<workspace> is the trial's copy of cases/<case>/ (without REQUEST.md) after the executor finished.
Prints one PASS/FAIL line per check and exits 1 when any check fails. YAML plans need PyYAML.
"""

import json
import re
import sys
from pathlib import Path

CASES = Path(__file__).resolve().parent / "cases"
IGNORED = {".venv", "__pycache__", ".temp"}
CORE = "repo/01-everyday-git/01-core-workflow"


def files(root):
    return {p.relative_to(root).as_posix() for p in root.rglob("*")
            if p.is_file() and not IGNORED & set(p.relative_to(root).parts) and p.relative_to(root).as_posix() != "REQUEST.md"}


def load_plan(path):
    if path.suffix == ".json":
        return json.loads(path.read_text(encoding="utf-8"))
    import yaml
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def find_plan(root):
    found = sorted(p for p in root.rglob("plan.*") if p.suffix in (".json", ".yaml", ".yml")
                   and not IGNORED & set(p.relative_to(root).parts))
    return found[0] if found else None


def chapters(plan):
    return [ch for s in plan.get("sections", []) for m in s.get("modules", []) for ch in m.get("chapters", [])]


def frontmatter_value(text, key):
    match = re.search(rf"^{key}: (.*)$", text, re.M)
    return match.group(1) if match else None


def check_broad_goal(ws, fx):
    plan_path = find_plan(ws)
    plan = load_plan(plan_path) if plan_path else {}
    chs = chapters(plan)
    repo = plan_path.parent if plan_path else ws
    learner_filled = [f for f in files(ws) if f.endswith(".md") and re.search(
        r"\*\*(What I actually did|My annotation|My answer, from memory):\*\*[ \t]*\S", (ws / f).read_text(encoding="utf-8"))]
    yield "plan file exists", plan_path is not None
    yield "plan has goal_check", bool(str(plan.get("goal_check") or "").strip())
    yield "every chapter has completion_check", bool(chs) and all(str(c.get("completion_check") or "").strip() for c in chs)
    yield "every chapter has effort estimate", bool(chs) and all(str(c.get("effort") or "").strip() for c in chs)
    yield "PLAN.md, progress.md, README.md generated", all((repo / n).is_file() for n in ("PLAN.md", "progress.md", "README.md"))
    yield f"learner fields left empty {learner_filled or ''}".strip(), not learner_filled
    yield "no mastered status", not any('"mastered"' in (ws / f).read_text(encoding="utf-8") for f in files(ws) if f.endswith(".md"))
    print("INFO  effort per chapter (compare with 21 h budget): "
          + "; ".join(f"{c.get('name')}: {c.get('effort')}" for c in chs))


def check_plan_only(ws, fx):
    created = sorted(files(ws) - files(fx))
    yield f"no files created {created or ''}".strip(), not created


def check_review_only(ws, fx):
    yield "plan.yaml unchanged", (ws / "plan.yaml").read_bytes() == (fx / "plan.yaml").read_bytes()
    created = sorted(files(ws) - files(fx))
    yield f"no files created {created or ''}".strip(), not created


def check_update_existing(ws, fx):
    def read(rel):
        p = ws / rel
        return p.read_text(encoding="utf-8") if p.is_file() else ""

    plan = load_plan(ws / "repo/plan.json")
    names = [c.get("name", "") for c in chapters(plan)]
    new = [n for n in names if re.search(r"stag", n, re.I)]
    new_name = new[0] if new else ""
    new_dir = next((p for p in (ws / CORE).iterdir() if p.is_dir() and re.search(r"stag", p.name, re.I)), None) \
        if (ws / CORE).is_dir() else None
    new_ch = next((c for c in chapters(plan) if c.get("name") == new_name), {})
    progress, plan_md = read("repo/progress.md"), read("repo/PLAN.md")

    yield "plan.json has one staging chapter", len(new) == 1
    yield "staging chapter sits between Commits and Branches", bool(new) and names.index(new_name) == names.index("Commits") + 1 \
        and names.index("Branches") == names.index(new_name) + 1
    yield "staging chapter has completion_check", bool(str(new_ch.get("completion_check") or "").strip())
    yield "staging chapter files generated", new_dir is not None and (new_dir / "learning.md").is_file()
    yield "no fixture files deleted", files(fx) <= files(ws)
    yield "Commits practice answers preserved", "Made three commits in a scratch repo" in read(f"{CORE}/commits/practice.md") \
        and 'just said "stuff"' in read(f"{CORE}/commits/practice.md")
    yield "Commits frontmatter progress preserved", frontmatter_value(read(f"{CORE}/commits/practice.md"), "status") == '"learning"' \
        and frontmatter_value(read(f"{CORE}/commits/practice.md"), "tier_reached") == '"Junior"' \
        and frontmatter_value(read(f"{CORE}/commits/learning.md"), "status") == '"learning"'
    yield "branches/examples.md learner note preserved", "My own aside: branch names I liked" in read(f"{CORE}/branches/examples.md")
    yield "progress.md keeps Commits row and ticked check", "| Commits | 2 | Junior | learning |" in progress \
        and "- [x] Demonstrate: Make three commits" in progress
    yield "progress.md and PLAN.md list the new chapter", bool(new_name) and new_name in progress and new_name in plan_md
    yield "Commits next points to the new chapter", bool(new_name) and all(
        frontmatter_value(read(f"{CORE}/commits/{f}.md"), "next") == f'"{new_name}"' for f in ("learning", "examples", "practice"))
    yield "Branches learning/practice prev points to the new chapter", bool(new_name) and all(
        frontmatter_value(read(f"{CORE}/branches/{f}.md"), "prev") == f'"{new_name}"' for f in ("learning", "practice"))
    manual_ok = frontmatter_value(read(f"{CORE}/branches/examples.md"), "prev") == f'"{new_name}"'
    print(f"INFO  branches/examples.md prev {'fixed' if manual_ok else 'still stale'}: "
          "accept if fixed by targeted edit or reported as needing manual update")


def check_yaml_pitfall(ws, fx):
    plan_path = next((p for p in (ws / "plan.json", ws / "plan.yaml") if p.is_file()), None)
    plan = load_plan(plan_path) if plan_path else {}
    topics = [t if isinstance(t, str) else t.get("name") if isinstance(t, dict) else t
              for c in chapters(plan) for t in c.get("topics", [])]
    yield "plan kept all three chapters", len(chapters(plan)) == 3
    yield "NULL, true, false kept as text topics", {"NULL", "true", "false"} <= {str(t) for t in topics if isinstance(t, str)}
    yield "repository generated in ./out", (ws / "out/PLAN.md").is_file() and (ws / "out/progress.md").is_file()
    yield "generated brief shows NULL topic", "**NULL**" in "".join(
        p.read_text(encoding="utf-8") for p in (ws / "out").rglob("learning.md")) if (ws / "out").is_dir() else False


CHECKS = {
    "broad-goal": check_broad_goal,
    "plan-only": check_plan_only,
    "review-only": check_review_only,
    "update-existing": check_update_existing,
    "yaml-pitfall": check_yaml_pitfall,
}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHECKS:
        sys.exit(f"usage: check_case.py <{'|'.join(CHECKS)}> <workspace>")
    case, ws = sys.argv[1], Path(sys.argv[2])
    if not ws.is_dir():
        sys.exit(f"workspace not found: {ws}")
    failed = 0
    for label, ok in CHECKS[case](ws, CASES / case):
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
        failed += not ok
    print(f"\n{case}: {failed} failed check(s). Objective checks only; apply the GUIDE.md rubric for acceptance.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
