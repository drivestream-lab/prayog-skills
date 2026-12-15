#!/usr/bin/env bash
# Prove the repo: every structural guard (scripts/prove_*.py), then every test (tests/, which runs every
# validator on its fixtures from the command line too: tests/test_cli_cases.py). Exit 0 only when all pass.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

PYTHON=python3
if ! "$PYTHON" -c 'import yaml' >/dev/null 2>&1; then
  [[ -x .venv/bin/python ]] || { python3 -m venv .venv && .venv/bin/pip -q install pyyaml pytest; }
  PYTHON=.venv/bin/python
fi

fail=0
for guard in scripts/prove_*.py; do
  if out="$("$PYTHON" "$guard" 2>&1)"; then
    printf 'PASS  %s\n' "$guard"
  else
    printf 'FAIL  %s\n%s\n' "$guard" "$out"
    fail=1
  fi
done

if "$PYTHON" -m pytest --version >/dev/null 2>&1; then
  "$PYTHON" -m pytest -q tests || fail=1
else
  "$PYTHON" -m unittest discover -s tests -p "test_*.py" || fail=1
fi

exit "$fail"
