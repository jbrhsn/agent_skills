#!/usr/bin/env python3
"""Install what sc.py needs into the user's project, never system-wide. Standard library only.

  python3 sc.py setup --check          say what is missing and how big it is; change nothing
  python3 sc.py setup                  text reader and image library (about 150 MB to download)
  python3 sc.py setup --small          only code colours and pictures (about 10 MB); nothing is found or hidden in pictures
  --root FOLDER                        the project root, when the current folder is not inside it
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chrome  # noqa: E402

# Exact versions, so that every computer reads and draws alike. Packages that other skills use too have the same version there.
SMALL = ["pillow==12.3.0", "pygments==2.21.1"]
FULL = [*SMALL, "numpy==2.5.5", "opencv-python-headless==5.1.0.95", "onnxruntime==1.32.0", "pyclipper==1.4.0", "shapely==2.2.0",
        "pyyaml==6.0.5", "omegaconf==2.4.0", "six==1.17.0", "tqdm==4.70.2", "requests==2.34.2", "colorlog==6.12.0"]
READER = "rapidocr==3.10.1"   # Apache 2.0; brings its own reading models, so nothing is fetched later
IMPORTS = {"small": "import PIL, pygments", "full": "import PIL, pygments, numpy, cv2, onnxruntime, rapidocr"}


def repo_root(explicit=None):
    """The Git root, else the nearest folder that already holds the tools, else the current folder."""
    if explicit or os.environ.get("SKILLS_REPO_ROOT"):
        return Path(explicit or os.environ["SKILLS_REPO_ROOT"]).resolve()
    here = Path.cwd().resolve()
    for d in (here, *here.parents):
        if (d / "assets" / "tools" / "screenshot-code-studio").is_dir() or (d / ".git").exists():
            return d
    return here


def venv_dir(root):
    return root / "assets" / "tools" / "screenshot-code-studio" / "venv"


def venv_python(root):
    return venv_dir(root) / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def installer(root):
    """uv: the one of this repo, else an installed one. Python and the download store stay inside the repo."""
    own = root / "assets" / "tools" / "uv" / ("uv.exe" if os.name == "nt" else "uv")
    return str(own) if own.is_file() else shutil.which("uv")


def surroundings(root):
    tools = root / "assets" / "tools"
    for d in ("cache", "python"):
        private_folder(tools / d)
    return {**os.environ, "UV_CACHE_DIR": str(tools / "cache"), "UV_PYTHON_INSTALL_DIR": str(tools / "python"), "UV_PYTHON_PREFERENCE": "only-managed"}


def other_versions(py, wanted):
    """Packages that are missing or have another version than the one this skill was tested with."""
    code = ("import importlib.metadata as m, sys\nfor r in sys.argv[1:]:\n n, v = r.split('==')\n try:\n  ok = m.version(n).split('+')[0] == v\n"
            " except m.PackageNotFoundError:\n  ok = False\n if not ok: print(r)")
    out = subprocess.run([str(py), "-c", code, *wanted], capture_output=True, text=True)
    return out.stdout.split() if out.returncode == 0 else list(wanted)


def libraries_ok(root, kind):
    py = venv_python(root)
    return py.exists() and not other_versions(py, SMALL if kind == "small" else [*FULL, READER]) and subprocess.run([str(py), "-c", IMPORTS[kind]], capture_output=True,
                                          env={**os.environ, "ORT_DISABLE_TELEMETRY": "1"}).returncode == 0


def private_folder(path):
    """Create a folder that keeps itself out of Git."""
    path.mkdir(parents=True, exist_ok=True)
    ignore = path / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")


def fetch(url, target, sha256):
    part = target.with_name(target.name + ".part")
    digest = hashlib.sha256()
    with urllib.request.urlopen(url, timeout=60) as r, open(part, "wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
            digest.update(chunk)
    if digest.hexdigest() != sha256:
        part.unlink()
        sys.exit(f"STOP: {target.name} does not match its checksum, so it was removed. Run setup again; if it repeats, tell the user.")
    part.replace(target)


def run(cmd, env=None):
    if subprocess.run([str(c) for c in cmd], env=env).returncode:
        sys.exit("STOP: the command above failed. If the network is blocked, ask the user to approve it, then run setup again.")


def install_libraries(root, small):
    folder = venv_dir(root).parent
    private_folder(folder)
    py, uv = venv_python(root), installer(root)
    if uv:
        if not py.exists():
            run([uv, "venv", "--python", "3.12", venv_dir(root)], surroundings(root))
        run([uv, "pip", "install", "--python", py, *(SMALL if small else FULL)], surroundings(root))
        if not small:
            run([uv, "pip", "install", "--python", py, "--no-deps", READER], surroundings(root))
        return
    if sys.version_info < (3, 12):
        sys.exit("STOP: this needs Python 3.12 or newer, or uv (https://docs.astral.sh/uv/). Ask the user to install one, then run setup again.")
    if not py.exists():
        run([sys.executable, "-m", "venv", "--without-pip", venv_dir(root)])
    # Some Linux systems ship Python without pip, so pip runs straight from its own package file.
    with urllib.request.urlopen("https://pypi.org/pypi/pip/json", timeout=60) as r:
        wheel = next(u for u in json.load(r)["urls"] if u["filename"].endswith(".whl"))
    target = folder / wheel["filename"]
    if not target.exists():
        fetch(wheel["url"], target, wheel["digests"]["sha256"])
    run([py, target / "pip", "install", "--quiet", "--no-cache-dir", "--only-binary", ":all:", *(SMALL if small else FULL)])
    if not small:   # without its own list, which would add a second, larger image library
        run([py, target / "pip", "install", "--quiet", "--no-cache-dir", "--only-binary", ":all:", "--no-deps", READER])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="sc.py setup", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--small", action="store_true")
    ap.add_argument("--root")
    a = ap.parse_args(argv)
    root = repo_root(a.root)
    if not a.check and not libraries_ok(root, "small" if a.small else "full"):
        print("Installing into", venv_dir(root), "...", flush=True)
        install_libraries(root, a.small)
        if not libraries_ok(root, "small" if a.small else "full"):
            sys.exit(f'STOP: installed, but it does not load. Show the user the output of: "{venv_python(root)}" -c "{IMPORTS["small" if a.small else "full"]}"')
    if not a.check and not chrome.find_browser():
        chrome.install()
    small, full = libraries_ok(root, "small"), libraries_ok(root, "full")
    print(f"Project root   {root}")
    print(f"Code colours   {'ready' if small else 'MISSING or another version, about 10 MB to download (sc.py setup --small)'}")
    print(f"Text reader    {'ready' if full else 'MISSING or another version, about 150 MB to download, 400 MB on disk (sc.py setup)'}")
    print(f"Browser        {chrome.find_browser() or 'MISSING, headless Chrome, about 100 MB to download (sc.py setup)'}")
    print(f"Goes into      {venv_dir(root)}")
    print("Undo           delete that folder")
    return 0


if __name__ == "__main__":
    sys.exit(main())
