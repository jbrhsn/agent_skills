#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Validate the spec-driven docs and report what is ready to work on.

  uv run scripts/check_plan.py            # validate; print summary, errors, warnings, ready units
  uv run scripts/check_plan.py --next     # only list units ready to start
  uv run scripts/check_plan.py --write    # also regenerate the status block in <docs>/plan/README.md
  uv run scripts/check_plan.py --strict   # treat warnings as errors

Errors: duplicate IDs, missing unit fields, invalid status, unknown or later-phase dependencies,
cycles, units without tests, uncovered Must/Should requirements, requirements without acceptance
criteria, tests citing criteria that don't exist, units covering unknown screens (SCR-## from
uiux.md), status contradictions. Exit code 1 on errors.
Warnings include screens no unit covers, screens missing from wireframes.html, mockups that
load files from the network, blocked units whose named units are all done, and learning.md or
content-creation.md citing missing or dropped units or not being ignored by Git.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

STATUSES = ("todo", "in-progress", "blocked", "done", "dropped")
REQ_HEADING = re.compile(r"^#{2,4}\s+((?:FR|NFR)-\d{3})\b\s*(?:[·:—-]\s*)?(.*)$")
UNIT_HEADING = re.compile(r"^###\s+(U\d{2,3})\b\s*(?:[·:—-]\s*)?(.*)$")
ANY_HEADING = re.compile(r"^#{1,4}\s")
PRIORITY = re.compile(r"\*\*Priority:\*\*\s*(Must|Should|Could|Won'?t)", re.IGNORECASE)
AC_LINE = re.compile(r"^\s*-\s*(?:\*\*)?(AC\d+)(?:\*\*)?\s*:")
FIELD = re.compile(r"^\s*-\s*\*\*(Status|Depends on|Covers|Goal):\*\*\s*(.*)$")
SECTION = re.compile(r"^\*\*(Steps|Files|Tests|Verify|Done when)\*\*\s*:?\s*$")
TEST_LINE = re.compile(r"^\s*-\s+(?:\[([ xX])\]\s*)?(.+)$")
REQ_REF = re.compile(r"\b((?:FR|NFR)-\d{3})(?:/(AC\d+))?")
UNIT_REF = re.compile(r"\bU\d{2,3}\b")
SCREEN_HEADING = re.compile(r"^###\s+(SCR-\d{2,3})\b\s*(?:[·:—-]\s*)?(.*)$")
SCREEN_REF = re.compile(r"\bSCR-\d{2,3}\b")
SCREEN_ID = re.compile(r"""\bid\s*=\s*["']?(SCR-\d{2,3})\b""")
EXTERNAL = re.compile(
    r"""(?:<(?:script|img|iframe|source|video|audio|embed)\b[^>]*?\bsrc|<link\b[^>]*?\bhref)\s*=\s*["']?"""
    r"""((?:https?:)?//[^"'\s>]+)|url\(\s*["']?((?:https?:)?//[^"')\s]+)|@import\s+["']((?:https?:)?//[^"']+)""",
    re.IGNORECASE,
)
FONT_HOSTS = {"fonts.googleapis.com", "fonts.gstatic.com"}  # a fallback font stack covers offline use
PHASE_FILE = re.compile(r"^phase-(\d+)")
STATUS_START, STATUS_END = "<!-- plan-status:start -->", "<!-- plan-status:end -->"
MAX_STEPS = 8
PERSONAL_PLANS = ("learning.md", "content-creation.md")  # optional, written for the user, kept out of Git


@dataclass
class Requirement:
    id: str
    title: str
    line: int
    priority: str = "must"
    acs: list[str] = field(default_factory=list)


@dataclass
class Unit:
    id: str
    title: str
    phase: int
    file: Path
    line: int
    fields: dict[str, str] = field(default_factory=dict)
    tests: list[tuple[bool, str]] = field(default_factory=list)
    steps: int = 0
    has_verify: bool = False

    @property
    def status(self) -> str:
        raw = self.fields.get("Status", "").strip().lower()
        return raw.split(":")[0].split()[0] if raw else ""

    @property
    def depends(self) -> list[str]:
        return UNIT_REF.findall(self.fields.get("Depends on", ""))

    @property
    def covers(self) -> list[str]:
        return [m.group(1) for m in REQ_REF.finditer(self.fields.get("Covers", ""))]

    @property
    def screens(self) -> list[str]:
        return SCREEN_REF.findall(self.fields.get("Covers", ""))

    @property
    def active(self) -> bool:
        return self.status != "dropped"


