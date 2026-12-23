"""The solution gate for one item, at the solution-design repo: refusals only (references/gate-script.md).

Usage: prayog gate solution REPO ID [--kind KIND] [--ref SHA]

REPO is the solution-design repo root (the meta repo and the programme's repos cloned beside it). Prints REFUSE
lines, the drop: paths the shared gate CLI derives and PASS / FAIL.

Refuses:
  missing-artifact      impact, the promoted solution or review is missing (unpromoted: candidates only)
  impact-lint / solution-lint / review-lint   a validator fails the package
  review-not-pass       the last judgement is not of the promoted solution (stage promoted), or recommends
                        findings or a new impact
  unanswered-blocking-question   a blocking question is open in a log this gate drops (impact, solution)
  unasked-consumer      a repo the catalog declares as a consumer of a contract the solution changes
                        is neither in nor a maybe in the impact map (rule: changed-contract consumers)
  contract-conflict     another solution that still stands in docs/solution/ (not this item's, not superseded by
                        this item or another solution there) names the same interface (api) version (names both
                        items and their owners)
  assumption-open-at-gate   an entry of the PRD's, the impact map's or the solution's register is open, or was
                        handed to a lane up to this one and no register closes it (references/assumptions.md)
  open-spike            a spike is not closed while an entry it closes is neither closed nor handed on
  owner-decisions-unresolved   the decision packet (docs/solution/{id}-decisions.md) is not resolved, or an
                        owner decision answered for the owner has no owner's answer in it
  review-unresolved     the owner has not reviewed the promoted solution (gates.solution.review: its manifest
                        review), or a gap the sweep finds now is not in it
Exit 0 on PASS, 1 on FAIL. Stdlib (+ PyYAML for the catalog when present).
"""
from __future__ import annotations

from pathlib import Path

from prayog.rules.papers import impact as impact_lint
from prayog import manifest as pm
from prayog.rules.papers import solution as solution_lint
from prayog.rules.papers import solution_review as solution_review_lint


def catalog_consumers(meta: Path | None) -> dict[str, set[str]]:
    """{contract id (lower): {repo}} from the meta repo's .prayog/service-catalog-*.yaml consumesApis (Backstage
    names)."""
    files = sorted((meta / ".prayog").glob("service-catalog-*.yaml")) if meta is not None else []
    if not files:
        return {}
    from prayog import yamlread as miniyaml  # never {} for an unreadable catalog: that would skip unasked-consumer (fail open)
    cat = (miniyaml.load_file(files[0]) or {}).get("services") or {}
    out: dict[str, set[str]] = {}
    for name, s in cat.items():
        for api in (s or {}).get("consumesApis") or []:
            out.setdefault(str(api).lower(), set()).add(name)
    return out


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    impact = repo / "docs" / "impact" / f"{item}.md"
    sol = repo / "docs" / "solution" / f"{item}.md"
    review = repo / "docs" / "solution" / f"{item}-review.md"
    missing = [str(p.relative_to(repo)) for p in (impact, sol, review) if not p.is_file()]
    if missing:
        return [f"missing-artifact: {', '.join(missing)}"]
    refuse = [f"impact-lint: {e}" for e in impact_lint.lint(impact)]
    refuse += [f"solution-lint: {e}" for e in solution_lint.lint(sol)]
    refuse += [f"review-lint: {e}" for e in solution_review_lint.lint(review)]
    rm = pm.manifest(review.read_text(encoding="utf-8"))[0] or {}
    action = (rm.get("recommend") or {}).get("action")
    if rm.get("stage") != "promoted" or action != "pass":
        refuse.append(f"review-not-pass: the last judgement is at {rm.get('stage')!r} and recommends {action!r}; "
                      f"the gate reads the judgement of the promoted solution, passed")
    for log in pm.gate_question_logs("solution", item):
        refuse += pm.open_blocking(repo / log, repo)
    refuse += pm.owner_unresolved(item, repo, gate)
    refuse += pm.review_unresolved(sol, item, gate)
    im = pm.manifest(impact.read_text(encoding="utf-8"))[0] or {}
    considered = {str(r.get("repo")).split("/")[-1] for r in im.get("repos") or []
                  if isinstance(r, dict) and r.get("verdict") in ("in", "maybe")}
    sm = pm.manifest(sol.read_text(encoding="utf-8"))[0] or {}
    consumers = catalog_consumers(pm.programme_meta(repo))
    others = solution_lint.standing_solutions(repo, item, kind)
    for c in sm.get("contracts") or []:
        if not isinstance(c, dict):
            continue
        for r in sorted(consumers.get(str(c.get("api") or "").lower(), set()) - considered - {c.get("provider")}):
            refuse.append(f"unasked-consumer: the catalog declares {r} a consumer of {c.get('id')}, which this item "
                          f"changes — make it in, or a maybe question to its owner, in the impact map")
        for o, om in others.items():
            for oc in om.get("contracts") or []:
                if isinstance(oc, dict) and (str(oc.get("api")), str(oc.get("version"))) == \
                        (str(c.get("api")), str(c.get("version"))):
                    refuse.append(f"contract-conflict: {c.get('api')} v{c.get('version')} is named by {o} "
                                  f"{oc.get('id')} (owner {solution_lint.item_owner(repo, o)}) and by {item} "
                                  f"{c.get('id')} (owner {solution_lint.item_owner(repo, item)}) — the two owners "
                                  f"agree an order, or {item} takes the next version")
    papers = pm.item_registers(item, "solution", meta=pm.programme_meta(repo), design=repo)
    return refuse + pm.open_at_gate("solution", papers) + pm.open_spikes("solution", sm, papers)
