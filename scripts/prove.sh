#!/usr/bin/env bash
# Wave oracle for contract-v3. Checks only gain; undoing a slice must fail.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

python_bin() {
  if python3 -c 'import yaml' >/dev/null 2>&1; then
    command -v python3
    return
  fi
  if [[ -x "$ROOT/.venv/bin/python" ]] && "$ROOT/.venv/bin/python" -c 'import yaml' >/dev/null 2>&1; then
    echo "$ROOT/.venv/bin/python"
    return
  fi
  python3 -m venv "$ROOT/.venv"
  "$ROOT/.venv/bin/pip" -q install pyyaml
  echo "$ROOT/.venv/bin/python"
}

PYTHON="$(python_bin)"

pass=0
fail=0

check() {
  local name="$1"
  shift
  local out rc
  set +e
  out="$("$@" 2>&1)"
  rc=$?
  set -e
  if [[ "$rc" -eq 0 ]]; then
    printf 'PASS  %s\n' "$name"
    pass=$((pass + 1))
  else
    printf 'FAIL  %s\n' "$name"
    if [[ -n "$out" ]]; then
      printf '%s\n' "$out"
    fi
    fail=$((fail + 1))
  fi
}

# Slice 0 — bootstrap
check "PLAN.md exists" test -f PLAN.md
check "PLAN.md names contract-v3" grep -q "contract-v3" PLAN.md
check "PLAN.md lists slice 0" grep -q "scripts/prove.sh" PLAN.md
check "reports/ exists" test -d reports
check "scripts/prove.sh is executable" test -x scripts/prove.sh

# Slice 1 — v3 contract and initiative workflow
check "scripts/prove_contract.py is executable" test -x scripts/prove_contract.py
check "v3 contract and initiative workflow" "$PYTHON" scripts/prove_contract.py

# Slice 2 — golden evals for walking-skeleton skills
check "scripts/prove_evals.py is executable" test -x scripts/prove_evals.py
check "walking-skeleton golden evals" "$PYTHON" scripts/prove_evals.py

# Slice 3 — walking-skeleton v3 skill packages
check "scripts/prove_skills.py is executable" test -x scripts/prove_skills.py
check "walking-skeleton v3 skill packages" "$PYTHON" scripts/prove_skills.py

# rc.2 — human guide (not Cursor-only)
check "docs/guide.md exists" test -f docs/guide.md
check "docs/guide.md names Claude Code" grep -q "Claude Code" docs/guide.md

# rc.2 — nine kinds, spike must not merge
check "workflow.yaml names kinds.enhancement" grep -q "enhancement:" workflow.yaml
check "skills/triage-item exists" test -f skills/triage-item/SKILL.md

printf '\npassed=%s failed=%s\n' "$pass" "$fail"
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi
exit 0
