"""Validate a contract review (rc.9, #124): the judge's record of a contract version.

Usage: contract_review_lint.py docs/contracts/{id}/{contract}-review.md

Rows: I1 each consumer's real use (its call sites, handlers or spec) fits the contract · I2 fields,
errors, examples, spec and stub agree · I3 every example, re-run against the stub, gives what it
promises · I4 compatibility follows the rules (computed against the previous version of the interface) ·
I5 nothing internal to the provider is part of the promise (and the programme's API style ruleset passes,
when it has one).

Manifest: {item, contract, version, round, rows: [{id: I1..I5, verdict: PASS | FAIL, quote}],
           consumers: [{repo, verdict: fits | misfits | unread, evidence: {at, path, line, quote} | null, note}],
           stub_rerun: {examples: <n>, passed: <n>},
           recommend: {action: pass | findings}, handoff: {stage: review-contract, outcome, next, forge?}}

Findings:
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as review-solution)
  unchecked-consumer  a consumer of the contract without a verdict, or a fit / misfit without evidence
  unrun-stub          the examples were not re-run against the stub (I3 rests on running them, not reading)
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
    cpath = path.resolve().parents[3] / "contracts" / f"{m.get('item')}-{m.get('contract')}" / f"v{m.get('version')}" \
        / "contract.md"
    cm = pm.manifest(cpath.read_text(encoding="utf-8"))[0] or {} if cpath.is_file() else {}
    checked = {str(c.get("repo")).split("/")[-1]: c for c in m.get("consumers") or [] if isinstance(c, dict)}
    for repo in [str(r).split("/")[-1] for r in cm.get("consumers") or []]:
        c = checked.get(repo)
        if not c or c.get("verdict") not in ("fits", "misfits", "unread"):
            errs.append(f"unchecked-consumer: {repo} consumes this contract; check its real use (fits | misfits | "
                        f"unread, with the call site or handler as evidence)")
        elif c["verdict"] != "unread" and not (isinstance(c.get("evidence"), dict) and c["evidence"].get("quote")):
            errs.append(f"unchecked-consumer: {repo} is {c['verdict']} with no evidence from its code or spec")
    n_ex = len(cm.get("examples") or [])
    rerun = m.get("stub_rerun") if isinstance(m.get("stub_rerun"), dict) else {}
    if n_ex and rerun.get("examples") != n_ex:
        errs.append(f"unrun-stub: re-run all {n_ex} examples against the stub and record it (stub_rerun)")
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
