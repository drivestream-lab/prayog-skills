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
check "scripts/prove_stamps.py is executable" test -x scripts/prove_stamps.py
check "skill stamps name the release that last changed the skill" "$PYTHON" scripts/prove_stamps.py
check "prd_lint passes a clean PRD" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/good.md
check "prd_lint fails dangling id, cross-candidate, bare Q, unconfirmed assumption" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad.md' "$PYTHON"
check "prd_lint fails visitor input shown without as-text" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-input-shown.md' "$PYTHON"
check "prd_lint fails assumption open after promote" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-open-at-gate.md' "$PYTHON"
check "prd_lint fails promote why restates the event" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-promote-why.md' "$PYTHON"
check "prd_lint fails override without answering readiness" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-override.md' "$PYTHON"
check "prd_lint fails missing C1–C7 challenge" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-challenge.md' "$PYTHON"
check "prd_lint fails replaces without supersedes" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-supersedes.md' "$PYTHON"
check "prd_lint fails assumptions without status" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-no-status.md' "$PYTHON"
check "prd_lint fails summary over 10 lines" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-summary-long.md' "$PYTHON"
check "prd_lint fails checkable kill assumption confirmed after the gate" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-kill-after-gate.md' "$PYTHON"
check "prd_lint fails before-promote assumption open whatever the evidence" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-assumed-open.md' "$PYTHON"
check "prd_lint fails success that counts system output" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-success-output.md' "$PYTHON"
check "prd_lint fails a decision whose only why is the brief" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-brief-why.md' "$PYTHON"
check "prd_lint fails adjacent line read as without owner" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad-reinterpreted.md' "$PYTHON"
check "prd_lint fails citing a PRD a live PRD supersedes" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd-cross/INIT-FX-002.md' "$PYTHON"
check "prd_lint warns (passes) when only a candidate supersedes" bash -c '"$0" scripts/prd_lint.py tests/fixtures/prd-cross-candidate/INIT-FX-002.md | grep -q "WARN"' "$PYTHON"
check "outline_lint passes a structured, answered outline" "$PYTHON" scripts/outline_lint.py tests/fixtures/outline/outline/INIT-FX-010.md
check "outline_lint fails shape chosen without the PM" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-shape.md' "$PYTHON"
check "outline_lint fails adjacent change not asked" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-adjacent.md' "$PYTHON"
check "outline_lint fails exposure not asked" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-exposure.md' "$PYTHON"
check "outline_lint fails invented threshold" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-threshold.md' "$PYTHON"
check "outline_lint fails invalid manifest json" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-invalid-json.md' "$PYTHON"
check "outline_lint fails no manifest" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-no-manifest.md' "$PYTHON"
check "outline_lint fails adjacent effect outside vocabulary" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-effect-vocab.md' "$PYTHON"
check "outline_lint fails empty answer" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-no-answer.md' "$PYTHON"
check "outline_lint fails asked check with no question" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-uncovered-asked.md' "$PYTHON"
check "outline_lint fails status questions-open" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-questions-open.md' "$PYTHON"
check "outline_lint fails citing a non-live initiative" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-borrowed.md' "$PYTHON"
check "outline_lint fails citing _compare or transcripts" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-borrowed-transcript.md' "$PYTHON"
check "outline_lint fails missing questions section" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-no-questions-section.md' "$PYTHON"
check "outline_lint fails parked without owner" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-parked.md' "$PYTHON"
check "outline_lint fails an option without pros and cons" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-thin-option.md' "$PYTHON"
check "outline_lint fails a recommendation without a why" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-bare-recommendation.md' "$PYTHON"
check "questions_lint passes a full questions log" "$PYTHON" scripts/questions_lint.py tests/fixtures/questions/good.md
check "questions_lint fails a question missing a field" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-short.md' "$PYTHON"
check "questions_lint fails an option without pros" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-no-pros.md' "$PYTHON"
check "questions_lint fails a recommendation without a why" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-bare-rec.md' "$PYTHON"
check "questions_lint fails a single option" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-one-option.md' "$PYTHON"
check "prd_lint passes gate-due assumption before the gate" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/gate-due-open.md
check "prd_lint --gate prd fails an open gate-due assumption" bash -c '! "$0" scripts/prd_lint.py --gate prd tests/fixtures/prd/gate-due-open.md' "$PYTHON"

# rc.2 — human guide (not Cursor-only)
check "docs/guide.md exists" test -f docs/guide.md
check "docs/guide.md names Claude Code" grep -q "Claude Code" docs/guide.md
check "docs/v2-to-v3.md exists" test -f docs/v2-to-v3.md
check "README is greenfield v3" grep -q "sdd-delivery/v3" README.md

# rc.2 — nine kinds, spike must not merge
check "workflow.yaml names kinds.enhancement" grep -q "enhancement:" workflow.yaml
check "skills/triage-item exists" test -f skills/triage-item/SKILL.md

# rc.3 slice 0 — lifecycle, no purge command
check "contract names lifecycle walk-time" grep -q "lifecycle: walk-time" delivery-contract.yaml
check "close.purge-command is false" grep -q "purge-command: false" delivery-contract.yaml
check "guide.md has no /purge" bash -c '! grep -q "/purge" docs/guide.md'

# rc.3 slices 2–3 — fold and meta PRD drop
check "scripts/prove_close.py is executable" test -x scripts/prove_close.py
check "close/fold leaves other ids" "$PYTHON" scripts/prove_close.py
check "sign-gate adversarial exists" test -f skills/sign-gate/evals/adversarial.yaml
check "eval-skill exists" test -f skills/eval-skill/SKILL.md
check "review-learnings exists" test -f skills/review-learnings/SKILL.md
check "no frozen skills/development" bash -c '! test -d skills/development'
check "no frozen skills/requirements" bash -c '! test -d skills/requirements'
check "no engg-reviews" bash -c '! test -d skills/engg-reviews'
check "prd-candidate path in contract" grep -q 'path: docs/prd/{id}/{n}.md' delivery-contract.yaml
check "write-prd names candidate folder" grep -q 'docs/prd/{id}/{n}.md' skills/write-prd/SKILL.md
check "ground-prd skill exists" test -f skills/ground-prd/SKILL.md
check "run-readiness stamps product-manager" grep -q '| role | product-manager |' skills/run-readiness/SKILL.md
check "ground-prd stamps principal-engineer" grep -q '| role | principal-engineer |' skills/ground-prd/SKILL.md
check "workflow ground-prd before write-spec" grep -n 'skill: ground-prd' workflow.yaml | head -1
check "meta-pm does not list ground-prd" bash -c '! grep -q -- "- ground-prd" profiles/meta-pm.yaml'
check "python-backend lists ground-prd" grep -q 'ground-prd' profiles/python-backend.yaml
check "write-spec refuses ungrounded-prd" grep -q 'ungrounded-prd' skills/write-spec/SKILL.md
check "contract grounding-report path" grep -q 'docs/grounding/{id}/report.md' delivery-contract.yaml
check "forge PRs do not require body_path" bash -c '! grep -q "body_path" workflow.yaml'
check "workflow has no mark_pr_ready" bash -c '! grep -q "mark_pr_ready" workflow.yaml'

printf '\npassed=%s failed=%s\n' "$pass" "$fail"
if [[ "$fail" -ne 0 ]]; then
  exit 1
fi
exit 0
