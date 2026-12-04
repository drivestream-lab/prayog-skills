#!/usr/bin/env python3
"""Validate a questions log (references/question-message.md; contract records.question).

Usage: questions_lint.py docs/readiness/{id}/questions.md [...]

Each `## Q{n}` block is a list of `- field: value` lines; options are indented
`- A: text. Pros: … Cons: …` lines. The fields come from the contract
(records.question.fields). Structure only; the judge rates the content.

Findings:
  short-question       a question block is missing a contract field
  thin-option          fewer than two options, or an option without Pros and Cons
  bare-recommendation  recommendation is a letter with no why
  bad-field            blocks is not true/false, applies-to is not candidate
                       numbers, or recommendation names no option
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


def lint(path: Path) -> list[str]:
    errs: list[str] = []
    for q in pm.question_blocks(path.read_text(encoding="utf-8")):
        qid, fields, opts = q["id"], q["fields"], q["options"]
        missing = [f for f in pm.contract()["question_fields"] if f not in fields]
        if missing:
            errs.append(f"short-question: {qid} lacks {', '.join(missing)}")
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
        if "applies-to" in fields and not re.fullmatch(r"\d+(\s*,\s*\d+)*", fields["applies-to"]):
            errs.append(f"bad-field: {qid} applies-to must be candidate numbers (e.g. 1 or 1, 2)")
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
        print(("FAIL  " if errs else "PASS  ") + arg)
        for e in errs:
            print(f"      {e}")
        bad += bool(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
