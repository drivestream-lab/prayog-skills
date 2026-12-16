"""The plan gate for one item, at the meta repo: refusals only (references/gate-script.md).

Usage: prayog gate plan REPO ID [--kind KIND] [--ref SHA]

REPO is the meta repo root (the programme's repos cloned beside it). The plan may be
signed while some impacted repos are still specifying (incremental): it covers what is
specified, and is re-run and re-signed as more specs land.

Refuses:
  missing-artifact    no plan
  plan-lint           the validator fails
  unanswered-blocking-question   a blocking plan-order question is open (plan questions log)
  uncovered-repo      an impacted repo is neither covered nor waiting
  review-not-pass     the plan review is missing or does not recommend pass
Exit 0 on PASS, 1 on FAIL. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog.rules.papers import plan as plan_lint
from prayog import manifest as pm
from prayog.rules.papers import solution as solution_lint


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    plan = repo / "docs" / "plan" / f"{item}.md"
    if not plan.is_file():
        return [f"missing-artifact: docs/plan/{item}.md"]
    refuse = [f"plan-lint: {e}" for e in plan_lint.lint(plan)]
    qlog = repo / "docs" / "plan" / f"{item}-questions.md"
    if qlog.is_file():
        for b in pm.question_blocks(qlog.read_text(encoding="utf-8")):
            if pm.is_blocking(b["fields"]) and not b["fields"].get("answer"):
                refuse.append(f"unanswered-blocking-question: {qlog.relative_to(repo)} {b['id']}")
    review = repo / "docs" / "plan" / f"{item}-review.md"
    rm = pm.manifest(review.read_text(encoding="utf-8"))[0] or {} if review.is_file() else {}
    if (rm.get("recommend") or {}).get("action") != "pass":
        refuse.append(f"review-not-pass: the plan review (docs/plan/{item}-review.md) "
                      f"{'recommends ' + repr((rm.get('recommend') or {}).get('action')) if rm else 'is missing'}")
    m = pm.manifest(plan.read_text(encoding="utf-8"))[0] or {}
    seen = {str(r).split("/")[-1] for r in [*(m.get("covers") or []), *(m.get("waiting") or [])]}
    impacted = solution_lint.impact_in(repo, item) or set()
    for r in sorted(impacted - seen):
        refuse.append(f"uncovered-repo: {r} is impacted but neither covered nor waiting in the plan")
    return refuse


def main(argv: list[str]) -> int:
    return pm.gate_main(argv, __name__, __doc__)
