"""Second half of setup: Python packages, ffmpeg and models listed in needs.json. Started by setup.sh / setup.ps1."""
import argparse
import fnmatch
import hashlib
import importlib.metadata as md
import json
import os
import platform
import re
import shutil
import ssl
import subprocess
import sys
import time
import urllib.parse
import urllib.request

from pathlib import Path

from repo_env import (chrome_path, copy_file, die, ffmpeg_path, ffprobe_path, find_cached, find_model, flow_needs, keep_out_of_git,
                      model_problems, needs, node_path, npm_folder, repo_root, uv_path)

GB = 1024 ** 3


def missing_packages(wanted):
    bad = []
    for req in wanted:
        name, _, pin = req.partition("==")
        try:
            have = md.version(name).split("+")[0]
            if pin and have != pin:
                bad.append(req)
        except md.PackageNotFoundError:
            bad.append(req)
    return bad


def imports_ok(modules):
    # A new process, because a package installed a moment ago is not visible to this one.
    return subprocess.run([sys.executable, "-c", "import " + ", ".join(modules)], capture_output=True).returncode == 0


def install_packages(root, wanted):
    env = {**os.environ, "UV_CACHE_DIR": str(root / "assets" / "tools" / "cache")}
    cmd = [str(uv_path(root)), "pip", "install", "--python", sys.executable, *wanted]
    # The CPU build avoids several GB of CUDA libraries that are useless without an NVIDIA GPU.
    if any(re.match(r"torch|qwen", p) for p in wanted):
        if subprocess.run(cmd + ["--torch-backend=cpu"], env=env).returncode == 0:
            return
        print("CPU-only PyTorch index failed; retrying with the default index (larger download).")
    if subprocess.run(cmd, env=env).returncode != 0:
        die("package install failed, see the uv output above")


def ffmpeg_ok(path):
    try:
        return subprocess.run([str(path), "-version"], capture_output=True).returncode == 0
    except OSError:
        return False


def install_ffmpeg(path):
    # The wheel carries a static build. get_ffmpeg_exe() is avoided: it can return the system ffmpeg.
    import imageio_ffmpeg
    found = sorted((Path(imageio_ffmpeg.__file__).parent / "binaries").glob("ffmpeg*"))
    if not found:
        die("no bundled ffmpeg for this platform; put an ffmpeg binary at " + str(path))
    keep_out_of_git(path.parent)
    shutil.copy2(found[0], path)
    path.chmod(0o755)
    if not ffmpeg_ok(path):
        die(f"ffmpeg was copied to {path} but does not run")


def runs(*cmd):
    try:
        return subprocess.run([str(c) for c in cmd], capture_output=True, timeout=60).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def node_env(root):
    """npm keeps its cache and settings inside the repo, and node is found first on PATH."""
    tools = root / "assets" / "tools"
    return {**os.environ, "PATH": str(node_path(root).parent) + os.pathsep + os.environ.get("PATH", ""),
            "npm_config_cache": str(tools / "cache" / "npm"), "npm_config_userconfig": str(tools / "cache" / "npmrc"),
            "npm_config_update_notifier": "false"}


def npm_missing(root, spec):
    """Packages in needs.json that are not installed in exactly the version asked for."""
    bad = []
    for req in spec["packages"]:
        name, _, version = req.rpartition("@")
        f = npm_folder(root, spec) / "node_modules" / name / "package.json"
        if not f.is_file() or json.loads(f.read_text(encoding="utf-8"))["version"] != version:
            bad.append(req)
    return bad


