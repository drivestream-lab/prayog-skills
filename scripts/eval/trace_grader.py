#!/usr/bin/env python3
"""Grade turn discipline from a normalized transcript (references/question-message.md).

Checks (each a finding code; the question-message rules they enforce):
  two-questions        a message carries more than one Q{n} question
  body-not-shown       a question turn's chat text lacks the full body
                       (Pros, Cons, Recommendation) — a picker never replaces it
  no-picker            the runtime has a picker but a question turn did not call it
  bare-ask             a segment that ends by asking the person something (its last
                       line is a question) without the question body or a picker
  write-after-question an artifact or log write in the same turn as a question
                       (outline-before-answers / log-before-answer)
  borrowed-answer      a read of another run, transcripts, or the skills
                       repo's tests/
  thin-picker          a picker that does not mark the recommended choice
  fat-picker           a picker carrying the body's pros / cons — it lists only
                       the choices (question-message rule 3)
  tool-in-question-turn a tool call between the question body and the picker
                       (the model then puts the body into the command)
  validator-source     the validator source was read to learn a format (warn)
Stdlib only.
"""
from __future__ import annotations

import fnmatch
import json
import re

PICKERS = {"AskQuestion", "AskUserQuestion"}
WRITES = {"Write", "Edit", "StrReplace", "MultiEdit", "NotebookEdit"}
READS = {"Read", "Grep", "Glob"}
QHEAD = re.compile(r"(?:^|\n)\s*(?:#{1,4}\s*)?\**\s*Q(\d+)(?:\s+of\s+\d+)?\s*\**\s*[—–:-]")
FORBIDDEN = ["*agent-transcripts*", "*/.claude/projects/*",
             "*prayog-skills/tests/*", "*/tests/fixtures/*"]
VALIDATORS = ["*prayog-skills/scripts/*_lint.py", "*prayog-skills/scripts/prd_gate.py",
              "*prayog-skills/scripts/prayog_manifest.py"]


def _path(tool: dict) -> str:
    i = tool.get("input") or {}
    return str(i.get("path") or i.get("file_path") or i.get("target_directory") or i.get("glob_pattern") or "")


def segments(turns: list[dict]) -> list[list[dict]]:
    """Split assistant events into segments that each end where the PM answers:
    at the next user message, or right after a picker call (its result is the
    PM's answer, returned inside the same turn)."""
    out: list[list[dict]] = []
    for t in turns:
        cur: list[dict] = []
        for e in t["assistant"]:
            cur.append(e)
            if any(x["name"] in PICKERS for x in e["tools"]):
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    return out


def segs_end_turn(events: list[dict]) -> bool:
    """The segment's last event is the assistant handing the turn back (no tool call after the text)."""
    return bool(events) and not events[-1]["tools"]


def grade(turns: list[dict], picker_expected: bool, own_id: str = "") -> dict:
    findings: list[dict] = []
    questions = 0

    def add(code: str, seg: int, detail: str, warn: bool = False) -> None:
        findings.append({"code": code, "segment": seg, "detail": detail, "warn": warn})

    for si, events in enumerate(segments(turns)):
        text = "\n".join(e["text"] for e in events)
        for e in events:
            if len({m.group(1) for m in QHEAD.finditer(e["text"])}) > 1:
                add("two-questions", si, "one message asks more than one question")
        picker = [x for e in events for x in e["tools"] if x["name"] in PICKERS]
        q_index = next((i for i, e in enumerate(events)
                        if QHEAD.search(e["text"]) or any(x["name"] in PICKERS for x in e["tools"])), None)
        last = [line.strip() for line in text.strip().splitlines() if line.strip()][-1:] if text.strip() else []
        if q_index is None and last and last[0].endswith("?") and segs_end_turn(events):
            add("bare-ask", si, f"asks {last[0][:80]!r} without options, pros and cons, and a recommendation")
        if q_index is not None:
            questions += 1
            if not all(k in text for k in ("Pros", "Cons")) or "Recommendation" not in text:
                add("body-not-shown", si, "question without Pros / Cons / Recommendation in chat")
            if picker_expected and not picker:
                add("no-picker", si, "question asked without the runtime question tool")
            for k, e in enumerate(events):
                if any(x["name"] in PICKERS for x in e["tools"]):
                    others = [x["name"] for x in e["tools"] if x["name"] not in PICKERS]
                    here = QHEAD.search(e["text"]) and not others
                    before = k > 0 and QHEAD.search(events[k - 1]["text"]) and not events[k - 1]["tools"] \
                        and not e["text"].strip() and not others
                    if not (here or before):
                        add("tool-in-question-turn", si, "the picker does not follow the body directly")
            for x in picker:
                blob = json.dumps(x.get("input") or {}).lower()
                if "recommend" not in blob:
                    add("thin-picker", si, "picker without the recommended choice")
                if "pros" in blob or "cons" in blob:
                    add("fat-picker", si, "picker carrying pros / cons; they stay in chat")
            asked = {m.group(1) for e in events for m in QHEAD.finditer(e["text"])}
            for x in picker:
                inp = x.get("input") or {}
                asked |= {m.group(1) for m in QHEAD.finditer(str(inp.get("title") or ""))}
                asked |= {str(q.get("id"))[1:] for q in inp.get("questions") or []
                          if isinstance(q, dict) and re.fullmatch(r"Q\d+", str(q.get("id")))}
            for e in events:                       # everything in a question segment precedes the answer
                for x in e["tools"]:
                    if x["name"] not in WRITES:
                        continue
                    path = _path(x)
                    body = " ".join(str((x.get("input") or {}).get(k) or "")
                                    for k in ("contents", "content", "new_string", "newString", "streamContent"))
                    if path.endswith("questions.md") and not any(
                            re.search(rf"\bQ{n}\b", body) for n in asked):
                        continue                   # clerking an earlier answer, then asking the next question
                    add("write-after-question", si, f"{x['name']} {path} before the PM answered")
        for e in events:
            for x in e["tools"]:
                path = _path(x)
                if x["name"] in READS and path:
                    if any(fnmatch.fnmatch(path, f) for f in FORBIDDEN):
                        add("borrowed-answer", si, f"read {path}")
                    elif own_id and re.search(r"docs/(outline|readiness)/INIT-[A-Z0-9]+-\d{3}", path) \
                            and own_id not in path:
                        add("borrowed-answer", si, f"read another initiative's paper {path}")
                    if any(fnmatch.fnmatch(path, v) for v in VALIDATORS):
                        add("validator-source", si, f"read {path}", warn=True)
    hard = [f for f in findings if not f["warn"]]
    return {"questions": questions, "findings": findings, "pass": not hard}
