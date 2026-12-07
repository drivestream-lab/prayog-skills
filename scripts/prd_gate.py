#!/usr/bin/env python3
"""Check the prd gate for one initiative from the manifests (sign-gate).

Usage: prd_gate.py docs {id}

Reads the live PRD manifest, the readiness manifest and questions.md, and the
manifests of the other live PRDs. Prints one line per refusal, then the paths
the gate drops. Exit 0 when the gate may be signed, 1 otherwise.

Refusals:
  unpromoted-prd                no live docs/prd/{id}.md
  prd-lint                      prd_lint --gate prd fails the live PRD (each finding)
  unanswered-blocking-question  a blocks: true question with an empty answer
  promote-without-readiness     readiness does not recommend promote
  unred-teamed-prd              readiness scored one candidate without RIVAL or SKIP
  cites-superseded-prd          another live PRD still touches the PRD this one supersedes
  bad-supersedes                supersedes is not an item id, or its PRD path leaves docs/prd/
                                (nothing is dropped for it)
Drops (printed as `drop: <path>`): docs/readiness/{id}/, a leftover outline or
docs/prd/{id}/, and the superseded PRD.

--ref SHA reads the facts at that commit (the attestation's facts-head, before the
drop), for a re-run after the drop was committed.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import prd_lint  # noqa: E402


def superseded_path_ok(docs: Path, sup: object) -> bool:
    """supersedes is an item id and docs/prd/{sup}.md resolves to a file directly in docs/prd/."""
    if not (isinstance(sup, str) and pm.item_id_ok(sup)):
        return False
    prd = (docs / "prd").resolve()
    return (prd / f"{sup}.md").resolve().parent == prd


def gate(docs: Path, iid: str) -> tuple[list[str], list[str]]:
    refuse: list[str] = []
    drop: list[str] = []
    live = docs / "prd" / f"{iid}.md"
    if not live.is_file():
        return [f"unpromoted-prd: {live} is missing"], drop
    refuse += [f"prd-lint: {e}" for e in prd_lint.lint(live, "prd")]
    lm, _ = pm.manifest(live.read_text(encoding="utf-8"))

    rdir = docs / "readiness" / iid
    report, qfile = rdir / "report.md", rdir / "questions.md"
    if not report.is_file():
        refuse.append(f"promote-without-readiness: {report} is missing")
    else:
        rm = pm.manifest(report.read_text(encoding="utf-8"))[0] or {}
        rec = rm.get("recommend") if isinstance(rm.get("recommend"), dict) else {}
        if rec.get("action") != "promote":
            refuse.append(f"promote-without-readiness: readiness recommends {rec.get('action')!r}")
        rt = rm.get("red_team") if isinstance(rm.get("red_team"), dict) else {}
        if len(rm.get("candidates") or []) < 2 and rt.get("verdict") != "SKIP":
            refuse.append("unred-teamed-prd: one candidate scored and no clerked red-team skip")
        drop.append(str(rdir) + "/")
    if qfile.is_file():
        for q in pm.question_blocks(qfile.read_text(encoding="utf-8")):
            if q["fields"].get("blocks", "").lower() == "true" and not q["fields"].get("answer"):
                refuse.append(f"unanswered-blocking-question: {q['id']}")

    if (docs / "prd" / iid).is_dir():                # leftovers promote should have dropped
        drop.append(str(docs / "prd" / iid) + "/")
    if (docs / "outline" / f"{iid}.md").is_file():
        drop.append(str(docs / "outline" / f"{iid}.md"))
    sup = (lm or {}).get("supersedes")
    if sup and not superseded_path_ok(docs, sup):
        refuse.append(f"bad-supersedes: {sup!r} does not name a PRD in {docs / 'prd'}/; set supersedes "
                      f"to the superseded item id (/write-prd revise-live) before this gate drops anything")
    elif sup:
        old = docs / "prd" / f"{sup}.md"
        if old.is_file():
            drop.append(str(old))
        for other in sorted(p for p in (docs / "prd").glob("*.md") if pm.item_id_ok(p.stem)):
            if other.stem in (iid, sup):
                continue
            om, _ = pm.manifest(other.read_text(encoding="utf-8"))
            touched = {a.get("prd") for a in (om or {}).get("adjacent") or [] if isinstance(a, dict)}
            if sup in touched:
                refuse.append(f"cites-superseded-prd: {other.stem} still touches {sup}; "
                              f"revise it (/write-prd revise-live) before this gate drops {sup}")
    return refuse, drop


def accepted_risks(docs: Path, iid: str) -> list[str]:
    """Rows the PM accepted at an exhausted readiness loop; the intent decider signs knowing them."""
    report = docs / "readiness" / iid / "report.md"
    esc = ((pm.manifest(report.read_text(encoding="utf-8"))[0] or {}).get("escalation") or {}) \
        if report.is_file() else {}
    if esc.get("choice") != "accept":
        return []
    return [f"{a.get('row')}: {a.get('risk')} (PM: {esc.get('why')})" for a in esc.get("accepted") or []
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
    for r in accepted_risks(Path(argv[1]), argv[2]):
        print(f"ACCEPTED RISK  {r} — signing this gate accepts it")
    print("PASS  prd gate" if not refuse else "FAIL  prd gate")
    return 1 if refuse else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
