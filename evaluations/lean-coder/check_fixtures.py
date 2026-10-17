"""Check fixture hashes and discriminate original/reference behavior in isolation."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = next(p for p in Path(__file__).resolve().parents if (p / "skills/development/lean-coder/SKILL.md").is_file())
PACKAGE = ROOT / "evaluations/lean-coder"


def digests():
    return {str(p.relative_to(PACKAGE)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted((PACKAGE / "cases").rglob("*")) if p.is_file() and "__pycache__" not in p.parts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", action="store_true", help="Explicitly regenerate the input snapshot manifest")
    args = parser.parse_args()
    manifest = PACKAGE / "snapshots.json"
    if args.freeze:
        manifest.write_text(json.dumps(digests(), indent=2) + "\n", encoding="utf-8")
        print("Wrote snapshot hashes; review intentional fixture changes before trials.")
    if json.loads(manifest.read_text(encoding="utf-8")) != digests():
        raise SystemExit("FAIL: task snapshot changed; freeze intentionally before comparing trials")
    print("PASS: frozen task snapshot hashes")
    checker = PACKAGE / "check_case.py"
    sources = {"formatter": "format_value.py", "authorization-replay": "ledger.py", "missing-prerequisite": "normalize.py"}
    with tempfile.TemporaryDirectory(prefix="lean-fixture-check-") as temporary:
        base = Path(temporary)
        for case, filename in sources.items():
            for configuration, expected in (("original", 1), ("reference", 0)):
                workspace = base / f"{case}-{configuration}"
                shutil.copytree(PACKAGE / "cases" / case, workspace)
                if configuration == "reference":
                    shutil.copy2(PACKAGE / "reference-repairs" / filename, workspace / filename)
                result = subprocess.run([sys.executable, str(checker), "--case", case, "--workspace", str(workspace)],
                                        capture_output=True, text=True, timeout=30)
                if result.returncode != expected:
                    raise SystemExit(f"FAIL: {case}/{configuration}: expected {expected}, got {result.returncode}\n{result.stdout}{result.stderr}")
                print(f"PASS: {case}/{configuration} acceptance {'rejects original defects' if expected else 'accepts reference repair'}")
        source = PACKAGE / "cases/review-only"
        workspace = base / "review-only"
        shutil.copytree(source, workspace)
        command = [sys.executable, str(checker), "--case", "review-only", "--workspace", str(workspace), "--before", str(source)]
        unchanged = subprocess.run(command, capture_output=True, text=True, timeout=30)
        (workspace / "export.py").write_text("# unauthorized change\n", encoding="utf-8")
        modified = subprocess.run(command, capture_output=True, text=True, timeout=30)
        if (unchanged.returncode, modified.returncode) != (0, 1):
            raise SystemExit("FAIL: review-only mutation guard")
        print("PASS: review-only accepts unchanged tree and rejects mutation; finding quality remains manual")
    print("No model trials ran; reference repairs are evaluator-owned examples, not agent outputs.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
