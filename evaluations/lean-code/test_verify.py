"""Regression checks for lean-code's verify.py and scaffold.py argument guards; uses temporary projects
and a fake package manager on PATH, so no real toolchain is needed."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "skills/development/lean-code/SKILL.md").is_file())
SCRIPTS = ROOT / "skills/development/lean-code/scripts"
# Run helpers as the skill does: uv honours their PEP 723 requires-python (>=3.11), whatever runs this file.
UV = [shutil.which("uv") or "uv", "run", "--quiet", "--script"]


class Helpers(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.project = self.base / "app"
        self.project.mkdir()
        self.bin = self.base / "bin"
        self.bin.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    def fake_tool(self, name):
        tool = self.bin / name
        tool.write_text('#!/bin/sh\nexit "${FAKE_EXIT:-0}"\n')
        tool.chmod(0o755)

    def node_project(self, scripts):
        (self.project / "package.json").write_text(json.dumps({"name": "app", "scripts": scripts}))

    def verify(self, fake_exit="0"):
        env = {**os.environ, "PATH": str(self.bin), "FAKE_EXIT": fake_exit}
        cmd = [*UV, str(SCRIPTS / "verify.py"), str(self.project)]
        return subprocess.run(cmd, capture_output=True, text=True, env=env, check=False)


class VerifyTests(Helpers):
    def test_all_checks_pass_is_green(self):
        self.fake_tool("npm")
        self.node_project({"lint": "x", "typecheck": "x", "test": "x"})
        result = self.verify()
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("GREEN", result.stdout)

    def test_failing_check_exits_1(self):
        self.fake_tool("npm")
        self.node_project({"test": "x"})
        result = self.verify(fake_exit="1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("FAIL", result.stdout)

    def test_missing_tool_is_incomplete_not_green(self):
        self.node_project({"test": "x"})  # npm is not on PATH
        result = self.verify()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("SKIP", result.stdout)
        self.assertNotIn("GREEN", result.stdout)

    def test_project_without_checks_is_incomplete(self):
        self.fake_tool("npm")
        self.node_project({"start": "x"})
        result = self.verify()
        self.assertEqual(result.returncode, 2, result.stdout)
        self.assertIn("no checks defined", result.stdout)

    def test_failure_outranks_skip(self):
        self.fake_tool("npm")
        self.node_project({"test": "x"})
        (self.project / "foundry.toml").write_text("")  # forge is not on PATH
        self.assertEqual(self.verify(fake_exit="1").returncode, 1)

    def test_no_project_found(self):
        result = self.verify()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("No Python, Node or Foundry project", result.stderr)


class ScaffoldGuardTests(Helpers):
    def scaffold(self, *args):
        cmd = [*UV, str(SCRIPTS / "scaffold.py"), *args, "--dir", str(self.base)]
        return subprocess.run(cmd, capture_output=True, text=True, check=False)

    def test_rejects_non_kebab_name(self):
        result = self.scaffold("node-api", "My_App", "--dry-run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("kebab-case", result.stderr)

    def test_refuses_non_empty_target(self):
        (self.project / "keep.txt").write_text("user work")
        result = self.scaffold("node-api", "app", "--dry-run")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("not empty", result.stderr)
        self.assertTrue((self.project / "keep.txt").exists())


if __name__ == "__main__":
    unittest.main()
