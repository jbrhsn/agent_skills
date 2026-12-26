"""Optional AI engine: Stable Audio 3 Small-SFX on the CPU (Stability AI's LiteRT build).

The engine lives in <repo>/assets/tools/sound-effects-ai with its own Python 3.11 environment, because its packages
clash with the shared one. Model weights go to <repo>/assets/models/huggingface.
A copy that already exists under ~/.cache is reused instead of downloading a second one.
"""
import os
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

from repo_env import hub_cache, keep_out_of_git, repo_root, uv_path

ROOT = repo_root()
OLD_HOME = Path.home() / ".cache" / "sound-effects-ai"
HOME = Path(os.environ.get("SOUND_EFFECTS_HOME") or
            (OLD_HOME if (OLD_HOME / "ready").exists() else ROOT / "assets" / "tools" / "sound-effects-ai"))
WEIGHTS = "models--stabilityai--stable-audio-3-optimized"
REPO = "https://github.com/Stability-AI/stable-audio-3"
COMMIT = "4007b6f2987bcb760626c2b4ae3e3541753984e9"  # pinned: this is the version the flags below were written for
SRC = HOME / "stable-audio-3"
APP = SRC / "optimized" / "tflite"
PY = APP / ".venv" / "bin" / "python"
READY = HOME / "ready"

NOTICE = """The AI engine is Stable Audio 3 Small-SFX by Stability AI.
  Size      about 1.2 GB of model files, downloaded from Hugging Face on the first sound, plus Python packages
  Folder    {home}
  License   Stability AI Community License. The weights are open, but this is not an open-source license.
            Commercial use needs under US$1M yearly revenue; above that, a paid license.
            The text encoder is under Google's Gemma Terms of Use.
            Read them: https://stability.ai/license  and  https://ai.google.dev/gemma/terms
If the user agrees to these terms, run:  sfx.py ai-setup --accept-license"""


def ready():
    return READY.exists() and PY.exists()


def _run(cmd, **kw):
    print("  $", " ".join(map(str, cmd)), flush=True)
    if subprocess.run([str(c) for c in cmd], **kw).returncode:
        sys.exit("error: setup step failed (see above). Fix the cause and run ai-setup again.")


def setup(accepted):
    if ready():
        print(f"AI engine is already set up in {HOME}")
        return
    if not accepted:
        print(NOTICE.format(home=HOME))
        return
    if not shutil.which("git"):
        sys.exit("error: git is required for ai-setup")
    keep_out_of_git(HOME)
    tools = ROOT / "assets" / "tools"          # uv would otherwise keep its downloads and Python in the user's home folder
    for d in ("cache", "python"):
        keep_out_of_git(tools / d)
    env = {**os.environ, "UV_CACHE_DIR": str(tools / "cache"), "UV_PYTHON_INSTALL_DIR": str(tools / "python"), "UV_PYTHON_PREFERENCE": "only-managed"}
    SRC.mkdir(parents=True, exist_ok=True)
    if not (SRC / ".git").exists():
        _run(["git", "init", "-q", SRC])
    _run(["git", "-C", SRC, "fetch", "-q", "--depth", "1", REPO, COMMIT])
    _run(["git", "-C", SRC, "checkout", "-q", "--force", "FETCH_HEAD"])
    uv = uv_path(ROOT) if uv_path(ROOT).is_file() else shutil.which("uv")
    if uv:
        if not PY.exists():
            _run([uv, "venv", "-q", "--python", "3.11", APP / ".venv"], env=env)
        _run([uv, "pip", "install", "-q", "--python", PY, "-r", APP / "requirements.txt"], env=env)
    else:
        if not PY.exists():
            _run([sys.executable, "-m", "venv", APP / ".venv"])
        _run([PY, "-m", "pip", "install", "-q", "--no-cache-dir", "-r", APP / "requirements.txt"])
    READY.touch()
    print("AI engine installed. The first sound downloads the model (about 1.2 GB); later ones are offline.")


def generate(prompt, seconds, seed, negative=None, guidance=1.0, source=None, strength=0.8, steps=8):
    """Returns (n, 2) float samples at 44.1 kHz."""
    if not ready():
        sys.exit("error: the AI engine is not set up. Run: sfx.py ai-setup")
    if negative and guidance == 1.0:
        guidance = 3.0  # the model ignores negative prompts at guidance 1
    env = dict(os.environ)
    if not (hub_cache() / WEIGHTS).is_dir():
        models = ROOT / "assets" / "models" / "huggingface"
        keep_out_of_git(models)
        env["HF_HUB_CACHE"] = str(models)
        env["HF_XET_CACHE"] = str(models / "xet")
    with tempfile.TemporaryDirectory() as tmp:
        wav = Path(tmp) / "out.wav"
        cmd = [PY, APP / "scripts" / "sa3_tflite.py", "--prompt", prompt, "--dit", "sm-sfx", "--decoder", "same-s",
               "--seconds", f"{seconds:.3f}", "--seed", seed, "--steps", steps, "--cfg", guidance,
               "--threads", min(8, os.cpu_count() or 4), "--out", wav]
        if negative:
            cmd += ["--negative-prompt", negative]
        if source:
            cmd += ["--init-audio", Path(source).resolve(), "--init-noise-level", strength]
        r = subprocess.run([str(c) for c in cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           stdin=subprocess.DEVNULL, text=True, env=env)
        if r.returncode or not wav.exists():
            log = r.stdout or ""
            low = log.lower()
            print(log[-1500:], file=sys.stderr)
            if "gated" in low or "401" in low or "restricted" in low:
                sys.exit("error: Hugging Face wants a login. The user should accept the license at "
                         "https://huggingface.co/stabilityai/stable-audio-3-optimized and run: "
                         f"{APP / '.venv/bin/hf'} auth login")
            if any(w in low for w in ("connect", "resolve", "proxy", "403", "offline", "localentrynotfound")):
                sys.exit("error: could not download the model from huggingface.co. Check the network or sandbox permissions.")
            sys.exit("error: the AI engine failed (output above)")
        with wave.open(str(wav)) as f:
            if f.getsampwidth() != 2 or f.getframerate() != 44100:
                sys.exit("error: unexpected audio format from the AI engine")
            x = np.frombuffer(f.readframes(f.getnframes()), "<i2").reshape(-1, f.getnchannels()) / 32768
    return np.repeat(x, 2, 1) if x.shape[1] == 1 else x[:, :2]


def trim_start(x, sr, floor_db=-45, keep=0.005):
    """Drop near-silence before the sound, so it starts on time."""
    loud = np.abs(x).max(1)
    hits = np.flatnonzero(loud > loud.max() * 10 ** (floor_db / 20))
    return x[max(0, hits[0] - int(keep * sr)):] if len(hits) else x
