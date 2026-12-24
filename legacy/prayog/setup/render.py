"""One repo's manifest: everything the code host and the repo must hold for delivery, rendered by the repo's pin.

The manifest (manifest_schema in the lock) names things neutrally — protected branches, required checks, change
requests, work items — and keeps the code host's payloads under its binding (`github`). The setup applies it as it
is. The meta repo's manifest also carries `.prayog/programme.json`, the facts the lanes read.
"""
from __future__ import annotations

import fnmatch
import json
from pathlib import Path
from typing import Any

from prayog.delivery import DeliveryError
from prayog.setup import github
from prayog.setup.programme import Programme, gate_applies

ROOT = Path(__file__).resolve().parent.parent.parent
PROGRAMME_JSON = ".prayog/programme.json"
GENERIC_PROFILE = "generic"
# The kind of the setup's own change (a pin move, harness files): one work pull request per repo.
SETUP_KIND = "harness"


# ── policy.json ──────────────────────────────────────────────────────────────


def _graph_gates(node: Any) -> list[str]:
    out: list[str] = []
    if isinstance(node, dict):
        if node.get("block") == "gate" and node.get("id"):
            out.append(str(node["id"]))
        for value in node.values():
            out += _graph_gates(value)
    elif isinstance(node, list):
        for value in node:
            out += _graph_gates(value)
    return out


def kind_gates(lock: dict[str, Any]) -> dict[str, list[str]]:
    """The gates on each kind's path (lock kind_graphs)."""
    return {kind: list(dict.fromkeys(_graph_gates(graph))) for kind, graph in (lock.get("kind_graphs") or {}).items()}


def policy_json(lock: dict[str, Any], p: Programme, repo: str) -> dict[str, Any]:
    """`.github/prayog/policy.json` for one repo (bindings.github.policy_json.shape): the branch model, the gate
    routes and drops (each gate drops the papers of this repo's role only), the labels each branch kind requires,
    the harness paths and the independence rules the `prayog` check reads, plus the governance the lanes read
    (autonomy, kind flows, item ids)."""
    from prayog.rules.policy import SCHEMA_VERSION
    gh = github.binding(lock)
    role = p.repos[repo]["role"]
    b, kinds = lock["branches"], list(lock["kinds"])
    wave_signoff = p.wave_signoff(repo)
    gates: dict[str, Any] = {}
    routes: set[tuple[str, str]] = set()
    for gate, spec in (lock.get("gates") or {}).items():
        merge = spec["merge"]
        if not gate_applies(str(spec.get("repo_role") or "any"), role, lock["app_roles"]):
            continue
        routes.add((merge["from"], merge["into"]))
        if spec.get("optional_by") == "wave_signoff" and wave_signoff != lock["wave_signoff"]["gate"]:
            continue
        rule = {"from": merge["from"], "into": merge["into"], **({"lane": merge["lane"]} if merge.get("lane") else {}),
                "drops": [a["path"] for a in lock["artifacts"].values() if a.get("drop-at") == gate  # this role's own
                          and gate_applies(str(a.get("role") or "any"), role, lock["app_roles"])]}
        contains = spec.get("contains")
        if isinstance(contains, dict):
            rule["contains"] = {k: contains[k] for k in ("branch", "applies_to", "refuses") if k in contains}
        gates[gate] = rule
    taken = accepts(b, routes)
    required = {"task": p.task_gate_labels(repo)} if "task" in taken["feature"] else {}
    if wave_signoff == "label" and "closeout" in taken["feature"]:
        required["closeout"] = [lock["wave_signoff"]["label"]]
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_by": "prayog-skills",
        "contract": lock["contract"],
        "org": p.org,
        "repo": repo,
        "repo_role": role,
        "task_gate": p.task_gate(repo),
        "wave_signoff": wave_signoff,
        "required_labels": {k: v for k, v in required.items() if v},
        "removes_on_push": list(gh["check"]["removes_on_push"]),
        "hold_label": str(lock["hold"]["label"]),
        "harness_paths": list(lock["harness_paths"]),
        "harness_kind": SETUP_KIND,
        "merge_commits": str(lock["independence"]["merge_commits"]),
        "merge_exempt_committers": list(lock["independence"]["merge_exempt_committers"]),
        "merge_exempt_requires": str(lock["independence"]["merge_exempt_requires"]),
        "autonomy": {"authorize": {lane: p.authorize_for(lane) for lane in ["*", *(lock.get("lanes") or {})]}},
        "deciders": dict(sorted(p.delivery.deciders.items())),
        "gates": gates,
        "kind_gates": kind_gates(lock),
        "kinds": kinds,
        "kind_flows": {k: {f: p.kind_flow(k)[f] for f in ("flow", "integrate_decider") if p.kind_flow(k).get(f)}
                       for k in kinds},
        "item_id": lock["item_id"]["pattern"],
        "item_id_revision": lock["item_id"]["revision"],
        "item_ids": p.item_ids,
        **({"programme_code": p.programme_code} if p.programme_code else {}),
        "repo_codes": p.repo_codes,
        "task_id": lock["ids"]["artifact"]["TSK"]["format"],
        "branches": {
            **p.branch_patterns(),
            "match_order": p.match_order(),
            "lanes": list(b.get("lanes") or []),
            "contract_id": next((rf"{x}-\d{{2,}}" for x, a in (lock.get("ids") or {}).get("artifact", {}).items()
                                 if a.get("name") == "contract"), r"(?!)"),
            "accepts": taken,
        },
    }


