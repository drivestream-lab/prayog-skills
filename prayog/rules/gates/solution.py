"""The solution gate for one item, at the solution-design repo: refusals only (references/gate-script.md).

Usage: prayog gate solution REPO ID [--kind KIND] [--ref SHA]

REPO is the solution-design repo root (the meta repo and the programme's repos cloned beside it). Prints REFUSE
lines, the drop: paths the shared gate CLI derives and PASS / FAIL.

Refuses:
  missing-artifact      impact, solution or review is missing
  impact-lint / solution-lint / review-lint   a validator fails the package
  review-not-pass       the review recommends findings or a new impact
  unanswered-blocking-question   a blocking question is open in a log this gate drops (impact, solution)
  unasked-consumer      a repo the catalog declares as a consumer of a contract the solution changes
                        is neither in nor a maybe in the impact map (rule: changed-contract consumers)
  ledger-conflict       another item claims the same interface (api) version in the ledger (names both owners)
  superseded-claim      the ledger still holds a claim of an item this revision supersedes: release it here
  open-spike            a blocking spike is still open
  owner-decisions-unresolved   the decision packet (docs/solution/{id}-decisions.md) is not resolved, or an
                        owner decision answered for the owner has no owner's answer in it
Exit 0 on PASS, 1 on FAIL. Stdlib (+ PyYAML for the catalog and ledger when present).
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
    action = ((pm.manifest(review.read_text(encoding="utf-8"))[0] or {}).get("recommend") or {}).get("action")
    if action != "pass":
        refuse.append(f"review-not-pass: the review recommends {action!r}")
    for log in pm.gate_question_logs("solution", item):
        refuse += pm.open_blocking(repo / log, repo)
    refuse += pm.owner_unresolved(item, repo, gate)
    im = pm.manifest(impact.read_text(encoding="utf-8"))[0] or {}
    considered = {str(r.get("repo")).split("/")[-1] for r in im.get("repos") or []
                  if isinstance(r, dict) and r.get("verdict") in ("in", "maybe")}
    sm = pm.manifest(sol.read_text(encoding="utf-8"))[0] or {}
    consumers = catalog_consumers(pm.programme_meta(repo))
    superseded = set(pm.superseded_ids(item, kind, pm.id_policy(repo)))
    for old in solution_lint.ledger_claims(repo):
        if str(old.get("item")) in superseded:
            refuse.append(f"superseded-claim: {old.get('item')} still claims {old.get('api')} v{old.get('version')} "
                          f"({old.get('contract')}) in docs/contracts/ledger.yaml; {item} supersedes it — remove "
                          f"the claim in this pull request")
    for c in sm.get("contracts") or []:
        if not isinstance(c, dict):
            continue
        for r in sorted(consumers.get(str(c.get("api") or "").lower(), set()) - considered - {c.get("provider")}):
            refuse.append(f"unasked-consumer: the catalog declares {r} a consumer of {c.get('id')}, which this item "
                          f"changes — make it in, or a maybe question to its owner, in the impact map")
        for other in solution_lint.ledger_claims(repo):
            if (str(other.get("api")), str(other.get("version"))) == (str(c.get("api")), str(c.get("version"))) \
                    and str(other.get("item")) not in {item, *superseded}:
                refuse.append(f"ledger-conflict: {c.get('api')} v{c.get('version')} ({c.get('id')}) is claimed by "
                              f"{other.get('item')} {other.get('contract')} (owner "
                              f"{solution_lint.item_owner(repo, str(other.get('item')))}) and by {item} (owner "
                              f"{solution_lint.item_owner(repo, item)}) — the two owners agree an order, or "
                              f"{item} takes the next version")
    for s in sm.get("spikes") or []:
        if isinstance(s, dict) and s.get("blocking") and s.get("status") != "closed":
            refuse.append(f"open-spike: {s.get('id')} ({s.get('question')}) blocks the solution until it closes")
    return refuse
