"""The programme's facts, as the setup wrote them to the meta repo's `.prayog/programme.json` (docs/setup-interface.md):
repos with their role, stack and status, branch names and the board. Lanes read these, never the setup's own files."""
from __future__ import annotations

import json
import os
from pathlib import Path

__all__ = ['PROGRAMME_JSON', 'DESIGN_ROLE', 'DesignRepoError', 'programme', 'beside', 'programme_meta', 'meta_name', 'app_roles',
           'design_repo', 'design_name', 'service_repos', 'target_problems', 'setup_needed', 'catalog_fingerprints',
           'catalog_drift']

PROGRAMME_JSON = ".prayog/programme.json"
BUILDABLE = ("planned", "live")  # a repo work can land in (archived and external repos take none)
DESIGN_ROLE = "solution-design"  # the repo role that holds the design papers (impact, solution, plan, ux)


class DesignRepoError(Exception):
    """The programme's solution-design repo cannot be found; the message leads with its code and names the fix."""


def programme(meta: Path | None) -> dict:
    """The meta repo's programme.json ({} without one; an unreadable file is an error, never an empty programme)."""
    f = meta / PROGRAMME_JSON if meta is not None else None
    return json.loads(f.read_text(encoding="utf-8")) if f is not None and f.is_file() else {}


def beside(repo: Path) -> list[Path]:
    """The directories beside a checkout that this session may read, sorted. A directory it may not enter (a shared
    temp folder's other users' folders, e.g. a CI runner's systemd-private-*) is never a programme repo: skipped,
    so a look inside it never fails."""
    parent = repo.parent
    if not parent.is_dir():
        return []
    return [d for d in sorted(parent.iterdir()) if d.is_dir() and os.access(d, os.R_OK | os.X_OK)]


def programme_meta(repo: Path) -> Path | None:
    """The meta repo for a checkout: itself when it holds programme.json, else the sibling that does (beside it)."""
    if (repo / PROGRAMME_JSON).is_file():
        return repo
    return next((d for d in beside(repo) if (d / PROGRAMME_JSON).is_file()), None)


def meta_name(repo: Path) -> str | None:
    """The folder name of the meta repo beside a checkout — the one holding programme.json, whatever it is
    called — for the `../{meta}/` reads; None when no sibling holds it."""
    meta = programme_meta(repo.resolve())
    return meta.name if meta is not None else None


def app_roles() -> set[str]:
    """The app repo roles (contract app_roles): where code lives; `service` on a gate or artifact means any of them."""
    from prayog import manifest as pm
    return set(pm.contract()["app_roles"])


def design_repo(here: Path) -> Path:
    """The programme's solution-design repo for a checkout: the repo programme.json gives the role solution-design,
    cloned beside the meta repo (this checkout itself when it is that repo). Raises DesignRepoError when there is
    no programme.json, when it lists no solution-design repo (or more than one), or when the clone is missing."""
    here = here.resolve()
    meta = programme_meta(here)
    if meta is None:
        raise DesignRepoError(f"no-programme: no {PROGRAMME_JSON} in {here.name} or beside it — clone the meta repo "
                              f"beside this one (the setup writes the file)")
    names = sorted(n for n, r in (programme(meta).get("repos") or {}).items() if r.get("role") == DESIGN_ROLE)
    if len(names) != 1:
        raise DesignRepoError(f"no-design-repo: {meta.name}/{PROGRAMME_JSON} lists "
                              f"{'no' if not names else len(names)} {DESIGN_ROLE} repo{'s' if len(names) > 1 else ''}"
                              f"{' (' + ', '.join(names) + ')' if names else ''} — a programme has exactly one; "
                              f"re-apply the programme setup with it")
    found = here if here.name == names[0] else meta.parent / names[0]
    if not found.is_dir():
        raise DesignRepoError(f"design-not-cloned: no {names[0]} beside {meta.name} — clone the {DESIGN_ROLE} repo "
                              f"there")
    return found


def design_name(here: Path) -> str | None:
    """The folder name of the solution-design repo beside a checkout, for the `../{design}/` reads; None when it
    cannot be found (those reads are then out of scope)."""
    try:
        return design_repo(here).name
    except DesignRepoError:
        return None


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
    """The programme's service repos work can land in: every planned or live repo of an app role (app_roles) —
    never the meta or the solution-design repo."""
    repos = programme(meta).get("repos") or {}
    apps = app_roles()
    return {n for n, r in repos.items() if r.get("role") in apps and r.get("status", "live") in BUILDABLE}


def catalog_fingerprints(meta: Path) -> dict[str, str] | None:
    """Each catalogue entry's fingerprint (the first 12 hex of the sha256 of its canonical JSON), keyed by repo;
    None when the meta repo has no catalogue (an unreadable one is an error, never an empty catalogue)."""
    import hashlib
    from prayog import yamlread
    files = sorted((meta / ".prayog").glob("service-catalog-*.yaml"))
    if not files:
        return None
    services = (yamlread.load_file(files[0]) or {}).get("services") or {}
    return {str(name): hashlib.sha256(json.dumps(entry, sort_keys=True, default=str).encode()).hexdigest()[:12]
            for name, entry in services.items()}


def catalog_drift(meta: Path | None, design: Path, item: str) -> list[str]:
    """The impact map's `catalog` (in the design repo) against the catalogue now (in the meta repo; #218): a repo
    whose entry changed (or appeared, or went) since the map recorded it. The map rests on what the catalogue said;
    the fix is to amend it."""
    p = design / "docs" / "impact" / f"{item}.md"
    now = catalog_fingerprints(meta) if meta is not None else None
    if not p.is_file() or now is None:
        return []
    from prayog import manifest as pm
    m = pm.manifest(p.read_text(encoding="utf-8"))[0] or {}
    seen = m.get("catalog") if isinstance(m.get("catalog"), dict) else None
    rows = {str(r.get("repo")).split("/")[-1] for r in m.get("repos") or [] if isinstance(r, dict)}
    if seen is None:
        want = json.dumps({r: now.get(r, "none") for r in sorted(rows)})
        return [f"catalog-drift: docs/impact/{item}.md records no catalog — the catalogue entries the map relied "
                f"on, as each row's fingerprint now: \"catalog\": {want}"]
    out = []
    for repo in sorted(rows | (set(now) & set(seen))):
        was, is_ = seen.get(repo, "none"), now.get(repo, "none")
        if was != is_:
            how = "is new" if was == "none" else "is gone" if is_ == "none" else "changed"
            out.append(f"catalog-drift: {repo}'s catalogue entry {how} since docs/impact/{item}.md recorded it — "
                       f"amend the impact map (amendments) and re-sign the solution gate")
    return out

