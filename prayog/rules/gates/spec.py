#!/usr/bin/env python3
"""The spec gate for one service repo: refusals only (references/gate-script.md).

Usage: prayog gate spec REPO ID [--kind KIND] [--ref SHA]

REPO is the service repo root (the meta, solution-design and provider clones beside it). Prints REFUSE lines,
the drop: paths the shared gate CLI derives (contract artifacts with drop-at
spec) and PASS / FAIL.

Refuses:
  spec-lint / tests-lint / review-lint   a validator fails the package
  review-not-pass                        the review recommends findings or back-to-pm
  adr-not-accepted                       an adr-required decision's ADR is not accepted
  unanswered-blocking-question           a blocking grounding or spec question is open
  unanswered-question                    a question of a log this gate drops has no answer (accepting its
                                         default records one): nothing open crosses the spec gate
  assumption-open-at-gate                an entry of any register of the item's signed papers (PRD, impact
                                         map, solution, contracts, this repo's work-manifest) is open, or was
                                         handed to a lane up to spec and no register closes it
  open-spike                             a spike of the solution is not closed while an entry it closes is open
  owner-decisions-unresolved             the spec's decision packet (docs/spec/{id}/decisions.md) is not resolved,
                                         or an owner decision answered for the owner has no owner's answer in it
  review-unresolved                      the owner has not reviewed the spec (gates.spec.review: its manifest
                                         review), or a gap the sweep finds now is not in it
  missing-artifact                       spec, work-manifest, test cases or review is missing
  ungrounded-solution                    no snapshot of the signed solution, or no signed solution on the
                                         solution-design repo's integration branch to check it against: every
                                         delivery kind grounds its spec on the signed solution
  stale-solution                         the snapshot differs from the solution on that integration branch
  stale-contract                         a contract the grounding read (provided or consumed) is not, on its
                                         provider's integration branch, the version it read (sha256)
Prints ACCEPTED RISK lines for findings the tech lead accepted at an exhausted
review loop: the design decider's signature is the second key.
Exit 0 on PASS, 1 on FAIL. Stdlib only.

--ref SHA reads the facts at that commit (the one before the drop), for a re-run
after the drop was committed.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import spec_review as review_lint
from prayog.rules.papers import spec as spec_lint
from prayog.rules.papers import tests as tests_lint


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    sdir = repo / "docs" / "spec" / item
    spec, wm, review = sdir / "spec.md", sdir / "manifest.yaml", sdir / "review.md"
    cases = sdir / "test-cases.md"
    missing = [str(p.relative_to(repo)) for p in (spec, wm, cases, review) if not p.is_file()]
    if missing:
        return [f"missing-artifact: {', '.join(missing)}"]
    refuse = [f"spec-lint: {e}" for e in spec_lint.lint(spec)]
    refuse += [f"tests-lint: {e}" for e in tests_lint.lint(cases)]
    refuse += [f"review-lint: {e}" for e in review_lint.lint(review)]
    action = ((pm.manifest(review.read_text(encoding="utf-8"))[0] or {}).get("recommend") or {}).get("action")
    if action != "pass":
        refuse.append(f"review-not-pass: the review recommends {action!r}")
    sm = pm.manifest(spec.read_text(encoding="utf-8"))[0] or {}
    for d in sm.get("decisions") or []:
        if isinstance(d, dict) and d.get("disposition") == "adr-required" and isinstance(d.get("adr"), str):
            adr = repo / d["adr"]
            status = pm.frontmatter(adr.read_text(encoding="utf-8")).get("status") if adr.is_file() else None
            if status != "accepted":
                refuse.append(f"adr-not-accepted: {d['adr']} is {status!r}; the tech lead's answer "
                              f"makes it accepted")
    refuse += grounded(repo, item)
    for log in pm.gate_question_logs("spec", item):
        refuse += pm.open_blocking(repo / log, repo) + pm.unanswered(repo / log, repo)
    refuse += pm.owner_unresolved(item, repo, gate) + pm.review_unresolved(spec, item, gate)
    return refuse + nothing_open("spec", item, repo, [repo])


def grounded(repo: Path, item: str) -> list[str]:
    """The spec grounds on the signed solution and contracts as they are now merged."""
    snap, signed = pm.grounded_solution(repo, item), pm.design_solution(repo, item)
    if snap is None:
        return [f"ungrounded-solution: no snapshot of the signed solution docs/grounding/{item}/solution.md — every "
                f"delivery kind grounds its spec on the signed solution; /ground-solution {item} snapshots it"]
    if signed is None:
        return [f"ungrounded-solution: no docs/solution/{item}.md on the solution-design repo's integration branch "
                f"to check the snapshot against — clone that repo beside this one and re-run"]
    if snap.read_text(encoding="utf-8") != signed:
        return ["stale-solution: the signed solution changed after grounding; re-run /ground-solution and the spec "
                "lane"]
    g = repo / "docs" / "grounding" / item / "report.md"
    gm = (pm.manifest(g.read_text(encoding="utf-8"))[0] or {}) if g.is_file() else {}
    sol = {str(c.get("id")): c for c in (pm.manifest(signed)[0] or {}).get("contracts") or [] if isinstance(c, dict)}
    out = []
    for e in gm.get("contracts") or []:
        c = sol.get(str((e or {}).get("id"))) if isinstance(e, dict) else None
        if c is None or e.get("role") not in ("provider", "consumer"):
            continue
        if pm.contract_digest(repo, str(c.get("provider")), item, e["id"], c.get("version")) != e.get("sha256"):
            out.append(f"stale-contract: {e['id']} v{c.get('version')} on {c.get('provider')}'s integration branch is "
                       f"not the version the grounding read; re-run /ground-solution and the spec lane")
    return out


def nothing_open(lane: str, item: str, here: Path, specs: list[Path], own: list[tuple[str, dict]] = ()) -> list[str]:
    """The spec and plan gates: no assumption open across the item's signed papers, no spike open."""
    from prayog.rules.gates import contract as contract_gate
    design = here if (here / "docs" / "solution").is_dir() else contract_gate.design_solution(here, item)[0]
    papers = pm.item_registers(item, lane, meta=pm.programme_meta(here), design=design,
                               contracts=pm.item_contracts(design, item), specs=specs) + list(own)
    sol = next((m for name, m in papers if name == "the solution"), {})
    return pm.open_at_gate(lane, papers) + pm.open_spikes(lane, sol, papers)


def accepted_risks(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Findings the tech lead accepted at an exhausted loop; the design decider signs knowing them."""
    review = repo / "docs" / "spec" / item / "review.md"
    esc = ((pm.manifest(review.read_text(encoding="utf-8"))[0] or {}).get("escalation") or {}) if review.is_file() else {}
    if esc.get("choice") != "accept":
        return []
    return [f"{a.get('row')}: {a.get('risk')} (tech lead: {esc.get('why')})" for a in esc.get("accepted") or []
            if isinstance(a, dict)]
