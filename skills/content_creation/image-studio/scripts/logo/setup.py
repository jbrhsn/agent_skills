"""Installs what the logo skill needs, inside the repo only. Runs with any Python 3.9 or newer, standard library only.

  python3 setup.py --check     report what is missing, change nothing
  python3 setup.py             install what is missing

Packages go into assets/tools/venv, fonts into assets/tools/fonts. Both are shared with other skills in the repo.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
UV = "0.14.0"
PACKAGES = ["numpy==2.5.5", "pillow==12.3.0", "scipy==1.18.1", "skia-python==144.1", "uharfbuzz==0.57.0", "vtracer==1.1.0"]
TEST = "import numpy, PIL, scipy.ndimage, skia, uharfbuzz, vtracer"
WIN = os.name == "nt"


def die(text):
    sys.exit("ERROR: " + text)


def repo_root():
    """The git repo, else the nearest folder that holds the tools or .claude, else this folder."""
    if os.environ.get("SKILLS_REPO_ROOT"):
        return Path(os.environ["SKILLS_REPO_ROOT"]).resolve()
    try:
        out = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if out.returncode == 0 and out.stdout.strip():
            return Path(out.stdout.strip()).resolve()
    except FileNotFoundError:
        pass
    here, home = Path.cwd().resolve(), Path.home().resolve()
    for d in (here, *here.parents):
        if d == home:
            break
        if (d / "assets" / "tools" / "uv").is_dir() or (d / ".claude").is_dir():
            return d
    return here


def venv_python(root):
    return root / "assets" / "tools" / "venv" / ("Scripts/python.exe" if WIN else "bin/python")


def keep_out_of_git(folder):
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / ".gitignore").exists():
        (folder / ".gitignore").write_text("*\n", encoding="utf-8")


def packages_missing(py):
    if not py.is_file():
        return list(PACKAGES)
    code = ("import importlib.metadata as m, sys\nfor r in sys.argv[1:]:\n n, v = r.split('==')\n try:\n  ok = m.version(n).split('+')[0] == v\n"
            " except m.PackageNotFoundError:\n  ok = False\n if not ok: print(r)")
    out = subprocess.run([str(py), "-c", code, *PACKAGES], capture_output=True, text=True)
    return out.stdout.split() if out.returncode == 0 else list(PACKAGES)


def install_uv(tools):
    uv = tools / "uv" / ("uv.exe" if WIN else "uv")
    if uv.is_file():
        return uv
    print("[install] uv -> assets/tools/uv", flush=True)
    keep_out_of_git(uv.parent)
    with tempfile.TemporaryDirectory() as tmp:
        if subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-cache-dir", "--disable-pip-version-check", "--target", tmp, f"uv=={UV}"]).returncode:
            die("uv could not be installed with pip; see the message above. It can also be put at " + str(uv) + " by hand")
        shutil.copy2(next(Path(tmp).glob("**/bin/" + uv.name)), uv)
    return uv


def install_packages(root, missing):
    tools = root / "assets" / "tools"
    uv, py = install_uv(tools), venv_python(root)
    env = {**os.environ, "UV_CACHE_DIR": str(tools / "cache"), "UV_PYTHON_INSTALL_DIR": str(tools / "python"), "UV_PYTHON_PREFERENCE": "only-managed"}
    for d in ("cache", "python"):
        keep_out_of_git(tools / d)
    if not py.is_file():
        print("[install] Python 3.12 -> assets/tools/venv", flush=True)
        if subprocess.run([str(uv), "venv", "--python", "3.12", str(tools / "venv")], env=env).returncode:
            die("the Python environment could not be made; see the message above")
        keep_out_of_git(tools / "venv")
    print("[install] " + ", ".join(missing), flush=True)
    if subprocess.run([str(uv), "pip", "install", "-q", "--python", str(py), *missing], env=env).returncode:
        die("package install failed; see the message above")


def font_files():
    spec = json.loads((HERE / "fonts.json").read_text(encoding="utf-8"))
    return spec, [f for font in spec["fonts"] for f in font["files"]]


def font_ok(folder, f):
    p = folder / Path(f["path"]).name
    return p.is_file() and p.stat().st_size == f["size"]


def fetch_font(base, folder, f):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(f"{base}/{urllib.parse.quote(f['path'])}", timeout=30) as r:
                data = r.read()
            break
        except OSError as e:
            error = e
    else:
        return f"{f['path']}: {error}"
    if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != f["sha"]:      # the way Git names a file
        return f"{f['path']}: arrived damaged"
    part = folder / (Path(f["path"]).name + ".part")
    part.write_bytes(data)
    part.replace(folder / Path(f["path"]).name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    root = repo_root()
    print(f"Repo root: {root}")
    py, folder = venv_python(root), root / "assets" / "tools" / "fonts"
    missing = packages_missing(py)
    if missing and not a.check:
        install_packages(root, missing)
        missing = packages_missing(py)
        if missing or subprocess.run([str(py), "-c", TEST]).returncode:
            die("the packages are installed but do not start; see the message above")
    print("[missing] Python packages, up to 90 MB: " + ", ".join(missing) if missing else "[ok]      Python packages")
    spec, files = font_files()
    lacking = [f for f in files if not font_ok(folder, f)]
    if lacking and not a.check:
        print(f"[install] {len(lacking)} font files -> assets/tools/fonts", flush=True)
        keep_out_of_git(folder)
        with ThreadPoolExecutor(8) as pool:
            bad = [e for e in pool.map(lambda f: fetch_font(f"{spec['source']}/{spec['revision']}", folder, f), lacking) if e]
        if bad:
            die("some fonts did not arrive, run setup again:\n  " + "\n  ".join(bad))
        lacking = []
    print(f"[missing] {len(lacking)} font files, {sum(f['size'] for f in lacking) / 1e6:.0f} MB" if lacking else f"[ok]      {len(files)} font files")
    if missing or lacking:
        print("Setup is not complete.")
        sys.exit(1)
    print("Setup complete.")


if __name__ == "__main__":
    main()
