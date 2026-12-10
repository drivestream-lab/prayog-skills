#!/usr/bin/env python3
"""The identity part of a stamp, from the session (#205): never typed by hand.

Usage: stamp.py [--repo DIR] [--model ID] [--json]

Prints the stamp lines `actor`, `actor-type`, `on-behalf-of` and `model` to paste
into the artifact's frontmatter.

- The person is the session's GitHub login (`gh api user`), else git user.name.
- When an agent runtime runs the step (Claude Code, Cursor's agent: the `AI_AGENT`,
  `CLAUDECODE` or `CURSOR_AGENT` environment), the actor is the agent, its type is
  `agent`, it works `on-behalf-of` the person, and its `model` is required: pass
  --model with the model you run as (the runtime knows it; never n/a).
- A person working without an agent: actor = the person, actor-type human, model n/a.

Programmes use human GitHub accounts only; an agent always acts in a person's session,
and that person never signs the agent's work (independence reads on-behalf-of).
Exit 0, or 1 when an agent gives no model. Stdlib only.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


def _run(*a: str, cwd: Path | None = None) -> str:
    try:
        r = subprocess.run(list(a), capture_output=True, text=True, cwd=cwd, timeout=20)
        return r.stdout.strip() if r.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def person(repo: Path) -> str:
    return _run("gh", "api", "user", "--jq", ".login", cwd=repo) or _run("git", "-C", str(repo), "config", "user.name")


def agent_runtime(env: dict | None = None) -> str | None:
    env = env if env is not None else os.environ
    tag = env.get("AI_AGENT") or ""
    if tag:
        return tag.split("_")[0]  # e.g. claude-code_2-1-333_agent → claude-code
    if env.get("CLAUDECODE"):
        return "claude-code"
    if env.get("CURSOR_AGENT"):
        return "cursor-agent"
    return None


def identity(repo: Path, model: str | None = None, env: dict | None = None) -> tuple[dict, str | None]:
    who = person(repo) or "unknown"
    agent = agent_runtime(env)
    if not agent:
        return {"actor": who, "actor-type": "human", "model": "n/a"}, None
    stamp = {"actor": agent, "actor-type": "agent", "on-behalf-of": who, "model": model or ""}
    if not model:
        return stamp, "an agent's stamp names its model: pass --model <the model you run as>"
    return stamp, None


def main(argv: list[str]) -> int:
    repo = Path(argv[argv.index("--repo") + 1]).resolve() if "--repo" in argv else Path(".").resolve()
    model = argv[argv.index("--model") + 1] if "--model" in argv else None
    stamp, problem = identity(repo, model)
    if problem:
        print(f"REFUSED  {problem}")
        return 1
    print(json.dumps(stamp) if "--json" in argv else "\n".join(f"{k}: {v}" for k, v in stamp.items()))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
