"""The plan gate for one item, at the solution-design repo: refusals only (references/gate-script.md).

Usage: prayog gate plan REPO ID [--kind KIND] [--ref SHA]

REPO is the solution-design repo root (the meta repo and the programme's repos cloned beside it). The plan may be
signed while some impacted repos are still specifying (incremental): it covers what is
specified, and is re-run and re-signed as more specs land.

Refuses:
  missing-artifact    no plan
  plan-lint           the validator fails
  unanswered-blocking-question   a blocking plan-order question is open (plan questions log)
  uncovered-repo      an impacted repo is neither covered nor waiting
  review-not-pass     the plan review is missing or does not recommend pass
  catalog-drift       a repo's catalogue entry changed since the impact map recorded it (amend the map)
  unpublished-contract  a contract the plan builds on (its provider covered) is not published: its file
                      (contracts/{id}-{CTR}/v{n}/contract.md) is not on the provider's integration branch, in its
                      clone beside REPO (the contract gate merges it there)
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
    refuse = [f"plan-lint: {e}" for e in plan_lint.lint(plan)] + pm.catalog_drift(pm.programme_meta(repo), repo, item)
    for log in pm.gate_question_logs("plan", item):
        refuse += pm.open_blocking(repo / log, repo)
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
    covered = {str(r).split("/")[-1] for r in m.get("covers") or []}
    sol = repo / "docs" / "solution" / f"{item}.md"
    sm = pm.manifest(sol.read_text(encoding="utf-8"))[0] or {} if sol.is_file() else {}
    for c in sm.get("contracts") or []:
        provider = str(c.get("provider")).split("/")[-1] if isinstance(c, dict) else ""
        if provider not in covered:
            continue
        rel = f"contracts/{item}-{c.get('id')}/v{c.get('version')}/contract.md"
        if rel not in pm.integration_files(repo.parent / provider, rel):
            refuse.append(f"unpublished-contract: {c.get('id')} v{c.get('version')} is not published — {rel} is "
                          f"not on {provider}'s integration branch (its clone beside {repo.name}); its contract "
                          f"gate merges it there first")
    return refuse