def install_npm(root, spec):
    folder, node = npm_folder(root, spec), node_path(root)
    keep_out_of_git(folder)
    if not (folder / "package.json").is_file():
        (folder / "package.json").write_text('{"private": true}\n', encoding="utf-8")
    npm = next(iter(sorted(node.parent.parent.glob("**/npm/bin/npm-cli.js")) or sorted(node.parent.glob("**/npm/bin/npm-cli.js"))), None)
    if not npm:
        die("npm is missing beside node; delete assets/tools/venv and rerun setup")
    # Install scripts stay off: none of these packages needs one, and they could write outside the repo.
    cmd = [str(node), str(npm), "install", "--prefix", str(folder), "--ignore-scripts", "--no-audit", "--no-fund", "--save-exact", *spec["packages"]]
    if subprocess.run(cmd, env=node_env(root), cwd=folder).returncode != 0:
        die("npm install failed, see the output above; rerun setup to try again")


def install_ffprobe(root, spec):
    found = [f for f in (npm_folder(root, spec) / "node_modules" / "@ffprobe-installer").glob("*/ffprobe*")
             if f.name in ("ffprobe", "ffprobe.exe")]
    if not found:
        die("no ffprobe for this platform; put an ffprobe binary at " + str(ffprobe_path(root)))
    keep_out_of_git(ffprobe_path(root).parent)
    shutil.copy2(found[0], ffprobe_path(root))
    ffprobe_path(root).chmod(0o755)
    if not ffmpeg_ok(ffprobe_path(root)):
        die(f"ffprobe was copied to {ffprobe_path(root)} but does not run")


def install_chrome(root, spec, version):
    folder = root / "assets" / "tools" / "chrome"
    keep_out_of_git(folder)
    tool = npm_folder(root, spec) / "node_modules" / "@puppeteer" / "browsers" / "package.json"
    entry = json.loads(tool.read_text(encoding="utf-8"))["bin"]
    entry = tool.parent / (entry if isinstance(entry, str) else next(iter(entry.values())))
    cmd = [str(node_path(root)), str(entry), "install", f"chrome-headless-shell@{version}", "--path", str(folder)]
    if subprocess.run(cmd, env=node_env(root)).returncode != 0 or not chrome_path(root):
        die("downloading Chrome failed, see the output above; rerun setup to try again")


def web(url, start=0, key=None):
    try:
        import certifi
        context = ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        context = ssl.create_default_context()
    head = {"User-Agent": "skill-setup", **({"Range": f"bytes={start}-"} if start else {})}
    ask = urllib.request.Request(url, headers=head)
    if key:
        ask.add_unredirected_header("Authorization", f"Bearer {key}")   # for Hugging Face only, not for the file server it points to
    return urllib.request.urlopen(ask, timeout=15, context=context)


def login(spec):
    """The user's own Hugging Face key, only for a model marked `gated`, whose maker asks for a login. Never printed."""
    if not spec.get("gated"):
        return None
    from huggingface_hub import get_token
    return get_token() or die(how_to_login(spec))


def how_to_login(spec):
    hf = Path(sys.executable).with_name("hf")
    return (f"the maker of {spec['id']} asks for a free login. The user does this once, by themselves:\n"
            f"  1. open https://huggingface.co/{spec['id']}, sign in and accept the terms\n"
            "  2. make a key of the type Read at https://huggingface.co/settings/tokens\n"
            f"  3. run `{hf} auth login` in their own terminal and paste the key there, never into a chat\n"
            "Then run setup again.")


def fetch(url, dest, size, sha, key=None):
    """One file, continued where it stopped. A connection that stalls or crawls is dropped and opened again."""
    part, idle = dest.with_name(dest.name + ".part"), 0
    dest.parent.mkdir(parents=True, exist_ok=True)
    part.touch()                                  # some files are empty and need no download
    while (have := part.stat().st_size if part.is_file() else 0) < size:
        try:
            with web(url, have, key) as r, open(part, "ab" if have and r.status == 206 else "wb") as f:
                since, got = time.time(), 0
                while block := r.read(1 << 16):
                    f.write(block)
                    got += len(block)
                    if time.time() - since > 20:
                        if got < 100_000:
                            break
                        since, got = time.time(), 0
        except OSError as e:
            if getattr(e, "code", None) in (401, 403, 404):
                raise
            time.sleep(2)
        idle = idle + 1 if (part.stat().st_size if part.is_file() else 0) <= have else 0
        if idle >= 20:
            raise OSError(f"nothing arrives any more for {dest.name}")
    digest = hashlib.sha256()
    if sha:
        with open(part, "rb") as f:
            while block := f.read(1 << 20):
                digest.update(block)
    if part.stat().st_size != size or sha and digest.hexdigest() != sha:
        part.unlink()
        raise ValueError(f"{dest.name} arrived damaged and was deleted")
    part.replace(dest)


