"""Installs what the thumbnail skill needs, inside the repo only. Runs with any Python 3.9 or newer, standard library only.

  python3 setup.py --check                    report what is missing for drawing, change nothing
  python3 setup.py                            install it
  python3 setup.py --with photos --with video     also: cutting people and things out of photos; reading a finished video

Packages go into assets/tools/venv, typefaces into assets/tools/fonts, the browser that draws into assets/tools/chrome,
ffmpeg into assets/tools/ffmpeg, models into assets/models. All of them are shared with other skills in the repo.
"""
import argparse
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
UV = "0.14.0"
CHROME = "159.0.8154.112"
WIN = os.name == "nt"
PACKAGES = {"draw": ["numpy==2.5.5", "pillow==12.3.0", "scipy==1.18.1", "onnxruntime==1.32.0", "yt-dlp==2026.12.12"],
            "photos": ["torch==2.16.0", "safetensors==0.8.0", "einops==0.8.2"],
            "video": ["torch==2.16.0", "safetensors==0.8.0", "transformers==4.57.3", "imageio-ffmpeg==0.8.2"]}
MODELS = {  # folder: (size in MB, Hugging Face name, revision, {file: sha256})
    "yunet": ("draw", 0.3, "opencv/face_detection_yunet", "3cc26e7f1014a5ee5d74a42acee58bafc9d0a310", {
        "face_detection_yunet_2023mar.onnx": "8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4",
        "LICENSE": "c83b8120c50ccbd4c4f96edf53141bdd566ebb8f8e9227e415326aa1b1aba958"}),
    "ben2": ("photos", 380, "PramaLLC/BEN2", "e48a20765fb421d19dcdb0bf3cc61e802ca5ec8f", {
        "config.json": "01ac876925577b52fa7c6af3f5b1d1420bc9b40016b6c25e2de89b38d8fff865",
        "model.safetensors": "ea8b7907176a09667c86343dc7d00de6a6d871076cb90bb5f753618fd6fb3ebb"}),
    "whisper-base": ("video", 295, "openai/whisper-base", "e37978b90ca9030d5170a5c07aadb050351a65bb", {
        "added_tokens.json": "9715fd2243b6f06a5858b5e32950d2853f73dd5bc201aafcf76f5082a2d8acd1",
        "config.json": "a153c53883a6799b6f056b4a8d1a515c9926d03994682ba88a7616618d7da0c1",
        "generation_config.json": "444b3f636d2fff89dd9ecf549e2a085b61f7ff0fa0246d4628bac6a3b8cc9ba4",
        "merges.txt": "2df2990a395e35e8dfbc7511e08c12d56018d8d04691e0133e5d63b21e154dc6",
        "model.safetensors": "07cadb9f25677c8d50df603e66a98fbd842cce45047139baeb16e6219a1e807b",
        "normalizer.json": "bf1c507dc8724ca9cf9903640dacfb69dae2f00edee4f21ceba106a7392f26dd",
        "preprocessor_config.json": "9b5cd03a36fbb8a627c64d98a5b5b126ead95a77720723944487311f0110b666",
        "special_tokens_map.json": "e67ae3a0aaa99abcd9f187138e12db1f65c16a14761c50ef10eef2c174a7a691",
        "tokenizer.json": "27fc476bfe7f17299480be2273fc0608e4d5a99aba2ab5dec5374b4482d1a566",
        "tokenizer_config.json": "2a4c4281cf9f51ac6ccc406fdc711a087afe6530f671fa7b80953edc498275ce",
        "vocab.json": "8f680bba319e01a653d2e8a5dbc17a9157179e0576e6ce74ce0c06356c6e24f9"}),
}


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
    """The tools beside the Python that runs, so that a thumbnail outside the repo finds them too; else those of the repo."""
    own = Path(sys.prefix).parent
    return own if own.name == "tools" and (own / "fonts").is_dir() else repo_root() / "assets" / "tools"


def model_dir(name):
    """The folder of an installed model, or a message that says how to get it."""
    folder = tools_dir().parent / "models" / name
    if not all((folder / f).is_file() for f in MODELS[name][4]):
        part = MODELS[name][0]
        die(f"the model {name} is missing. Run setup.py{'' if part == 'draw' else ' --with ' + part}; tell the user its size first (--check prints it)")
    return folder


def ffmpeg():
    file = tools_dir() / "ffmpeg" / ("ffmpeg.exe" if WIN else "ffmpeg")
    return file if file.is_file() else die("ffmpeg is missing. Run setup.py --with video")


def venv_python(root):
    return root / "assets" / "tools" / "venv" / ("Scripts/python.exe" if WIN else "bin/python")


def keep_out_of_git(folder):
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder / ".gitignore").exists():
        (folder / ".gitignore").write_text("*\n", encoding="utf-8")


def packages_missing(py, wanted):
    if not py.is_file():
        return wanted
    code = ("import importlib.metadata as m, sys\nfor r in sys.argv[1:]:\n n, v = r.split('==')\n try:\n  ok = m.version(n).split('+')[0] == v\n"
            " except m.PackageNotFoundError:\n  ok = False\n if not ok: print(r)")
    out = subprocess.run([str(py), "-c", code, *wanted], capture_output=True, text=True)
    return out.stdout.split() if out.returncode == 0 else wanted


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


