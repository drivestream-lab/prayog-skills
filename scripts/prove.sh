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
check "prd_lint passes a manifest-backed candidate" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/INIT-FX-010/1.md
check "prd_lint passes a manifest-backed live PRD" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/INIT-FX-010.md
check "prd_lint passes a prd-gate assumption before the gate" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/gate/INIT-FX-010.md
check "prd_lint --gate prd fails an open prd-gate assumption" bash -c '! "$0" scripts/prd_lint.py --gate prd tests/fixtures/prd/gate/INIT-FX-010.md' "$PYTHON"
check "prd_lint fails touching a PRD a live PRD supersedes" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/cross-live/INIT-FX-002.md' "$PYTHON"
check "prd_lint warns when only a candidate supersedes" bash -c '"$0" scripts/prd_lint.py tests/fixtures/prd/cross-candidate/INIT-FX-002.md | grep -q WARN' "$PYTHON"
check "prd_gate refuses bad-blocking-open" bash -c '! "$0" scripts/prd_gate.py tests/fixtures/gate/bad-blocking-open/docs INIT-FX-010' "$PYTHON"
check "prd_gate refuses bad-cites-superseded" bash -c '! "$0" scripts/prd_gate.py tests/fixtures/gate/bad-cites-superseded/docs INIT-FX-010' "$PYTHON"
check "prd_gate refuses bad-not-promote" bash -c '! "$0" scripts/prd_gate.py tests/fixtures/gate/bad-not-promote/docs INIT-FX-010' "$PYTHON"
check "prd_gate refuses bad-open-assumption" bash -c '! "$0" scripts/prd_gate.py tests/fixtures/gate/bad-open-assumption/docs INIT-FX-010' "$PYTHON"
check "prd_gate refuses bad-unpromoted" bash -c '! "$0" scripts/prd_gate.py tests/fixtures/gate/bad-unpromoted/docs INIT-FX-010' "$PYTHON"
check "prd_gate refuses bad-unred-teamed" bash -c '! "$0" scripts/prd_gate.py tests/fixtures/gate/bad-unred-teamed/docs INIT-FX-010' "$PYTHON"
check "prd_gate passes good" "$PYTHON" scripts/prd_gate.py tests/fixtures/gate/good/docs INIT-FX-010
check "prd_gate passes good-skip" "$PYTHON" scripts/prd_gate.py tests/fixtures/gate/good-skip/docs INIT-FX-010
check "prd_gate passes good-supersede" "$PYTHON" scripts/prd_gate.py tests/fixtures/gate/good-supersede/docs INIT-FX-010
check "prd_gate drops the superseded PRD" bash -c '"$0" scripts/prd_gate.py tests/fixtures/gate/good-supersede/docs INIT-FX-010 | grep -q "drop: .*INIT-FX-000.md"' "$PYTHON"
check "readiness_lint --post-promote passes a promoted walk" "$PYTHON" scripts/readiness_lint.py --post-promote tests/fixtures/walk/post-promote/docs/readiness/INIT-FX-030/report.md
check "readiness_lint without --post-promote needs the candidates" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/walk/post-promote/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "walk_check passes a promoted walk" "$PYTHON" scripts/walk_check.py tests/fixtures/walk/post-promote/docs INIT-FX-030
check "walk_check passes a walk before promote" "$PYTHON" scripts/walk_check.py tests/fixtures/readiness/good-promote/docs INIT-FX-030
check "walk_check fails a promote the PM was not asked" bash -c '! "$0" scripts/walk_check.py tests/fixtures/walk/bad-post-promote-unasked/docs INIT-FX-030' "$PYTHON"
check "walk_check fails when there is no walk" bash -c '! "$0" scripts/walk_check.py tests/fixtures/walk/post-promote/docs INIT-FX-999' "$PYTHON"
check "ground_lint fails bad-borrowed-answer" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-borrowed-answer/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-misrouted" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-misrouted/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-missing-path" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-missing-path/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-out-without-why" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-out-without-why/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-phantom-symbol" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-phantom-symbol/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-prd-escape" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-prd-escape/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-prd-in-service" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-prd-in-service/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-unasked-product" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-unasked-product/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-uncovered-id" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-uncovered-id/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-unsearched" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-unsearched/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint fails bad-wrong-verdict" bash -c '! "$0" scripts/ground_lint.py tests/fixtures/grounding/bad-wrong-verdict/fx-api/docs/grounding/INIT-FX-030/report.md' "$PYTHON"
check "ground_lint passes good-carried" "$PYTHON" scripts/ground_lint.py tests/fixtures/grounding/good-carried/fx-api/docs/grounding/INIT-FX-030/report.md
check "ground_lint passes good-in" "$PYTHON" scripts/ground_lint.py tests/fixtures/grounding/good-in/fx-api/docs/grounding/INIT-FX-030/report.md
check "ground_lint passes good-needs-input" "$PYTHON" scripts/ground_lint.py tests/fixtures/grounding/good-needs-input/fx-api/docs/grounding/INIT-FX-030/report.md
check "ground_lint passes good-out" "$PYTHON" scripts/ground_lint.py tests/fixtures/grounding/good-out/fx-api/docs/grounding/INIT-FX-030/report.md
check "ground_lint passes good-prd-findings" "$PYTHON" scripts/ground_lint.py tests/fixtures/grounding/good-prd-findings/fx-api/docs/grounding/INIT-FX-030/report.md
check "spec_lint fails bad-adr-not-asked" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-adr-not-asked/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-adr-one-option" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-adr-one-option/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-dependency-cycle" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-dependency-cycle/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-file-action" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-file-action/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-misrouted" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-misrouted/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-missing-interface" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-missing-interface/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-no-proof" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-no-proof/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-thin-context" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-thin-context/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-ungrounded" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-ungrounded/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-unresolved-item" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-unresolved-item/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-untraced-req" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-untraced-req/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint fails bad-yaml-manifest" bash -c '! "$0" scripts/spec_lint.py tests/fixtures/spec/bad-yaml-manifest/fx-api/docs/spec/INIT-FX-030/spec.md' "$PYTHON"
check "spec_lint passes good" "$PYTHON" scripts/spec_lint.py tests/fixtures/spec/good/fx-api/docs/spec/INIT-FX-030/spec.md
check "adr_lint passes a MADR 4.0 ADR" "$PYTHON" scripts/adr_lint.py tests/fixtures/spec/good/fx-api/docs/specification/adr/adr-0001-typed-error-body.md
check "adr_lint fails a one-option ADR" bash -c '! "$0" scripts/adr_lint.py tests/fixtures/spec/bad-adr-one-option/fx-api/docs/specification/adr/adr-0001-typed-error-body.md' "$PYTHON"
check "tests_lint fails bad-cover" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-cover/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint fails bad-not-red" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-not-red/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint fails bad-outside-dir" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-outside-dir/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint fails bad-phantom-test" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-phantom-test/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint fails bad-red-gap" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-red-gap/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint fails bad-uncovered" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-uncovered/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint fails bad-unspecified" bash -c '! "$0" scripts/tests_lint.py tests/fixtures/tests/bad-unspecified/fx-api/tests/acceptance/INIT-FX-030/coverage.md' "$PYTHON"
check "tests_lint passes good" "$PYTHON" scripts/tests_lint.py tests/fixtures/tests/good/fx-api/tests/acceptance/INIT-FX-030/coverage.md
check "review_lint fails bad-lint-overruled" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-lint-overruled/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint fails bad-missing-row" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-missing-row/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint fails bad-paraphrased-quote" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-paraphrased-quote/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint fails bad-pass-over-critical" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-pass-over-critical/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint fails bad-s10-not-critical" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-s10-not-critical/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint fails bad-severity" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-severity/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint fails bad-unanchored" bash -c '! "$0" scripts/review_lint.py tests/fixtures/review/bad-unanchored/fx-api/docs/spec/INIT-FX-030/review.md' "$PYTHON"
check "review_lint passes good" "$PYTHON" scripts/review_lint.py tests/fixtures/review/good/fx-api/docs/spec/INIT-FX-030/review.md
check "review_lint passes good-back-to-pm" "$PYTHON" scripts/review_lint.py tests/fixtures/review/good-back-to-pm/fx-api/docs/spec/INIT-FX-030/review.md
check "review_lint passes good-findings" "$PYTHON" scripts/review_lint.py tests/fixtures/review/good-findings/fx-api/docs/spec/INIT-FX-030/review.md
check "spec_gate refuses bad-adr-proposed" bash -c '! "$0" scripts/spec_gate.py tests/fixtures/spec-gate/bad-adr-proposed/fx-api INIT-FX-030' "$PYTHON"
check "spec_gate refuses bad-no-review" bash -c '! "$0" scripts/spec_gate.py tests/fixtures/spec-gate/bad-no-review/fx-api INIT-FX-030' "$PYTHON"
check "spec_gate refuses bad-review-findings" bash -c '! "$0" scripts/spec_gate.py tests/fixtures/spec-gate/bad-review-findings/fx-api INIT-FX-030' "$PYTHON"
check "spec_gate passes good" "$PYTHON" scripts/spec_gate.py tests/fixtures/spec-gate/good/fx-api INIT-FX-030
check "walk_check passes a spec-lane walk" "$PYTHON" scripts/walk_check.py --lane spec tests/fixtures/spec-gate/good/fx-api INIT-FX-030
check "walk_check fails a spec-lane walk the review sent back" bash -c '! "$0" scripts/walk_check.py --lane spec tests/fixtures/spec-gate/bad-review-findings/fx-api INIT-FX-030' "$PYTHON"
check "eval harness unit tests" "$PYTHON" -m unittest -q tests.test_eval_harness
check "eval planted defects stay lint-clean" "$PYTHON" -c "import sys,json,tempfile;sys.path[:0]=['scripts/eval','scripts'];import planted;from pathlib import Path;[planted.build(json.loads(p.read_text()),Path('.'),Path(tempfile.mkdtemp())) for p in sorted(Path('evals/planted').rglob('*.json')) if 'base' not in p.parts]"
check "skill prompts are product-free" "$PYTHON" scripts/prove_product_free.py
check "product-free guard fails a hardcoded walk example" bash -c '! "$0" scripts/prove_product_free.py tests/fixtures/walk-flavour' "$PYTHON"
check "product-free guard fails a prompt with product terms" bash -c '! "$0" scripts/prove_product_free.py tests/fixtures/product-free' "$PYTHON"
check "outline_lint passes INIT-FX-010" "$PYTHON" scripts/outline_lint.py tests/fixtures/outline/outline/INIT-FX-010.md
check "outline_lint passes INIT-FX-011" "$PYTHON" scripts/outline_lint.py tests/fixtures/outline/outline/INIT-FX-011.md
check "outline_lint fails bad-all-or-nothing" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-all-or-nothing.md' "$PYTHON"
check "outline_lint fails bad-bare-recommendation" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-bare-recommendation.md' "$PYTHON"
check "outline_lint fails bad-borrowed-transcript" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-borrowed-transcript.md' "$PYTHON"
check "outline_lint fails bad-borrowed" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-borrowed.md' "$PYTHON"
check "outline_lint fails bad-bundle-undecided" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-bundle-undecided.md' "$PYTHON"
check "outline_lint fails bad-bundle-unsplit" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-bundle-unsplit.md' "$PYTHON"
check "outline_lint fails bad-decided-adjacent" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-adjacent.md' "$PYTHON"
check "outline_lint fails bad-decided-data-flow" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-data-flow.md' "$PYTHON"
check "outline_lint fails bad-decided-exposure" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-exposure.md' "$PYTHON"
check "outline_lint fails bad-decided-shape" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-shape.md' "$PYTHON"
check "outline_lint fails bad-decided-threshold" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-decided-threshold.md' "$PYTHON"
check "outline_lint fails bad-effect-vocab" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-effect-vocab.md' "$PYTHON"
check "outline_lint fails bad-handoff" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-handoff.md' "$PYTHON"
check "outline_lint fails bad-invalid-json" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-invalid-json.md' "$PYTHON"
check "outline_lint fails bad-no-answer" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-no-answer.md' "$PYTHON"
check "outline_lint fails bad-no-manifest" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-no-manifest.md' "$PYTHON"
check "outline_lint fails bad-no-questions-section" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-no-questions-section.md' "$PYTHON"
check "outline_lint fails bad-parked" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-parked.md' "$PYTHON"
check "outline_lint fails bad-questions-open" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-questions-open.md' "$PYTHON"
check "outline_lint fails bad-stamp-lane" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-stamp-lane.md' "$PYTHON"
check "outline_lint fails bad-thin-option" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-thin-option.md' "$PYTHON"
check "outline_lint fails bad-uncovered-asked" bash -c '! "$0" scripts/outline_lint.py tests/fixtures/outline/outline/bad-uncovered-asked.md' "$PYTHON"
check "prd_lint passes a data flow sent as a message" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/message/INIT-FX-010/1.md
check "prd_lint passes a decision replaced_by a later owner decision" "$PYTHON" scripts/prd_lint.py tests/fixtures/prd/replaced/INIT-FX-010/1.md
check "prd_lint fails adjacent-undecided" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/adjacent-undecided/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails bad-destination" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/bad-destination/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails bad-replacement" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/bad-replacement/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails borrowed" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/borrowed/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails challenge" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/challenge/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails conflicting-decisions" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/conflicting-decisions/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails dangling" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/dangling/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails data-flow-undecided" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/data-flow-undecided/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails data-vocab" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/data-vocab/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails decision-kind" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/decision-kind/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails decision-no-q" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/decision-no-q/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails drift" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/drift/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails exposure-undecided" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/exposure-undecided/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails handoff" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/handoff/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails input-undecided" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/input-undecided/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails input-vocab" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/input-vocab/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails kill-after-gate" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/kill-after-gate/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails negative-gap" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/negative-gap/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails no-confirm" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/no-confirm/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails no-manifest" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/no-manifest/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails open-at-promote" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/open-at-promote/INIT-FX-010.md' "$PYTHON"
check "prd_lint fails outline-lost" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/outline-lost/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails promote-why" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/promote-why/INIT-FX-010.md' "$PYTHON"
check "prd_lint fails stamp-lane" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/stamp-lane/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails success-output" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/success-output/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails summary" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/summary/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails supersedes" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/supersedes/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails unasked-owner-decision" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/unasked-owner-decision/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails uncovered-cap" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/uncovered-cap/INIT-FX-010/1.md' "$PYTHON"
check "prd_lint fails unqualified" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/prd/bad/unqualified/INIT-FX-010/1.md' "$PYTHON"
check "readiness_lint fails bad-borrowed" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-borrowed/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-handoff" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-handoff/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-handover-mismatch" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-handover-mismatch/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-honesty-overruled" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-honesty-overruled/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-lint-overruled" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-lint-overruled/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-missing-row" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-missing-row/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-override-unanswered" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-override-unanswered/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-promote-not-yes" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-promote-not-yes/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-promote-unasked" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-promote-unasked/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-question-log" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-question-log/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-reasons" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-reasons/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-red-team-lost" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-red-team-lost/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-scoped-unfolded" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-scoped-unfolded/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-severity" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-severity/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-stamp-lane" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-stamp-lane/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-strawman" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-strawman/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-thin-check" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-thin-check/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-thin-h1" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-thin-h1/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unanchored-reason" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unanchored-reason/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unasked-owner-decision" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unasked-owner-decision/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unfolded" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unfolded/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unjudged-adjacent" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unjudged-adjacent/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unjudged-data" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unjudged-data/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unjudged-exposure" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unjudged-exposure/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unjudged-input" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unjudged-input/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unquoted" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unquoted/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unred-teamed" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unred-teamed/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-unscored" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-unscored/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-weak-rival" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-weak-rival/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint fails bad-wrong-step" bash -c '! "$0" scripts/readiness_lint.py tests/fixtures/readiness/bad-wrong-step/docs/readiness/INIT-FX-030/report.md' "$PYTHON"
check "readiness_lint passes good-answer-questions" "$PYTHON" scripts/readiness_lint.py tests/fixtures/readiness/good-answer-questions/docs/readiness/INIT-FX-030/report.md
check "readiness_lint passes good-data-flow" "$PYTHON" scripts/readiness_lint.py tests/fixtures/readiness/good-data-flow/docs/readiness/INIT-FX-030/report.md
check "readiness_lint passes good-pending-owner-decision" "$PYTHON" scripts/readiness_lint.py tests/fixtures/readiness/good-pending-owner-decision/docs/readiness/INIT-FX-030/report.md
check "readiness_lint passes good-promote" "$PYTHON" scripts/readiness_lint.py tests/fixtures/readiness/good-promote/docs/readiness/INIT-FX-030/report.md
check "readiness_lint passes good-rival" "$PYTHON" scripts/readiness_lint.py tests/fixtures/readiness/good-rival/docs/readiness/INIT-FX-030/report.md
check "readiness_lint passes good-scoped-answer" "$PYTHON" scripts/readiness_lint.py tests/fixtures/readiness/good-scoped-answer/docs/readiness/INIT-FX-030/report.md
check "prd_lint promote fails bad-mismatch" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/promote/bad-mismatch/docs/prd/INIT-FX-010.md' "$PYTHON"
check "prd_lint promote fails bad-not-promote" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/promote/bad-not-promote/docs/prd/INIT-FX-010.md' "$PYTHON"
check "prd_lint promote fails bad-unasked" bash -c '! "$0" scripts/prd_lint.py tests/fixtures/promote/bad-unasked/docs/prd/INIT-FX-010.md' "$PYTHON"
check "prd_lint promote passes good-follow" "$PYTHON" scripts/prd_lint.py tests/fixtures/promote/good-follow/docs/prd/INIT-FX-010.md
check "prd_lint promote passes good-override" "$PYTHON" scripts/prd_lint.py tests/fixtures/promote/good-override/docs/prd/INIT-FX-010.md
check "questions_lint passes a full questions log" "$PYTHON" scripts/questions_lint.py tests/fixtures/questions/good.md
check "questions_lint fails bad-applies-value" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-applies-value.md' "$PYTHON"
check "questions_lint fails bad-bare-rec" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-bare-rec.md' "$PYTHON"
check "questions_lint fails bad-no-applies" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-no-applies.md' "$PYTHON"
check "questions_lint fails a running-count total" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-numbering.md' "$PYTHON"
check "questions_lint fails bad-no-pros" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-no-pros.md' "$PYTHON"
check "questions_lint fails bad-one-option" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-one-option.md' "$PYTHON"
check "questions_lint fails bad-short" bash -c '! "$0" scripts/questions_lint.py tests/fixtures/questions/bad-short.md' "$PYTHON"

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
