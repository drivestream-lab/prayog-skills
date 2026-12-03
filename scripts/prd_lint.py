#!/usr/bin/env python3
"""Mechanical PRD checks for write-prd / run-readiness (V5 and schema rules).

Usage: prd_lint.py [--gate prd] docs/prd/{id}.md [docs/prd/{id}/{n}.md ...]

--gate prd   also fail assumptions still open that are due by the prd gate
             (sign-gate runs this on the live PRD).

Fails on:
  dangling-id                a cited CAP/REQ/J/CTR/OQ/A/D id that is not defined
  cross-candidate-reference  "candidate N", "n=N" or a walk-time paper cited
  bare-q-source              a decisions row whose source is a bare Q{n}
  assumption-without-confirm an assumption with evidence `none` and no confirm-by
  missing-section            a schema section heading is absent
  input-shown-unsafe         visitor text is shown back but the nfr Security row
                             does not say it is shown as text, never markup
  assumption-open-at-gate    an evidence-`none` assumption due by promote (live
                             PRD) or by the prd gate (--gate prd) is still open
  assumption-without-status  assumptions table has no status column
  promote-why-empty          the promote decision's why only restates the event
  override-unanswered        promote overrode the readiness recommendation and
                             the why does not answer it
  missing-challenge          decisions lacks the C1–C7 challenge rows
  missing-supersedes         text says it replaces/supersedes INIT-… but the
                             frontmatter has no `supersedes:`
  unqualified-external-id    another PRD's id cited without its full INIT id
                             (e.g. "005 REQ-02" instead of "INIT-ORANGE-005 REQ-02")
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

SECTIONS = [
    "summary", "intent", "job", "why-now", "success-measure", "actors", "capabilities",
    "requirements", "journeys", "negative-paths", "contracts", "nfr",
    "constraints", "non-goals", "assumptions", "decisions", "seams",
    "open-questions",
]
ID = re.compile(r"\b(CAP|REQ|J|CTR|OQ|A|D)-(\d{2})\b")
DEF_ROW = re.compile(r"^\|\s*((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\s*\|", re.M)
EXTERNAL = re.compile(r"\bINIT-[A-Z0-9]+-\d{3}\s+((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b")
SHORT_EXTERNAL = re.compile(r"(?<![-\w])\d{3}\s+((?:CAP|REQ|J|CTR|OQ|A|D)-\d{2})\b")
SHOWS_INPUT = re.compile(
    r"\b(shows?|displays?|returns?)\b[^|\n]{0,80}\b(returned|typed|submitted|entered|"
    r"same characters|as typed|exactly as)\b",
    re.I,
)
SAFE_RENDER = re.compile(r"as text|never (as )?markup|not (as )?markup|escaped", re.I)
SUPERSEDE_TEXT = re.compile(r"\b(replaces|supersedes)\s+(INIT-[A-Z0-9]+-\d{3})", re.I)
EVENT_ONLY_WHY = re.compile(
    r"^(the )?(pm|product manager)\s+(named|chose|picked|promoted|selected)\b", re.I
)
CROSS = re.compile(
    r"\b(as|same as|see|per|like)\s+(candidate\s+\d|n\s*=\s*\d)"
    r"|docs/readiness/|docs/outline/|readiness log|questions\.md",
    re.I,
)


def sections(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    parts = re.split(r"^##\s+(.+?)\s*$", text, flags=re.M)
    for i in range(1, len(parts), 2):
        out[parts[i].strip().lower()] = parts[i + 1]
    return out


def table_rows(body: str) -> list[list[str]]:
    rows = []
    for line in body.splitlines():
        if line.startswith("|") and not re.match(r"^\|\s*-", line):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows


def frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    head = text.split("\n---\n", 1)[0]
    out = {}
    for line in head.splitlines()[1:]:
        if ":" in line:
            k, v = line.split(":", 1)
            out[k.strip()] = v.strip()
    return out


def lint(path: Path, gate: str | None = None) -> list[str]:
    text = path.read_text(encoding="utf-8")
    body = text.split("\n---\n", 1)[-1] if text.startswith("---") else text
    fm = frontmatter(text)
    is_live = "candidate" not in fm
    errs: list[str] = []
    secs = sections(body)
    for name in SECTIONS:
        if name not in secs:
            errs.append(f"missing-section: {name}")
    defined = set(DEF_ROW.findall(body))
    external_spans = {m.start(1) for m in EXTERNAL.finditer(body)}
    for m in SHORT_EXTERNAL.finditer(body):
        line = body[: m.start()].count("\n") + 1
        errs.append(f"unqualified-external-id: {m.group(0)!r} (line ~{line})")
        external_spans.add(m.start(1))
    for m in ID.finditer(body):
        ident = m.group(0)
        if m.start() in external_spans:
            continue
        if ident not in defined:
            line = body[: m.start()].count("\n") + 1
            errs.append(f"dangling-id: {ident} (line ~{line})")
    for m in CROSS.finditer(body):
        line = body[: m.start()].count("\n") + 1
        errs.append(f"cross-candidate-reference: {m.group(0)!r} (line ~{line})")
    dec = secs.get("decisions", "")
    rows = table_rows(dec)
    if rows:
        header = [h.lower() for h in rows[0]]
        if "source" in header:
            k = header.index("source")
            for r in rows[1:]:
                if k < len(r) and re.fullmatch(r"(readiness|outline)?\s*Q\d+\b.*", r[k], re.I) \
                        and not re.search(r"[:—-]\s*\w", r[k]):
                    errs.append(f"bare-q-source: {r[0]} source {r[k]!r}")
    asm = table_rows(secs.get("assumptions", ""))
    if asm:
        header = [h.lower() for h in asm[0]]
        st = header.index("status") if "status" in header else None
        if st is None:
            errs.append("assumption-without-status: assumptions table has no status column")
        if "evidence" in header:
            e = header.index("evidence")
            c = header.index("confirm-by") if "confirm-by" in header else None
            for r in asm[1:]:
                if e < len(r) and r[e].lower() == "none":
                    if c is None or c >= len(r) or not r[c] or r[c] in {"—", "-"}:
                        errs.append(f"assumption-without-confirm: {r[0]}")
                        continue
                    status = r[st].lower() if st is not None and st < len(r) else "open"
                    closed = status.startswith("confirmed") or status.startswith("overridden")
                    due = r[c].lower()
                    due_promote = "promote" in due
                    due_gate = "prd gate" in due or "prd-gate" in due
                    if not closed and ((is_live and due_promote) or (gate == "prd" and (due_promote or due_gate))):
                        errs.append(f"assumption-open-at-gate: {r[0]} due {r[c]!r} is {status or 'open'}")
                    if status.startswith("overridden") and len(status.split()) < 4:
                        errs.append(f"assumption-open-at-gate: {r[0]} overridden without why")

    # visitor input shown back must be rendered as text
    shown = SHOWS_INPUT.search(secs.get("requirements", "") + secs.get("contracts", ""))
    if shown:
        nfr_rows = table_rows(secs.get("nfr", ""))
        security = " ".join(" ".join(r) for r in nfr_rows if r and r[0].lower().startswith("security"))
        if not SAFE_RENDER.search(security):
            errs.append(f"input-shown-unsafe: shows visitor text ({shown.group(0)!r}) but Security does not say 'as text, never markup'")

    # challenge carried into decisions
    missing_c = [c for c in ("C1", "C2", "C3", "C4", "C5", "C6", "C7")
                 if not re.search(rf"^\|\s*{c}\b", dec, re.M)]
    if missing_c:
        errs.append(f"missing-challenge: decisions has no {', '.join(missing_c)} row(s)")

    # promote decision
    if is_live and rows:
        header = [h.lower() for h in rows[0]]
        why_i = header.index("why") if "why" in header else None
        src_i = header.index("source") if "source" in header else None
        for r in rows[1:]:
            joined = " ".join(r).lower()
            if src_i is None or src_i >= len(r) or "promote" not in r[src_i].lower():
                continue
            why = r[why_i] if why_i is not None and why_i < len(r) else ""
            if EVENT_ONLY_WHY.search(why) or len(why.split()) < 8:
                errs.append(f"promote-why-empty: {r[0]} why {why!r}")
            m = re.search(r"readiness recommended ([^).|;]+)", joined)
            chosen = r[3].lower() if len(r) > 3 else ""
            if m and m.group(1).strip() not in chosen:
                if not re.search(r"recommend|readiness", why, re.I) or len(why.split()) < 15:
                    errs.append(f"override-unanswered: {r[0]} overrides 'readiness recommended {m.group(1).strip()}' without answering it")

    # supersede
    sup = SUPERSEDE_TEXT.search(body)
    if sup and not fm.get("supersedes"):
        errs.append(f"missing-supersedes: text says {sup.group(0)!r} but frontmatter has no supersedes:")
    # dedupe, keep order
    seen, out = set(), []
    for x in errs:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    args = argv[1:]
    gate = None
    if args[:1] == ["--gate"]:
        gate, args = args[1], args[2:]
    bad = 0
    for arg in args:
        errs = lint(Path(arg), gate)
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
