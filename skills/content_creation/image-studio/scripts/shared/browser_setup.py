"""Finds the browser that measures and photographs the pages, or installs one inside the repo. Any Python 3.9 or newer, standard library only.

  python3 browser_setup.py --check     report what is missing, change nothing
  python3 browser_setup.py             install it if it is missing: headless Chrome, about 100 MB, into assets/tools/chrome

The browser in assets/tools/chrome is shared by all flows and by other skills of the repo and comes first; else an installed Chrome, Edge,
Chromium or Brave is used, and then nothing needs to be installed. IMAGE_BROWSER=/path/to/chrome overrules both.
"""
import argparse
import io
import os
import platform
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from pathlib import Path

sys.dont_write_bytecode = True
CHROME = "159.0.8154.112"
ENV = "IMAGE_BROWSER"
WIN = os.name == "nt"


def die(text):
    sys.exit("ERROR: " + text)


def repo_root():
    """The git repo, else the nearest folder that holds the tools or .claude, else this folder."""
    if os.environ.get("SKILLS_REPO_ROOT"):
        return Path(os.environ["SKILLS_REPO_ROOT"]).resolve()
    here, home = Path.cwd().resolve(), Path.home().resolve()
    for d in (here, *here.parents):
        if d == home:
            break
        if (d / ".git").exists() or (d / "assets" / "tools" / "chrome").is_dir() or (d / ".claude").is_dir():
            return d
    return here


def chrome_in(tools):
    found = sorted((tools / "chrome").glob(f"chrome-headless-shell/*/*/chrome-headless-shell{'.exe' if WIN else ''}"))
    return next((p for p in found if CHROME in p.parts[-3]), found[-1] if found else None)


def find_browser():
    """Path of a browser, or None. The variable first, then the one of the repo, then an installed one."""
    env = os.environ.get(ENV)
    if env:
        return shutil.which(env) or (env if Path(env).is_file() else None)
    here, skill = Path.cwd().resolve(), Path(__file__).resolve().parent
    roots = [Path(os.environ["SKILLS_REPO_ROOT"]).resolve()] if os.environ.get("SKILLS_REPO_ROOT") else []
    for d in dict.fromkeys([*roots, here, *here.parents, *skill.parents]):
        own = chrome_in(d / "assets" / "tools")
        if own:
            return str(own)
    paths = []
    if platform.system() == "Darwin":
        for base in ("/Applications", str(Path.home() / "Applications")):
            paths += [f"{base}/{n}.app/Contents/MacOS/{n}" for n in ("Google Chrome", "Microsoft Edge", "Chromium", "Brave Browser")]
    elif WIN:
        for base in filter(None, map(os.environ.get, ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA"))):
            paths += [f"{base}\\{p}" for p in ("Google\\Chrome\\Application\\chrome.exe", "Microsoft\\Edge\\Application\\msedge.exe", "Chromium\\Application\\chrome.exe")]
    names = ["google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "microsoft-edge-stable", "brave-browser", "chrome", "msedge"]
    return next((p for p in paths if Path(p).exists()), None) or next((shutil.which(n) for n in names if shutil.which(n)), None)


def missing():
    """What to tell the agent when there is no browser."""
    if os.environ.get(ENV):
        return f"{ENV} is set to {os.environ[ENV]}, which does not exist."
    return f'no browser found. Ask the user, then install one into this repo (about 100 MB): python3 "{Path(__file__).resolve()}". Or set {ENV} to the program file of a Chrome, Edge or Chromium.'


def install():
    arm = platform.machine().lower() in ("arm64", "aarch64")
    build = {"Darwin": "mac-arm64" if arm else "mac-x64", "Windows": "win64", "Linux": None if arm else "linux64"}.get(platform.system())
    if not build:
        die(f"there is no ready-made headless Chrome for {platform.system()} on {platform.machine()}. Install Chromium and set {ENV} to its program file")
    home = repo_root() / "assets" / "tools" / "chrome" / "chrome-headless-shell"
    home.mkdir(parents=True, exist_ok=True)
    if not (home.parent / ".gitignore").exists():
        (home.parent / ".gitignore").write_text("*\n", encoding="utf-8")
    part, done = home / "part", home / f"{build.replace('-', '_').replace('mac_arm64', 'mac_arm')}-{CHROME}"
    url = f"https://storage.googleapis.com/chrome-for-testing-public/{CHROME}/{build}/chrome-headless-shell-{build}.zip"
    print(f"[install] headless Chrome -> {done}", flush=True)
    data = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                data = r.read()
            break
        except OSError as e:
            error = e
    if data is None:
        die(f"{url} did not arrive: {error}. If the network is blocked, ask the user to approve it, then run setup again")
    shutil.rmtree(part, ignore_errors=True)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        z.extractall(part)
        for i in z.infolist():                       # zipfile forgets which files may be started
            if i.external_attr >> 16 & 0o111 and not i.is_dir():
                (part / i.filename).chmod(0o755)
    shutil.rmtree(done, ignore_errors=True)          # only an incomplete copy can be here; a complete one was found before
    part.rename(done)


def answers(exe):
    """Its version line, or None when it does not start."""
    if WIN and "headless-shell" not in exe:          # an installed browser opens a window there instead of answering
        return "found, not started"
    try:
        r = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=30)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if sys.version_info < (3, 9):
        die("Python 3.9 or newer is needed")
    if not a.check and not find_browser():
        install()
    exe = find_browser()
    says = answers(exe) if exe else None
    if not exe:
        print(f"[missing] headless Chrome, about 100 MB, would go into {repo_root() / 'assets' / 'tools' / 'chrome'}")
    elif not says:
        print(f"[missing] {exe} does not start. Set {ENV} to another browser")
    else:
        print(f"[ok]      browser: {exe} ({says})\nSetup complete.")
        return
    print("Setup is not complete.")
    sys.exit(1)


if __name__ == "__main__":
    main()
