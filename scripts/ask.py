#!/usr/bin/env python3
"""Record an answered question to a person (references/question-message.md).

The question turn is the body in the reply and nothing else; the person
replies in chat. In the answer turn, pipe the same body with a meta block
here: the script checks the body has the full shape (heading, question,
When, the options table with pros and cons, the example, the recommendation
and its why, ids named), appends it to the log in the persisted shape and
runs questions_lint on the log.

  ask.py record LOG < answered.md
  ask.py record LOG --open < asked.md   (a pause: the question was asked and
                                         not yet answered; the meta block has
                                         no answer)

A pause records each open question with an empty answer (--open). The next
run asks it again in chat, one question per turn, and records the answer the
usual way: an answered question whose text matches an open one in the log
fills that question in place (same number) instead of adding a new one.

The meta block, after the body:
  <!-- meta
  raiser: tech-lead
  blocks: true
  round: 1
  applies-to: 1
  answer: the person's words or the chosen option's full text
  answered-by: owner          (owner in person | acting: whoever does the step |
                               policy: an answer policy the owner recorded)
  changes_prd: false          (any further skill field is persisted as is)
  -->

An escalation (an `escalation: true` kind such as prd-escalation, spec-change,
blocked or reclassify, or any question raised on a capped loop) is recorded
only with `answered-by: owner`: a policy or whoever is acting never answers
it (policy-answered-escalation). A `blocked` question names its dependency in
`blocks` instead of true / false.

Exit 0 when recorded and the log is clean, 1 with the findings otherwise. Stdlib only.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import questions_lint  # noqa: E402

BODY = ("total", "title", "question", "scenario", "example", "options", "recommendation", "why", "kind")
META = ("raiser", "blocks", "round", "applies-to")
KNOWN = set(BODY) | set(META) | {"n", "checks", "answer", "answered-by", "lane"}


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
    said = " ".join([str(q.get("question", "")), str(q.get("scenario", "")),
                     " ".join(f"{o.get('text', '')} {o.get('pros', '')} {o.get('cons', '')}" for o in opts),
                     str(q.get("example", "")), str(q.get("why", ""))])
    if q.get("kind"):
        kind = str(q["kind"])
        errs += pm.kind_problems(kind, str(q.get("lane") or pm.contract()["decision_kinds_lanes"].get(kind, "")))
    named = pm.unnamed_ids(said)
    if named:
        errs.append(f"unnamed-id: {', '.join(named)} without its name on first mention — {pm.name_them(named)}")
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
         "kind": (label(after, "Decision").split() or [""])[0].strip("`*"),
         "options": [{"id": r.group(1), "text": r.group(2).strip(), "pros": r.group(3).strip(),
                      "cons": r.group(4).strip()} for r in ROW.finditer(after)]}
    q.update(meta)
    return q, []


def persisted(q: dict, n: int) -> str:
    opts = "\n".join(f"  - {o['id']}: {cell(o['text'])}. Pros: {cell(o['pros'])}. Cons: {cell(o['cons'])}."
                     for o in q["options"])
    blocks = str(q["blocks"]).strip() if pm.names_dependency(q) \
        else "true" if str(q["blocks"]).lower() == "true" else "false"
    by = f"- answered-by: {q['answered-by']}\n" if q.get("answered-by") else ""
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
- kind: {q['kind']}
- answer: {cell(q.get('answer', ''))}
{by}- round: {q['round']}
- applies-to: {q['applies-to']}
{extra}"""


def open_block(log: Path, q: dict) -> re.Match | None:
    """The log's open (unanswered) block that asks the same question, or None."""
    if not log.is_file():
        return None
    text = log.read_text(encoding="utf-8")
    for b in pm.question_blocks(text):
        if pm.blank(b["fields"].get("answer", "")) and b["fields"].get("question") == cell(q.get("question", "")):
            return re.search(rf"^##\s+{b['id']}\b.*?(?=^##\s+Q\d+\b|\Z)", text, re.M | re.S)
    return None


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if a != "--open"]
    is_open = "--open" in argv[1:]
    if len(args) < 2 or args[0] != "record" or any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 2
    log = Path(args[1])
    q, errs = parse(sys.stdin.read())
    if log.is_file():
        q.setdefault("lane", pm.frontmatter(log.read_text(encoding="utf-8")).get("lane") or "")
    resume = None if errs or is_open else open_block(log, q)
    n = int(resume.group(0)[4:].split()[0]) if resume else next_id(log)
    if not errs:
        errs = check(q, n, BODY + META)
    if is_open and not pm.blank(str(q.get("answer", ""))):
        errs.append("bad-field: --open records an unanswered question; drop the answer, or record without --open")
    if not is_open and pm.blank(str(q.get("answer", ""))):
        errs.append("missing: answer in the meta block (record only an answered question; on a pause, "
                    "record the open question with --open)")
    if q.get("answered-by") and q["answered-by"] not in pm.answered_by():
        errs.append(f"bad-field: answered-by is one of {', '.join(pm.answered_by())}")
    if not errs:
        lane = str(q.get("lane") or pm.producer_lane(log) or "pm")
        errs += pm.escalation_problems({k: str(v) for k, v in q.items() if k != "options"}, f"Q{n}",
                                       capped_loop=questions_lint.capped({"round": str(q.get("round", ""))},
                                                                         pm.loop_node(lane)))
    if errs:
        print("FAIL  the question is not complete — fix the body or the meta block and run again:")
        for e in errs:
            print(f"      {e}")
        return 1
    text = log.read_text(encoding="utf-8") if log.is_file() else f"# Questions — {log.parent.name}\n\n"
    if resume:
        tail = "\n" if resume.end() < len(text) else ""
        log.write_text(text[:resume.start()] + persisted(q, n) + tail + text[resume.end():], encoding="utf-8")
    else:
        sep = "" if text.endswith("\n\n") else ("\n" if text.endswith("\n") else "\n\n")
        log.write_text(text + sep + persisted(q, n), encoding="utf-8")
    lerrs = questions_lint.lint(log)
    what = "answered open" if resume else "recorded open" if is_open else "recorded"
    print(("FAIL  " if lerrs else "PASS  ") + f"{what} Q{n} in {log}")
    for e in lerrs:
        print(f"      {e}")
    return 1 if lerrs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
