"""The programme's facts, as the setup wrote them to the meta repo's `.prayog/programme.json` (docs/setup-interface.md):
repos with their role, stack and status, branch names and the board. Lanes read these, never the setup's own files."""
from __future__ import annotations

import json
from pathlib import Path

__all__ = ['PROGRAMME_JSON', 'programme', 'programme_meta', 'service_repos']

PROGRAMME_JSON = ".prayog/programme.json"
BUILDABLE = ("planned", "live")  # a repo work can land in (archived and external repos take none)


def programme(meta: Path | None) -> dict:
    """The meta repo's programme.json ({} without one; an unreadable file is an error, never an empty programme)."""
    f = meta / PROGRAMME_JSON if meta is not None else None
    return json.loads(f.read_text(encoding="utf-8")) if f is not None and f.is_file() else {}


def programme_meta(repo: Path) -> Path | None:
    """The meta repo for a checkout: itself when it holds programme.json, else the sibling that does (beside it)."""
    if (repo / PROGRAMME_JSON).is_file():
        return repo
    return next((d for d in sorted(repo.parent.iterdir()) if (d / PROGRAMME_JSON).is_file()), None) \
        if repo.parent.is_dir() else None


def service_repos(meta: Path) -> set[str]:
    """The programme's service repos work can land in: every planned or live repo but the meta repo."""
    repos = programme(meta).get("repos") or {}
    return {n for n, r in repos.items() if r.get("role") != "meta" and r.get("status", "live") in BUILDABLE}
