#!/usr/bin/env python3
"""The spec gate for one service repo: refusals and drop paths.

Usage: spec_gate.py REPO INIT-ID

REPO is the service repo root (the meta clone beside it). Prints REFUSE lines,
drop: paths (contract artifacts with drop-at spec) and PASS / FAIL.

Refuses:
  spec-lint / tests-lint / review-lint   a validator fails the package
  review-not-pass                        the review recommends findings or back-to-pm
  adr-not-accepted                       an adr-required decision's ADR is not accepted
  unanswered-blocking-question           a blocking grounding or spec question is open
  missing-artifact                       spec, work-manifest, test cases or review is missing
  stale-prd                              the PRD snapshot differs from a meta clone beside the repo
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


def gate(repo: Path, iid: str) -> tuple[list[str], list[str]]:
    sdir = repo / "docs" / "spec" / iid
    spec, wm, review = sdir / "spec.md", sdir / "manifest.yaml", sdir / "review.md"
    cases = sdir / "test-cases.md"
    missing = [str(p.relative_to(repo)) for p in (spec, wm, cases, review) if not p.is_file()]
    if missing:
        return [f"missing-artifact: {', '.join(missing)}"], []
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
    snap, clone = pm.approved_prd(repo, iid), pm.meta_clone_prd(repo, iid)
    if snap and clone and snap.read_text(encoding="utf-8") != clone.read_text(encoding="utf-8"):
        refuse.append("stale-prd: the approved PRD changed after grounding; re-run /ground-prd and the spec lane")
    elif snap and clone is None:
        g = repo / "docs" / "grounding" / iid / "report.md"
        src = ((pm.manifest(g.read_text(encoding="utf-8"))[0] or {}).get("prd_source") or {}) if g.is_file() else {}
        name = str(src.get("repo") or "?").split("/")[-1]
        refuse.append(f"prd-source-unchecked: the meta clone {name} (grounding prd_source) is not beside this repo "
                      f"with docs/prd/{iid}.md — clone it to ../{name} on its integration branch and re-run")
    for q in (repo / "docs" / "grounding" / iid / "questions.md", sdir / "questions.md"):
        if q.is_file():
            for b in pm.question_blocks(q.read_text(encoding="utf-8")):
                if b["fields"].get("blocks", "").lower() == "true" and not b["fields"].get("answer"):
                    refuse.append(f"unanswered-blocking-question: {q.relative_to(repo)} {b['id']}")
    drop = []
    for art in pm.contract()["artifacts"].values():
        if art.get("drop-at") == "spec":
            p = repo / art["path"].replace("{id}", iid)
            if p.is_file():
                drop.append(str(p.relative_to(repo)))
    return refuse, sorted(set(drop))


def accepted_risks(repo: Path, iid: str) -> list[str]:
    """Findings the tech lead accepted at an exhausted loop; the design decider signs knowing them."""
    review = repo / "docs" / "spec" / iid / "review.md"
    esc = ((pm.manifest(review.read_text(encoding="utf-8"))[0] or {}).get("escalation") or {}) if review.is_file() else {}
    if esc.get("choice") != "accept":
        return []
    return [f"{a.get('row')}: {a.get('risk')} (tech lead: {esc.get('why')})" for a in esc.get("accepted") or []
            if isinstance(a, dict)]


def main(argv: list[str]) -> int:
    ref = None
    if "--ref" in argv:
        i = argv.index("--ref")
        ref, argv = argv[i + 1], argv[:i] + argv[i + 2:]
    if len(argv) != 3:
        print(__doc__)
        return 2
    if ref:  # re-run at the facts-head, before the drop (sign-gate § Drop, then sign)
        import shutil
        at, tmp = pm.tree_at(Path(argv[1]), ref)
        try:
            return main([argv[0], str(at), argv[2]])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    refuse, drop = gate(Path(argv[1]), argv[2])
    for r in refuse:
        print(f"REFUSE  {r}")
    for d in drop:
        print(f"drop: {d}")
    for a in accepted_risks(Path(argv[1]), argv[2]):
        print(f"ACCEPTED RISK  {a} — signing this gate accepts it")
    print("PASS  spec gate" if not refuse else "FAIL  spec gate")
    return 1 if refuse else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
