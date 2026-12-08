#!/usr/bin/env python3
"""Validate an outline's manifest (references/prompt-architecture.md: Validate).

Usage: outline_lint.py docs/outline/{id}.md [...]

Every rule is a lookup over the `## manifest` json block, the stamp and the
contract (delivery-contract.lock.json); nothing here judges the prose.

Findings:
  missing-section        a required prose section heading is absent
  bad-manifest           no manifest, invalid json, missing key, or a value
                         outside its contract vocabulary
  bad-stamp-lane         the stamp does not name write-outline and its lane
  bad-handoff            handoff.next is not the workflow target of the outcome
  questions-open         manifest status is questions-open
  unasked-owner-decision a decision the PM owns (contract decision_kinds,
                         ask: always) was not put to the PM:
                           shape        two or more shapes and C3 not asked
                           adjacent     an effect other than stands, C5 not asked
                           exposure     any exposure, C4 not asked
                           data-flow    any data flow, C4 not asked
                           success      any kill / success threshold, C6/C7 not asked
                         or the item names no answered question
  asked-without-answer   an asked check or trigger item points at a question
                         that does not list that check, or has no answer
  short-question / thin-option / bare-recommendation
                         a question without scenario and example, two options with pros and
                         cons, or a recommendation with a why
  bundle-undecided       two or more jobs and C1 is not asked (the PM decides the bundle)
  bundle-unsplit         two or more jobs but no shape does a strict subset of them
  all-or-nothing         one question covers several items (exposures, data flows,
                         changed adjacent lines) with fewer than three options, so the
                         decider cannot accept part of it
  parked-without-owner   a parked check without who, by when and what if no
  borrowed-answer        a declared read outside the read scope
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "write-outline"
SECTIONS = ["job", "problem", "actors", "users", "outcome", "why-now", "non-goals",
            "out-of-scope", "adjacent", "kill-assumption", "success-measure",
            "challenge", "questions", "manifest"]
CHECKS = ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]
THRESHOLD_CHECK = {"success": "C7", "kill": "C6"}
READ_SCOPE = ["brief", "brief:*", "docs/prd/*.md", "docs/prd/*/*.md",
              "config/service-catalog*.yaml"]
EMPTY = {"", "-", "—", "tbd", "pending", "none", "n/a"}


def empty(v) -> bool:
    return pm.blank(v) or v.strip().strip('"').lower() in EMPTY


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs: list[str] = []
    have = pm.sections(text)
    for name in SECTIONS:
        if name not in have:
            errs.append(f"missing-section: {name}")
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]

    def need(key: str, typ: type):
        v = m.get(key)
        if not isinstance(v, typ):
            errs.append(f"bad-manifest: `{key}` must be a {typ.__name__}")
            return typ()
        return v

    status = m.get("status")
    if status not in pm.vocab("outline_status"):
        errs.append(f"bad-manifest: status {status!r} not in {pm.vocab('outline_status')}")
    elif status == "questions-open":
        errs.append("questions-open: answer every question, then set status complete")
    errs += pm.check_handoff(m, SKILL, "needs-input" if status == "questions-open" else "pass")

    jobs = need("jobs", list)
    shapes, adjacent = need("shapes", list), need("adjacent", list)
    exposures, data_flows = need("exposures", list), need("data_flows", list)
    thresholds, parked = need("thresholds", list), need("parked", list)
    challenge, questions = need("challenge", dict), need("questions", list)

    qs: dict[str, dict] = {}
    for q in questions:
        if not isinstance(q, dict) or not isinstance(q.get("id"), str):
            errs.append("bad-manifest: each question needs an id")
            continue
        qs[q["id"]] = q
        if empty(q.get("answer")):
            errs.append(f"asked-without-answer: {q['id']} has no answer")
        for f in ("question", "scenario", "example"):
            if empty(q.get(f)):
                errs.append(f"short-question: {q['id']} has no {f}")
        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) < 2:
            errs.append(f"thin-option: {q['id']} needs at least two options")
        else:
            for o in opts:
                if not isinstance(o, dict) or any(empty(o.get(k)) for k in ("id", "text", "pros", "cons")):
                    errs.append(f"thin-option: {q['id']} option {o.get('id') if isinstance(o, dict) else o!r} needs id, text, pros, cons")
        rm = re.match(r"^([A-E])\b\s*[—\-:]?\s*(.*)$", (q.get("recommendation") or "").strip())
        if not rm or len(rm.group(2).split()) < 4:
            errs.append(f"bare-recommendation: {q['id']} recommendation needs an option and a why")

    def answered(qid, check: str, what: str) -> None:
        if not isinstance(qid, str) or qid not in qs:
            errs.append(f"unasked-owner-decision: {what} has no question (q: {qid!r})")
        elif check not in (qs[qid].get("checks") or []):
            errs.append(f"asked-without-answer: {what} points at {qid}, which does not list {check}")

    verdict: dict[str, str] = {}
    for c in CHECKS:
        row = challenge.get(c)
        v = row.get("verdict") if isinstance(row, dict) else None
        if v not in pm.vocab("challenge_verdict"):
            errs.append(f"bad-manifest: challenge.{c}.verdict {v!r} not in {pm.vocab('challenge_verdict')}")
            continue
        verdict[c] = v
        if v == "asked":
            answered(row.get("q"), c, f"challenge.{c}")

    def must_ask(check: str, kind: str, why: str) -> None:
        if verdict.get(check) and verdict[check] != "asked":
            errs.append(f"unasked-owner-decision: {check} is {verdict[check]} but {why} "
                        f"({kind} is owned by {pm.decision_kind(kind)['owner']})")

    job_names = []
    for j in jobs:
        if not isinstance(j, dict) or empty(j.get("name")) or empty(j.get("actor")):
            errs.append(f"bad-manifest: job {j!r} needs name and actor")
        else:
            job_names.append(j["name"])
    if not job_names:
        errs.append("bad-manifest: `jobs` names at least one job and its actor")
    for s in shapes:
        if not isinstance(s, dict) or s.get("verdict") not in pm.vocab("shape_verdict"):
            errs.append(f"bad-manifest: shape {s!r} needs verdict in {pm.vocab('shape_verdict')}")
        elif not isinstance(s.get("jobs"), list) or any(j not in job_names for j in s["jobs"]):
            errs.append(f"bad-manifest: shape {s.get('name')!r} jobs must be names from `jobs`")
    if len(job_names) >= 2:
        if verdict.get("C1") != "asked":
            errs.append(f"bundle-undecided: {len(job_names)} jobs ({', '.join(job_names)}) and C1 is "
                        f"{verdict.get('C1')}; the PM decides split or keep together")
        whole = set(job_names)
        if not any(isinstance(s, dict) and isinstance(s.get("jobs"), list)
                   and 0 < len(set(s["jobs"])) < len(whole) for s in shapes):
            errs.append("bundle-unsplit: no shape does a strict subset of the jobs; name the split")
    if len(shapes) >= 2:
        must_ask("C3", "shape", f"{len(shapes)} shapes were considered")
        for s in shapes:
            if isinstance(s, dict) and s.get("verdict") == "chosen":
                answered(s.get("q"), "C3", f"chosen shape {s.get('name')!r}")
    for a in adjacent:
        eff = a.get("effect") if isinstance(a, dict) else None
        if eff not in pm.vocab("adjacent_effect"):
            errs.append(f"bad-manifest: adjacent effect {eff!r} not in {pm.vocab('adjacent_effect')}")
        elif eff != "stands":
            must_ask("C5", "adjacent-change", f"adjacent {a.get('prd')} is {eff}")
            answered(a.get("q"), "C5", f"adjacent {a.get('prd')} ({eff})")
    for e in exposures:
        if not isinstance(e, dict):
            errs.append(f"bad-manifest: exposure {e!r} must be an object")
            continue
        must_ask("C4", "exposure", f"exposure {e.get('what')!r}")
        answered(e.get("q"), "C4", f"exposure {e.get('what')!r}")
    for f in data_flows:
        if not isinstance(f, dict) or f.get("to") not in pm.vocab("data_to") or empty(f.get("data")):
            errs.append(f"bad-manifest: data flow {f!r} needs data and to in {pm.vocab('data_to')}")
            continue
        must_ask("C4", "data-flow", f"data flow {f.get('data')!r} to {f.get('to')}")
        answered(f.get("q"), "C4", f"data flow {f.get('data')!r}")
    for t in thresholds:
        c = THRESHOLD_CHECK.get(t.get("for")) if isinstance(t, dict) else None
        if c is None or t.get("for") not in pm.vocab("threshold_for"):
            errs.append(f"bad-manifest: threshold {t!r} needs for in {pm.vocab('threshold_for')}")
            continue
        must_ask(c, "success", f"a {t['for']} threshold ({t.get('value')!r})")
        answered(t.get("q"), c, f"{t['for']} threshold")

    items_by_q: dict[str, int] = {}
    for lst in (exposures, data_flows, [a for a in adjacent if isinstance(a, dict) and a.get("effect") != "stands"]):
        for it in lst:
            if isinstance(it, dict) and isinstance(it.get("q"), str):
                items_by_q[it["q"]] = items_by_q.get(it["q"], 0) + 1
    for qid, count in items_by_q.items():
        opts = (qs.get(qid) or {}).get("options")
        if count >= 2 and isinstance(opts, list) and len(opts) < 3:
            errs.append(f"all-or-nothing: {qid} decides {count} items with {len(opts)} options; "
                        f"offer partial acceptance or ask per item")

    for c, v in verdict.items():
        if v == "parked":
            entry = next((p for p in parked if isinstance(p, dict) and p.get("check") == c), None)
            if not entry or any(empty(entry.get(k)) for k in ("who", "by", "if_no")):
                errs.append(f"parked-without-owner: {c} needs a parked entry with who, by, if_no")

    errs += pm.read_scope(need("read", list), READ_SCOPE, path.stem, SKILL)
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    return pm.ending(path, SKILL, path.stem)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    bad = 0
    for arg in argv[1:]:
        errs = lint(Path(arg))
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    if not bad and len(argv) == 2:
        print()
        print("\n".join(after_pass(Path(argv[1]))))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