def download(spec, target):
    """The files of a model at a fixed version. `files` must be there; `also` are patterns for more, such as program code."""
    base, version = f"https://huggingface.co/{{}}{spec['id']}/{{}}/{spec.get('revision', 'main')}", spec["files"] + spec.get("also", [])
    items, url, key = [], base.format("api/models/", "tree") + "?recursive=true", login(spec)
    while url:
        with web(url, key=key) as r:
            items += json.loads(r.read())
            more = re.search(r'<([^>]+)>; *rel="next"', r.headers.get("Link", ""))
        url = more and more[1]
    wanted = [i for i in items if i["type"] == "file" and any(fnmatch.fnmatch(i["path"], v) for v in version)]
    todo = [i for i in wanted if not (target / i["path"]).is_file() or (target / i["path"]).stat().st_size != i["size"]]
    for n, i in enumerate(todo, 1):
        if i["size"] > 5_000_000:
            print(f"          {i['path']}, {i['size'] / 1e6:.0f} MB ({n} of {len(todo)})", flush=True)
        fetch(base.format("", "resolve") + "/" + urllib.parse.quote(i["path"]), target / i["path"], i["size"], (i.get("lfs") or {}).get("oid"), key)


def install_model(root, spec, cached):
    target = root / "assets" / "models" / spec["folder"]
    keep_out_of_git(target)
    if cached:
        print(f"[reuse]   {spec['id']} from the Hugging Face cache -> {target}")
        for f in spec["files"] + [str(x.relative_to(cached)) for p in spec.get("also", []) for x in cached.glob(p.replace("/*", "/**/*")) if x.is_file()]:
            copy_file(cached / f, target / f)
    else:
        if shutil.disk_usage(root).free < spec["gb"] * 1.3 * GB:
            die(f"not enough free disk space; {spec['id']} needs about {spec['gb']} GB")
        print(f"[install] {spec['id']} (about {spec['gb']} GB) -> {target}\n          Safe to interrupt; a rerun resumes.", flush=True)
        try:
            download(spec, target)
        except (OSError, ValueError, KeyError) as e:
            if spec.get("gated") and getattr(e, "code", None) in (401, 403):
                die("Hugging Face refused the login. " + how_to_login(spec))
            die(f"model download failed: {type(e).__name__}: {e}\nRerun setup to resume, or download the files by hand "
                f"from huggingface.co/{spec['id']} into {target} and rerun setup to verify them.")
    bad = model_problems(target, spec)
    if bad:
        die("model is still incomplete: " + ", ".join(bad))
    return target


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root")
    ap.add_argument("--check", action="store_true", help="report only")
    ap.add_argument("--skip-model", action="store_true")
    ap.add_argument("--for", dest="flows", action="append", default=[], help="the flow to set up, such as shorts; may be given again")
    ap.add_argument("--language", action="append", default=[], help="a language whose models are wanted too, for a flow that offers a choice; may be given again")
    a = ap.parse_args()
    known = needs()["flows"]
    if not a.flows or set(a.flows) - set(known):
        die(f"say what to set up: --for {', '.join(known)}. Only what that flow needs is looked at")
    root, need, missing = repo_root(a.root), flow_needs(a.flows), 0
    offered = need["languages"]
    chosen = {l.capitalize() for l in a.language}
    if chosen - set(offered):
        die(f"no models for {', '.join(sorted(chosen - set(offered)))}; this flow offers " + (", ".join(offered) or "no choice of language"))
    tools = root / "assets" / "tools"
    wanted, modules = list(need["packages"]), list(need["imports"])
    if "ffmpeg" in need["tools"]:
        wanted.append("imageio-ffmpeg==0.8.2")
        modules.append("imageio_ffmpeg")
    if need["models"]:
        wanted.append("huggingface_hub==0.36.2")  # the newest that transformers 4.57.3 accepts
    if any(p.startswith("torch") for p in wanted) and platform.system() == "Darwin" and platform.machine() == "x86_64":
        print("WARNING: PyTorch no longer ships builds for Intel Macs, so package install may fail here.")
    for d in ("uv", "python", "venv", "cache"):
        if (tools / d).is_dir():
            keep_out_of_git(tools / d)

    lacking = missing_packages(wanted)
    if not lacking and imports_ok(modules):
        print("[ok]      Python packages")
    elif a.check:
        print("[missing] Python packages: " + (", ".join(lacking) or "installed, but they do not import")); missing = 1
    else:
        print("[install] Python packages -> assets/tools/venv")
        install_packages(root, wanted)
        if not imports_ok(modules):
            die("packages installed but do not import")

    if "ffmpeg" in need["tools"]:
        ff = ffmpeg_path(root)
        if ffmpeg_ok(ff):
            print("[ok]      ffmpeg")
        elif a.check:
            print("[missing] ffmpeg"); missing = 1
        else:
            print("[install] ffmpeg -> assets/tools/ffmpeg")
            install_ffmpeg(ff)

    spec = need.get("npm")
    if spec:
        lacking = npm_missing(root, spec) if node_path(root) else spec["packages"]
        steps = [("Node packages in assets/tools/" + spec["folder"], not lacking, lambda: install_npm(root, spec)),
                 ("ffprobe", ffmpeg_ok(ffprobe_path(root)), lambda: install_ffprobe(root, spec))]
        if spec.get("chrome"):
            have = chrome_path(root)
            steps.append((f"Chrome {spec['chrome']} (headless)", bool(have and spec["chrome"] in str(have) and runs(have, "--version")),
                          lambda: install_chrome(root, spec, spec["chrome"])))
        for name, fine, install in steps:
            if fine:
                print(f"[ok]      {name}")
            elif a.check:
                print(f"[missing] {name}"); missing = 1
            else:
                print(f"[install] {name}")
                install()

    ready = {l: all(find_model(root, m) for m in need["models"] if l in m.get("for", [])) for l in offered}
    for spec in need["models"]:
        if spec.get("for") and not chosen & set(spec["for"]):
            continue
        found = find_model(root, spec)
        if found:
            print(f"[ok]      model: {found}")
            continue
        cached = find_cached(spec)
        if a.check or a.skip_model:
            how = "will be copied from the Hugging Face cache, no download" if cached else f"about {spec['gb']} GB to download"
            print(f"[missing] model {spec['folder']} ({how})"); missing = 1
            if spec.get("gated") and not cached:
                from huggingface_hub import get_token
                if not get_token():
                    print("          " + how_to_login(spec).replace("\n", "\n          "))
        else:
            print(f"[ok]      model: {install_model(root, spec, cached)}")

    if offered:
        rest = [l for l in offered if not ready[l] and l not in chosen]
        always = [need["always"]] if need.get("always") and not missing else []
        print("Languages ready: " + (", ".join(always + [l for l in offered if ready[l] or l in chosen and not missing]) or "none") +
              (f". Can be added with --language: {', '.join(rest)}" if rest else ""))
    if missing:
        print("Setup is not complete.")
        sys.exit(1 if a.check else 0)
    print("Setup complete.")


if __name__ == "__main__":
    main()
