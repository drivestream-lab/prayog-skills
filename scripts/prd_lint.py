#!/usr/bin/env python3
"""Validate a PRD candidate or live PRD (references/prompt-architecture.md: Validate).

Usage: prd_lint.py [--gate prd] docs/prd/{id}.md [docs/prd/{id}/{n}.md ...]

Every rule is a lookup over the PRD's `## manifest` json block, plus id
tokens and headings in the prose (parsing, not meaning). Whether the prose
is true to the manifest is judged by /run-readiness (H1), never here.

--gate prd   also fail an assumption due by promote or the prd gate that is
             still open (sign-gate runs this on the live PRD).

Findings:
  missing-section            a schema section heading is absent
  bad-manifest               missing / invalid manifest, key, type or vocabulary
  manifest-drift             ids defined in the prose tables differ from the manifest
  dangling-id                a cited id (prose or manifest) is not defined
  unqualified-external-id    another PRD's id without its INIT id ("005 REQ-02")
  uncovered-cap              a CAP with no REQ or no journey
  negative-path-gap          a CAP missing a negative-path category, or waiting
                             without a bound
  decision-without-question  an outline / readiness decision with no Q id
  outline-answer-lost        an outline question not carried into decisions
  assumption-without-confirm evidence none with no confirm_by
  kill-assumption-after-gate kills_shape + evidence none confirmed after the prd gate
  assumption-open-at-gate    due by promote (live) or by the gate (--gate prd), still open
  success-is-output          success counted_by is not actor
  bad-destination            success lands_in is not a defined CTR or pm-notes
  data-flow-undecided        a data_flows entry with no defined decision
  input-undecided            an untrusted_input entry with no defined decision
  adjacent-undecided         an adjacent effect other than stands with no decision
  exposure-undecided         an exposure with no decision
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

import fnmatch
import json
import re
import sys
from pathlib import Path

SECTIONS = [
    "summary", "intent", "job", "why-now", "success-measure", "actors", "capabilities",
    "requirements", "journeys", "negative-paths", "contracts", "nfr", "constraints",
    "non-goals", "assumptions", "decisions", "seams", "open-questions", "manifest",
]
KINDS = {"CAP": "caps", "REQ": "reqs", "J": "journeys", "CTR": "contracts",
         "OQ": "open_questions", "A": "assumptions", "D": "decisions"}
ID = re.compile(r"\b(CAP|REQ|J|CTR|OQ|A|D)-(\d{2})\b")
DEF_ROW = re.compile(r"^\|\s*((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\s*\|", re.M)
EXTERNAL = re.compile(r"\bINIT-[A-Z0-9]+-\d{3}\s+((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b")
SHORT_EXTERNAL = re.compile(r"(?<![-\w])\d{3}\s+((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b")
INIT = re.compile(r"^INIT-[A-Z0-9]+-\d{3}$")
Q = re.compile(r"^Q\d+$")

EVIDENCE = {"unit", "live", "inspection"}
NEG = ["error", "empty", "unavailable", "waiting", "repeat", "unauthorized", "partial"]
COUNTED_BY = {"actor", "system"}
DATA_TO = {"client-storage", "server-store", "log", "address", "third-party", "other-repo"}
BASIS = {"consent", "contract", "legitimate-interest", "not-personal"}
HANDLING = {"escaped", "validated", "rejected", "not-rendered"}
AREAS = ["security", "reliability", "performance", "observability", "privacy",
         "migration", "rollback", "operations"]
AREA_V = {"specified", "n/a"}
EFFECTS = {"stands", "reversed", "reversed-in-part", "amended", "read-as", "replaced"}
A_EVIDENCE = {"observed", "assumed", "none"}
STAGES = ["promote", "prd-gate", "spike", "ground-prd", "spec", "release"]
A_STATUS = {"open", "confirmed", "overridden"}
SOURCES = {"outline", "readiness", "red-team", "write-prd", "promote"}
VERDICTS = {"settled", "asked", "parked"}
READ_ALLOWED = ["brief", "brief:*", "docs/outline/{own}.md", "docs/prd/INIT-*.md",
                "docs/prd/{own}/*.md", "docs/prd/INIT-*/*.md",
                "docs/readiness/{own}/*", "config/service-catalog*.yaml"]


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    out = {}
    for line in text.split("\n---\n", 1)[0].splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def sections(body: str) -> dict[str, str]:
    out: dict[str, str] = {}
    parts = re.split(r"^##\s+(.+?)\s*$", body, flags=re.M)
    for i in range(1, len(parts), 2):
        out[parts[i].strip().lower()] = parts[i + 1]
    return out


def manifest(secs: dict[str, str]) -> tuple[dict | None, str]:
    m = re.search(r"```json\s*\n(.*?)\n```", secs.get("manifest", ""), re.S)
    if not m:
        return None, "no ```json block under ## manifest"
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return None, f"invalid json ({e.msg} at line {e.lineno})"
    return (data, "") if isinstance(data, dict) else (None, "manifest is not a json object")


def blank(v) -> bool:
    return not isinstance(v, str) or not v.strip()


def initiative_of(path: Path) -> tuple[Path, str]:
    if INIT.match(path.parent.name):
        return path.parent.parent, path.parent.name
    return path.parent, path.stem


def lint(path: Path, gate: str | None = None) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = frontmatter(text)
    body = text.split("\n---\n", 1)[-1] if text.startswith("---") else text
    secs = sections(body)
    errs: list[str] = []
    for name in SECTIONS:
        if name not in secs:
            errs.append(f"missing-section: {name}")
    m, why = manifest(secs)
    if m is None:
        errs.append(f"bad-manifest: {why}")
        return errs

    def bad(msg: str) -> None:
        errs.append(f"bad-manifest: {msg}")

    def get(obj, key, typ, where):
        v = obj.get(key) if isinstance(obj, dict) else None
        if not isinstance(v, typ):
            bad(f"{where}{key} must be a {typ.__name__ if not isinstance(typ, tuple) else '/'.join(t.__name__ for t in typ)}")
            return typ() if not isinstance(typ, tuple) else typ[0]()
        return v

    _, own = initiative_of(path)
    cand = m.get("candidate")
    is_live = cand is None
    if not (cand is None or isinstance(cand, int)):
        bad("candidate must be an int or null (live)")
    fm_cand = fm.get("candidate")
    if (fm_cand is None) != is_live or (fm_cand is not None and str(cand) != fm_cand):
        bad(f"candidate {cand!r} differs from frontmatter candidate {fm_cand!r}")

    ids = get(m, "ids", dict, "")
    caps = get(ids, "caps", list, "ids.")
    reqs = get(ids, "reqs", list, "ids.")
    journeys = get(ids, "journeys", list, "ids.")
    contracts = get(ids, "contracts", list, "ids.")
    oqs = get(ids, "open_questions", list, "ids.")
    assumptions = get(m, "assumptions", list, "")
    decisions = get(m, "decisions", list, "")

    def idset(items, key="id"):
        return {x[key] if isinstance(x, dict) else x for x in items
                if (isinstance(x, dict) and isinstance(x.get(key), str)) or isinstance(x, str)}

    declared = {"caps": idset(caps), "reqs": idset(reqs), "journeys": idset(journeys),
                "contracts": idset(contracts), "open_questions": idset(oqs),
                "assumptions": idset(assumptions), "decisions": idset(decisions)}
    defined = set().union(*declared.values())

    prose = body.split("## manifest", 1)[0]
    prose_defined = set(DEF_ROW.findall(prose))
    for kind, key in KINDS.items():
        p = {i for i in prose_defined if i.startswith(kind + "-")}
        if p != declared[key]:
            errs.append(f"manifest-drift: {key} prose {sorted(p)} vs manifest {sorted(declared[key])}")

    external = {mm.start(1) for mm in EXTERNAL.finditer(prose)}
    for mm in SHORT_EXTERNAL.finditer(prose):
        errs.append(f"unqualified-external-id: {mm.group(0)!r}")
        external.add(mm.start(1))
    for mm in ID.finditer(prose):
        if mm.start() not in external and mm.group(0) not in defined:
            errs.append(f"dangling-id: {mm.group(0)} (prose line ~{prose[:mm.start()].count(chr(10)) + 1})")

    def ref(v, what: str) -> None:
        if isinstance(v, str) and ID.fullmatch(v) and v not in defined:
            errs.append(f"dangling-id: {v} ({what})")

    for c in caps:
        if not isinstance(c, dict):
            continue
        if not any(isinstance(r, dict) and r.get("cap") == c.get("id") for r in reqs):
            errs.append(f"uncovered-cap: {c.get('id')} has no REQ")
        js = c.get("journeys") or []
        if not js:
            errs.append(f"uncovered-cap: {c.get('id')} has no journey")
        for j in js:
            ref(j, f"{c.get('id')}.journeys")
    for r in reqs:
        if not isinstance(r, dict):
            continue
        ref(r.get("cap"), f"{r.get('id')}.cap")
        if r.get("evidence") not in EVIDENCE:
            bad(f"{r.get('id')}.evidence {r.get('evidence')!r} not in {sorted(EVIDENCE)}")
        for j in r.get("journeys") or []:
            ref(j, f"{r.get('id')}.journeys")

    neg = get(m, "negative_paths", dict, "")
    for c in declared["caps"]:
        row = neg.get(c)
        if not isinstance(row, dict):
            errs.append(f"negative-path-gap: {c} has no negative_paths entry")
            continue
        for cat in NEG:
            v = row.get(cat)
            if cat == "waiting" and isinstance(v, dict):
                ref(v.get("req"), f"{c}.waiting")
                if blank(v.get("bound")):
                    errs.append(f"negative-path-gap: {c} waiting has no bound")
            elif isinstance(v, str) and v.lower().startswith("n/a:") and len(v) > 5:
                continue
            elif isinstance(v, str) and ID.fullmatch(v):
                ref(v, f"{c}.{cat}")
            else:
                errs.append(f"negative-path-gap: {c} {cat} needs a REQ id or 'n/a: why'")

    oq_ids = []
    for q in oqs:
        if not isinstance(q, dict) or blank(q.get("owner")) or not isinstance(q.get("blocking"), bool) \
                or blank(q.get("required_by")) or blank(q.get("default")):
            bad(f"open question {q!r} needs id, owner, blocking, required_by, default")
        oq_ids.append(q)

    for d in decisions:
        if not isinstance(d, dict):
            continue
        src = d.get("source_stage")
        if src not in SOURCES:
            bad(f"{d.get('id')}.source_stage {src!r} not in {sorted(SOURCES)}")
        elif src in ("outline", "readiness") and not (isinstance(d.get("q"), str) and Q.match(d["q"])):
            errs.append(f"decision-without-question: {d.get('id')} from {src} names no Q id")
    outline_qs = get(m, "outline_questions", list, "")
    carried = {d.get("q") for d in decisions if isinstance(d, dict) and d.get("source_stage") == "outline"}
    for q in outline_qs:
        if q not in carried:
            errs.append(f"outline-answer-lost: outline {q} has no decision")

    for a in assumptions:
        if not isinstance(a, dict):
            continue
        aid = a.get("id")
        ev, status = a.get("evidence"), a.get("status")
        cb = a.get("confirm_by") if isinstance(a.get("confirm_by"), dict) else {}
        stage = cb.get("stage")
        if ev not in A_EVIDENCE:
            bad(f"{aid}.evidence {ev!r} not in {sorted(A_EVIDENCE)}")
        if status not in A_STATUS:
            bad(f"{aid}.status {status!r} not in {sorted(A_STATUS)}")
        elif status != "open" and blank(a.get("status_note")):
            bad(f"{aid} is {status} without status_note")
        if not isinstance(a.get("kills_shape"), bool):
            bad(f"{aid}.kills_shape must be true or false")
        if ev == "none" and (blank(cb.get("who")) or stage not in STAGES):
            errs.append(f"assumption-without-confirm: {aid}")
            continue
        if cb and stage not in STAGES:
            bad(f"{aid}.confirm_by.stage {stage!r} not in {STAGES}")
        if a.get("kills_shape") is True and ev == "none" and status == "open" \
                and stage not in ("promote", "prd-gate", "spike"):
            errs.append(f"kill-assumption-after-gate: {aid} kills the shape but is confirmed at {stage}")
        if status == "open" and ((is_live and stage == "promote")
                                 or (gate == "prd" and stage in ("promote", "prd-gate"))):
            errs.append(f"assumption-open-at-gate: {aid} due by {stage} is open")

    sm = get(m, "success", dict, "")
    if sm.get("counted_by") not in COUNTED_BY:
        bad(f"success.counted_by {sm.get('counted_by')!r} not in {sorted(COUNTED_BY)}")
    elif sm["counted_by"] != "actor":
        errs.append("success-is-output: success counts what the system does; count what the actor does")
    for k in ("counted", "threshold", "window"):
        if blank(sm.get(k)):
            bad(f"success.{k} is empty")
    lands = sm.get("lands_in")
    if not (lands == "pm-notes" or (isinstance(lands, str) and lands in declared["contracts"])):
        errs.append(f"bad-destination: success.lands_in {lands!r} is not a defined CTR or pm-notes")

    nfr = get(m, "nfr", dict, "")
    areas = nfr.get("areas") if isinstance(nfr.get("areas"), dict) else {}
    for a in AREAS:
        if areas.get(a) not in AREA_V:
            bad(f"nfr.areas.{a} {areas.get(a)!r} not in {sorted(AREA_V)}")

    for f in get(m, "data_flows", list, ""):
        if not isinstance(f, dict):
            bad(f"data_flows entry {f!r} must be an object")
            continue
        what = f.get("data")
        if blank(what) or blank(f.get("who_can_see")) or blank(f.get("retention")):
            bad(f"data_flows {what!r} needs data, who_can_see, retention")
        if f.get("to") not in DATA_TO:
            bad(f"data_flows {what!r} to {f.get('to')!r} not in {sorted(DATA_TO)}")
        if f.get("basis") not in BASIS:
            bad(f"data_flows {what!r} basis {f.get('basis')!r} not in {sorted(BASIS)}")
        if f.get("decision") not in declared["decisions"]:
            errs.append(f"data-flow-undecided: {what!r} to {f.get('to')} has no decision")
    for u in get(m, "untrusted_input", list, ""):
        if not isinstance(u, dict):
            bad(f"untrusted_input entry {u!r} must be an object")
            continue
        if blank(u.get("input")) or blank(u.get("used_where")):
            bad(f"untrusted_input {u.get('input')!r} needs input and used_where")
        if u.get("handling") not in HANDLING:
            bad(f"untrusted_input {u.get('input')!r} handling {u.get('handling')!r} not in {sorted(HANDLING)}")
        if u.get("decision") not in declared["decisions"]:
            errs.append(f"input-undecided: {u.get('input')!r} has no decision")

    for a in get(m, "adjacent", list, ""):
        eff = a.get("effect") if isinstance(a, dict) else None
        if eff not in EFFECTS:
            bad(f"adjacent effect {eff!r} not in {sorted(EFFECTS)}")
        elif eff != "stands":
            if a.get("decision") not in declared["decisions"]:
                errs.append(f"adjacent-undecided: {a.get('prd')} is {eff} with no decision")
    for e in get(m, "exposures", list, ""):
        if not isinstance(e, dict) or e.get("decision") not in declared["decisions"]:
            errs.append(f"exposure-undecided: {e.get('what') if isinstance(e, dict) else e!r} has no decision")

    ch = get(m, "challenge", dict, "")
    missing = [c for c in ("C1", "C2", "C3", "C4", "C5", "C6", "C7") if ch.get(c) not in VERDICTS]
    if missing:
        errs.append(f"missing-challenge: {', '.join(missing)}")

    if (m.get("supersedes") or None) != (fm.get("supersedes") or None):
        errs.append(f"missing-supersedes: manifest {m.get('supersedes')!r} vs frontmatter {fm.get('supersedes')!r}")

    lines = [l for l in secs.get("summary", "").splitlines() if l.strip()]
    if len(lines) > 10:
        errs.append(f"summary-too-long: {len(lines)} lines (max 10)")

    promote = m.get("promote")
    if is_live:
        if not isinstance(promote, dict):
            bad("live PRD needs a promote block")
        else:
            if blank(promote.get("why")):
                errs.append("promote-why-empty: promote.why is empty")
            chosen, rec = promote.get("chosen_n"), promote.get("readiness_recommended")
            answers = promote.get("answers") if isinstance(promote.get("answers"), list) else []
            for ans in answers:
                if not isinstance(ans, dict) or blank(ans.get("reason_id")) or blank(ans.get("response")):
                    errs.append(f"promote-why-empty: answer {ans!r} needs reason_id and response")
            if isinstance(rec, int) and chosen != rec and not answers:
                errs.append(f"override-unanswered: chose n={chosen} over recommended n={rec} with no answers")
            report = path.resolve().parent.parent / "readiness" / own / "report.md"
            if report.is_file():          # readiness drops at the prd gate; check while it exists
                rm, _ = manifest(sections(report.read_text(encoding="utf-8")))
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
    elif promote is not None:
        bad("a candidate has no promote block")

    for r in get(m, "read", list, ""):
        pats = [p.replace("{own}", own) for p in READ_ALLOWED]
        if not isinstance(r, str) or not any(fnmatch.fnmatch(r, p) for p in pats):
            errs.append(f"borrowed-answer: read {r!r} is outside the read scope")

    return list(dict.fromkeys(errs))


def cross_prd(path: Path) -> tuple[list[str], list[str]]:
    root, own = initiative_of(path)
    secs = sections(path.read_text(encoding="utf-8"))
    m, _ = manifest(secs)
    if m is None or not root.is_dir():
        return [], []
    touched = {a.get("prd") for a in m.get("adjacent") or [] if isinstance(a, dict)} - {m.get("supersedes")}
    errs, warns = [], []
    for other in sorted(list(root.glob("INIT-*.md")) + list(root.glob("INIT-*/*.md"))):
        _, oid = initiative_of(other)
        if oid == own:
            continue
        om, _ = manifest(sections(other.read_text(encoding="utf-8")))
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
        if errs:
            bad += 1
            print(f"FAIL  {arg}")
            for e in errs:
                print(f"      {e}")
        else:
            print(f"PASS  {arg}")
        for w in warns:
            print(f"WARN  {arg}\n      {w}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
