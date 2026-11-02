"""Regression checks for the spec-plan helpers; uses isolated synthetic docs."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "skills/development/spec-plan/SKILL.md").is_file())
SCRIPTS = ROOT / "skills/development/spec-plan/scripts"
# Run helpers as the skill does: uv honours their PEP 723 requires-python (>=3.11), whatever runs this file.
UV = [shutil.which("uv") or "uv", "run", "--quiet", "--script"]

PRD = """# PRD

### FR-001 · Tag a note

- **Priority:** Must
- **Acceptance criteria:**
  - AC1: Given a note, when I add a tag, then the note shows it.
  - AC2: Given 5 tags, when I add a 6th, then I see an error.

### FR-002 · Export tags

- **Priority:** Could
- **Acceptance criteria:**
  - AC1: Given tags, when I export, then I get a CSV.
"""


def unit(uid, status="todo", depends="none", covers="FR-001", tests=("FR-001/AC1: Given a, when b, then c.",)):
    lines = "\n".join(f"- [ ] {t}" for t in tests)
    return f"""### {uid} · Unit {uid}

- **Status:** {status}
- **Depends on:** {depends}
- **Covers:** {covers}
- **Goal:** Something works.

**Steps**
1. Do it.

**Tests**
{lines}

**Verify**
```bash
make check
```
"""


def phase(n, *units):
    return f"# Phase {n}: P{n}\n\n- **Goal:** g\n- **Exit criteria:** e\n\n" + "\n".join(units)


class Helpers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def run_script(self, name, *args):
        cmd = [*UV, str(SCRIPTS / name), "--root", str(self.root), *args]
        return subprocess.run(cmd, capture_output=True, text=True, check=False)

    def write_docs(self, *phases):
        plan = self.root / "docs/plan"
        plan.mkdir(parents=True)
        (self.root / "docs/PRD.md").write_text(PRD)
        for n, body in enumerate(phases, 1):
            (plan / f"phase-{n:02d}-p{n}.md").write_text(body)


class InitDocsTests(Helpers):
    def test_creates_docs_and_numbers_phases(self):
        result = self.run_script("init_docs.py", "--name", "Demo", "--phase", "Foundation", "--phase", "Core flow")
        self.assertEqual(result.returncode, 0, result.stderr)
        for rel in ("docs/PRD.md", "docs/SPEC.md", "docs/plan/README.md",
                    "docs/plan/phase-01-foundation.md", "docs/plan/phase-02-core-flow.md"):  # fmt: skip
            self.assertTrue((self.root / rel).is_file(), rel)
        self.run_script("init_docs.py", "--phase", "Hardening")
        self.assertTrue((self.root / "docs/plan/phase-03-hardening.md").is_file())

    def test_never_overwrites(self):
        self.run_script("init_docs.py", "--name", "Demo")
        prd = self.root / "docs/PRD.md"
        prd.write_text("edited")
        result = self.run_script("init_docs.py", "--name", "Demo")
        self.assertEqual(prd.read_text(), "edited")
        self.assertIn("left unchanged", result.stdout)

    def test_agents_pointer_is_idempotent(self):
        self.run_script("init_docs.py", "--name", "Demo", "--agents-md")
        self.run_script("init_docs.py", "--agents-md")
        self.assertEqual((self.root / "AGENTS.md").read_text().count("<!-- spec-plan -->"), 1)


class CheckPlanTests(Helpers):
    def test_clean_plan_passes_and_lists_ready_units(self):
        u2 = unit("U02", depends="U01", tests=("FR-001/AC2: Given a, when b, then c.",))
        self.write_docs(phase(1, unit("U01"), u2))
        result = self.run_script("check_plan.py")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Ready now: U01", result.stdout)
        self.assertEqual(self.run_script("check_plan.py", "--next").stdout.split()[0], "U01")

    def test_cycle_is_an_error(self):
        self.write_docs(phase(1, unit("U01", depends="U02"), unit("U02", depends="U01")))
        result = self.run_script("check_plan.py")
        self.assertEqual(result.returncode, 1)
        self.assertIn("dependency cycle", result.stdout)

    def test_later_phase_dependency_is_an_error(self):
        self.write_docs(phase(1, unit("U01", depends="U02")), phase(2, unit("U02")))
        self.assertIn("in later phase 2", self.run_script("check_plan.py").stdout)

    def test_test_citing_missing_ac_is_an_error(self):
        self.write_docs(phase(1, unit("U01", tests=("FR-001/AC9: Given a, when b, then c.",))))
        self.assertIn("FR-001/AC9, which is not in the PRD", self.run_script("check_plan.py").stdout)

    def test_uncovered_must_fr_is_an_error_but_could_is_not(self):
        self.write_docs(phase(1, unit("U01", covers="NFR-001", tests=("unit: something",))))
        out = self.run_script("check_plan.py").stdout
        self.assertIn("FR-001: not covered by any unit", out)
        self.assertNotIn("FR-002: not covered", out)

    def test_blocked_with_reason_is_valid_and_not_ready(self):
        u2 = unit("U02", status="blocked: Q-001 (partner contract)", tests=("FR-001/AC2: Given a, when b, then c.",))
        self.write_docs(phase(1, unit("U01"), u2))
        result = self.run_script("check_plan.py")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("Ready now: U01\n", result.stdout + "\n")

    def test_done_with_unfinished_dependency_is_an_error(self):
        self.write_docs(phase(1, unit("U01"), unit("U02", status="done", depends="U01")))
        self.assertIn("U02 is done but its dependency U01 is todo", self.run_script("check_plan.py").stdout)

    def test_write_is_idempotent(self):
        self.write_docs(phase(1, unit("U01")))
        readme = self.root / "docs/plan/README.md"
        self.run_script("check_plan.py", "--write")
        first = readme.read_text()
        self.run_script("check_plan.py", "--write")
        self.assertEqual(readme.read_text(), first)
        self.assertEqual(first.count("<!-- plan-status:start -->"), 1)


if __name__ == "__main__":
    unittest.main()
