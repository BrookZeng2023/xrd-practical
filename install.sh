#!/bin/sh
# xrd-practical installer for macOS and Linux:
#   curl -LsSf https://raw.githubusercontent.com/BrookZeng2023/xrd-practical/main/install.sh | sh
# Installs uv (if missing), xrd-practical, then GSAS-II, QualX3, the COD database and a desktop icon.
# Extra arguments go to `xrdp setup` (e.g. --no-qualx).
set -eu
SRC="${XRDP_SOURCE:-xrd-practical @ https://github.com/BrookZeng2023/xrd-practical/archive/refs/heads/main.zip}"

if ! command -v uv >/dev/null 2>&1 && [ ! -x "$HOME/.local/bin/uv" ]; then
  echo "==> Installing uv (Python manager from astral.sh)"
  curl -LsSf https://astral.sh/uv/install.sh | sh
fi
UV="$(command -v uv 2>/dev/null || echo "$HOME/.local/bin/uv")"

echo "==> Installing xrd-practical"
"$UV" tool install --force --python 3.12 "$SRC"
"$UV" tool update-shell >/dev/null 2>&1 || true

"$("$UV" tool dir --bin)/xrdp" setup "$@"
echo
echo "Done. Double-click \"XRD 分析\" on your Desktop and choose the folder with your data."
