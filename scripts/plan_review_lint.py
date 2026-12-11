"""Validate a plan review: the judge's record of a cross-repo build plan.

Usage: plan_review_lint.py docs/plan/{id}-review.md

The judge (a fresh chat or a sub-agent given only the files) scores six rows and derives the outcome.

Rows: P1 every covered repo's waves are planned and every impacted repo is covered or waiting ·
P2 a library is released before a wave that needs it · P3 nothing is switched on for users before every
provider it needs is live · P4 the critical path has no avoidable wait and no repo is a bottleneck it need
not be · P5 each wave can be tested on its own (its needs are met by stubs or released providers) ·
P6 the repos still specifying are honestly waiting, and what they will change is said.

Manifest (```json under ## manifest):
  {item, round, rows: [{id: P1..P6, verdict: PASS | FAIL, quote}],
   critical_path: ["<repo> W<n>", ...],
   recommend: {action: pass | findings}, handoff: {stage: review-plan, outcome, forge?}}

Findings:
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as the other judges)
  no-critical-path   the critical path is not named (P4 rests on it)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "review-plan"
ROWS = ("P1", "P2", "P3", "P4", "P5", "P6")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    rows = {str(r.get("id")): r for r in m.get("rows") or [] if isinstance(r, dict)}
    for rid in ROWS:
        r = rows.get(rid) or {}
        if r.get("verdict") not in ("PASS", "FAIL") or not str(r.get("quote") or "").strip():
            errs.append(f"missing-row: {rid} needs a PASS / FAIL verdict and a quote from the files")
    if not m.get("critical_path"):
        errs.append("no-critical-path: name the critical path (the chain of waves the item's finish waits on)")
    want = "findings" if any((rows.get(r) or {}).get("verdict") == "FAIL" for r in ROWS) else "pass"
    errs += pm.reason_problems(m, ROWS)
    got = (m.get("recommend") or {}).get("action")
    if got != want:
        errs.append(f"wrong-next-step: recommend.action is {got!r}; the rows require {want!r}")
    errs += pm.check_handoff(m, SKILL, (m.get("handoff") or {}).get("outcome"))
    return errs


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__)
        return 2
    errs = lint(Path(argv[1]))
    print("FAIL" if errs else "PASS", argv[1])
    for e in errs:
        print("  " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
