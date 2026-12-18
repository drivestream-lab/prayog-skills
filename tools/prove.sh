#!/usr/bin/env bash
# Prove the repo: every structural guard (tools/prove_*.py), then every test (tests/, which runs every
# validator on its fixtures from the command line too: tests/test_cli_cases.py). Exit 0 only when all pass.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PYTHON=python3
if ! "$PYTHON" -c 'import yaml, pytest' >/dev/null 2>&1; then
  [[ -x .venv/bin/python ]] || { python3 -m venv .venv && .venv/bin/pip -q install pyyaml pytest; }
  PYTHON=.venv/bin/python
fi

fail=0
for guard in tools/prove_*.py; do
  if out="$("$PYTHON" "$guard" 2>&1)"; then
    printf 'PASS  %s\n' "$guard"
  else
    printf 'FAIL  %s\n%s\n' "$guard" "$out"
    fail=1
  fi
done

# pytest, never unittest: tests/conftest.py keeps every team read offline (a pytest hook)
"$PYTHON" -m pytest -q tests || fail=1

exit "$fail"
