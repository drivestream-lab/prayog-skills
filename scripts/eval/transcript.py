#!/usr/bin/env python3
"""Normalize runtime transcripts into one event list.

Supported: Cursor agent transcripts (~/.cursor/projects/*/agent-transcripts/
*.jsonl) and Claude Code sessions / `claude -p --output-format stream-json`.
Each event is one message:
  {"role": "user"|"assistant", "text": str, "tools": [{"name", "input"}],
   "turn_end": bool, "tokens": {"in": int, "out": int}}
A user event after assistant events starts a new turn; Cursor also writes an
explicit turn_ended line. Stdlib only.
"""
from __future__ import annotations

import json
from pathlib import Path


def _content(content) -> tuple[str, list[dict]]:
    if isinstance(content, str):
        return content, []
    text, tools = [], []
    for c in content or []:
        if not isinstance(c, dict):
            continue
        if c.get("type") == "text":
            text.append(c.get("text") or "")
        elif c.get("type") == "tool_use":
            tools.append({"name": c.get("name") or "", "input": c.get("input") or {}})
    return "\n".join(text), tools


def load(path: Path) -> list[dict]:
    events: list[dict] = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        if o.get("type") == "turn_ended":                      # Cursor
            if events:
                events[-1]["turn_end"] = True
            continue
        if o.get("isSidechain"):                               # Claude Code sub-agent
            continue
        role = o.get("role") or o.get("type")
        msg = o.get("message") if isinstance(o.get("message"), dict) else None
        if role not in ("user", "assistant") or msg is None:
            continue
        text, tools = _content(msg.get("content"))
        if role == "user" and not text.strip() and not tools:
            continue                                           # tool results only
        if role == "user" and isinstance(msg.get("content"), list) and \
                all(isinstance(c, dict) and c.get("type") == "tool_result" for c in msg["content"]):
            continue
        usage = msg.get("usage") if isinstance(msg.get("usage"), dict) else {}
        events.append({"role": role, "text": text, "tools": tools, "turn_end": False,
                       "tokens": {"in": int(usage.get("input_tokens") or 0)
                                  + int(usage.get("cache_read_input_tokens") or 0)
                                  + int(usage.get("cache_creation_input_tokens") or 0),
                                  "out": int(usage.get("output_tokens") or 0)}})
    for i, e in enumerate(events):                             # a turn ends before the next user message
        if e["role"] == "assistant" and (i + 1 == len(events) or events[i + 1]["role"] == "user"):
            e["turn_end"] = True
    return events


def turns(events: list[dict]) -> list[dict]:
    """Group into turns: {"user": text, "assistant": [events]}."""
    out: list[dict] = []
    for e in events:
        if e["role"] == "user":
            out.append({"user": e["text"], "assistant": []})
        elif out:
            out[-1]["assistant"].append(e)
        else:
            out.append({"user": "", "assistant": [e]})
    return out
