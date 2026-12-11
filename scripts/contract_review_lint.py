"""Validate a contract review (rc.9, #124): the judge's record of a contract version.

Usage: contract_review_lint.py docs/contracts/{id}/{contract}-review.md

Rows: I1 every consumer's need from the solution is met · I2 fields, errors and examples
agree · I3 the stub serves what the contract promises · I4 breaking is right (computed) ·
I5 nothing internal to the provider leaks into the promise.

Manifest: {item, contract, version, round, rows: [{id: I1..I5, verdict: PASS | FAIL, quote}],
           recommend: {action: pass | findings}, handoff: {stage: review-contract, outcome, next, forge?}}

Findings:
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as review-solution)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "review-contract"
ROWS = ("I1", "I2", "I3", "I4", "I5")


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
            errs.append(f"missing-row: {rid} needs a PASS / FAIL verdict and a quote from the contract")
    want = "findings" if any((rows.get(r) or {}).get("verdict") == "FAIL" for r in ROWS) else "pass"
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