@dataclass
class Phase:
    number: int
    name: str
    file: Path
    goal: bool = False
    exit_criteria: bool = False
    units: list[Unit] = field(default_factory=list)


@dataclass
class Report:
    root: Path
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def where(self, path: Path, line: int | None = None) -> str:
        rel = path.relative_to(self.root) if path.is_relative_to(self.root) else path
        return f"{rel}:{line}" if line else str(rel)

    def error(self, path: Path, line: int | None, msg: str) -> None:
        self.errors.append(f"{self.where(path, line)}  {msg}")

    def warn(self, path: Path, line: int | None, msg: str) -> None:
        self.warnings.append(f"{self.where(path, line)}  {msg}")


# ---------------------------------------------------------------- parsing


def parse_prd(path: Path, report: Report) -> dict[str, Requirement]:
    reqs: dict[str, Requirement] = {}
    current: Requirement | None = None
    for n, line in unfenced(path.read_text().splitlines()):
        if m := REQ_HEADING.match(line):
            if m.group(1) in reqs:
                report.error(path, n, f"duplicate requirement ID {m.group(1)}")
            current = Requirement(m.group(1), m.group(2).strip(), n)
            reqs[current.id] = current
        elif ANY_HEADING.match(line):
            current = None
        elif current:
            if p := PRIORITY.search(line):
                current.priority = p.group(1).lower().replace("'", "")
            elif a := AC_LINE.match(line):
                current.acs.append(a.group(1))
    return reqs


def parse_uiux(path: Path, report: Report) -> dict[str, int]:
    """Screen IDs from `### SCR-## · Name` headings, with their line numbers."""
    screens: dict[str, int] = {}
    for n, line in unfenced(path.read_text().splitlines()):
        if m := SCREEN_HEADING.match(line):
            if m.group(1) in screens:
                report.error(path, n, f"duplicate screen ID {m.group(1)}")
            screens.setdefault(m.group(1), n)
    return screens


def parse_phase(path: Path, number: int, report: Report) -> Phase:
    lines = path.read_text().splitlines()
    title = next((ln for ln in lines if ln.startswith("# ")), f"# Phase {number}")
    phase = Phase(number, re.sub(r"^#\s*Phase\s*\d+\s*[:·—-]?\s*", "", title).strip() or f"Phase {number}", path)
    unit: Unit | None = None
    section, fenced = "", False
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
            continue
        if fenced:
            if unit is not None and section == "Verify" and line.strip():
                unit.has_verify = True
            continue
        if m := UNIT_HEADING.match(line):
            unit = Unit(m.group(1), m.group(2).strip(), number, path, n)
            phase.units.append(unit)
            section = ""
            continue
        if ANY_HEADING.match(line):
            unit = None
            continue
        if unit is None:
            phase.goal |= line.lstrip("- ").startswith("**Goal:**")
            phase.exit_criteria |= line.lstrip("- ").startswith("**Exit criteria:**")
            continue
        if f := FIELD.match(line):
            unit.fields[f.group(1)] = f.group(2).strip()
        elif s := SECTION.match(line):
            section = s.group(1)
        elif section == "Tests" and (t := TEST_LINE.match(line)):
            unit.tests.append((t.group(1) in ("x", "X"), t.group(2)))
        elif section == "Steps" and re.match(r"^\s*\d+\.\s", line):
            unit.steps += 1
        elif section == "Verify" and line.strip():
            unit.has_verify = True
    if not phase.units:
        report.warn(path, None, "phase has no units yet")
    return phase


def unfenced(lines: list[str]) -> list[tuple[int, str]]:
    """Numbered lines outside fenced code blocks (so `# comments` in code aren't headings)."""
    out, fenced = [], False
    for n, line in enumerate(lines, 1):
        if line.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced:
            out.append((n, line))
    return out


def placeholders(path: Path, report: Report) -> None:
    hits = [n for n, line in enumerate(path.read_text().splitlines(), 1) if "{{" in line]
    if hits:
        report.warn(path, hits[0], f"{len(hits)} line(s) still contain {{{{placeholders}}}}")


# ---------------------------------------------------------------- checks


