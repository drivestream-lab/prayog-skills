"""Whether a change list that touches skills or formats also touches evals."""
from __future__ import annotations

import subprocess
from pathlib import Path


def skills_or_formats_need_evals(paths: list[str]) -> bool:
    touched = False
    evals = False
    for path in paths:
        if path.startswith("skills/") or path.startswith("formats/"):
            touched = True
        if path.startswith("evals/"):
            evals = True
    return (not touched) or evals


def changed_paths(root: str | Path, base: str) -> list[str]:
    diff = subprocess.run(
        ["git", "diff", "--name-only", f"{base}...HEAD"],
        cwd=root, capture_output=True, text=True, check=False,
    )
    if diff.returncode != 0:
        raise RuntimeError(diff.stderr.strip() or "cannot compare with the base branch")
    return [line for line in diff.stdout.splitlines() if line]
