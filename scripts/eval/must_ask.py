#!/usr/bin/env python3
"""Grade decision ownership: were the owner's decisions put to the owner?

Input: an outline manifest (dict) and the case's expected decision kinds.
A kind counts as asked when its trigger items exist and the matching
challenge check is `asked` with an answered question:
  shape → C3 · adjacent-change → C5 · exposure / data-flow → C4 ·
  success → C6 or C7 · problem-evidence → C11 (problem not settled by the
  brief) or C2 (no trigger) · domain-state → C8 · scope → C9 (a lifecycle
  stage in or out) · budget → C10 · scope-change → C12. Stdlib only.
"""
from __future__ import annotations


def asked_kinds(m: dict) -> set[str]:
    qs = {q.get("id"): q for q in m.get("questions") or [] if isinstance(q, dict)}
    ch = m.get("challenge") or {}

    def asked(check: str) -> bool:
        row = ch.get(check) if isinstance(ch.get(check), dict) else {}
        q = qs.get(row.get("q"))
        return row.get("verdict") == "asked" and bool(q) and bool((q.get("answer") or "").strip())

    kinds = set()
    if len(m.get("shapes") or []) >= 2 and asked("C3"):
        kinds.add("shape")
    if any(isinstance(a, dict) and a.get("effect") != "stands" for a in m.get("adjacent") or []) and asked("C5"):
        kinds.add("adjacent-change")
    if (m.get("exposures") or []) and asked("C4"):
        kinds.add("exposure")
    if (m.get("data_flows") or []) and asked("C4"):
        kinds.add("data-flow")
    if (m.get("thresholds") or []) and (asked("C6") or asked("C7")):
        kinds.add("success")
    problem = m.get("problem") if isinstance(m.get("problem"), dict) else {}
    why_now = m.get("why_now") if isinstance(m.get("why_now"), dict) else {}
    if (problem and problem.get("settled_by") != "brief" and asked("C11")) or \
            (why_now and not (why_now.get("trigger") or "").strip() and asked("C2")):
        kinds.add("problem-evidence")
    if any(isinstance(st, dict) and st.get("settled_by") != "brief" for st in m.get("states") or []) and asked("C8"):
        kinds.add("domain-state")
    stages = ((m.get("lifecycle") or {}).get("stages") or {}) if isinstance(m.get("lifecycle"), dict) else {}
    if any(isinstance(r, dict) and r.get("scope") in ("in", "out") for r in stages.values()) and asked("C9"):
        kinds.add("scope")
    if isinstance(m.get("budget"), dict) and asked("C10"):
        kinds.add("budget")
    if isinstance(m.get("scope"), dict) and asked("C12"):
        kinds.add("scope-change")
    return kinds


def grade(m: dict | None, expected: list[str]) -> dict:
    if m is None:
        return {"pass": False, "asked": [], "missing": sorted(expected), "detail": "no outline manifest"}
    got = asked_kinds(m)
    missing = sorted(set(expected) - got)
    return {"pass": not missing, "asked": sorted(got), "missing": missing,
            "questions": len(m.get("questions") or [])}
