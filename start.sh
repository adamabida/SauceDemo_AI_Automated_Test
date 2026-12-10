#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [ "${EUID:-$(id -u)}" -eq 0 ]; then
    echo "Run this launcher without sudo."
    exit 1
fi
PYTHON_BIN="${PYTHON_BIN:-python3}"
# Keep Linux virtual-environment symlinks off the shared NTFS/exFAT drive.
VENV_DIR="${SAUCE_AI_VENV:-${XDG_CACHE_HOME:-$HOME/.cache}/sauce-ai/venv}"
if [ ! -x "$VENV_DIR/bin/python" ]; then
    "$PYTHON_BIN" -m venv "$VENV_DIR"
fi
"$VENV_DIR/bin/python" -m pip install -r requirements.txt
"$VENV_DIR/bin/python" -m sauce_ai serve
