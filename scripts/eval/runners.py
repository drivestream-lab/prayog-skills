#!/usr/bin/env python3
"""Headless runtime runners: one turn in, the transcript lines out.

claude       `claude -p … --output-format stream-json --verbose`, resumed by session id
cursor-agent `cursor-agent -p … --output-format stream-json`, resumed by chat id
Each returns (session_id, new transcript lines, final assistant text).
Headless runtimes have no interactive question picker; graders are told so.
Stdlib only.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

RUNTIMES = {"claude": {"picker": False}, "cursor-agent": {"picker": True}}   # cursor-agent -p offers AskQuestion (auto-rejected)


def _cmd(runtime: str, model: str, prompt: str, ws: Path, session: str | None) -> list[str]:
    if runtime == "claude":
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
               "--permission-mode", "acceptEdits", "--allowedTools", "Read,Write,Edit,Glob,Grep,Bash"]
        if model != "default":
            cmd += ["--model", model]
        return cmd + (["--resume", session] if session else [])
    if runtime == "cursor-agent":
        cmd = ["cursor-agent", "-p", prompt, "--output-format", "stream-json",
               "--force", "--trust", "--workspace", str(ws)]
        if model != "default":                      # `default`: the runtime picks its model
            cmd += ["--model", model]
        return cmd + (["--resume", session] if session else [])
    raise ValueError(f"unknown runtime {runtime}")


def turn(runtime: str, model: str, prompt: str, ws: Path, session: str | None,
         timeout: int = 900) -> tuple[str | None, list[str], str]:
    proc = subprocess.run(_cmd(runtime, model, prompt, ws, session), cwd=ws, capture_output=True,
                          text=True, timeout=timeout)
    lines = [l for l in proc.stdout.splitlines() if l.strip().startswith("{")]
    sid, final = session, ""
    for l in lines:
        try:
            o = json.loads(l)
        except json.JSONDecodeError:
            continue
        sid = o.get("session_id") or o.get("chatId") or o.get("chat_id") or sid
        if o.get("type") == "result" and isinstance(o.get("result"), str):
            final = o["result"]
    if proc.returncode != 0 and not lines:
        raise RuntimeError(f"{runtime} failed: {proc.stderr.strip()[:300]}")
    # the prompt itself is part of the transcript so turns can be graded
    user = json.dumps({"type": "user", "message": {"role": "user", "content": prompt}})
    return sid, [user] + lines, final
