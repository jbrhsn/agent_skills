"""Installs what the carousel skill needs, inside the repo only. Runs with any Python 3.9 or newer, standard library only.

  python3 setup.py --check     report what is missing, change nothing
  python3 setup.py             install what is missing

Packages go into assets/tools/venv, typefaces into assets/tools/fontsource, the browser that draws into assets/tools/chrome.
All of them are shared with other skills in the repo.
"""
import argparse
import base64
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
UV = "0.14.0"
PACKAGES = ["numpy==2.5.5", "pillow==12.3.0", "scipy==1.18.1"]
CHROME = "159.0.8154.112"
WIN = os.name == "nt"


def die(text):
    sys.exit(text if text.startswith("FIX") else "ERROR: " + text)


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


def tools_dir():
    """The tools beside the Python that runs, so that a carousel outside the repo finds them too; else those of the repo."""
    own = Path(sys.prefix).parent
    return own if own.name == "tools" and (own / "fontsource").is_dir() else repo_root() / "assets" / "tools"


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


def fetch(url):
    for attempt in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except OSError as e:
            error = e
    die(f"{url} did not arrive: {error}. Run setup again")


# ---------- typefaces ----------

def fonts():
    return json.loads((HERE / "fonts.json").read_text(encoding="utf-8"))


def install_font(folder, slug, spec):
    """The style sheets, the .woff2 files and the licence of one npm package; the rest of it is left out."""
    data = fetch(spec["url"])
    if "sha512-" + base64.b64encode(hashlib.sha512(data).digest()).decode() != spec["integrity"]:
        die(f"{spec['url']} arrived damaged. Run setup again")
    part = folder / (slug + ".part")
    shutil.rmtree(part, ignore_errors=True)
    (part / "files").mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        for m in tar.getmembers():
            name = PurePosixPath(m.name).name
            if m.isfile() and name in ("index.css", "wght-italic.css", "LICENSE"):
                (part / name).write_bytes(tar.extractfile(m).read())
            elif m.isfile() and name.endswith(".woff2"):
                (part / "files" / name).write_bytes(tar.extractfile(m).read())
    part.rename(folder / slug)


# ---------- browser ----------

def chrome_build():
    arm = platform.machine().lower() in ("arm64", "aarch64")
    build = {"Darwin": "mac-arm64" if arm else "mac-x64", "Windows": "win64", "Linux": None if arm else "linux64"}.get(platform.system())
    return build or die(f"there is no ready-made headless Chrome for {platform.system()} on {platform.machine()}")


def chrome_path(tools):
    found = sorted((tools / "chrome").glob(f"chrome-headless-shell/*{CHROME}/*/chrome-headless-shell{'.exe' if WIN else ''}"))
    return found[-1] if found else None


def install_chrome(tools):
    build = chrome_build()
    home = tools / "chrome" / "chrome-headless-shell"
    keep_out_of_git(tools / "chrome")
    home.mkdir(exist_ok=True)
    part, done = home / "part", home / f"{build.replace('-', '_').replace('mac_arm64', 'mac_arm')}-{CHROME}"
    shutil.rmtree(part, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(fetch(f"https://storage.googleapis.com/chrome-for-testing-public/{CHROME}/{build}/chrome-headless-shell-{build}.zip"))) as z:
        z.extractall(part)
        for i in z.infolist():                       # zipfile forgets which files may be started
            if i.external_attr >> 16 & 0o111 and not i.is_dir():
                (part / i.filename).chmod(0o755)
    shutil.rmtree(done, ignore_errors=True)          # only an incomplete copy can be here; a complete one was found before
    part.rename(done)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    root = repo_root()
    print(f"Repo root: {root}")
    tools, py = root / "assets" / "tools", venv_python(root)
    folder = tools / "fontsource"
    lacking = lambda: {slug: spec for slug, spec in fonts().items() if not (folder / slug).is_dir()}
    if not a.check:
        if packages := packages_missing(py):
            install_packages(root, packages)
        if faces := lacking():
            print(f"[install] {len(faces)} typefaces -> assets/tools/fontsource", flush=True)
            keep_out_of_git(folder)
            with ThreadPoolExecutor(6) as pool:
                list(pool.map(lambda f: install_font(folder, *f), faces.items()))
        if not chrome_path(tools):
            print("[install] headless Chrome -> assets/tools/chrome", flush=True)
            install_chrome(tools)
    packages, faces, chrome = packages_missing(py), lacking(), chrome_path(tools)
    print("[missing] Python packages, up to 60 MB: " + ", ".join(packages) if packages else "[ok]      Python packages")
    print(f"[missing] {len(faces)} typefaces, up to 10 MB: " + ", ".join(faces) if faces else f"[ok]      {len(fonts())} typefaces")
    print("[ok]      headless Chrome" if chrome else "[missing] headless Chrome, about 100 MB")
    if packages or faces or not chrome:
        print("Setup is not complete.")
        sys.exit(1)
    print("Setup complete.")


if __name__ == "__main__":
    main()
