#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Create the spec-driven docs skeleton from templates. Never overwrites existing files.

  uv run scripts/init_docs.py --name "Acme Portal"
  uv run scripts/init_docs.py --name "Acme Portal" --phase Foundation --phase "Core flow"
  uv run scripts/init_docs.py --agents-md            # add the plan pointer to AGENTS.md

Creates <docs>/PRD.md, <docs>/SPEC.md, <docs>/plan/README.md and one
<docs>/plan/phase-NN-<slug>.md per --phase. Run from the repository root.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
MARKER = "<!-- spec-plan -->"


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "phase"


def render(template: str, values: dict[str, str]) -> str:
    text = (ASSETS / template).read_text()
    for key, value in values.items():
        text = text.replace(key, value)
    return text


def create(path: Path, content: str) -> None:
    if path.exists():
        print(f"= {path} (exists, left unchanged)")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    print(f"+ {path}")


def next_phase_number(plan: Path) -> int:
    numbers = [int(m.group(1)) for p in plan.glob("phase-*.md") if (m := re.match(r"phase-(\d+)", p.name))]
    return max(numbers, default=0) + 1


def add_agents_pointer(root: Path, docs: str, target: str) -> None:
    path = root / target
    text = path.read_text() if path.exists() else ""
    if MARKER in text:
        print(f"= {path} (pointer already present)")
        return
    block = render("agents-pointer.md", {"__DOCS__": docs})
    path.write_text((text.rstrip("\n") + "\n\n" if text else "") + block)
    print(f"~ {path} (plan pointer added)")


def warn_if_ignored(root: Path, docs: Path) -> None:
    probe = docs / "PRD.md"
    result = subprocess.run(["git", "check-ignore", "-q", str(probe)], cwd=root, capture_output=True, check=False)
    if result.returncode == 0:
        print(f"! {docs} is gitignored. These docs are the source of truth: remove the ignore rule and commit them.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", help="project name used in document titles")
    parser.add_argument("--phase", action="append", default=[], help="phase name; repeat for each phase, in order")
    parser.add_argument("--docs", default="docs", help="docs folder relative to the repo root (default: docs)")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="repository root (default: cwd)")
    parser.add_argument(
        "--agents-md", nargs="?", const="AGENTS.md", metavar="FILE",
        help="append a pointer to the plan in FILE (default AGENTS.md; use CLAUDE.md if that is what your agent reads)",
    )  # fmt: skip
    args = parser.parse_args()

    root = args.root.resolve()
    docs = root / args.docs
    plan = docs / "plan"
    if not (args.name or args.phase or args.agents_md):
        parser.error("nothing to do: pass --name, --phase or --agents-md")
    if (args.name is None) and not (docs / "PRD.md").exists() and not args.agents_md:
        parser.error("--name is required when creating the docs for the first time")

    values = {"{{PROJECT}}": args.name or root.name, "{{DATE}}": dt.date.today().isoformat()}
    if args.name:
        create(docs / "PRD.md", render("PRD.md", values))
        create(docs / "SPEC.md", render("SPEC.md", values))
        create(plan / "README.md", render("plan-README.md", values))
    number = next_phase_number(plan)
    for offset, name in enumerate(args.phase):
        n = number + offset
        phase_values = {**values, "{{PHASE_NUMBER}}": str(n), "{{PHASE_NAME}}": name}
        create(plan / f"phase-{n:02d}-{slug(name)}.md", render("phase.md", phase_values))
    if args.agents_md:
        add_agents_pointer(root, args.docs, args.agents_md)
    if (root / ".git").exists():
        warn_if_ignored(root, docs)


if __name__ == "__main__":
    try:
        main()
    except OSError as err:
        sys.exit(f"error: {err}")