def check_units(
    units: dict[str, Unit], reqs: dict[str, Requirement], screens: dict[str, int], uiux: Path, report: Report
) -> None:
    dependents: dict[str, list[str]] = {uid: [] for uid in units}
    for u in units.values():
        for dep in u.depends:
            if dep in dependents:
                dependents[dep].append(u.id)
    for u in units.values():
        for name in ("Status", "Depends on", "Covers"):
            if name not in u.fields:
                report.error(u.file, u.line, f"{u.id}: missing '- **{name}:**' line")
        if u.fields.get("Status") is not None and u.status not in STATUSES:
            report.error(u.file, u.line, f"{u.id}: status '{u.status}' is not one of {', '.join(STATUSES)}")
        if not u.active:
            continue
        for dep in u.depends:
            target = units.get(dep)
            if dep == u.id:
                report.error(u.file, u.line, f"{u.id}: depends on itself")
            elif target is None:
                report.error(u.file, u.line, f"{u.id}: depends on unknown unit {dep}")
            elif target.phase > u.phase:
                report.error(u.file, u.line, f"{u.id}: depends on {dep} in later phase {target.phase}")
            elif not target.active:
                report.error(u.file, u.line, f"{u.id}: depends on dropped unit {dep}")
            elif u.status in ("in-progress", "done") and target.status != "done":
                report.error(u.file, u.line, f"{u.id} is {u.status} but its dependency {dep} is {target.status}")
        for rid in u.covers:
            if reqs and rid not in reqs:
                report.error(u.file, u.line, f"{u.id}: covers unknown requirement {rid}")
        for sid in u.screens:
            if sid not in screens:
                where = "" if uiux.exists() else f" ({uiux.name} is missing)"
                report.error(u.file, u.line, f"{u.id}: covers unknown screen {sid}{where}")
        if not u.tests:
            report.error(u.file, u.line, f"{u.id}: no test cases under **Tests**")
        for _, text in u.tests:
            for m in REQ_REF.finditer(text):
                rid, ac = m.group(1), m.group(2)
                if reqs and rid not in reqs:
                    report.error(u.file, u.line, f"{u.id}: test cites unknown requirement {rid}")
                elif ac and rid in reqs and ac not in reqs[rid].acs:
                    report.error(u.file, u.line, f"{u.id}: test cites {rid}/{ac}, which is not in the PRD")
        if u.status == "blocked":
            reason = u.fields["Status"]
            waits = [units.get(d) for d in UNIT_REF.findall(reason)]
            if waits and "Q-" not in reason and all(w is not None and w.status == "done" for w in waits):
                report.warn(u.file, u.line, f"{u.id}: blocked, but the units it names are done; set it to todo if nothing else blocks it")
        if not u.has_verify:
            report.warn(u.file, u.line, f"{u.id}: no command under **Verify**")
        if u.steps > MAX_STEPS:
            report.warn(u.file, u.line, f"{u.id}: {u.steps} steps; consider splitting (> {MAX_STEPS})")
        if u.status == "done" and any(not ticked for ticked, _ in u.tests):
            report.warn(u.file, u.line, f"{u.id}: done but has unticked tests")
        if not (u.covers or u.screens) and not dependents[u.id]:
            report.warn(u.file, u.line, f"{u.id}: covers no requirement or screen and nothing depends on it")


def check_cycles(units: dict[str, Unit], report: Report) -> None:
    state: dict[str, int] = {}

    def visit(uid: str, path: list[str]) -> None:
        state[uid] = 1
        for dep in units[uid].depends:
            if dep not in units:
                continue
            if state.get(dep) == 1:
                cycle = [*path[path.index(dep) :], dep] if dep in path else [uid, dep]
                u = units[uid]
                report.error(u.file, u.line, f"dependency cycle: {' -> '.join(cycle)}")
            elif state.get(dep) is None:
                visit(dep, [*path, dep])
        state[uid] = 2

    for uid in sorted(units):
        if uid not in state:
            visit(uid, [uid])


def check_coverage(units: dict[str, Unit], reqs: dict[str, Requirement], prd: Path, report: Report) -> None:
    active = [u for u in units.values() if u.active]
    covered = {rid for u in active for rid in u.covers}
    cited = {(m.group(1), m.group(2)) for u in active for _, t in u.tests for m in REQ_REF.finditer(t)}
    for r in reqs.values():
        needed = r.priority in ("must", "should")
        if r.id.startswith("FR") and needed and not r.acs:
            report.error(prd, r.line, f"{r.id}: no acceptance criteria (AC1: Given ..., when ..., then ...)")
        if not active or not needed:
            continue
        if r.id not in covered:
            (report.error if r.id.startswith("FR") else report.warn)(prd, r.line, f"{r.id}: not covered by any unit")
        for ac in r.acs:
            if (r.id, ac) not in cited:
                report.warn(prd, r.line, f"{r.id}/{ac}: no unit test cites it")


