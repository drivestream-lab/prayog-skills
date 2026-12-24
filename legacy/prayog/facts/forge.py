"""The forge seam: every forge read a command makes runs gh through here, and only in a session that may
read the forge (prayog/session.py forge). None means not read: the caller reports it as NOT CHECKED HERE,
or refuses when its whole answer is the read."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Mapping

from prayog import session


def unread(env: Mapping[str, str] | None = None) -> str:
    """Why this session reads no forge, or '' when it may."""
    if session.forge(env) == "gh":
        return ""
    return (f"this session reads no forge (governed by {session.governor(env)}, PRAYOG_FORGE unset) — the "
            f"governor checks it")


def gh(*args: str, cwd: Path, timeout: float | None = None, env: Mapping[str, str] | None = None,
       host: str | None = None) -> subprocess.CompletedProcess | None:
    """gh's result, or None when the session may not read the forge, gh is missing, or it timed out. `host`
    (a GitHub Enterprise host) is where gh asks, for a command that has no repo to infer it from."""
    if unread(env):
        return None
    try:
        return subprocess.run(["gh", *args], cwd=cwd, capture_output=True, text=True, timeout=timeout,
                              env={**os.environ, "GH_HOST": host} if host else None)
    except (OSError, subprocess.TimeoutExpired):
        return None
