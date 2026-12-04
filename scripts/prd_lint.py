#!/usr/bin/env python3
"""Validate a PRD candidate or live PRD (references/prompt-architecture.md: Validate).

Usage: prd_lint.py [--gate prd] docs/prd/{id}.md [docs/prd/{id}/{n}.md ...]

Every rule is a lookup over the PRD's `## manifest` json block, its stamp, id
tokens and headings in the prose, and the contract (delivery-contract.lock.json).
Whether the prose is true to the manifest is judged by /run-readiness (H1).

--gate prd   also fail an assumption due by promote or the prd gate that is
             still open (sign-gate runs this on the live PRD).

Findings:
  missing-section            a schema section heading is absent
  bad-manifest               missing / invalid manifest, key, type or contract vocabulary
  bad-stamp-lane             the stamp does not name write-prd and its lane
  bad-handoff                handoff.next is not the workflow target of the outcome
  manifest-drift             ids defined in the prose tables differ from the manifest
  dangling-id                a cited id (prose or manifest) is not defined
  unqualified-external-id    another PRD's id without its INIT id ("005 REQ-02")
  uncovered-cap              a CAP with no REQ or no journey
  negative-path-gap          a CAP missing a negative-path category, or waiting
                             without a bound
  decision-without-question  an outline / readiness decision with no Q id
  outline-answer-lost        an outline question not carried into decisions
  unasked-owner-decision     a decision of a kind its owner must make (contract
                             decision_kinds, ask: always) that the owner did not
                             make; in a candidate, a rival's `red-team` decision is
                             pending until readiness asks
  assumption-without-confirm evidence none with no confirm_by
  kill-assumption-after-gate kills_shape + evidence none confirmed after the prd gate
  assumption-open-at-gate    due by promote (live) or by the gate (--gate prd), still open
  success-is-output          success counted_by is not actor
  bad-destination            success lands_in is not a defined CTR or pm-notes
  data-flow-undecided        a data_flows entry with no defined decision
  input-undecided            an untrusted_input entry with no defined decision
  adjacent-undecided         an adjacent effect other than stands with no decision
  exposure-undecided         an exposure with no decision
  bad-replacement            replaced_by names an undefined decision, another kind,
                             or a decision its owner did not make
  conflicting-decisions      two live (not replaced) `shape` decisions
  missing-challenge          a C1–C7 verdict is absent
  missing-supersedes         manifest supersedes differs from frontmatter supersedes
  summary-too-long           summary over 10 non-blank lines
  promote-why-empty          live PRD promote block without a why or answer text
  override-unanswered        promote chose another n than recommended without
                             answering every readiness reason id
  promote-without-readiness  live PRD while readiness does not recommend promote
  promote-recommendation-mismatch
                             promote.readiness_recommended differs from readiness
  borrowed-answer            a declared read outside the read scope
  cites-superseded-prd       touches a PRD another initiative supersedes
                             (FAIL if that initiative is live, WARN if a candidate)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "write-prd"
SECTIONS = ["summary", "intent", "job", "why-now", "success-measure", "actors", "capabilities",
            "requirements", "journeys", "negative-paths", "contracts", "nfr", "constraints",
            "non-goals", "assumptions", "decisions", "seams", "open-questions", "manifest"]
CHECKS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
READ_SCOPE = ["brief", "brief:*", "docs/outline/{own}.md", "docs/prd/INIT-*.md",
              "docs/prd/{own}/*.md", "docs/prd/INIT-*/*.md", "docs/readiness/{own}/*",
              "config/service-catalog*.yaml"]
ITEM_KIND = {"exposures": "exposure", "data_flows": "data-flow", "adjacent": "adjacent-change"}


def lint(path: Path, gate: str | None = None) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = pm.frontmatter(text)
    secs = pm.sections(pm.body(text))
    errs: list[str] = []
    for name in SECTIONS:
        if name not in secs:
            errs.append(f"missing-section: {name}")
    errs += pm.check_stamp(fm, SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]

    def bad(msg: str) -> None:
        errs.append(f"bad-manifest: {msg}")

    def get(obj, key, typ, where=""):
        v = obj.get(key) if isinstance(obj, dict) else None
        if not isinstance(v, typ):
            bad(f"{where}{key} must be a {typ.__name__}")
            return typ()
        return v

    def check_vocab(value, name: str, what: str) -> bool:
        if value not in pm.vocab(name):
            bad(f"{what} {value!r} not in {pm.vocab(name)}")
            return False
        return True

    _, own = pm.initiative_of(path)
    cand = m.get("candidate")
    is_live = cand is None
    if not (cand is None or isinstance(cand, int)):
        bad("candidate must be an int or null (live)")
    fm_cand = fm.get("candidate")
    if (fm_cand is None) != is_live or (fm_cand is not None and str(cand) != fm_cand):
        bad(f"candidate {cand!r} differs from frontmatter candidate {fm_cand!r}")
    errs += pm.check_handoff(m, SKILL, "promoted" if is_live else "pass")

    ids = get(m, "ids", dict)
    caps, reqs = get(ids, "caps", list, "ids."), get(ids, "reqs", list, "ids.")
    journeys, contracts = get(ids, "journeys", list, "ids."), get(ids, "contracts", list, "ids.")
    oqs = get(ids, "open_questions", list, "ids.")
    assumptions, decisions = get(m, "assumptions", list), get(m, "decisions", list)

    def idset(items):
        return {x["id"] if isinstance(x, dict) else x for x in items
                if (isinstance(x, dict) and isinstance(x.get("id"), str)) or isinstance(x, str)}

    declared = {"caps": idset(caps), "reqs": idset(reqs), "journeys": idset(journeys),
                "contracts": idset(contracts), "open_questions": idset(oqs),
                "assumptions": idset(assumptions), "decisions": idset(decisions)}
    defined = set().union(*declared.values())
    dec = {d["id"]: d for d in decisions if isinstance(d, dict) and isinstance(d.get("id"), str)}

    prose = pm.body(text).split("## manifest", 1)[0]
    prose_defined = pm.table_ids(prose)
    for kind, key in pm.ID_KINDS.items():
        p = {i for i in prose_defined if i.startswith(kind + "-")}
        if p != declared[key]:
            errs.append(f"manifest-drift: {key} prose {sorted(p)} vs manifest {sorted(declared[key])}")
    external = {mm.start(1) for mm in pm.EXTERNAL.finditer(prose)}
    for mm in pm.SHORT_EXTERNAL.finditer(prose):
        errs.append(f"unqualified-external-id: {mm.group(0)!r}")
        external.add(mm.start(1))
    for mm in pm.ID.finditer(prose):
        if mm.start() not in external and mm.group(0) not in defined:
            errs.append(f"dangling-id: {mm.group(0)} (prose line ~{prose[:mm.start()].count(chr(10)) + 1})")

    def ref(v, what: str) -> None:
        if isinstance(v, str) and pm.ID.fullmatch(v) and v not in defined:
            errs.append(f"dangling-id: {v} ({what})")

    for c in caps:
        if not isinstance(c, dict):
            continue
        if not any(isinstance(r, dict) and r.get("cap") == c.get("id") for r in reqs):
            errs.append(f"uncovered-cap: {c.get('id')} has no REQ")
        if not c.get("journeys"):
            errs.append(f"uncovered-cap: {c.get('id')} has no journey")
        for j in c.get("journeys") or []:
            ref(j, f"{c.get('id')}.journeys")
    for r in reqs:
        if isinstance(r, dict):
            ref(r.get("cap"), f"{r.get('id')}.cap")
            check_vocab(r.get("evidence"), "req_evidence", f"{r.get('id')}.evidence")
            for j in r.get("journeys") or []:
                ref(j, f"{r.get('id')}.journeys")

    neg = get(m, "negative_paths", dict)
    for c in declared["caps"]:
        row = neg.get(c)
        if not isinstance(row, dict):
            errs.append(f"negative-path-gap: {c} has no negative_paths entry")
            continue
        for cat in pm.vocab("negative_paths"):
            v = row.get(cat)
            if cat == "waiting" and isinstance(v, dict):
                ref(v.get("req"), f"{c}.waiting")
                if pm.blank(v.get("bound")):
                    errs.append(f"negative-path-gap: {c} waiting has no bound")
            elif isinstance(v, str) and v.lower().startswith("n/a:") and len(v) > 5:
                continue
            elif isinstance(v, str) and pm.ID.fullmatch(v):
                ref(v, f"{c}.{cat}")
            else:
                errs.append(f"negative-path-gap: {c} {cat} needs a REQ id or 'n/a: why'")

    for q in oqs:
        if not isinstance(q, dict) or pm.blank(q.get("owner")) or not isinstance(q.get("blocking"), bool) \
                or pm.blank(q.get("required_by")) or pm.blank(q.get("default")):
            bad(f"open question {q!r} needs id, owner, blocking, required_by, default")

    for d in dec.values():
        src = d.get("source_stage")
        if src not in pm.source_stages():
            bad(f"{d['id']}.source_stage {src!r} not in {pm.source_stages()}")
        elif src in ("outline", "readiness") and not (isinstance(d.get("q"), str) and pm.QID.match(d["q"])):
            errs.append(f"decision-without-question: {d['id']} from {src} names no Q id")
        kind = pm.decision_kind(d.get("kind", ""))
        if kind is None:
            bad(f"{d['id']}.kind {d.get('kind')!r} is not a contract decision kind")
        elif kind["ask"] == "always" and not pm.owner_decided(d) \
                and not (not is_live and src == "red-team"):
            errs.append(f"unasked-owner-decision: {d['id']} ({d['kind']}) is owned by {kind['owner']} "
                        f"but came from {src} without the owner's answer")
    for d in dec.values():
        rb = d.get("replaced_by")
        if rb is None:
            continue
        target = dec.get(rb)
        if target is None:
            errs.append(f"bad-replacement: {d['id']} replaced_by {rb!r} is not a decision")
        elif target.get("kind") != d.get("kind"):
            errs.append(f"bad-replacement: {d['id']} ({d.get('kind')}) replaced by {rb} ({target.get('kind')})")
        elif not pm.owner_decided(target) and not (not is_live and target.get("source_stage") == "red-team"):
            errs.append(f"bad-replacement: {rb} replaces {d['id']} but is not the owner's decision")
    live_shapes = [d["id"] for d in dec.values() if d.get("kind") == "shape" and not d.get("replaced_by")]
    if len(live_shapes) > 1:
        errs.append(f"conflicting-decisions: {', '.join(live_shapes)} are all live shape decisions; "
                    f"mark the overridden ones replaced_by")
    carried = {d.get("q") for d in dec.values() if d.get("source_stage") == "outline"}
    for q in get(m, "outline_questions", list):
        if q not in carried:
            errs.append(f"outline-answer-lost: outline {q} has no decision")

    for a in assumptions:
        if not isinstance(a, dict):
            continue
        aid, ev, status = a.get("id"), a.get("evidence"), a.get("status")
        cb = a.get("confirm_by") if isinstance(a.get("confirm_by"), dict) else {}
        stage = cb.get("stage")
        check_vocab(ev, "assumption_evidence", f"{aid}.evidence")
        if check_vocab(status, "assumption_status", f"{aid}.status") and status != "open" \
                and pm.blank(a.get("status_note")):
            bad(f"{aid} is {status} without status_note")
        if not isinstance(a.get("kills_shape"), bool):
            bad(f"{aid}.kills_shape must be true or false")
        if ev == "none" and (pm.blank(cb.get("who")) or stage not in pm.vocab("confirm_stage")):
            errs.append(f"assumption-without-confirm: {aid}")
            continue
        if cb:
            check_vocab(stage, "confirm_stage", f"{aid}.confirm_by.stage")
        if a.get("kills_shape") is True and ev == "none" and status == "open" \
                and stage not in ("promote", "prd-gate", "spike"):
            errs.append(f"kill-assumption-after-gate: {aid} kills the shape but is confirmed at {stage}")
        if status == "open" and ((is_live and stage == "promote")
                                 or (gate == "prd" and stage in ("promote", "prd-gate"))):
            errs.append(f"assumption-open-at-gate: {aid} due by {stage} is open")

    sm = get(m, "success", dict)
    if check_vocab(sm.get("counted_by"), "counted_by", "success.counted_by") and sm["counted_by"] != "actor":
        errs.append("success-is-output: success counts what the system does; count what the actor does")
    for k in ("counted", "threshold", "window"):
        if pm.blank(sm.get(k)):
            bad(f"success.{k} is empty")
    lands = sm.get("lands_in")
    if not (lands == "pm-notes" or (isinstance(lands, str) and lands in declared["contracts"])):
        errs.append(f"bad-destination: success.lands_in {lands!r} is not a defined CTR or pm-notes")

    areas = get(m, "nfr", dict).get("areas")
    areas = areas if isinstance(areas, dict) else {}
    for a in pm.vocab("nfr_areas"):
        check_vocab(areas.get(a), "nfr_area_value", f"nfr.areas.{a}")

    def owned_item(item: dict, key: str, label: str, missing_code: str) -> None:
        did = item.get("decision")
        if did not in declared["decisions"]:
            errs.append(f"{missing_code}: {label} has no decision")
            return
        d = dec.get(did) or {}
        if d.get("kind") != ITEM_KIND[key]:
            bad(f"{label} decision {did} has kind {d.get('kind')!r}, not {ITEM_KIND[key]!r}")

    for f in get(m, "data_flows", list):
        if not isinstance(f, dict):
            bad(f"data_flows entry {f!r} must be an object")
            continue
        what = f.get("data")
        if pm.blank(what) or pm.blank(f.get("who_can_see")) or pm.blank(f.get("retention")):
            bad(f"data_flows {what!r} needs data, who_can_see, retention")
        check_vocab(f.get("to"), "data_to", f"data_flows {what!r} to")
        check_vocab(f.get("basis"), "data_basis", f"data_flows {what!r} basis")
        owned_item(f, "data_flows", f"data flow {what!r} to {f.get('to')}", "data-flow-undecided")
    for u in get(m, "untrusted_input", list):
        if not isinstance(u, dict):
            bad(f"untrusted_input entry {u!r} must be an object")
            continue
        if pm.blank(u.get("input")) or pm.blank(u.get("used_where")):
            bad(f"untrusted_input {u.get('input')!r} needs input and used_where")
        check_vocab(u.get("handling"), "input_handling", f"untrusted_input {u.get('input')!r} handling")
        if u.get("decision") not in declared["decisions"]:
            errs.append(f"input-undecided: {u.get('input')!r} has no decision")
    for a in get(m, "adjacent", list):
        eff = a.get("effect") if isinstance(a, dict) else None
        if check_vocab(eff, "adjacent_effect", "adjacent effect") and eff != "stands":
            owned_item(a, "adjacent", f"adjacent {a.get('prd')} ({eff})", "adjacent-undecided")
    for e in get(m, "exposures", list):
        if not isinstance(e, dict):
            errs.append(f"exposure-undecided: {e!r} has no decision")
            continue
        owned_item(e, "exposures", f"exposure {e.get('what')!r}", "exposure-undecided")

    ch = get(m, "challenge", dict)
    missing = [c for c in CHECKS if ch.get(c) not in pm.vocab("challenge_verdict")]
    if missing:
        errs.append(f"missing-challenge: {', '.join(missing)}")
    if (m.get("supersedes") or None) != (fm.get("supersedes") or None):
        errs.append(f"missing-supersedes: manifest {m.get('supersedes')!r} vs frontmatter {fm.get('supersedes')!r}")
    lines = [l for l in secs.get("summary", "").splitlines() if l.strip()]
    if len(lines) > 10:
        errs.append(f"summary-too-long: {len(lines)} lines (max 10)")

    promote = m.get("promote")
    if is_live:
        errs += check_promote(path, own, promote)
    elif promote is not None:
        bad("a candidate has no promote block")

    errs += pm.read_scope(get(m, "read", list), READ_SCOPE, own)
    return list(dict.fromkeys(errs))


def check_promote(path: Path, own: str, promote) -> list[str]:
    if not isinstance(promote, dict):
        return ["bad-manifest: live PRD needs a promote block"]
    errs = []
    if pm.blank(promote.get("why")):
        errs.append("promote-why-empty: promote.why is empty")
    chosen, rec = promote.get("chosen_n"), promote.get("readiness_recommended")
    answers = promote.get("answers") if isinstance(promote.get("answers"), list) else []
    for ans in answers:
        if not isinstance(ans, dict) or pm.blank(ans.get("reason_id")) or pm.blank(ans.get("response")):
            errs.append(f"promote-why-empty: answer {ans!r} needs reason_id and response")
    if isinstance(rec, int) and chosen != rec and not answers:
        errs.append(f"override-unanswered: chose n={chosen} over recommended n={rec} with no answers")
    report = path.resolve().parent.parent / "readiness" / own / "report.md"
    if report.is_file():          # readiness drops at the prd gate; check while it exists
        rm, _ = pm.manifest(report.read_text(encoding="utf-8"))
        r = (rm or {}).get("recommend") if isinstance((rm or {}).get("recommend"), dict) else {}
        if r.get("action") != "promote":
            errs.append(f"promote-without-readiness: readiness recommends {r.get('action')!r}, not promote")
        if r.get("n") != rec:
            errs.append(f"promote-recommendation-mismatch: promote.readiness_recommended {rec!r} "
                        f"but readiness recommended n={r.get('n')!r}")
        if chosen != r.get("n"):
            need = {x.get("id") for x in r.get("reasons") or [] if isinstance(x, dict)}
            have = {x.get("reason_id") for x in answers if isinstance(x, dict)}
            if need - have:
                errs.append(f"override-unanswered: chose n={chosen} over n={r.get('n')} without "
                            f"answering readiness reasons {sorted(need - have)}")
    return errs


def cross_prd(path: Path) -> tuple[list[str], list[str]]:
    root, own = pm.initiative_of(path)
    m, _ = pm.manifest(path.read_text(encoding="utf-8"))
    if m is None or not root.is_dir():
        return [], []
    touched = {a.get("prd") for a in m.get("adjacent") or [] if isinstance(a, dict)} - {m.get("supersedes")}
    errs, warns = [], []
    for other in sorted(list(root.glob("INIT-*.md")) + list(root.glob("INIT-*/*.md"))):
        _, oid = pm.initiative_of(other)
        if oid == own:
            continue
        om, _ = pm.manifest(other.read_text(encoding="utf-8"))
        sup = om.get("supersedes") if om else None
        if sup and sup in touched:
            live = other.parent == root
            msg = (f"cites-superseded-prd: touches {sup}, which {oid} supersedes "
                   f"({'live' if live else 'candidate ' + other.stem}); record what happens if {oid} lands first")
            (errs if live else warns).append(msg)
    return list(dict.fromkeys(errs)), list(dict.fromkeys(warns))


def main(argv: list[str]) -> int:
    args = argv[1:]
    if not args:
        print(__doc__)
        return 2
    gate = None
    if args[:1] == ["--gate"]:
        gate, args = args[1], args[2:]
    bad = 0
    for arg in args:
        errs = lint(Path(arg), gate)
        x_errs, warns = cross_prd(Path(arg))
        errs += x_errs
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        for w in warns:
            print(f"WARN  {arg}\n      {w}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
