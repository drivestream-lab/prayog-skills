#!/usr/bin/env python3
"""A reproducible PM for eval runs.

Reads the last assistant turn, finds the question (Q{n} heading, options A–E,
recommendation) and answers by policy:
  recommend   take the recommended option
  scripted    the case's answers[] — first entry whose `match` (a plain,
              case-insensitive substring) occurs in the question — else recommend
When the turn holds no question it says `continue` so a paused skill resumes.
Stdlib only.
"""
from __future__ import annotations

import re

OPTION = re.compile(r"(?m)^\s*\|?\s*\**([A-E])\**\s*\|\s*([^|\n]+)")
REC = re.compile(r"Recommendation:?\**\s*\**\s*([A-E])\b")
QHEAD = re.compile(r"\**\s*Q(\d+)(?:\s+of\s+\d+)?\s*\**\s*[—–:-]\s*([^\n*]+)")


def parse(text: str) -> dict | None:
    head = QHEAD.search(text)
    if not head:
        return None
    options = {m.group(1): m.group(2).strip() for m in OPTION.finditer(text)}
    rec = REC.search(text)
    return {"id": f"Q{head.group(1)}", "title": head.group(2).strip(), "text": text,
            "options": options, "recommendation": rec.group(1) if rec else None}


def answer(last_turn_text: str, policy: str = "recommend", answers: list[dict] | None = None) -> str:
    q = parse(last_turn_text)
    if q is None:
        return "continue"
    choice = None
    if policy == "scripted":
        low = q["text"].lower()
        for a in answers or []:
            if a.get("match", "").lower() in low:
                choice = a.get("answer")
                break
    choice = choice or q["recommendation"] or (sorted(q["options"])[0] if q["options"] else "A")
    text = q["options"].get(choice, "")
    return f"{choice} — {text}".strip(" —") if text else choice
