#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Run lint, format, type and test checks for every project found at PATH (default: cwd)
and one directory level below it. Detects uv/Python, Node (pnpm/npm/yarn/bun) and Foundry
projects.

Exit codes: 0 every check ran and passed; 1 a check failed; 2 nothing failed but the run is
incomplete (a tool is not installed, or a project defines no checks), so it is not green.

  uv run scripts/verify.py [PATH] [--fail-fast]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

NODE_LOCKS = {"pnpm-lock.yaml": "pnpm", "bun.lock": "bun", "yarn.lock": "yarn", "package-lock.json": "npm"}
NODE_SCRIPTS = ("lint", "typecheck", "test")
SKIP_DIRS = {"node_modules", ".venv", ".git", "lib", "out", "dist", ".next"}


def python_checks(root: Path) -> list[list[str]]:
    pyproject = tomllib.loads((root / "pyproject.toml").read_text())
    dev = {d.split("[")[0].split(">")[0].split("=")[0].strip().lower()
           for d in pyproject.get("dependency-groups", {}).get("dev", [])}  # fmt: skip
    run = ["uv", "run"] if (root / "uv.lock").exists() else ["uvx"]
    checks = [[*run, "ruff", "check"], [*run, "ruff", "format", "--check"]]
    checks += [[*run, tool] for tool in ("pyright", "mypy") if tool in dev]
    if "ty" in dev:
        checks.append([*run, "ty", "check"])
    if "pytest" in dev and (root / "tests").exists():
        checks.append([*run, "pytest", "-q"])
    return checks


def node_checks(root: Path) -> list[list[str]]:
    manager = next((pm for lock, pm in NODE_LOCKS.items() if (root / lock).exists()), "npm")
    scripts = json.loads((root / "package.json").read_text()).get("scripts", {})
    return [[manager, "run", s] for s in NODE_SCRIPTS if s in scripts]


def foundry_checks(_: Path) -> list[list[str]]:
    return [["forge", "fmt", "--check"], ["forge", "build", "--sizes"], ["forge", "test"]]


DETECTORS = (("pyproject.toml", python_checks), ("package.json", node_checks), ("foundry.toml", foundry_checks))


def projects(base: Path) -> list[Path]:
    dirs = [base, *(d for d in sorted(base.iterdir()) if d.is_dir() and d.name not in SKIP_DIRS)]
    return [d for d in dirs if any((d / marker).exists() for marker, _ in DETECTORS)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("path", nargs="?", type=Path, default=Path.cwd())
    parser.add_argument("--fail-fast", action="store_true", help="stop at the first failing check")
    args = parser.parse_args()

    found = projects(args.path.resolve())
    if not found:
        sys.exit(f"No Python, Node or Foundry project found in {args.path}")
    results: list[tuple[Path, str, str]] = []  # (project, command, PASS | FAIL | SKIP)
    commands: list[tuple[Path, list[str]]] = []
    for root in found:
        for marker, checks in DETECTORS:
            if not (root / marker).exists():
                continue
            if cmds := checks(root):
                commands += [(root, cmd) for cmd in cmds]
            else:
                results.append((root, f"{marker}: no checks defined (add {', '.join(NODE_SCRIPTS)} scripts)", "SKIP"))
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
        print(f"  {state}  {root.name}: {cmd}")
    states = {state for *_, state in results}
    if "FAIL" in states:
        sys.exit(1)
    if "SKIP" in states:
        print("\nINCOMPLETE: skipped checks above did not run; install the tools or add the scripts, then rerun.")
        sys.exit(2)
    print("\nGREEN: every check ran and passed.")


if __name__ == "__main__":
    main()
