"""The programme's facts, as the setup wrote them to the meta repo's `.prayog/programme.json` (docs/setup-interface.md):
repos with their role, stack and status, branch names and the board. Lanes read these, never the setup's own files."""
from __future__ import annotations

import json
from pathlib import Path

__all__ = ['PROGRAMME_JSON', 'programme', 'programme_meta', 'service_repos', 'target_problems', 'setup_needed']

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


def target_problems(meta: Path, repos: list[str], where: str) -> list[str]:
    """A repo work may not land in: archived (retired) or external (a reference only). A repo programme.json does
    not list yet is allowed — the setup creates it before build (waiting-on-setup)."""
    known = programme(meta).get("repos") or {}
    errs = []
    for name in dict.fromkeys(str(r).split("/")[-1] for r in repos):
        status = (known.get(name) or {}).get("status")
        if status == "archived":
            errs.append(f"archived-repo: {where} names {name}, an archived repo; no new work lands there — "
                        f"name the repo that replaced it, or the setup revives it (status live)")
        elif status == "external":
            errs.append(f"external-repo: {where} names {name}, an external repo the programme only references — "
                        f"name the programme repo that changes, and keep {name} as a dependency")
    return errs


def setup_needed(meta: Path | None, name: str) -> dict | None:
    """What the setup must do before work lands in a repo, or None when the repo is live: {repo, status, role,
    stack, team} (the team is the catalogue's owner); status is `missing` when programme.json does not list it."""
    entry = (programme(meta).get("repos") or {}).get(name)
    if entry is not None and entry.get("status", "live") == "live":
        return None
    team = ""
    if meta is not None:
        from prayog import yamlread
        files = sorted((meta / ".prayog").glob("service-catalog-*.yaml"))
        services = ((yamlread.load_file(files[0]) or {}).get("services") or {}) if files else {}
        team = str((services.get(name) or {}).get("owner") or "")
    entry = entry or {}
    return {"repo": name, "status": entry.get("status", "missing"), "role": entry.get("role", ""),
            "stack": entry.get("stack", ""), "team": team}


def service_repos(meta: Path) -> set[str]:
    """The programme's service repos work can land in: every planned or live repo but the meta repo."""
    repos = programme(meta).get("repos") or {}
    return {n for n, r in repos.items() if r.get("role") != "meta" and r.get("status", "live") in BUILDABLE}
