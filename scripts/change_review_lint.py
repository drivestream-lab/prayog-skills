"""Validate a change review: the review block of one task pull request, kept beside the task record.

Usage: change_review_lint.py docs/spec/{id}/reviews/{task}.md

The review is posted on the pull request as a comment review; the same block is kept here so the
outcome is a fact in the repo (a review that finds blocking problems sends the task back).

Manifest (```json under ## manifest):
  {item, task, head: <the pull request's head sha>, outcome: pass | findings,
   findings: [{ref: REQ-nn | TCS-nn | a record field, severity: blocking | advisory, finding}],
   handoff: {stage: review-change, outcome}}

Findings:
  bad-manifest       missing / invalid manifest or vocabulary
  bad-stamp-lane     the stamp does not name review-change and its lane
  unanchored-finding a finding names no requirement, case or record field
  wrong-outcome      outcome differs from what the findings give (any blocking → findings, else pass)
  bad-handoff        the handoff does not carry the outcome
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "review-change"
SEVERITIES = ("blocking", "advisory")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    if not m.get("item") or not m.get("task") or not m.get("head") or m.get("outcome") not in ("pass", "findings"):
        return errs + ["bad-manifest: item, task, head (the pull request's head sha) and outcome (pass | findings)"]
    blocking = False
    for f in m.get("findings") or []:
        if not isinstance(f, dict) or f.get("severity") not in SEVERITIES or not f.get("finding"):
            errs.append(f"bad-manifest: a finding is {{ref, severity: {' | '.join(SEVERITIES)}, finding}}: {f}")
            continue
        if not str(f.get("ref") or "").strip():
            errs.append(f"unanchored-finding: {f.get('finding')!r} names no requirement, case or record field")
        blocking = blocking or f["severity"] == "blocking"
    want = "findings" if blocking else "pass"
    if m["outcome"] != want:
        errs.append(f"wrong-outcome: outcome is {m['outcome']!r}; the findings give {want!r}")
    errs += pm.check_handoff(m, SKILL, m["outcome"])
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
