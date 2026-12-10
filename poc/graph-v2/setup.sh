#!/bin/sh
# Build (or rebuild) the PoC sandbox.  usage: setup.sh [ROOT] [--with-ux-skills]
set -e
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="${1:-$HOME/workspace/drivestream-lab/poc-graph-v2}"
case "$ROOT" in --*) ROOT="$HOME/workspace/drivestream-lab/poc-graph-v2";; esac
EXTRA=""; for a in "$@"; do [ "$a" = "--with-ux-skills" ] && EXTRA="--with-ux-skills"; done
if [ -e "$ROOT" ]; then
  [ -f "$ROOT/.poc-root" ] || { echo "REFUSED  $ROOT exists and is not a PoC sandbox"; exit 1; }
  VENV_KEEP="$ROOT/.venv"; TMPV="$(mktemp -d)"; mv "$VENV_KEEP" "$TMPV/" 2>/dev/null || true
  rm -rf "$ROOT"; mkdir -p "$ROOT"; mv "$TMPV/.venv" "$ROOT/" 2>/dev/null || true; rmdir "$TMPV" 2>/dev/null || true
else
  mkdir -p "$ROOT"
fi
touch "$ROOT/.poc-root"
if [ ! -x "$ROOT/.venv/bin/python" ]; then
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/pip" install -q pyyaml
fi
"$ROOT/.venv/bin/python" "$HERE/setup.py" "$ROOT" $EXTRA
