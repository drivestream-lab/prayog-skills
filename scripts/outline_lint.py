#!/usr/bin/env python3
"""Validate an outline's manifest (references/prompt-architecture.md: Validate).

Usage: outline_lint.py docs/outline/{id}.md [...]

The outline ends with `## manifest` holding one fenced json block. Every rule
is a lookup over that manifest; nothing here judges the prose (that is the
judge's job). Findings:

  missing-section        a required prose section heading is absent
  bad-manifest           no manifest, invalid json, missing key, or a value
                         outside its vocabulary
  questions-open         manifest status is questions-open
  decided-for-pm         a must-ask trigger fired but its check is not asked:
                           C3  two or more shapes
                           C5  an adjacent entry whose effect is not stands
                           C4  any exposure or data flow
                           C6/C7 any kill / success threshold
                         or a trigger item has no question
  asked-without-answer   an asked check, or a trigger item, points at a question
                         that does not list that check, or has no answer
  parked-without-owner   a parked check without a parked entry naming who, by
                         when, and what happens if no
  borrowed-answer        a declared read outside the read scope
  short-question / thin-option / bare-recommendation
                         a question without scenario, two options with pros and
                         cons, or a recommendation with a why
                         (references/question-message.md)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import fnmatch
import json
import re
import sys
from pathlib import Path

SECTIONS = [
    "job", "problem", "actors", "users", "outcome", "why-now", "non-goals",
    "out-of-scope", "adjacent", "kill-assumption", "success-measure",
    "challenge", "questions", "manifest",
]
CHECKS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
VERDICTS = {"settled", "asked", "parked"}
STATUS = {"complete", "questions-open"}
EFFECTS = {"stands", "reversed", "reversed-in-part", "amended", "read-as", "replaced"}
SHAPE_VERDICTS = {"chosen", "not-chosen"}
THRESHOLD_FOR = {"success": "C7", "kill": "C6"}
DATA_TO = {"client-storage", "server-store", "log", "address", "third-party", "other-repo"}
READ_ALLOWED = [
    "brief", "brief:*",
    "docs/prd/INIT-*.md",          # live PRDs (C5)
    "docs/prd/INIT-*/*.md",        # in-flight candidates, conflicts only
    "config/service-catalog*.yaml",
]
EMPTY = {"", "-", "—", "tbd", "pending", "none", "n/a"}


def sections(text: str) -> set[str]:
    return {m.group(1).strip().lower() for m in re.finditer(r"^##\s+(.+?)\s*$", text, re.M)}


def manifest(text: str) -> tuple[dict | None, str]:
    m = re.search(r"^##\s+manifest\s*$.*?```json\s*\n(.*?)\n```", text, re.M | re.S)
    if not m:
        return None, "no ```json block under ## manifest"
    try:
        data = json.loads(m.group(1))
    except json.JSONDecodeError as e:
        return None, f"invalid json ({e.msg} at line {e.lineno})"
    if not isinstance(data, dict):
        return None, "manifest is not a json object"
    return data, ""


def blank(v) -> bool:
    return not isinstance(v, str) or v.strip().strip('"').lower() in EMPTY


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs: list[str] = []
    have = sections(text)
    for name in SECTIONS:
        if name not in have:
            errs.append(f"missing-section: {name}")

    m, why = manifest(text)
    if m is None:
        errs.append(f"bad-manifest: {why}")
        return errs

    def need(key: str, typ: type):
        v = m.get(key)
        if not isinstance(v, typ):
            errs.append(f"bad-manifest: `{key}` must be a {typ.__name__}")
            return typ()
        return v

    status = m.get("status")
    if status not in STATUS:
        errs.append(f"bad-manifest: status {status!r} not in {sorted(STATUS)}")
    elif status == "questions-open":
        errs.append("questions-open: answer every question, then set status complete")

    shapes = need("shapes", list)
    adjacent = need("adjacent", list)
    exposures = need("exposures", list)
    data_flows = need("data_flows", list)
    thresholds = need("thresholds", list)
    parked = need("parked", list)
    reads = need("read", list)
    challenge = need("challenge", dict)
    questions = need("questions", list)

    qs: dict[str, dict] = {}
    for q in questions:
        if not isinstance(q, dict) or not isinstance(q.get("id"), str):
            errs.append("bad-manifest: each question needs an id")
            continue
        qs[q["id"]] = q
        if blank(q.get("answer")):
            errs.append(f"asked-without-answer: {q['id']} has no answer")
        for f in ("question", "scenario"):
            if blank(q.get(f)):
                errs.append(f"short-question: {q['id']} has no {f}")
        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) < 2:
            errs.append(f"thin-option: {q['id']} needs at least two options")
        else:
            for o in opts:
                if not isinstance(o, dict) or any(blank(o.get(k)) for k in ("id", "text", "pros", "cons")):
                    errs.append(f"thin-option: {q['id']} option {o.get('id') if isinstance(o, dict) else o!r} needs id, text, pros, cons")
        rec = q.get("recommendation") if isinstance(q.get("recommendation"), str) else ""
        rm = re.match(r"^([A-E])\b\s*[—\-:]?\s*(.*)$", rec.strip())
        if not rm or len(rm.group(2).split()) < 4:
            errs.append(f"bare-recommendation: {q['id']} recommendation needs an option and a why")

    def answered(qid, check: str, what: str) -> None:
        if not isinstance(qid, str) or qid not in qs:
            errs.append(f"decided-for-pm: {what} has no question (q: {qid!r})")
            return
        if check not in (qs[qid].get("checks") or []):
            errs.append(f"asked-without-answer: {what} points at {qid}, which does not list {check}")

    verdict: dict[str, str] = {}
    for c in CHECKS:
        row = challenge.get(c)
        v = row.get("verdict") if isinstance(row, dict) else None
        if v not in VERDICTS:
            errs.append(f"bad-manifest: challenge.{c}.verdict {v!r} not in {sorted(VERDICTS)}")
            continue
        verdict[c] = v
        if v == "asked":
            answered(row.get("q"), c, f"challenge.{c}")

    def must_ask(c: str, why: str) -> None:
        if verdict.get(c) and verdict[c] != "asked":
            errs.append(f"decided-for-pm: {c} is {verdict[c]} but {why}")

    for s in shapes:
        if not isinstance(s, dict) or s.get("verdict") not in SHAPE_VERDICTS:
            errs.append(f"bad-manifest: shape {s!r} needs verdict in {sorted(SHAPE_VERDICTS)}")
    if len(shapes) >= 2:
        must_ask("C3", f"{len(shapes)} shapes were considered (the PM picks the shape)")
        for s in shapes:
            if isinstance(s, dict) and s.get("verdict") == "chosen":
                answered(s.get("q"), "C3", f"chosen shape {s.get('name')!r}")

    for a in adjacent:
        eff = a.get("effect") if isinstance(a, dict) else None
        if eff not in EFFECTS:
            errs.append(f"bad-manifest: adjacent effect {eff!r} not in {sorted(EFFECTS)}")
        elif eff != "stands":
            must_ask("C5", f"adjacent {a.get('prd')} is {eff}")
            answered(a.get("q"), "C5", f"adjacent {a.get('prd')} ({eff})")

    for e in exposures:
        if not isinstance(e, dict):
            errs.append(f"bad-manifest: exposure {e!r} must be an object")
            continue
        must_ask("C4", f"exposure {e.get('what')!r} for {e.get('who')!r}")
        answered(e.get("q"), "C4", f"exposure {e.get('what')!r}")

    for f in data_flows:
        if not isinstance(f, dict) or f.get("to") not in DATA_TO or blank(f.get("data")):
            errs.append(f"bad-manifest: data flow {f!r} needs data and to in {sorted(DATA_TO)}")
            continue
        must_ask("C4", f"data flow {f.get('data')!r} to {f.get('to')}")
        answered(f.get("q"), "C4", f"data flow {f.get('data')!r}")

    for t in thresholds:
        c = THRESHOLD_FOR.get(t.get("for")) if isinstance(t, dict) else None
        if c is None:
            errs.append(f"bad-manifest: threshold {t!r} needs for in {sorted(THRESHOLD_FOR)}")
            continue
        must_ask(c, f"a {t['for']} threshold ({t.get('value')!r}) comes from the PM")
        answered(t.get("q"), c, f"{t['for']} threshold")

    for c, v in verdict.items():
        if v != "parked":
            continue
        entry = next((p for p in parked if isinstance(p, dict) and p.get("check") == c), None)
        if not entry or any(blank(entry.get(k)) for k in ("who", "by", "if_no")):
            errs.append(f"parked-without-owner: {c} needs a parked entry with who, by, if_no")

    for r in reads:
        if not isinstance(r, str) or not any(fnmatch.fnmatch(r, pat) for pat in READ_ALLOWED):
            errs.append(f"borrowed-answer: read {r!r} is outside the read scope")

    return list(dict.fromkeys(errs))


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        if errs:
            bad += 1
            print(f"FAIL  {arg}")
            for e in errs:
                print(f"      {e}")
        else:
            print(f"PASS  {arg}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