def accepts(branches: dict[str, Any], routes: set[tuple[str, str]]) -> dict[str, list[str]]:
    """The head branch kinds each branch role takes in this repo: those of the contract's (branches.roles.<role>
    .accepts) that some gate of the repo role merges from into that role (routes: (from, into)) — a lane branch
    only where a lane gate is (the solution-design repo), a task branch only where the task gate is (an app repo)."""
    return {r: [k for k in s.get("accepts") or [] if (k, r) in routes] for r, s in branches["roles"].items()}


# ── the rest of the manifest ─────────────────────────────────────────────────


def change_request(lock: dict[str, Any], p: Programme) -> dict[str, str]:
    """The pull request the setup lands content through on a repo that exists: a `harness` work branch, its id
    one number per repo (`prayog ids propose --kind harness`, counted programme-wide)."""
    if SETUP_KIND not in lock["kinds"]:
        raise DeliveryError("render-setup", f"the contract has no {SETUP_KIND} kind", "pin a prayog-skills release")
    return {"kind": SETUP_KIND, "branch": p.branch_patterns()["work"].replace("{kind}", SETUP_KIND)}


def manual_steps(team_access: dict[str, str]) -> list[dict[str, Any]]:
    """What the setup cannot do and a person must, each with its fix: the setup checks each one it can read."""
    return [{"kind": "team-members", "teams": sorted(team_access),
             "fix": "add the people to each team in the code host: an approval counts only from someone with write "
                    "access, so an empty team means no one in it can approve"}]


def _profile(lock: dict[str, Any], stack: str, role: str) -> tuple[str, list[str]]:
    """(the profile a repo mounts, warnings): its stack's, else its role's (role_profiles: meta, solution-design),
    else the generic one (an app repo)."""
    if (ROOT / "profiles" / f"{stack}.yaml").is_file():
        return stack, []
    fallback = lock["role_profiles"].get(role) or GENERIC_PROFILE
    return fallback, [f"stack {stack!r} has no profile in this pin: the repo mounts {fallback} — add "
                      f"profiles/{stack}.yaml to prayog-skills for a stack-specific layout"]


def _profile_skills(name: str) -> list[str]:
    from prayog import yamlread
    return [str(s) for s in (yamlread.load_file(ROOT / "profiles" / f"{name}.yaml") or {}).get("skills") or []]


def community_skills(stack: str, wanted: list[str]) -> list[str]:
    """The delivery file's extra skills for a stack, each a curated community skill this pin carries (active)."""
    from prayog import yamlread
    reg = yamlread.load_file(ROOT / "skills" / "community" / "registry.yaml") or {}
    carried = sorted(s["name"] for s in reg.get("skills") or [] if s.get("status") == "active")
    for name in wanted:
        if name not in carried:
            raise DeliveryError(f"delivery.stacks.{stack}.skills", f"{name!r} is not a community skill this pin carries",
                                f"use one of: {', '.join(carried)} (docs/community-skills.md)")
    return list(wanted)


def labels(lock: dict[str, Any], profile: str, role: str) -> list[dict[str, str]]:
    """The contract's labels for the repo's profile (`app`: the profile of any app role, app_roles)."""
    out = []
    for entry in github.binding(lock)["labels"]:
        scope = [str(x) for x in entry.get("profiles") or []]
        if not scope or profile in scope or ("app" in scope and role in lock["app_roles"]):
            out.append({"name": entry["name"], "color": str(entry["color"]).lstrip("#"),
                        "description": str(entry.get("description") or "")})
    return out


