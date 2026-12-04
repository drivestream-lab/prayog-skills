#!/usr/bin/env python3
"""Validate a readiness questions log (references/question-message.md fields).

Usage: questions_lint.py docs/readiness/{id}/questions.md [...]

Each `## Q{n}` block is a list of `- field: value` lines, with options as
indented `- A: text. Pros: … Cons: …` lines. Structure only; the judge rates
the content. Findings:

  short-question     a question block is missing question, scenario, example,
                     options, recommendation, raiser, blocks, round or applies_to
  thin-option        fewer than two options, or an option without Pros and Cons
  bare-recommendation  recommendation is a letter with no why
  bad-field          blocks is not true/false, or recommendation names no option
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

FIELDS = ["question", "scenario", "example", "options", "recommendation", "raiser", "blocks", "round",
          "applies_to"]


def blocks(text: str) -> list[tuple[str, str]]:
    return [(m.group(1), m.group(2)) for m in
            re.finditer(r"^##\s+(Q\d+)\b.*?$(.*?)(?=^##\s+Q\d+\b|\Z)", text, re.M | re.S)]


def lint(path: Path) -> list[str]:
    errs: list[str] = []
    qs = blocks(path.read_text(encoding="utf-8"))
    if not qs:
        return errs  # an empty log is allowed (no questions this round)
    for qid, body in qs:
        fields = {m.group(1).lower(): m.group(2).strip()
                  for m in re.finditer(r"^-[ \t]*([a-z_-]+):[ \t]*(.*)$", body, re.M)}
        missing = [f for f in FIELDS if f not in fields]
        if missing:
            errs.append(f"short-question: {qid} lacks {', '.join(missing)}")
        opts = {m.group(1): m.group(2) for m in
                re.finditer(r"^[ \t]+-[ \t]*([A-E]):[ \t]*(.*)$", body, re.M)}
        if len(opts) < 2:
            errs.append(f"thin-option: {qid} has {len(opts)} option(s); needs at least two")
        for o, t in opts.items():
            if not (re.search(r"\bPros?:", t) and re.search(r"\bCons?:", t)):
                errs.append(f"thin-option: {qid} option {o} lacks Pros and Cons")
        rec = fields.get("recommendation", "")
        m = re.match(r"^([A-E])\b\s*[—\-:]?\s*(.*)$", rec)
        if rec and not m:
            errs.append(f"bad-field: {qid} recommendation names no option")
        elif m and len(m.group(2).split()) < 4:
            errs.append(f"bare-recommendation: {qid} recommendation has no why")
        elif m and opts and m.group(1) not in opts:
            errs.append(f"bad-field: {qid} recommends {m.group(1)}, which is not an option")
        if "applies_to" in fields and not re.fullmatch(r"\d+(\s*,\s*\d+)*", fields["applies_to"]):
            errs.append(f"bad-field: {qid} applies_to must be candidate numbers (e.g. 1 or 1, 2)")
        if "blocks" in fields and fields["blocks"].lower() not in ("true", "false"):
            errs.append(f"bad-field: {qid} blocks must be true or false")
    return errs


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
