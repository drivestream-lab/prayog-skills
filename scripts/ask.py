#!/usr/bin/env python3
"""Check and record questions to a person (references/question-message.md).

The model writes the question body **in its reply** — the person reads chat,
never tool output — and then pipes the same text here. The script checks the
body has the full shape (heading, question, When, the options table with pros
and cons, the example, the recommendation and its why, ids named) and only
prints the picker payload: only the choices and the recommended one. The
reasons stay in chat, so the picker never stands in for the body.

  ask.py check [LOG] < body.md
      Check the body you have just written in your reply. On PASS, call the
      runtime's question tool with the printed payload as is, then end your
      turn. On FAIL, write the corrected body in your reply and run again. LOG (the skill's questions log) checks the id continues it.
  ask.py record LOG < answered.md
      The same body followed by a meta block with the answer; appends the
      question to LOG in the persisted shape and runs questions_lint on LOG.

The meta block (needed by record, ignored by check):
  <!-- meta
  raiser: tech-lead
  blocks: true
  round: 1
  applies-to: 1
  answer: the person's words or the chosen option's full text
  changes_prd: false          (any further skill field is persisted as is)
  -->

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

BODY = ("total", "title", "question", "scenario", "example", "options", "recommendation", "why")
META = ("raiser", "blocks", "round", "applies-to")
KNOWN = set(BODY) | set(META) | {"n", "checks", "answer"}


def next_id(log: Path | None) -> int:
    if log is None or not log.is_file():
        return 1
    return len(pm.question_blocks(log.read_text(encoding="utf-8"))) + 1


def check(q: dict, n: int, need=BODY) -> list[str]:
    errs = [f"missing: {k}" for k in need if k not in q or q[k] in ("", None, [])]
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
    if isinstance(q.get("total"), int) and q["total"] < q.get("n", n):
        errs.append(f"bad-numbering: Q{q.get('n', n)} of {q['total']} — the total is below the id")
    if q.get("n", n) != n:
        errs.append(f"bad-numbering: this is Q{n} (the log has {n - 1}), not Q{q.get('n')}")
    said = " ".join(str(q.get(k, "")) for k in ("question", "scenario", "example", "why"))
    said += " " + " ".join(f"{o.get('text', '')} {o.get('pros', '')} {o.get('cons', '')}" for o in opts)
    named = pm.unnamed_ids(said)
    if named:
        errs.append(f"unnamed-id: {', '.join(named)} without its name on first mention ('contract CTR-03')")
    return errs


def cell(text) -> str:
    return " ".join(str(text).split()).replace("|", "/")


HEAD = re.compile(r"^##\s+Q(\d+)\s+of\s+(\d+)\s+[—–-]\s+(.+?)(?:\s+\(checks:\s*([^)]*)\))?\s*$", re.M)
ROW = re.compile(r"^\|\s*\*\*([A-E])\*\*\s*\|(.*?)\|(.*?)\|(.*?)\|\s*$", re.M)


def label(text: str, name: str) -> str:
    m = re.search(rf"^\*\*{name}:\*\*[ \t]*(.*)$", text, re.M)
    return m.group(1).strip() if m else ""


def parse(text: str) -> tuple[dict, list[str]]:
    """The chat body (and an optional meta block) → the question dict."""
    meta = {}
    mm = re.search(r"<!--\s*meta\s*\n(.*?)-->", text, re.S)
    if mm:
        for line in mm.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[:mm.start()] + text[mm.end():]
    h = HEAD.search(text)
    if not h:
        return {}, ["bad-numbering: the body starts with '## Q{n} of {total} — {title}'"]
    after = text[h.end():]
    question = next((l.strip() for l in after.splitlines()
                     if l.strip() and not l.lstrip().startswith(("**", "|"))), "")
    q = {"n": int(h.group(1)), "total": int(h.group(2)), "title": h.group(3).strip(),
         "checks": h.group(4) or "", "question": question, "scenario": label(after, "When"),
         "example": label(after, "Example to paste"),
         "recommendation": label(after, "Recommendation").strip("* ").split()[0] if label(after, "Recommendation") else "",
         "why": label(after, "Why"),
         "options": [{"id": r.group(1), "text": r.group(2).strip(), "pros": r.group(3).strip(),
                      "cons": r.group(4).strip()} for r in ROW.finditer(after)]}
    q.update(meta)
    return q, []


def picker(q: dict, n: int) -> dict:
    """The picker payload: only the choices and which one is recommended — the reasons stay in chat."""
    rec = q["recommendation"]
    return {"title": f"Q{n} of {q['total']} — {q['title']}",
            "prompt": f"{cell(q['question'])} Recommended: {rec}",
            "options": [{"id": o["id"], "label": f"{o['id']} — {cell(o['text'])}" + (" (recommended)" if o["id"] == rec else "")}
                        for o in q["options"]] + [{"id": "other", "label": "Other — in your own words"}]}


def persisted(q: dict, n: int) -> str:
    opts = "\n".join(f"  - {o['id']}: {cell(o['text'])}. Pros: {cell(o['pros'])}. Cons: {cell(o['cons'])}."
                     for o in q["options"])
    blocks = "true" if str(q["blocks"]).lower() == "true" else "false"
    extra = "".join(f"- {k}: {v}\n" for k, v in q.items() if k not in KNOWN)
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
    if len(argv) < 2 or argv[1] not in ("check", "record") or (argv[1] == "record" and len(argv) < 3) \
            or any(a in ("-h", "--help") for a in argv[1:]):
        print(__doc__)
        return 2
    log = Path(argv[2]) if len(argv) > 2 else None
    q, errs = parse(sys.stdin.read())
    n = next_id(log) if log else int(q.get("n") or 1)
    if not errs:
        errs = check(q, n, BODY + (META if argv[1] == "record" else ()))
    if argv[1] == "record" and pm.blank(str(q.get("answer", ""))):
        errs.append("missing: answer in the meta block (record only an answered question)")
    if errs:
        print("FAIL  the question is not complete. Write the corrected body in your reply, then run again:")
        for e in errs:
            print(f"      {e}")
        return 1
    if argv[1] == "check":
        print("PASS  the body is complete. It must already be in your reply (the person never sees tool output;")
        print("      if it is not, write it now). Then call the question tool with this payload as is — it lists only")
        print("      the choices and the recommended one; the pros, cons and why stay in chat. Then end your turn:")
        print(json.dumps(picker(q, n), ensure_ascii=False))
        return 0
    text = log.read_text(encoding="utf-8") if log.is_file() else f"# Questions — {log.parent.name}\n\n"
    sep = "" if text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
    log.write_text(text + sep + persisted(q, n), encoding="utf-8")
    lerrs = questions_lint.lint(log)
    print(("FAIL  " if lerrs else "PASS  ") + f"recorded Q{n} in {log}")
    for e in lerrs:
        print(f"      {e}")
    return 1 if lerrs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
