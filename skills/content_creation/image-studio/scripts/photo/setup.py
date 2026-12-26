#!/usr/bin/env python3
"""Install what photo.py needs into the user's project, never system-wide. Standard library only.

  python3 setup.py --check             say what is missing and how big it is; change nothing
  python3 setup.py                     install the image libraries (about 100 MB to download)
  python3 setup.py --subject           also fetch the subject-mask model (179 MB)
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

# Exact versions, so that a recipe gives the same picture everywhere. Packages that other skills use too have the same version there.
PACKAGES = ["numpy==2.5.5", "opencv-python-headless==5.1.0.95", "pillow==12.3.0", "pillow-heif==1.8.1", "rawpy==0.28.0"]
IMPORTS = "import numpy, cv2, PIL, pillow_heif, rawpy"
MODEL = {  # ISNet general use, Apache 2.0, from https://github.com/xuebinqin/DIS
    "file": "isnet_general.onnx",
    "url": "https://github.com/danielgatis/rembg/releases/download/v0.0.0/isnet-general-use.onnx",
    "sha256": "60920e99c45464f2ba57bee2ad08c919a52bbf852739e96947fbb4358c0d964a",
    "size": 178648008,
}


def repo_root(explicit=None):
    """The Git root, else the nearest folder that already holds the tools, else the current folder."""
    if explicit or os.environ.get("SKILLS_REPO_ROOT"):
        return Path(explicit or os.environ["SKILLS_REPO_ROOT"]).resolve()
    here = Path.cwd().resolve()
    for d in (here, *here.parents):
        if (d / "assets" / "tools" / "photo-studio").is_dir() or (d / ".git").exists():
            return d
    return here


def venv_dir(root):
    return root / "assets" / "tools" / "photo-studio" / "venv"


def venv_python(root):
    return venv_dir(root) / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def model_path(root):
    return root / "assets" / "models" / "photo-studio" / MODEL["file"]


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


def libraries_ok(root):
    py = venv_python(root)
    return py.exists() and not other_versions(py, PACKAGES) and subprocess.run([str(py), "-c", IMPORTS], capture_output=True).returncode == 0


def model_ok(root):
    p = model_path(root)
    return p.is_file() and p.stat().st_size == MODEL["size"]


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


def install_libraries(root):
    folder = venv_dir(root).parent
    private_folder(folder)
    py, uv = venv_python(root), installer(root)
    if uv:
        if not py.exists():
            run([uv, "venv", "--python", "3.12", venv_dir(root)], surroundings(root))
        run([uv, "pip", "install", "--python", py, *PACKAGES], surroundings(root))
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
    run([py, target / "pip", "install", "--quiet", "--no-cache-dir", "--only-binary", ":all:", *PACKAGES])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--subject", action="store_true")
    ap.add_argument("--root")
    a = ap.parse_args()
    root = repo_root(a.root)
    libs, model = libraries_ok(root), model_ok(root)
    if not a.check:
        if not libs:
            print("Installing the image libraries ...", flush=True)
            install_libraries(root)
            libs = libraries_ok(root)
            if not libs:
                sys.exit("STOP: the libraries were installed but do not load. Show the user the output of: " f'"{venv_python(root)}" -c "{IMPORTS}"')
        if a.subject and not model:
            print("Fetching the subject-mask model, 179 MB ...", flush=True)
            private_folder(model_path(root).parent)
            fetch(MODEL["url"], model_path(root), MODEL["sha256"])
            model = True
    print(f"Repo root      {root}")
    print(f"Libraries      {'ready' if libs else 'MISSING or another version, up to 100 MB to download, 300 MB on disk'}")
    print(f"Subject model  {'ready' if model else 'not installed, 179 MB; only for subject and background masks (--subject)'}")
    print(f"Python         {venv_python(root)}")


if __name__ == "__main__":
    main()
