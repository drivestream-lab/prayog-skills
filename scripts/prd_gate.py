#!/usr/bin/env python3
"""The prd gate for one item: refusals only (references/gate-script.md).

Usage: prd_gate.py REPO ID [--kind KIND] [--ref SHA]

REPO is the meta repo root. Reads the live PRD manifest, the readiness manifest
and questions.md, and the manifests of the other live PRDs. Prints one line per
refusal, the paths the gate drops (derived from the contract's drop-at by the
shared gate CLI) and PASS / FAIL. Exit 0 when the gate may be signed, 1 otherwise.

Refusals:
  unpromoted-prd                no live docs/prd/{id}.md
  prd-lint                      prd_lint --gate prd fails the live PRD (each finding)
  unanswered-blocking-question  a blocks: true question with an empty answer
  promote-without-readiness     readiness does not recommend promote
  unred-teamed-prd              one candidate, and no owner's red-team skip or cap accept
  review-unresolved             the owner has not reviewed the promoted PRD (gates.prd.review): no
                                resolved review in its manifest, or a gap the sweep finds that the
                                review never asked
  owner-decisions-unresolved    the decision packet is not resolved, or an owner decision answered
                                for the owner (acting or policy) has no owner's answer in it
  cites-superseded-prd          another live PRD still touches the PRD this one supersedes
  bad-supersedes                supersedes is not an item id, or its PRD path leaves docs/prd/
                                (nothing is dropped for it)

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


def gate(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    docs = repo / "docs"
    refuse: list[str] = []
    live = docs / "prd" / f"{item}.md"
    if not live.is_file():
        return [f"unpromoted-prd: {live} is missing"]
    refuse += [f"prd-lint: {e}" for e in prd_lint.lint(live, gate)]
    lm, _ = pm.manifest(live.read_text(encoding="utf-8"))

    rdir = docs / "readiness" / item
    report, qfile = rdir / "report.md", rdir / "questions.md"
    if not report.is_file():
        refuse.append(f"promote-without-readiness: {report} is missing")
    else:
        rm = pm.manifest(report.read_text(encoding="utf-8"))[0] or {}
        rec = rm.get("recommend") if isinstance(rm.get("recommend"), dict) else {}
        if rec.get("action") != "promote":
            refuse.append(f"promote-without-readiness: readiness recommends {rec.get('action')!r}")
        rt = rm.get("red_team") if isinstance(rm.get("red_team"), dict) else {}
        esc = rm.get("escalation") if isinstance(rm.get("escalation"), dict) else {}
        owner_settled = (rt.get("verdict") == "SKIP" or isinstance(rm.get("red_team_skip"), dict)
                         or esc.get("choice") == "accept")  # the owner skipped the rival, or accepted at the cap
        if len(rm.get("candidates") or []) < 2 and not owner_settled:
            refuse.append("unred-teamed-prd: one candidate scored, and the owner neither skipped the red team "
                          "(red_team_skip) nor accepted at the loop's cap (escalation accept)")
    if qfile.is_file():
        for q in pm.question_blocks(qfile.read_text(encoding="utf-8")):
            if q["fields"].get("blocks", "").lower() == "true" and not q["fields"].get("answer"):
                refuse.append(f"unanswered-blocking-question: {q['id']}")

    refuse += owner_unresolved(item, repo, gate)
    refuse += review_unresolved(live, item, gate)

    sup = pm.scalar((lm or {}).get("supersedes"))
    if sup and not superseded_path_ok(docs, sup):
        refuse.append(f"bad-supersedes: {sup!r} does not name a PRD in {docs / 'prd'}/; set supersedes "
                      f"to the superseded item id (/write-prd revise-live) before this gate drops anything")
    elif sup:
        for other in sorted(p for p in (docs / "prd").glob("*.md") if pm.item_id_ok(p.stem)):
            if other.stem in (item, sup):
                continue
            om, _ = pm.manifest(other.read_text(encoding="utf-8"))
            touched = {a.get("prd") for a in (om or {}).get("adjacent") or [] if isinstance(a, dict)}
            if sup in touched:
                refuse.append(f"cites-superseded-prd: {other.stem} still touches {sup}; "
                              f"revise it (/write-prd revise-live) before this gate drops {sup}")
    return refuse


def review_unresolved(live: Path, item: str, gate: str) -> list[str]:
    """The owner reviewed the promoted paper (gap closure): its manifest records a resolved review, and every gap
    the sweep finds now was asked in it. The record lives in the paper, so it holds after the packet drops."""
    script = (pm.gates().get(gate) or {}).get("review")
    if not script:
        return []
    import importlib
    sweep = importlib.import_module(script.removesuffix(".py"))
    rv = (pm.manifest(live.read_text(encoding="utf-8"))[0] or {}).get("review")
    rv = rv if isinstance(rv, dict) else {}
    found = sweep.sweep(live)["entries"]
    if rv.get("status") != "resolved":
        what = "; ".join(f"{e['check']} {e['ref']}" for e in found) or "nothing found — confirm it in one line"
        return [f"review-unresolved: the owner has not reviewed the promoted PRD ({len(found)} "
                f"entr{'y' if len(found) == 1 else 'ies'}: {what}) — /resolve-decisions {item}, a human skill: the "
                f"owner, in person"]
    asked = {str(x.get("from")) for x in rv.get("entries") or [] if isinstance(x, dict)}
    return [f"review-unresolved: {sweep.entry_from(e)} — {e['what']} — is not in the owner's review; run "
            f"/resolve-decisions {item} again" for e in found if sweep.entry_from(e) not in asked]


def owner_unresolved(item: str, repo: Path, gate: str) -> list[str]:
    """The gate's decision packet (decision_packet) is resolved, and every owner decision someone answered for
    the owner has the owner's own answer in it. No packet and nothing answered for the owner: nothing owed."""
    art = pm.packet_artifacts().get(gate)
    if not art:
        return []
    files = pm.artifact_files(art, item, repo)
    text = (repo / files[0]).read_text(encoding="utf-8") if files else ""
    blocks = pm.question_blocks(text)
    out = []
    status = pm.packet_header(text).get("status")
    if files and status != "resolved":
        out.append(f"owner-decisions-unresolved: the decision packet is {status or 'without a status'} — the owner "
                   f"resolves it (/resolve-decisions)")
    mine = {b["fields"].get("from") for b in blocks
            if b["fields"].get("answered-by") == "owner" and not pm.blank(b["fields"].get("answer"))}
    owed = [a["ref"] for a in pm.owner_answers_owed(repo, item, pm.contract()["gate_lanes"][gate])
            if a["ref"] not in mine]
    if owed:
        out.append(f"owner-decisions-unresolved: {', '.join(owed)} answered for the owner (acting or policy) with "
                   f"no owner's answer in the decision packet")
    return out


def accepted_risks(item: str, kind: str, repo: Path, gate: str) -> list[str]:
    """Rows the PM accepted at an exhausted readiness loop; the intent decider signs knowing them."""
    report = repo / "docs" / "readiness" / item / "report.md"
    esc = ((pm.manifest(report.read_text(encoding="utf-8"))[0] or {}).get("escalation") or {}) \
        if report.is_file() else {}
    if esc.get("choice") != "accept":
        return []
    return [f"{a.get('row')}: {a.get('risk')} (PM: {esc.get('why')})" for a in esc.get("accepted") or []
            if isinstance(a, dict)]


if __name__ == "__main__":
    sys.exit(pm.gate_main(sys.argv, __file__, __doc__))
