#!/usr/bin/env python3
"""The spec gate for one service repo: refusals and drop paths.

Usage: spec_gate.py REPO INIT-ID

REPO is the service repo root (the meta clone beside it). Prints REFUSE lines,
drop: paths (contract close.drop spec-gate) and PASS / FAIL.

Refuses:
  spec-lint / tests-lint / review-lint   a validator fails the package
  review-not-pass                        the review recommends findings or back-to-pm
  adr-not-accepted                       an adr-required decision's ADR is not accepted
  unanswered-blocking-question           a blocking grounding or spec question is open
  missing-artifact                       spec, work-manifest, coverage or review is missing
  stale-prd                              the PRD snapshot differs from a meta clone beside the repo
Exit 0 on PASS, 1 on FAIL. Stdlib only.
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
    cov = repo / "tests" / "acceptance" / iid / "coverage.md"
    missing = [str(p.relative_to(repo)) for p in (spec, wm, cov, review) if not p.is_file()]
    if missing:
        return [f"missing-artifact: {', '.join(missing)}"], []
    refuse = [f"spec-lint: {e}" for e in spec_lint.lint(spec)]
    refuse += [f"tests-lint: {e}" for e in tests_lint.lint(cov)]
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
    for q in (repo / "docs" / "grounding" / iid / "questions.md", sdir / "questions.md"):
        if q.is_file():
            for b in pm.question_blocks(q.read_text(encoding="utf-8")):
                if b["fields"].get("blocks", "").lower() == "true" and not b["fields"].get("answer"):
                    refuse.append(f"unanswered-blocking-question: {q.relative_to(repo)} {b['id']}")
    drop = []
    for art in pm.contract()["artifacts"].values():
        if art.get("drop-at") == "spec-gate":
            p = repo / art["path"].replace("{id}", iid)
            if p.is_file():
                drop.append(str(p.relative_to(repo)))
    return refuse, sorted(set(drop))


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(__doc__)
        return 2
    refuse, drop = gate(Path(argv[1]), argv[2])
    for r in refuse:
        print(f"REFUSE  {r}")
    for d in drop:
        print(f"drop: {d}")
    print("PASS  spec gate" if not refuse else "FAIL  spec gate")
    return 1 if refuse else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
