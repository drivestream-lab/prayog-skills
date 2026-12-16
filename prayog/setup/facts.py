"""The setup facts: what the setup tool knows about the programme and passes to the renderer, as JSON.

{
  "org": "acme", "code_host": "github", "meta_repo": "acme-meta",
  "tracker": {"kind": "github"},                      optional
  "branches": {"integration": "develop", "release": "main"},   optional: the contract's defaults
  "board": {"name": "Acme Board", "number": 7},       optional
  "teams": ["pm-team", "backend-devs"],
  "repos": {"acme-api": {"role": "service", "stack": "python-backend", "visibility": "public",
            "status": "live", "code_owners_extra": ["/infra/ @acme/platform"],
            "check_apps": {"sonar": "sonarcloud"}, "ci_checks": {"feature": ["ci"]}}}
}

ci_checks: the checks the repo's own CI posts per branch role (a foundation template's jobs); they are required
unless the delivery file sets the repo's required_checks. check_apps: the App that posts a check when it is not
the code host's own CI. Agents are delivery choices: the delivery file lists them.
"""
from __future__ import annotations

import re
from typing import Any

from prayog.delivery import DeliveryError

CODE_HOSTS = ("github",)
STATUSES = ("planned", "live", "archived", "external")
VISIBILITIES = ("public", "private", "internal")
REPO_KEYS = ("role", "stack", "visibility", "status", "code_owners_extra", "check_apps", "ci_checks")
_NAME = re.compile(r"^[A-Za-z0-9._-]+$")
_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]*$")


def check_facts(raw: Any, lock: dict[str, Any]) -> dict[str, Any]:
    """The setup facts, checked; DeliveryError naming the fix otherwise."""
    if not isinstance(raw, dict):
        raise DeliveryError("facts", "is not a JSON object", "pass the setup facts (docs/setup-interface.md)")
    host = raw.get("code_host")
    if host not in CODE_HOSTS:
        raise DeliveryError("facts.code_host", f"{host!r} is not supported", f"use one of: {', '.join(CODE_HOSTS)}")
    for key in ("org", "meta_repo"):
        if not isinstance(raw.get(key), str) or not _NAME.match(raw[key]):
            raise DeliveryError(f"facts.{key}", f"{raw.get(key)!r} is not a name", f"set {key}")
    teams = raw.get("teams") or []
    if not isinstance(teams, list) or not all(isinstance(t, str) and _SLUG.match(t) for t in teams):
        raise DeliveryError("facts.teams", "must be a list of team slugs", "e.g. teams: [pm-team, backend-devs]")
    roles = list(lock.get("repo_roles") or [])
    branch_roles = list((lock.get("branches") or {}).get("roles") or {})
    repos = raw.get("repos")
    if not isinstance(repos, dict) or raw["meta_repo"] not in repos:
        raise DeliveryError("facts.repos", "must map every repo, the meta repo included, to its facts",
                            f"e.g. repos: {{{raw['meta_repo']}: {{role: meta, stack: meta-pm, status: live}}}}")
    out_repos: dict[str, dict[str, Any]] = {}
    for name, r in repos.items():
        w = f"facts.repos.{name}"
        if not isinstance(r, dict) or set(r) - set(REPO_KEYS):
            raise DeliveryError(w, f"takes only {', '.join(REPO_KEYS)}", "remove the other keys")
        if r.get("role") not in roles:
            raise DeliveryError(f"{w}.role", f"{r.get('role')!r} is not a repo role", f"use one of: {', '.join(roles)}")
        if not isinstance(r.get("stack"), str) or not _SLUG.match(r["stack"]):
            raise DeliveryError(f"{w}.stack", f"{r.get('stack')!r} is not a stack name", "name the repo's stack")
        if r.get("status", "live") not in STATUSES:
            raise DeliveryError(f"{w}.status", f"{r.get('status')!r} is invalid", f"use one of: {', '.join(STATUSES)}")
        if r.get("visibility", "private") not in VISIBILITIES:
            raise DeliveryError(f"{w}.visibility", f"{r.get('visibility')!r} is invalid", f"use one of: {', '.join(VISIBILITIES)}")
        for role in (r.get("ci_checks") or {}):
            if role not in branch_roles:
                raise DeliveryError(f"{w}.ci_checks.{role}", "not a branch role", f"use one of: {', '.join(branch_roles)}")
        out_repos[str(name)] = {"status": "live", "visibility": "private", "code_owners_extra": [], "check_apps": {},
                                "ci_checks": {}, **r}
    branches = raw.get("branches") or {}
    if not isinstance(branches, dict) or set(branches) - {"integration", "release"}:
        raise DeliveryError("facts.branches", "names only the integration and release branches",
                            "e.g. branches: {integration: develop, release: main}")
    return {"tracker": {}, "board": {}, **raw, "teams": list(teams), "branches": dict(branches), "repos": out_repos}
