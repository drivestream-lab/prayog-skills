#!/usr/bin/env python3
"""Render and record questions to a person (references/question-message.md).

The model decides a question's content; this script validates it and writes
the body, so every question — Q1 or Q9, on any model — has the same full
shape: heading, question, When, the options table with pros and cons, the
example, the recommendation and its why.

  ask.py show [LOG] < question.json
      Validate the question and print (1) the chat body — the person never
      sees tool output, so write it in your reply verbatim — and (2) the
      picker payload — then pass it to the runtime's question tool as is; it
      carries the recommendation and each option's pros and cons, so it stands
      on its own. Then end the turn. Both, always: chat text and picker. LOG (the
      skill's questions log, if it keeps one) sets the next id.
  ask.py record LOG < answered.json
      Append the question with the person's answer to LOG in the persisted
      shape, then run questions_lint on LOG.

question.json:
  {"total": 5, "title": "...", "question": "...", "scenario": "...",
   "example": "...", "options": [{"id": "A", "text": "...", "pros": "...",
   "cons": "..."}, ...], "recommendation": "A", "why": "...",
   "raiser": "tech-lead", "blocks": true, "round": 1, "applies-to": "1",
   "n": 3 (optional), "checks": "C3" (optional), "answer": "..." (record),
   any further skill field (e.g. "changes_prd": false) is persisted as is}

Exit 0 when the question is complete, 1 with the findings otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import questions_lint  # noqa: E402

CORE = ("total", "title", "question", "scenario", "example", "options", "recommendation", "why",
        "raiser", "blocks", "round", "applies-to")
KNOWN = set(CORE) | {"n", "checks", "answer"}


SHOW_HEAD = ("===== 1. WRITE THIS IN YOUR REPLY, AS CHAT TEXT, VERBATIM =====\n"
             "The person never sees tool output: this body reaches them only if you write it in your reply.\n"
             "A picker without this text before it is body-not-shown.\n")
SHOW_MID = ("\n===== END OF CHAT TEXT =====\n"
            "===== 2. THEN, AFTER THE TEXT ABOVE IS IN YOUR REPLY, CALL THE QUESTION TOOL WITH THIS PAYLOAD =====")
SHOW_TAIL = "===== 3. THEN END YOUR TURN ====="


def next_id(log: Path | None) -> int:
    if log is None or not log.is_file():
        return 1
    return len(pm.question_blocks(log.read_text(encoding="utf-8"))) + 1


def check(q: dict, n: int) -> list[str]:
    errs = [f"missing: {k}" for k in CORE if k not in q or q[k] in ("", None, [])]
    opts = q.get("options") or []
    if len(opts) < 2:
        errs.append("thin-option: at least two real options")
    ids = []
    for o in opts:
        ids.append(o.get("id"))
        for k in ("id", "text", "pros", "cons"):
            if pm.blank(str(o.get(k, ""))):
                errs.append(f"thin-option: option {o.get('id', '?')} lacks {k}")
    if q.get("recommendation") not in ids:
        errs.append(f"bad-field: recommendation {q.get('recommendation')!r} is not one of the options {ids}")
    if len(str(q.get("why", "")).split()) < 4:
        errs.append("bare-recommendation: the why says why this option and not the others")
    if isinstance(q.get("total"), int) and q["total"] < n:
        errs.append(f"bad-numbering: Q{n} of {q['total']} — the total is below the id")
    said = " ".join(str(q.get(k, "")) for k in ("question", "scenario", "example", "why"))
    said += " " + " ".join(f"{o.get('text', '')} {o.get('pros', '')} {o.get('cons', '')}" for o in opts)
    named = pm.unnamed_ids(said)
    if named:
        errs.append(f"unnamed-id: {', '.join(named)} without its name on first mention ('contract CTR-03')")
    return errs


def cell(text) -> str:
    return " ".join(str(text).split()).replace("|", "/")


def body(q: dict, n: int) -> str:
    checks = f"   (checks: {q['checks']})" if q.get("checks") else ""
    letters = ", ".join(f"**{o['id']}**" for o in q["options"])
    rows = "\n".join(f"| **{o['id']}** | {cell(o['text'])} | {cell(o['pros'])} | {cell(o['cons'])} |"
                     for o in q["options"])
    return f"""## Q{n} of {q['total']} — {q['title']}{checks}

{q['question']}

**When:** {q['scenario']}

| | Choice | Pros | Cons |
|---|---|---|---|
{rows}

**Example to paste:** {q['example']}

**Recommendation:** {q['recommendation']}
**Why:** {q['why']}

Reply {letters}, or your own words. I'll wait."""


def picker(q: dict, n: int) -> dict:
    """The picker payload: it stands on its own (recommendation and why in the prompt, pros and cons per option)."""
    return {"title": f"Q{n} of {q['total']} — {q['title']}",
            "prompt": f"{cell(q['question'])} When: {cell(q['scenario'])} "
                      f"Recommendation: {q['recommendation']} — {cell(q['why'])}",
            "options": [{"id": o["id"], "label": f"{o['id']} — {cell(o['text'])} (pros: {cell(o['pros'])}; "
                                                 f"cons: {cell(o['cons'])})"} for o in q["options"]]
            + [{"id": "other", "label": "Other — in your own words"}]}


def persisted(q: dict, n: int) -> str:
    opts = "\n".join(f"  - {o['id']}: {cell(o['text'])}. Pros: {cell(o['pros'])}. Cons: {cell(o['cons'])}."
                     for o in q["options"])
    blocks = "true" if q["blocks"] in (True, "true") else "false"
    extra = "".join(f"- {k}: {json.dumps(v) if isinstance(v, bool) else v}\n"
                    for k, v in q.items() if k not in KNOWN)
    return f"""## Q{n} of {q['total']} — {q['title']}

- question: {cell(q['question'])}
- scenario: {cell(q['scenario'])}
- example: {cell(q['example'])}
- recommendation: {q['recommendation']} — {cell(q['why'])}
- options:
{opts}
- raiser: {q['raiser']}
- blocks: {blocks}
- answer: {cell(q.get('answer', ''))}
- round: {q['round']}
- applies-to: {q['applies-to']}
{extra}"""


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in ("show", "record") or (argv[1] == "record" and len(argv) < 3):
        print(__doc__)
        return 2
    log = Path(argv[2]) if len(argv) > 2 else None
    try:
        q = json.loads(sys.stdin.read())
    except json.JSONDecodeError as e:
        print(f"FAIL  question.json is not JSON ({e})")
        return 1
    n = int(q.get("n") or next_id(log))
    errs = check(q, n)
    if argv[1] == "record" and pm.blank(str(q.get("answer", ""))):
        errs.append("missing: answer (record only an answered question)")
    if errs:
        print("FAIL  question is not complete — fix and run again:")
        for e in errs:
            print(f"      {e}")
        return 1
    if argv[1] == "show":
        print(SHOW_HEAD)
        print(body(q, n))
        print(SHOW_MID)
        print(json.dumps(picker(q, n), ensure_ascii=False))
        print(SHOW_TAIL)
        return 0
    text = log.read_text(encoding="utf-8") if log.is_file() else f"# Questions — {log.parent.name}\n\n"
    sep = "" if not text or text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
    log.write_text(text + sep + persisted(q, n), encoding="utf-8")
    lerrs = questions_lint.lint(log)
    print(("FAIL  " if lerrs else "PASS  ") + f"recorded Q{n} in {log}")
    for e in lerrs:
        print(f"      {e}")
    return 1 if lerrs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