def board(lock: dict[str, Any], p: Programme) -> dict[str, Any]:
    """What the board holds (the setup applies the union over the repos' pins): states and fields."""
    b = lock["board"]
    fields = {}
    for name, f in (b.get("fields") or {}).items():
        options = list(f.get("options") or (lock.get(f["options_from"]) or [] if f.get("options_from") else []))
        fields[name] = {"type": f["type"], **({"options": options} if options else {})}
    return {**p.facts["board"], "states": list(b["states"]), "closed": list(b.get("closed") or []), "fields": fields}


def programme_json(p: Programme) -> dict[str, Any]:
    """The facts the lanes read (`.prayog/programme.json` in the meta repo): repos (with the checks each one's
    ruleset requires, and the apps that post them), branches, board."""
    return {"manifest_schema": p.lock["manifest_schema"], "org": p.org, "code_host": p.facts["code_host"],
            "meta_repo": p.facts["meta_repo"], "branches": p.branch_names(), "board": dict(p.facts["board"]),
            "repos": {n: {"role": r["role"], "stack": r["stack"], "status": r["status"],
                          "required_checks": p.required_checks(n), "check_apps": dict(r["check_apps"])}
                      for n, r in p.repos.items()}}


def manifest(lock: dict[str, Any], p: Programme, repo: str) -> dict[str, Any]:
    if repo not in p.repos:
        raise DeliveryError(f"--repo {repo}", "is not a repo of the setup facts", f"use one of: {', '.join(p.repos)}")
    r = p.repos[repo]
    if r["status"] == "external":
        raise DeliveryError(f"--repo {repo}", "is external: the programme references it and sets nothing up",
                            "render a planned, live or archived repo")
    profile, warnings = _profile(lock, r["stack"], r["role"])
    policy = policy_json(lock, p, repo)
    files = {github.binding(lock)["policy_json"]["path"]: json.dumps(policy, indent=2) + "\n",
             **github.evaluator_files(lock), **github.workflow_files(lock),
             ".github/CODEOWNERS": github.render_codeowners(lock, p, repo), **github.form_files(lock, p, repo)}
    if r["role"] == "meta":  # the programme's facts live in the meta repo only
        files[PROGRAMME_JSON] = json.dumps(programme_json(p), indent=2) + "\n"
    else:
        files[".harness/profile.yaml"] = (ROOT / "profiles" / f"{profile}.yaml").read_text(encoding="utf-8")
    layout = (lock.get("repo_layout") or {}).get(r["role"]) or {}
    rulesets = github.rulesets(lock, p, repo)
    access = github.team_access(lock, p, repo)
    owned = github.owned(lock, r["role"])
    stray = [f for f in files if not any(fnmatch.fnmatchcase(f, g) for g in owned)]
    if stray:
        raise DeliveryError("render-setup", f"renders {', '.join(stray)}, which no owned glob covers",
                            "add a glob to the contract's bindings.github.owned")
    return {
        "manifest_schema": lock["manifest_schema"],
        "contract": lock["contract"],
        "repo": repo,
        "role": r["role"],
        "files": dict(sorted(files.items())),
        "owned": owned,
        "folders": list(layout.get("folders") or []),
        "empty_files": list(layout.get("files") or []),
        "skills": {"profile": profile, "skills": _profile_skills(profile),
                   "extra": community_skills(r["stack"], list(p.delivery.stacks.get(r["stack"]) or []))},
        "protected_branches": [
            {"role": role, "branch": branch,
             "required_checks": [c for rule in rs["rules"] if rule["type"] == "required_status_checks"
                                 for c in rule["parameters"]["required_status_checks"]]}
            for (role, branch), rs in zip(p.branch_names().items(), rulesets)],
        "default_branch": p.branch_names()["integration"],
        "labels": labels(lock, profile, r["role"]),
        "board": board(lock, p),
        "github": {"rulesets": rulesets, "event_policies": github.event_policies(lock), "team_access": access,
                   "workflow_permissions": github.workflow_permissions(lock)},
        "change_request": change_request(lock, p),
        "manual_steps": manual_steps(access),
        "warnings": list(p.delivery.warnings) + warnings,
    }
