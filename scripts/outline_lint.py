#!/usr/bin/env python3
"""Mechanical outline checks for write-outline (and write-prd's input gate).

Usage: outline_lint.py docs/outline/{id}.md [...]

Fails on:
  missing-section        a required outline section heading is absent
  missing-challenge      a C1–C7 row is absent or has no verdict
  decided-for-pm         a must-ask trigger fired but its check is not `asked`.
                         Triggers are read from structured fields, not prose:
                           C3  the job shapes table has two or more rows
                           C5  an `adjacent` row whose effect is not `stands`
                           C4  any row in the `exposures` table
                           C6/C7 a threshold whose `threshold-source` is not `PM (Q{n})`
                         and a challenge row that declares `trigger: no` when the
                         fields say yes
  bad-field              an adjacent effect outside the vocabulary, or a section
                         with a number but no `threshold-source:` line
  asked-without-answer   an `asked` check has no question in `questions`, or that
                         question's answer is empty
  questions-open         frontmatter has `status: questions-open`
  borrowed-answer        cites another initiative that is not a live PRD outside
                         adjacent / challenge / questions, or cites a walk paper,
                         transcript or _compare
  parked-without-owner   a `parked` row lacks who, by when, or what if no
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SECTIONS = [
    "job", "problem", "actors", "users", "outcome", "why-now", "non-goals",
    "out-of-scope", "adjacent", "exposures", "kill-assumption", "success-measure",
    "challenge", "questions",
]
EFFECTS = {"stands", "reversed", "reversed-in-part", "amended", "read-as", "replaced"}
PM_SOURCE = re.compile(r"^PM\s*\(Q\d+\)", re.I)
VERDICTS = ("settled", "asked", "parked")
NUMBER = re.compile(r"\d+\s*%|\b\d+\s*/\s*\d+\b|≥\s*\d|\b\d+\b")
INIT = re.compile(r"\bINIT-[A-Z0-9]+-\d{3}\b")
FORBIDDEN_SRC = re.compile(r"_compare/|agent-transcripts|docs/readiness/|docs/outline/INIT-", re.I)
EMPTY = {"", "—", "-", "tbd", "pending", "none", "n/a"}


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


def table_rows(body: str) -> list[list[str]]:
    rows = []
    for line in body.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*:?-", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def questions(body: str) -> dict[str, dict[str, str]]:
    """### Q{n} blocks → {Qn: {checks, answer, ...}}."""
    out: dict[str, dict[str, str]] = {}
    for m in re.finditer(r"^###\s+(Q\d+)\b.*?$(.*?)(?=^###\s+Q\d+|\Z)", body, re.M | re.S):
        fields = {}
        for f in re.finditer(r"^-[ \t]*([a-z-]+):[ \t]*(.*)$", m.group(2), re.M):
            fields[f.group(1).lower()] = f.group(2).strip()
        out[m.group(1)] = fields
    return out


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = frontmatter(text)
    body = text.split("\n---\n", 1)[-1] if text.startswith("---") else text
    secs = sections(body)
    errs: list[str] = []

    if fm.get("status", "").lower() == "questions-open":
        errs.append("questions-open: status is questions-open; answer every question first")
    for name in SECTIONS:
        if name not in secs:
            errs.append(f"missing-section: {name}")

    # challenge table: Check | Trigger | Verdict | Q | Evidence
    rows = table_rows(secs.get("challenge", ""))
    header = [h.lower() for h in rows[0]] if rows else []
    ti = header.index("trigger") if "trigger" in header else None
    vi = header.index("verdict") if "verdict" in header else None
    qi = header.index("q") if "q" in header else None
    verdict: dict[str, tuple[str, str]] = {}
    declared: dict[str, str] = {}
    qref: dict[str, str] = {}
    for r in rows[1:]:
        m = re.match(r"^(C[1-7])\b", r[0]) if r else None
        if not m:
            continue
        c = m.group(1)
        v = r[vi].lower() if vi is not None and vi < len(r) else ""
        verdict[c] = (v if v in VERDICTS else "", " ".join(r))
        declared[c] = r[ti].lower() if ti is not None and ti < len(r) else ""
        qref[c] = r[qi] if qi is not None and qi < len(r) else ""
    if rows and (ti is None or vi is None or qi is None):
        errs.append("bad-field: challenge needs columns Check | Trigger | Verdict | Q | Evidence")
    for c in ("C1", "C2", "C3", "C4", "C5", "C6", "C7"):
        if c not in verdict or not verdict[c][0]:
            errs.append(f"missing-challenge: {c} row absent or has no verdict")
        elif declared.get(c) == "yes" and verdict[c][0] != "asked":
            errs.append(f"decided-for-pm: {c} declares trigger yes but verdict is {verdict[c][0]}")

    fired: dict[str, str] = {}
    shapes = [r for r in table_rows(secs.get("job", ""))[1:] if r and r[0]]
    if len(shapes) >= 2:
        fired["C3"] = f"the job shapes table has {len(shapes)} rows (the PM picks the shape)"
    adj = table_rows(secs.get("adjacent", ""))
    if adj:
        ah = [h.lower() for h in adj[0]]
        if "effect" not in ah:
            errs.append("bad-field: adjacent needs an Effect column")
        else:
            ei = ah.index("effect")
            for r in adj[1:]:
                eff = re.sub(r"[*`]", "", r[ei]).strip().lower() if ei < len(r) else ""
                if eff not in EFFECTS:
                    errs.append(f"bad-field: adjacent effect {eff!r} not in {sorted(EFFECTS)}")
                elif eff != "stands":
                    fired.setdefault("C5", f"adjacent row {r[0]!r} has effect {eff}")
    exp = [r for r in table_rows(secs.get("exposures", ""))[1:] if r and r[0]]
    if exp:
        fired["C4"] = f"exposures lists {len(exp)} row(s) ({exp[0][0][:50]!r})"
    for check, sec in (("C6", "kill-assumption"), ("C7", "success-measure")):
        body_s = secs.get(sec, "")
        src = re.search(r"^-?\s*\**threshold-source\**:\s*(.+)$", body_s, re.M | re.I)
        has_num = NUMBER.search(re.sub(r"^-?\s*\**threshold-source.*$", "", body_s, flags=re.M | re.I))
        if has_num and not src:
            errs.append(f"bad-field: {sec} holds a number but no `threshold-source:` line")
        if src and not src.group(1).strip().lower().startswith("none") and not PM_SOURCE.match(src.group(1).strip()):
            errs.append(f"decided-for-pm: {sec} threshold-source is {src.group(1).strip()!r}; a threshold comes from the PM (Q{{n}}), who may say 'use your number'")
        elif src and PM_SOURCE.match(src.group(1).strip()):
            fired.setdefault(check, f"{sec} threshold came from the PM")
        elif has_num and not src:
            fired[check] = f"{sec} holds a number with no PM source"
    for c, why in fired.items():
        v = verdict.get(c, ("", ""))[0]
        if v and v != "asked":
            errs.append(f"decided-for-pm: {c} is {v} but {why}")
        elif declared.get(c) == "no":
            errs.append(f"decided-for-pm: {c} declares trigger no but {why}")

    qs = questions(secs.get("questions", ""))
    covered: dict[str, str] = {}
    for q, f in qs.items():
        for c in re.findall(r"C[1-7]", f.get("checks", "")):
            covered.setdefault(c, q)
        ans = f.get("answer", "").strip().strip('"').lower()
        if ans in EMPTY:
            errs.append(f"asked-without-answer: {q} has no answer")
    for c, (v, row) in verdict.items():
        if v != "asked":
            continue
        cited = [q for q in re.findall(r"\bQ\d+\b", qref.get(c, "") + " " + row) if q in qs]
        cited_ok = any(not qs[q].get("checks") for q in cited)
        if not (c in covered or cited_ok):
            errs.append(f"asked-without-answer: {c} is asked but no question in `questions` covers it")

    for r in table_rows(secs.get("challenge", "")):
        if r and re.match(r"^C[1-7]\b", r[0]) and any(c.lower() == "parked" for c in r[1:]):
            row = " ".join(r)
            has_by = re.search(r"\bby\b|\bbefore\b", row, re.I)
            has_no = re.search(r"\bif (the answer is )?(no|not|false|refused)\b|\bif .{0,20}\bno\b", row, re.I)
            if not (has_by and has_no):
                errs.append(f"parked-without-owner: {r[0]} needs who, by when, and what if no")

    own = path.stem
    prd_root = path.resolve().parent.parent / "prd"
    live = {p.stem for p in prd_root.glob("INIT-*.md")} if prd_root.is_dir() else set()
    for name, sec in secs.items():
        if name in ("adjacent", "challenge", "questions"):
            continue
        for ref in set(INIT.findall(sec)) - {own} - live:
            errs.append(f"borrowed-answer: section {name} cites {ref}, which is not a live PRD (conflicts belong in adjacent)")
    for m in FORBIDDEN_SRC.finditer(body):
        errs.append(f"borrowed-answer: cites {m.group(0)!r} (outside the read scope)")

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