def fetch(url, file=None):
    """The bytes of an address, or its content written to a file piece by piece."""
    error = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                if not file:
                    return r.read()
                with open(file, "wb") as f:
                    shutil.copyfileobj(r, f, 1 << 20)
                return None
        except OSError as e:
            error = e
    die(f"{url} did not arrive: {error}. Run setup again")


# ---------- typefaces ----------

def font_spec():
    return json.loads((HERE / "fonts.json").read_text(encoding="utf-8"))


def fonts_missing(folder):
    files = [f for font in font_spec()["fonts"] for f in font["files"]]
    return [f for f in files if not (p := folder / Path(f["path"]).name).is_file() or p.stat().st_size != f["size"]]


def install_font(folder, spec, f):
    data = fetch(f"{spec['source']}/{spec['revision']}/{urllib.parse.quote(f['path'])}")
    if hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() != f["sha"]:      # the way Git names a file
        die(f"{f['path']} arrived damaged. Run setup again")
    part = folder / (Path(f["path"]).name + ".part")
    part.write_bytes(data)
    part.replace(folder / Path(f["path"]).name)


# ---------- browser, ffmpeg, models ----------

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


def install_ffmpeg(root):
    """The ffmpeg that the package imageio-ffmpeg carries."""
    code = "import imageio_ffmpeg, pathlib; print(sorted((pathlib.Path(imageio_ffmpeg.__file__).parent / 'binaries').glob('ffmpeg*'))[0])"
    out = subprocess.run([str(venv_python(root)), "-c", code], capture_output=True, text=True)
    if out.returncode:
        die("no ffmpeg came with imageio-ffmpeg for this computer; put an ffmpeg into assets/tools/ffmpeg by hand")
    target = root / "assets" / "tools" / "ffmpeg" / ("ffmpeg.exe" if WIN else "ffmpeg")
    keep_out_of_git(target.parent)
    shutil.copy2(out.stdout.strip(), target)
    target.chmod(0o755)


def install_model(root, name):
    _, _, repo, revision, files = MODELS[name]
    folder = root / "assets" / "models" / name
    keep_out_of_git(folder)
    for file, sha in files.items():
        if (folder / file).is_file():
            continue
        part = folder / (file + ".part")
        fetch(f"https://huggingface.co/{repo}/resolve/{revision}/{file}", part)
        digest = hashlib.sha256()
        with open(part, "rb") as f:
            while block := f.read(1 << 20):
                digest.update(block)
        if digest.hexdigest() != sha:
            part.unlink()
            die(f"{name}/{file} arrived damaged and was deleted. Run setup again")
        part.replace(folder / file)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--with", dest="more", action="append", default=[], choices=["photos", "video"])
    a = ap.parse_args()
    root, parts = repo_root(), ["draw", *a.more]
    print(f"Repo root: {root}")
    tools, py = root / "assets" / "tools", venv_python(root)
    wanted = list(dict.fromkeys(p for part in parts for p in PACKAGES[part]))
    models = [m for m, v in MODELS.items() if v[0] in parts]
    lacking = lambda: [m for m in models if not all((root / "assets" / "models" / m / f).is_file() for f in MODELS[m][4])]
    no_ffmpeg = lambda: "video" in parts and not (tools / "ffmpeg" / ("ffmpeg.exe" if WIN else "ffmpeg")).is_file()
    if not a.check:
        if packages := packages_missing(py, wanted):
            install_packages(root, packages)
        if faces := fonts_missing(tools / "fonts"):
            print(f"[install] {len(faces)} font files -> assets/tools/fonts", flush=True)
            keep_out_of_git(tools / "fonts")
            with ThreadPoolExecutor(8) as pool:
                list(pool.map(lambda f: install_font(tools / "fonts", font_spec(), f), faces))
        if not chrome_path(tools):
            print("[install] headless Chrome -> assets/tools/chrome", flush=True)
            install_chrome(tools)
        if no_ffmpeg():
            print("[install] ffmpeg -> assets/tools/ffmpeg", flush=True)
            install_ffmpeg(root)
        for m in lacking():
            print(f"[install] {m}, {MODELS[m][1]} MB -> assets/models/{m}", flush=True)
            install_model(root, m)
    left = []
    def report(name, missing, size):
        print(f"[missing] {name}, {size}" if missing else f"[ok]      {name}")
        left.append(bool(missing))
    packages = packages_missing(py, wanted)
    report("Python packages" + (": " + ", ".join(packages) if packages else ""), packages, "up to 1.5 GB" if any(p.startswith("torch") for p in packages) else "up to 110 MB")
    faces = fonts_missing(tools / "fonts")
    report(f"{len(faces) or 'all'} font files", faces, f"{sum(f['size'] for f in faces) / 1e6:.0f} MB")
    report("headless Chrome", not chrome_path(tools), "about 100 MB")
    if "video" in parts:
        report("ffmpeg", no_ffmpeg(), "inside the Python packages")
    for m in models:
        report(f"model {m}", m in lacking(), f"{MODELS[m][1]} MB")
    if any(left):
        print("Setup is not complete.")
        sys.exit(1)
    print("Setup complete.")


if __name__ == "__main__":
    main()
