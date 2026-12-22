"""Facts from the local clone: the origin's owner/name.

Nothing here judges; the rules read what this returns.
"""
from __future__ import annotations

import re
import subprocess
from pathlib import Path


def slug(repo: Path) -> tuple[str, str] | None:
    """(owner, name) of the repo's GitHub origin, or None."""
    r = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"], capture_output=True, text=True)
    m = re.search(r"github\.com[:/]([\w.-]+)/([\w.-]+?)(?:\.git)?$", r.stdout.strip())
    return (m.group(1), m.group(2)) if m else None
