"""Validate a wave review: the judge's record of a wave's closeout.

Usage: wave_review_lint.py docs/spec/{id}/closeout/reviews/W{wave}.md

The judge (a fresh chat or a sub-agent given only the files) checks that what the closeout claims is
true and evidenced, and derives the outcome.

Rows: W1 every requirement the wave claims is implemented by its merged tasks · W2 every claim has a test
that proves it — including its numbers (a time, a limit, a count) · W3 the wave's acceptance cases ran
and pass · W4 the contracts the wave provides hold against the real implementation, not only the stub ·
W5 nothing is left open (blocking review findings resolved, stops answered).

Manifest (```json under ## manifest):
  {item, wave, round, rows: [{id: W1..W5, verdict: PASS | FAIL, quote}],
   claims: [{req: REQ-nn, verdict: evidenced | unevidenced, evidence: "<test or case that proves it>"}],
   recommend: {action: pass | findings}, handoff: {stage: review-wave, outcome}}

Findings:
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as the other judges)
  unjudged-claim   a requirement the closeout claims is not judged, or is "evidenced" with no evidence
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "review-wave"
ROWS = ("W1", "W2", "W3", "W4", "W5")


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
    closeout = path.resolve().parents[1] / f"W{m.get('wave')}.md"
    claimed = {str(r.get("req")) for r in (pm.manifest(closeout.read_text(encoding="utf-8"))[0] or {}).get("reqs")
               or [] if isinstance(r, dict)} if closeout.is_file() else set()
    judged = {str(c.get("req")): c for c in m.get("claims") or [] if isinstance(c, dict)}
    for req in sorted(claimed):
        c = judged.get(req)
        if not c or c.get("verdict") not in ("evidenced", "unevidenced") or \
                (c["verdict"] == "evidenced" and not str(c.get("evidence") or "").strip()):
            errs.append(f"unjudged-claim: {req} is claimed met by the closeout; judge it (evidenced with the test "
                        f"that proves it, or unevidenced)")
    want = "findings" if any((rows.get(r) or {}).get("verdict") == "FAIL" for r in ROWS) or \
        any(c.get("verdict") == "unevidenced" for c in judged.values()) else "pass"
    errs += pm.reason_problems(m, ROWS)
    got = (m.get("recommend") or {}).get("action")
    if got != want:
        errs.append(f"wrong-next-step: recommend.action is {got!r}; the rows and claims require {want!r}")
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
