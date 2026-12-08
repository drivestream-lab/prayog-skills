#!/usr/bin/env python3
"""The spec gate for one service repo: refusals only (references/gate-script.md).

Usage: spec_gate.py REPO ID [--kind KIND] [--ref SHA]

REPO is the service repo root (the meta clone beside it). Prints REFUSE lines,
the drop: paths the shared gate CLI derives (contract artifacts with drop-at
spec) and PASS / FAIL.

Refuses:
  spec-lint / tests-lint / review-lint   a validator fails the package
  review-not-pass                        the review recommends findings or back-to-pm
  adr-not-accepted                       an adr-required decision's ADR is not accepted
  unanswered-blocking-question           a blocking grounding or spec question is open
  missing-artifact                       spec, work-manifest, test cases or review is missing
  stale-prd                              the PRD snapshot differs from a meta clone beside the repo
  prd-source-unchecked                   no meta clone beside the repo to check the PRD snapshot against
The PRD checks apply only when the prd gate is on the item's kind path
(pm.grounding_source, from kind_graphs); a kind without it grounds on the
triaged intake issue, which ground_lint checks in the walk.
Prints ACCEPTED RISK lines for findings the tech lead accepted at an exhausted
review loop: the design decider's signature is the second key.
Exit 0 on PASS, 1 on FAIL. Stdlib only.

--ref SHA reads the facts at that commit (the attestation's facts-head, before the
drop), for a re-run after the drop was committed.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import review_lint  # noqa: E402
import spec_lint  # noqa: E402
import tests_lint  # noqa: E402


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
    if pm.grounding_source(kind) not in (None, *pm.gates()):
        # no prd gate on the kind path: the spec grounds on the triaged intake issue (ground_lint checks the
        # snapshot; the attestation's upstream-heads names the issue), there is no PRD source to check
        return refuse + open_questions(item, repo, sdir)
    snap, clone = pm.approved_prd(repo, item), pm.meta_clone_prd(repo, item)
    if snap and clone and snap.read_text(encoding="utf-8") != clone.read_text(encoding="utf-8"):
        refuse.append("stale-prd: the approved PRD changed after grounding; re-run /ground-prd and the spec lane")
    elif snap and clone is None:
        g = repo / "docs" / "grounding" / item / "report.md"
        src = ((pm.manifest(g.read_text(encoding="utf-8"))[0] or {}).get("prd_source") or {}) if g.is_file() else {}
        name = str(src.get("repo") or "?").split("/")[-1]
        refuse.append(f"prd-source-unchecked: the meta clone {name} (grounding prd_source) is not beside this repo "
                      f"with docs/prd/{item}.md — clone it to ../{name} on its integration branch and re-run")
    return refuse + open_questions(item, repo, sdir)


def open_questions(item: str, repo: Path, sdir: Path) -> list[str]:
    out = []
    for q in (repo / "docs" / "grounding" / item / "questions.md", sdir / "questions.md"):
        if q.is_file():
            for b in pm.question_blocks(q.read_text(encoding="utf-8")):
                if b["fields"].get("blocks", "").lower() == "true" and not b["fields"].get("answer"):
                    out.append(f"unanswered-blocking-question: {q.relative_to(repo)} {b['id']}")
    return out


def accepted_risks(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Findings the tech lead accepted at an exhausted loop; the design decider signs knowing them."""
    review = repo / "docs" / "spec" / item / "review.md"
    esc = ((pm.manifest(review.read_text(encoding="utf-8"))[0] or {}).get("escalation") or {}) if review.is_file() else {}
    if esc.get("choice") != "accept":
        return []
    return [f"{a.get('row')}: {a.get('risk')} (tech lead: {esc.get('why')})" for a in esc.get("accepted") or []
            if isinstance(a, dict)]


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