def check_screens(units: dict[str, Unit], screens: dict[str, int], uiux: Path, report: Report) -> None:
    active = [u for u in units.values() if u.active]
    covered = {sid for u in active for sid in u.screens}
    if active:
        for sid, line in screens.items():
            if sid not in covered:
                report.warn(uiux, line, f"{sid}: no unit covers it (add it to a unit's Covers line)")
    mockups = uiux.parent / "wireframes.html"
    if not mockups.exists():
        if screens:
            report.warn(uiux, None, f"wireframes.html is missing; {uiux.name} lists {len(screens)} screen(s)")
        return
    html = mockups.read_text()
    built = set(SCREEN_ID.findall(html))
    for sid, line in screens.items():
        if sid not in built:
            report.warn(uiux, line, f"{sid}: no <section id=\"{sid}\"> in wireframes.html")
    for sid in sorted(built - set(screens)):
        report.warn(mockups, None, f"{sid}: section has no '### {sid} · Name' heading in {uiux.name}")
    for m in EXTERNAL.finditer(html):
        url = next(g for g in m.groups() if g)
        host = urlparse(url if url.startswith("http") else f"https:{url}").hostname or ""
        if host not in FONT_HOSTS:
            line = html.count("\n", 0, m.start()) + 1
            report.warn(mockups, line, f"loads {url} from the network; inline it so the file works offline")


def check_personal_plans(docs: Path, units: dict[str, Unit], report: Report) -> None:
    for path in (docs / name for name in PERSONAL_PLANS):
        if not path.exists():
            continue
        placeholders(path, report)
        for n, line in unfenced(path.read_text().splitlines()):
            for uid in dict.fromkeys(UNIT_REF.findall(line)):
                if uid not in units:
                    report.warn(path, n, f"cites unknown unit {uid}")
                elif not units[uid].active:
                    report.warn(path, n, f"cites dropped unit {uid}")
        if (report.root / ".git").exists() and not gitignored(report.root, path):
            report.warn(path, None, "personal plan is not ignored by Git; add it to .gitignore (and untrack it if tracked)")


# ---------------------------------------------------------------- output


def ready(units: dict[str, Unit]) -> list[Unit]:
    def deps_done(u: Unit) -> bool:
        return all(units.get(d) is not None and units[d].status == "done" for d in u.depends)

    return [u for u in units.values() if u.status == "todo" and deps_done(u)]


def status_block(phases: list[Phase], units: dict[str, Unit], plan: Path) -> str:
    active = [u for u in units.values() if u.active]
    done = sum(u.status == "done" for u in active)
    pct = round(100 * done / len(active)) if active else 0
    out = [f"**Progress:** {done}/{len(active)} units done ({pct}%)", "", "### Ready now", ""]
    out += [f"- **{u.id}** · {u.title} (phase {u.phase})" for u in ready(units)] or ["- Nothing ready."]
    out += ["", "### Status", ""]
    for ph in phases:
        out += [f"#### Phase {ph.number}: {ph.name} ([{ph.file.name}]({ph.file.relative_to(plan).as_posix()}))", ""]
        out += ["| Unit | Title | Status | Depends on | Covers |", "|---|---|---|---|---|"]
        for u in ph.units:
            deps, cov = ", ".join(u.depends) or "—", ", ".join(u.covers + u.screens) or "—"
            out.append(f"| {u.id} | {u.title} | {u.status or '?'} | {deps} | {cov} |")
        out.append("")
    out += ["### Dependency graph", "", "```mermaid", "flowchart LR"]
    for ph in phases:
        out.append(f'  subgraph P{ph.number}["Phase {ph.number}: {ph.name.replace(chr(34), chr(39))}"]')
        out += [f'    {u.id}["{u.id} · {u.title.replace(chr(34), chr(39))}"]' for u in ph.units]
        out.append("  end")
    out += [f"  {d} --> {u.id}" for u in units.values() for d in u.depends if d in units]
    out += [
        "  classDef done fill:#dcfce7,stroke:#16a34a,color:#14532d",
        "  classDef active fill:#fef9c3,stroke:#ca8a04,color:#713f12",
        "  classDef blocked fill:#fee2e2,stroke:#dc2626,color:#7f1d1d",
        "  classDef dropped fill:#f3f4f6,stroke:#9ca3af,color:#6b7280,stroke-dasharray:4 3",
    ]
    styles = {"done": "done", "in-progress": "active", "blocked": "blocked", "dropped": "dropped"}
    for status, css in styles.items():
        ids = [u.id for u in units.values() if u.status == status]
        if ids:
            out.append(f"  class {','.join(ids)} {css}")
    out.append("```")
    return "\n".join(out)


