#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Run the lint, format, type and test checks each project has configured, for every project
found at PATH (default: cwd) and one directory level below it. Detects uv/Python, Node
(pnpm/npm/yarn/bun), Foundry and Cargo (Rust) projects. When PATH is a Cargo workspace, its
member folders are checked once, through the workspace, not again on their own.

Only tools the project configures are run, so an existing repo is never held to a formatter or
linter it doesn't use (that would invite repo-wide reformatting). Tools it doesn't use are
listed as N/A and don't affect the result.

Exit codes: 0 every check ran and passed; 1 a check failed; 2 nothing failed but the run is
incomplete (a tool is not installed, tests exist that can't be run, or a project defines no
checks), so it is not green. In an existing repo, run it before changing anything: checks that
already fail then are not caused by the change.

  uv run scripts/verify.py [PATH] [--fail-fast]
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

NODE_LOCKS = {"pnpm-lock.yaml": "pnpm", "bun.lock": "bun", "yarn.lock": "yarn", "package-lock.json": "npm"}
NODE_SCRIPTS = ("lint", "typecheck", "test")
SKIP_DIRS = {"node_modules", ".venv", ".git", "lib", "out", "dist", ".next", "target"}


@dataclass
class Plan:
    """What to do for one project marker."""

    run: list[list[str]] = field(default_factory=list)  # commands to run
    skip: list[str] = field(default_factory=list)  # needed but can't run: the result is incomplete
    na: list[str] = field(default_factory=list)  # not used by this project: informational only


def python_deps(root: Path, pyproject: dict) -> set[str]:
    """Names declared anywhere a project lists dev tools: dependency groups, extras, requirements files."""
    specs = [d for group in pyproject.get("dependency-groups", {}).values() for d in group if isinstance(d, str)]
    specs += [d for extra in pyproject.get("project", {}).get("optional-dependencies", {}).values() for d in extra]
    for req in root.glob("requirements*.txt"):
        specs += [line for line in req.read_text().splitlines() if line.strip() and not line.startswith(("#", "-"))]
    return {re.split(r"[\[<>=!~;\s]", spec.strip(), maxsplit=1)[0].lower() for spec in specs}


def python_checks(root: Path) -> Plan:
    pyproject = tomllib.loads((root / "pyproject.toml").read_text())
    tool = pyproject.get("tool", {})
    deps = python_deps(root, pyproject)
    uv = (root / "uv.lock").exists()

    def cmd(name: str, *args: str) -> list[str]:  # the project's own environment
        return ["uv", "run", name, *args] if uv else [name, *args]

    plan = Plan()
    if "ruff" in tool or "ruff" in deps or any((root / f).exists() for f in ("ruff.toml", ".ruff.toml")):
        ruff = cmd("ruff") if "ruff" in deps else ["uvx", "ruff"]
        plan.run.append([*ruff, "check"])
        if "black" not in tool:
            plan.run.append([*ruff, "format", "--check"])
    else:
        plan.na.append("ruff (not configured)")
    if "black" in tool:
        plan.run.append(cmd("black", "--check", "."))
    checkers = [name for name in ("pyright", "mypy", "ty") if name in deps or name in tool]
    plan.run += [cmd("ty", "check") if name == "ty" else cmd(name) for name in checkers]
    if not checkers:
        plan.na.append("type checker (none configured)")
    has_tests = (root / "tests").is_dir() or any(root.glob("test_*.py"))
    has_pytest = "pytest" in deps or "pytest" in tool or (root / "pytest.ini").exists()
    if has_tests and has_pytest:
        plan.run.append(cmd("pytest", "-q"))
    elif has_tests:
        plan.skip.append("tests exist but no pytest is declared; add it, or run the tests the way the project does")
    else:
        plan.na.append("tests (none found)")
    return plan


