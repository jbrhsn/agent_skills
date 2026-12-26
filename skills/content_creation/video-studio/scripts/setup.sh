#!/usr/bin/env bash
# macOS / Linux entry point, for every flow of this skill. Puts uv, Python and one shared venv
# under <repo>/assets/tools, then hands over to setup.py for what needs.json lists for that flow.
#   bash setup.sh --for shorts --check     report only, change nothing
#   bash setup.sh --for shorts             install whatever is missing
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
project_root() {  # same rule as repo_root() in repo_env.py
  git rev-parse --show-toplevel 2>/dev/null && return
  local d; d="$(pwd -P)"
  while [ "$d" != "/" ] && [ "$d" != "$(cd "$HOME" && pwd -P)" ]; do
    if [ -d "$d/assets/tools/uv" ] || [ -d "$d/.claude" ]; then echo "$d"; return; fi
    d="$(dirname "$d")"
  done
  pwd -P
}
ROOT="${SKILLS_REPO_ROOT:-$(project_root)}"
TOOLS="$ROOT/assets/tools"
UV="$TOOLS/uv/uv"
PY="$TOOLS/venv/bin/python"
UV_VERSION="0.14.0"   # the same in setup.ps1
CHECK=0
FLOWS="" LAST=""
for a in "$@"; do
  [ "$a" = "--check" ] && CHECK=1
  [ "$LAST" = "--for" ] && FLOWS="$FLOWS $a"
  LAST="$a"
done
for f in ${FLOWS:-none}; do
  if ! grep -q "^    \"$f\": {" "$HERE/needs.json"; then
    echo "ERROR: say what to set up: --for $(sed -n 's/^    "\([a-z-]*\)": {"download.*/\1/p' "$HERE/needs.json" | tr '\n' ' ')" >&2
    exit 1
  fi
done
echo "Repo root: $ROOT"

if [ "$CHECK" = 1 ] && { [ ! -x "$UV" ] || [ ! -x "$PY" ]; }; then
  [ -x "$UV" ] && echo "[ok]      uv" || echo "[missing] uv"
  [ -x "$PY" ] && echo "[ok]      python venv" || echo "[missing] python venv, and the packages in it"
  for f in $FLOWS; do sed -n "s/^    \"$f\": {\"download\": \"\([^\"]*\)\".*/A full install for $f downloads \1./p" "$HERE/needs.json"; done
  exit 1
fi

if [ -x "$UV" ]; then
  echo "[ok]      uv ($("$UV" --version))"
else
  mkdir -p "$TOOLS/uv"
  [ -f "$TOOLS/uv/.gitignore" ] || echo '*' > "$TOOLS/uv/.gitignore"
  echo "[install] uv -> assets/tools/uv"
  TMP="$(mktemp)"
  curl -fsSL "https://astral.sh/uv/$UV_VERSION/install.sh" -o "$TMP" 2>/dev/null ||
    curl -fsSL "https://github.com/astral-sh/uv/releases/download/$UV_VERSION/uv-installer.sh" -o "$TMP"
  UV_UNMANAGED_INSTALL="$TOOLS/uv" sh "$TMP"   # unmanaged: does not touch PATH or shell profiles
  rm -f "$TMP"
fi

export UV_PYTHON_INSTALL_DIR="$TOOLS/python" UV_CACHE_DIR="$TOOLS/cache" UV_PYTHON_PREFERENCE=only-managed
export PYTHONDONTWRITEBYTECODE=1
if [ -x "$PY" ] && "$PY" -c 1 2>/dev/null; then
  echo "[ok]      python venv ($("$PY" --version))"
else
  echo "[install] Python 3.12 venv -> assets/tools/venv"
  "$UV" venv --clear --python 3.12 "$TOOLS/venv"
fi
exec "$PY" "$HERE/setup.py" --root "$ROOT" "$@"
