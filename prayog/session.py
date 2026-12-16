"""The session: who steers this run, who the person is, and what it may read (docs/governor.md).

A session is attended (PRAYOG_GOVERNOR unset: a person, or a walker standing in for one, steers in chat)
or governed (PRAYOG_GOVERNOR=<name>: a governor launched the run and nobody steers it). Declared, never
guessed. Stdlib only.
"""
from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Mapping

FORGES = ("gh", "none")


def _env(env: Mapping[str, str] | None) -> Mapping[str, str]:
    return os.environ if env is None else env


def governor(env: Mapping[str, str] | None = None) -> str:
    """The governor's name, or '' in an attended session."""
    return (_env(env).get("PRAYOG_GOVERNOR") or "").strip()


def mode(env: Mapping[str, str] | None = None) -> str:
    return "governed" if governor(env) else "attended"


def forge(env: Mapping[str, str] | None = None) -> str:
    """gh when this session may read the forge through gh: always when attended; when governed, only where the
    governor declares it (PRAYOG_FORGE=gh: the run holds a credential)."""
    if not governor(env):
        return "gh"
    return "gh" if (_env(env).get("PRAYOG_FORGE") or "").strip() == "gh" else "none"


def problems(env: Mapping[str, str] | None = None) -> list[str]:
    """What a governed session lacks to stamp its work (docs/governor.md, What a governor sets)."""
    e = _env(env)
    if not governor(e):
        return []
    out = [f"{v} is not set: {why}" for v, why in (
        ("PRAYOG_ON_BEHALF_OF", "the governor names the person accountable for the run"),
        ("PRAYOG_MODEL", "the governor names the model the agent runs as")) if not (e.get(v) or "").strip()]
    given = (e.get("PRAYOG_FORGE") or "").strip()
    if given and given not in FORGES:
        out.append(f"PRAYOG_FORGE is {given!r}: it is one of {', '.join(FORGES)}")
    return out


def person(repo: Path, env: Mapping[str, str] | None = None) -> tuple[str, str]:
    """(the person, where it came from). Governed: PRAYOG_ON_BEHALF_OF. Attended: the session's GitHub login,
    else git user.name. '' when none is known."""
    e = _env(env)
    if governor(e):
        who = (e.get("PRAYOG_ON_BEHALF_OF") or "").strip()
        return (who, "PRAYOG_ON_BEHALF_OF") if who else ("", "")
    from prayog.facts import forge as forge_facts  # the forge seam reads this module
    r = forge_facts.gh("api", "user", "--jq", ".login", cwd=repo, timeout=20, env=e)
    if r is not None and r.returncode == 0 and r.stdout.strip():
        return r.stdout.strip(), "gh api user"
    try:
        g = subprocess.run(["git", "-C", str(repo), "config", "user.name"], capture_output=True, text=True, timeout=20)
        return (g.stdout.strip(), "git user.name") if g.returncode == 0 and g.stdout.strip() else ("", "")
    except (OSError, subprocess.TimeoutExpired):
        return "", ""


def agent_runtime(env: Mapping[str, str] | None = None) -> str | None:
    """The coding agent running this session (Claude Code, Cursor's agent), or None for a person alone."""
    e = _env(env)
    tag = e.get("AI_AGENT") or ""
    if tag:
        return tag.split("_")[0]  # e.g. claude-code_2-1-333_agent → claude-code
    if e.get("CLAUDECODE"):
        return "claude-code"
    if e.get("CURSOR_AGENT"):
        return "cursor-agent"
    return None