def node_checks(root: Path) -> Plan:
    manager = next((pm for lock, pm in NODE_LOCKS.items() if (root / lock).exists()), "npm")
    scripts = json.loads((root / "package.json").read_text()).get("scripts", {})
    plan = Plan(run=[[manager, "run", s] for s in NODE_SCRIPTS if s in scripts])
    has_tests = any((root / d).is_dir() for d in ("tests", "test", "__tests__")) or any(
        root.glob("src/**/*.test.*")
    )
    for name in NODE_SCRIPTS:
        if name in scripts:
            continue
        if name == "test" and has_tests:
            plan.skip.append("test files exist but package.json has no `test` script")
        else:
            plan.na.append(f"`{name}` script (not defined)")
    return plan


def foundry_checks(root: Path) -> Plan:
    plan = Plan(run=[["forge", "build", "--sizes"], ["forge", "test"]])
    if "fmt" in tomllib.loads((root / "foundry.toml").read_text()):
        plan.run.insert(0, ["forge", "fmt", "--check"])
    else:
        plan.na.append("forge fmt (no [fmt] section)")
    return plan


def rust_checks(_: Path) -> Plan:
    return Plan(
        run=[
            ["cargo", "fmt", "--check"],
            ["cargo", "clippy", "--all-targets", "--", "-D", "warnings"],
            ["cargo", "test"],
        ]
    )


DETECTORS = (
    ("pyproject.toml", python_checks),
    ("package.json", node_checks),
    ("foundry.toml", foundry_checks),
    ("Cargo.toml", rust_checks),
)


def is_cargo_workspace(root: Path) -> bool:
    manifest = root / "Cargo.toml"
    return manifest.exists() and "workspace" in tomllib.loads(manifest.read_text())


def markers(root: Path, base: Path) -> list[str]:
    """Markers to check in `root`; a Cargo member of a workspace at `base` is covered by it."""
    found = [marker for marker, _ in DETECTORS if (root / marker).exists()]
    if root != base and is_cargo_workspace(base):
        found = [m for m in found if m != "Cargo.toml"]
    return found


def projects(base: Path) -> list[Path]:
    dirs = [base, *(d for d in sorted(base.iterdir()) if d.is_dir() and d.name not in SKIP_DIRS)]
    return [d for d in dirs if markers(d, base)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--fail-fast", action="store_true", help="stop at the first failing check")
    args = parser.parse_args()

    base = args.path.resolve()
    found = projects(base)
    if not found:
        sys.exit(f"No Python, Node, Foundry or Cargo project found in {args.path}")
    results: list[tuple[Path, str, str]] = []  # (project, command, PASS | FAIL | SKIP | N/A)
    commands: list[tuple[Path, list[str]]] = []
    for root in found:
        present = markers(root, base)
        for marker, checks in DETECTORS:
            if marker not in present:
                continue
            plan = checks(root)
            results += [(root, f"{marker}: {reason}", "SKIP") for reason in plan.skip]
            results += [(root, f"{marker}: {item}", "N/A") for item in plan.na]
            if plan.run:
                commands += [(root, cmd) for cmd in plan.run]
            elif not plan.skip:
                results.append((root, f"{marker}: no checks defined", "SKIP"))
    for root, cmd in commands:
        if shutil.which(cmd[0]) is None:
            results.append((root, f"{' '.join(cmd)}  ({cmd[0]} not installed)", "SKIP"))
            continue
        print(f"\n$ {' '.join(cmd)}   [{root}]", flush=True)
        ok = subprocess.run(cmd, cwd=root, check=False).returncode == 0
        results.append((root, " ".join(cmd), "PASS" if ok else "FAIL"))
        if not ok and args.fail_fast:
            break

    print("\nSummary")
    for root, cmd, state in results:
        print(f"  {state:<4}  {root.name}: {cmd}")
    states = {state for *_, state in results}
    if "FAIL" in states:
        sys.exit(1)
    if "SKIP" in states:
        print("\nINCOMPLETE: skipped checks above did not run; install the tools or add the scripts, then rerun.")
        sys.exit(2)
    print("\nGREEN: every configured check ran and passed (N/A lines are tools this project doesn't use).")


if __name__ == "__main__":
    main()