def write_index(readme: Path, block: str) -> None:
    text = readme.read_text() if readme.exists() else "# Development plan\n"
    wrapped = f"{STATUS_START}\n{block}\n{STATUS_END}"
    if STATUS_START in text and STATUS_END in text:
        head, rest = text.split(STATUS_START, 1)
        text = head + wrapped + rest.split(STATUS_END, 1)[1]
    else:
        text = text.rstrip("\n") + "\n\n" + wrapped + "\n"
    readme.write_text(text)


def gitignored(root: Path, path: Path) -> bool:
    try:
        result = subprocess.run(["git", "check-ignore", "-q", str(path)], cwd=root, capture_output=True, check=False)
    except OSError:
        return False
    return result.returncode == 0


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--docs", default="docs", help="docs folder relative to the repo root (default: docs)")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root (default: cwd)")
    parser.add_argument("--next", action="store_true", help="only list units ready to start")
    parser.add_argument("--write", action="store_true", help="regenerate the status block in plan/README.md")
    parser.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = parser.parse_args()

    root = args.root.resolve()
    docs, report = root / args.docs, Report(root)
    plan, prd = docs / "plan", docs / "PRD.md"
    if not docs.exists():
        sys.exit(f"{docs} not found. Create it with scripts/init_docs.py --name <Project>.")

    reqs = parse_prd(prd, report) if prd.exists() else {}
    uiux = docs / "uiux.md"
    screens = parse_uiux(uiux, report) if uiux.exists() else {}
    if not prd.exists():
        report.warn(prd, None, "PRD.md is missing")
    files = sorted(plan.glob("phase-*.md"), key=lambda p: int(m.group(1)) if (m := PHASE_FILE.match(p.name)) else 0)
    phases = [parse_phase(f, int(PHASE_FILE.match(f.name).group(1)), report) for f in files]  # type: ignore[union-attr]
    units: dict[str, Unit] = {}
    for ph in phases:
        if not (ph.goal and ph.exit_criteria):
            report.warn(ph.file, 1, "phase needs '**Goal:**' and '**Exit criteria:**' lines")
        for u in ph.units:
            if u.id in units:
                first = report.where(units[u.id].file, units[u.id].line)
                report.error(u.file, u.line, f"duplicate unit ID {u.id} (first at {first})")
                continue
            units[u.id] = u

    if args.next:
        for u in ready(units):
            print(f"{u.id}  {u.title}  ({report.where(u.file, u.line)})")
        return

    check_units(units, reqs, screens, uiux, report)
    check_cycles(units, report)
    check_coverage(units, reqs, prd, report)
    if uiux.exists():
        check_screens(units, screens, uiux, report)
    check_personal_plans(docs, units, report)
    for path in [prd, uiux, docs / "wireframes.html", docs / "SPEC.md", *files]:
        if path.exists():
            placeholders(path, report)
    if not phases:
        report.warn(plan, None, "no phase files yet (plan/phase-01-<name>.md)")
    if (root / ".git").exists() and gitignored(root, prd):
        report.warn(docs, None, "docs are gitignored; they are the source of truth and should be committed")

    counts = {s: sum(u.status == s for u in units.values()) for s in STATUSES}
    summary = ", ".join(f"{s} {n}" for s, n in counts.items() if n)
    n_fr = sum(r.id.startswith("FR") for r in reqs.values())
    prd_counts = f"PRD: {n_fr} FR, {len(reqs) - n_fr} NFR"
    if uiux.exists():
        prd_counts += f" · UI: {len(screens)} screen(s)"
    print(f"Plan: {len(phases)} phase(s), {len(units)} unit(s) ({summary or 'none'}) · {prd_counts}")
    if args.strict:
        report.errors += report.warnings
        report.warnings = []
    for title, items in (("Errors", report.errors), ("Warnings", report.warnings)):
        if items:
            print(f"\n{title} ({len(items)}):")
            print("\n".join(f"  {item}" for item in items))
    ready_now = ready(units)
    print(f"\nReady now: {', '.join(u.id for u in ready_now) or 'nothing'}")
    if args.write:
        write_index(plan / "README.md", status_block(phases, units, plan))
        print(f"Updated {report.where(plan / 'README.md')}")
    sys.exit(1 if report.errors else 0)


if __name__ == "__main__":
    main()
