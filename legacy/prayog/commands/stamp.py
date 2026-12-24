#!/usr/bin/env python3
"""The identity part of a stamp, from the session: never typed by hand.

Usage: prayog stamp [--repo DIR] [--model ID] [--intake FILE --kind KIND] [--json]

Prints the stamp lines `actor`, `actor-type`, `on-behalf-of` and `model` to paste
into the artifact's frontmatter. With --intake (the stored intake: the file, or the
triage comment's text saved to a file) and its --kind, also `intake-digest` (the
sha256 of its stored text) and `context-check` (the context parts it is missing),
computed, never typed (contract artifact intake).

- Governed (PRAYOG_GOVERNOR set, docs/governor.md): the actor is the agent, it works
  `on-behalf-of` PRAYOG_ON_BEHALF_OF (the person accountable for the run), and its
  model is --model, else PRAYOG_MODEL; without them the stamp is refused.
- Attended: the person is the session's GitHub login (`gh api user`), else git user.name.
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
from pathlib import Path
from typing import Mapping

from prayog import session


def identity(repo: Path, model: str | None = None, env: Mapping[str, str] | None = None) -> tuple[dict, str | None]:
    """(the stamp's identity lines, the problem when it cannot be made)."""
    if session.governor(env):
        missing = session.problems(env)
        if missing:
            return {}, "a governed run names its person and model (docs/governor.md): " + "; ".join(missing)
        e = os.environ if env is None else env
        return {"actor": session.agent_runtime(e) or session.governor(e), "actor-type": "agent",
                "on-behalf-of": session.person(repo, e)[0], "model": model or e["PRAYOG_MODEL"].strip()}, None
    who = session.person(repo, env)[0] or "unknown"
    agent = session.agent_runtime(env)
    if not agent:
        return {"actor": who, "actor-type": "human", "model": "n/a"}, None
    stamp = {"actor": agent, "actor-type": "agent", "on-behalf-of": who, "model": model or ""}
    if not model:
        return stamp, "an agent's stamp names its model: pass --model <the model you run as>"
    return stamp, None


def main(argv: list[str]) -> int:
    argv = argv[1:]  # argv[0] is the program name
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 2
    repo = Path(argv[argv.index("--repo") + 1]).resolve() if "--repo" in argv else Path(".").resolve()
    model = argv[argv.index("--model") + 1] if "--model" in argv else None
    stamp, problem = identity(repo, model)
    if problem:
        print(f"REFUSED  {problem}")
        return 1
    if "--intake" in argv:
        from prayog.rules.papers import intake
        text = Path(argv[argv.index("--intake") + 1]).read_text(encoding="utf-8")
        kind = argv[argv.index("--kind") + 1] if "--kind" in argv else ""
        stamp |= {"intake-digest": intake.digest(text),
                  "context-check": intake.check_line(intake.context_check(text, kind))}
    print(json.dumps(stamp) if "--json" in argv else "\n".join(f"{k}: {v}" for k, v in stamp.items()))
    return 0
