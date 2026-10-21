"""Regression checks for the create-learning-repo helper; uses isolated synthetic plans."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "skills/learning/create-learning-repo/SKILL.md").is_file())
HELPER = ROOT / "skills/learning/create-learning-repo/scripts/scaffold.py"
spec = importlib.util.spec_from_file_location("scaffold", HELPER)
scaffold = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scaffold)


def chapter(name, **extra):
    return {"name": name, "purpose": f"Why {name} matters.", "depth": "Enough to apply it.", "serves": "The goal.",
            "completion_check": f"Demonstrate {name}.", "topics": [f"{name} basics"], **extra}


def plan(*names, **top):
    chs = [chapter(n) for n in names]
    return {"repo_name": "demo", "goal": "Learn the demo subject.", "goal_check": "Show it.", **top,
            "sections": [{"name": "Section", "arc": "Arc.", "modules": [{"name": "Module", "chapters": chs}]}]}


class ScaffoldTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.out = self.root / "repo"
        self.chapters = self.out / "01-section/01-module"

    def run_helper(self, content, *flags, name="plan.json"):
        path = self.root / name
        path.write_text(json.dumps(content) if name.endswith(".json") else content, encoding="utf-8")
        return subprocess.run([sys.executable, str(HELPER), str(path), "--out", str(self.out), *flags],
                              capture_output=True, text=True)

    def snapshot(self):
        return {p.relative_to(self.root).as_posix(): p.read_bytes() for p in self.out.rglob("*") if p.is_file()}

    def test_dry_run_writes_nothing(self):
        result = self.run_helper(plan("Alpha", "Beta"), "--dry-run")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("would create", result.stdout)
        self.assertFalse(self.out.exists())

    def test_rerun_skips_and_points_to_update(self):
        self.run_helper(plan("Alpha"))
        result = self.run_helper(plan("Alpha"))
        self.assertEqual(result.returncode, 0)
        self.assertIn("rerun with --update", result.stdout)

    def test_update_adds_chapter_and_preserves_learner_work(self):
        self.run_helper(plan("Alpha", "Gamma"))
        practice = self.chapters / "alpha/practice.md"
        practice.write_text(practice.read_text().replace(
            "**What I actually did:**\n", "**What I actually did:** My own attempt.\n", 1).replace(
            'status: "todo"', 'status: "learning"'))
        progress = self.out / "progress.md"
        progress.write_text(progress.read_text().replace("| Alpha | 1 | none | todo |", "| Alpha | 1 | Junior | learning |")
                            .replace("- [ ] Demonstrate: Demonstrate Alpha.", "- [x] Demonstrate: Demonstrate Alpha."))

        result = self.run_helper(plan("Alpha", "Beta", "Gamma"), "--update")
        self.assertEqual(result.returncode, 0, result.stderr)
        text = practice.read_text()
        self.assertIn("My own attempt.", text)
        self.assertIn('status: "learning"', text)
        self.assertIn('next: "Beta"', text)
        self.assertIn('prev: "Beta"', (self.chapters / "gamma/learning.md").read_text())
        self.assertIn("**Next:** [Beta](../beta/learning.md)", text)
        self.assertTrue((self.chapters / "beta/learning.md").is_file())
        merged = progress.read_text()
        self.assertIn("| Alpha | 1 | Junior | learning |", merged)
        self.assertIn("- [x] Demonstrate: Demonstrate Alpha.", merged)
        self.assertIn("| Beta | 1 | none | todo |", merged)
        self.assertIn("Beta", (self.out / "PLAN.md").read_text())

    def test_update_is_idempotent(self):
        self.run_helper(plan("Alpha"))
        self.run_helper(plan("Alpha", "Beta"), "--update")
        before = self.snapshot()
        result = self.run_helper(plan("Alpha", "Beta"), "--update")
        self.assertNotIn("refreshed", result.stdout)
        self.assertEqual(before, self.snapshot())

    def test_update_dry_run_writes_nothing(self):
        self.run_helper(plan("Alpha"))
        before = self.snapshot()
        result = self.run_helper(plan("Alpha", "Beta"), "--update", "--dry-run")
        self.assertIn("would refresh", result.stdout)
        self.assertEqual(before, self.snapshot())

    def test_update_leaves_edited_footer_for_manual_fix(self):
        self.run_helper(plan("Alpha", "Gamma"))
        examples = self.chapters / "alpha/examples.md"
        examples.write_text(examples.read_text() + "\nLearner note after the footer.\n")
        before = examples.read_bytes()
        result = self.run_helper(plan("Alpha", "Beta", "Gamma"), "--update")
        self.assertIn("needs manual update", result.stdout)
        self.assertIn(str(examples), result.stdout)
        self.assertEqual(before, examples.read_bytes())

    def test_update_drops_removed_chapter_without_deleting(self):
        self.run_helper(plan("Alpha", "Beta"))
        self.run_helper(plan("Alpha"), "--update")
        self.assertNotIn("Beta", (self.out / "progress.md").read_text())
        self.assertNotIn("Beta", (self.out / "PLAN.md").read_text())
        self.assertTrue((self.chapters / "beta/learning.md").is_file())
        self.assertIn('next: ""', (self.chapters / "alpha/learning.md").read_text())

    def test_force_and_update_are_exclusive(self):
        result = self.run_helper(plan("Alpha"), "--force", "--update")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not allowed with", result.stderr)

    def test_dependency_errors_exit_one(self):
        bad = plan("Alpha", "Beta")
        bad["sections"][0]["modules"][0]["chapters"][0]["builds_on"] = ["Beta"]
        result = self.run_helper(bad, "--dry-run")
        self.assertEqual(result.returncode, 1)
        self.assertIn("must reference a chapter appearing earlier", result.stderr)

    def test_malformed_fields_report_without_traceback(self):
        bad = plan("Alpha", counts=[3])
        bad["sections"][0]["modules"][0]["chapters"][0]["tiers"] = ["junior"]
        bad["excluded"] = "not a list"
        result = self.run_helper(bad, "--dry-run")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Traceback", result.stderr)
        for fragment in ("`counts` must be a mapping", "`tiers` must be a mapping", "`excluded` must be a list"):
            self.assertIn(fragment, result.stderr)

    def test_coercion_hints(self):
        self.assertIn("null", scaffold.coerced(None))
        self.assertIn("boolean", scaffold.coerced(True))
        self.assertIn("number", scaffold.coerced(3.1))
        self.assertEqual("", scaffold.coerced("NULL"))

    def test_yaml_null_topic_is_explained(self):
        try:
            import yaml  # noqa: F401
        except ImportError:
            self.skipTest("PyYAML not installed in this interpreter")
        content = ("repo_name: demo\ngoal: g\nsections:\n  - name: S\n    modules:\n      - name: M\n        chapters:\n"
                   "          - name: A\n            purpose: p\n            topics: [NULL, yes]\n")
        result = self.run_helper(content, "--dry-run", name="plan.yaml")
        self.assertEqual(result.returncode, 1)
        self.assertIn("YAML read it as null", result.stderr)
        self.assertIn("YAML read it as a boolean", result.stderr)


if __name__ == "__main__":
    unittest.main()
