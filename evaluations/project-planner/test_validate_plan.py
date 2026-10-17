"""Regression checks for plan validation; uses isolated synthetic documents."""

import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "skills/development/project-planner/SKILL.md").is_file())
CHECKER = ROOT / "skills/development/project-planner/scripts/validate_plan.py"
spec = importlib.util.spec_from_file_location("validate_plan", CHECKER)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class PlanValidationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def write(self, name, content):
        path = self.root / name
        path.write_text(content, encoding="utf-8")
        return path

    def graph(self, units):
        return self.write("graph.json", json.dumps({"units": units}))

    def unit(self, identity, dependencies=()):
        return {"id": identity, "document": "plan.md", "depends_on": list(dependencies)}

    def test_links_fragments_and_read_only(self):
        self.write("other file.md", "# Café\n# Repeat\n# Repeat\n")
        self.write("part(v2).md", "# Detail\n")
        self.write("plan.md", '[space](<other file.md#café>)\n[repeat](other%20file.md#repeat-1)\n[nested](part(v2).md#detail)\n[remote](https://example.invalid/no-fetch)\n')
        before = {p.name: p.read_bytes() for p in self.root.iterdir()}
        count, links, errors = checker.validate([self.root])
        self.assertEqual((count, links, errors), (3, 3, []))
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.root.iterdir()})

    def test_fenced_examples_are_not_dependencies(self):
        path = self.write("plan.md", '# Actual\n```markdown\n# Fake\n[missing](missing.md)\n```\n~~~\n[also missing](missing.md)\n~~~\n[self](#actual)\n')
        self.assertEqual(checker.validate([path])[1:], (1, []))

    def test_missing_files_and_fragments(self):
        path = self.write("plan.md", "# Actual\n[bad](missing.md)\n[wrong](#missing)\n")
        errors = checker.validate([path])[2]
        self.assertEqual(len(errors), 2)
        self.assertTrue(any("missing link target" in error for error in errors))
        self.assertTrue(any("missing heading fragment" in error for error in errors))

    def test_graph_checks_its_documents(self):
        self.write("plan.md", "# Unit\n[bad](missing.md)\n")
        errors = checker.validate([], self.graph([self.unit("U-01"), self.unit("U-02", ["U-01"])]))[2]
        self.assertEqual(len(errors), 1)
        self.assertIn("missing link target", errors[0])

    def test_valid_graph_is_read_only(self):
        self.write("plan.md", "# Units\n[self](#units)\n")
        path = self.graph([self.unit("U-01"), self.unit("U-02", ["U-01"])])
        before = path.read_bytes()
        self.assertEqual(checker.validate([], path), (1, 1, []))
        self.assertEqual(path.read_bytes(), before)

    def test_unknown_and_duplicate_ids(self):
        self.write("plan.md", "# Units\n")
        errors = checker.validate([], self.graph([self.unit("U-01"), self.unit("U-01", ["U-99"])]))[2]
        self.assertTrue(any("duplicate unit ID" in error for error in errors))
        self.assertTrue(any("unknown dependency" in error for error in errors))

    def test_cycle_and_self_dependency(self):
        self.write("plan.md", "# Units\n")
        for units in ([self.unit("U-01", ["U-01"])], [self.unit("U-01", ["U-02"]), self.unit("U-02", ["U-01"])]):
            with self.subTest(units=units):
                self.assertTrue(any("dependency cycle" in error for error in checker.validate([], self.graph(units))[2]))

    def test_missing_graph_document(self):
        self.assertIn("missing document", checker.validate([], self.graph([self.unit("U-01")]))[2][0])

    def test_invalid_graph_schema(self):
        for payload in ({"units": None}, {"units": []}, {"units": [{"id": "U-01"}]}, {"units": [self.unit("U-01", [False])]}, {"units": [{"id": "U-01", "document": str(self.root / "plan.md"), "depends_on": []}]}, {"units": [], "typo": True}):
            with self.subTest(payload=payload):
                path = self.write("graph.json", json.dumps(payload))
                with self.assertRaises(ValueError):
                    checker.validate([], path)

    def test_cli_exit_codes_and_dry_run(self):
        good = self.write("good.md", "# Good\n[self](#good)\n")
        bad = self.write("bad.md", "[bad](missing.md)\n")
        invalid = self.write("invalid.json", "{")
        for args, expected in (([str(good), "--dry-run"], 0), ([str(bad)], 1), (["--graph", str(invalid)], 2), ([str(self.root / "absent")], 2)):
            with self.subTest(args=args):
                result = subprocess.run([sys.executable, str(CHECKER), *args], capture_output=True, text=True)
                self.assertEqual(result.returncode, expected, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
