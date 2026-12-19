"""One repo's manifest: everything the code host and the repo must hold for delivery, rendered by the repo's pin.

The manifest (manifest_schema in the lock) names things neutrally — protected branches, required checks, change
requests, work items — and keeps the code host's payloads under its binding (`github`). The setup applies it as it
is. The meta repo's manifest also carries `.prayog/programme.json`, the facts the lanes read.
"""
from __future__ import annotations

import json
import re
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


def autonomy_table(lock: dict[str, Any], p: Programme) -> dict[str, Any]:
    """Who may do each act: sign per gate then kind ('*' included), the other acts per kind, authorize per lane."""
    from prayog.delivery import gate_keyed
    kinds = ["*", *lock["kinds"]]
    out: dict[str, Any] = {}
    for act in (lock.get("autonomy") or {}).get("acts") or []:
        if gate_keyed(lock, act):
            out[act] = {g: {k: p.autonomy_for(act, k, g) for k in kinds} for g in ["*", *lock["gates"]]}
        else:
            out[act] = {k: p.autonomy_for(act, k) for k in kinds}
    out["authorize"] = {lane: p.authorize_for(lane) for lane in ["*", *(lock.get("lanes") or {})]}
    return out


def governance_fields(lock: dict[str, Any], p: Programme) -> dict[str, Any]:
    """policy.json fields the shape sources from a choice key (`"independent": "governance verify_independent"`)."""
    choices = {k for k, s in (lock.get("governance") or {}).items()
               if isinstance(s.get("values"), list) and s.get("scope") == "programme"}
    out: dict[str, Any] = {}
    for field, source in (github.binding(lock)["policy_json"].get("shape") or {}).items():
        m = re.match(r"governance (\w+)\b", str(source))
        if m and m.group(1) in choices:
            out[field] = p.setting(m.group(1))
    return out


def policy_json(lock: dict[str, Any], p: Programme, repo: str) -> dict[str, Any]:
    """`.github/prayog/policy.json` for one repo: bindings.github.policy_json.shape plus the branch model and
    routes the evaluator needs. It names each decider's team, never its people: the evaluator reads the teams live."""
    from prayog.rules.policy import SCHEMA_VERSION
    gh = github.binding(lock)
    role = p.repos[repo]["role"]
    names, b, patterns = p.branch_names(), lock["branches"], p.branch_patterns()
    agents, kinds = p.agent_logins, list(lock["kinds"])

    def attesters(gate: str, kind: str) -> list[str]:
        return sorted(agents) if p.autonomy_for("sign", kind, gate) == "agent" else []

    gates: dict[str, Any] = {}
    routes: dict[str, Any] = {}
    for gate, spec in (lock.get("gates") or {}).items():
        if spec.get("enforced_by") != "policy-gate" or not gate_applies(str(spec.get("repo_role") or "any"), role):
            continue
        skill = ((lock.get("nodes") or {}).get(gate) or {}).get("skill")
        base = {"decider_team": p.team_of(str(spec["decider"])), "attesters": attesters(gate, "*"),
                "signs": [lock["artifacts"][a]["path"] for a in spec.get("signs") or [] if a in lock["artifacts"]],
                "drops": [a["path"] for a in lock["artifacts"].values() if a.get("drop-at") == gate],
                **({"sign": f"/{skill} {gate} {{id}}"} if skill else {})}
        by_kind: dict[str, Any] = {}
        for kind in kinds:
            decider = str(spec["decider"])
            if spec.get("decider_from") == "kind_flows.integrate_decider":
                decider = str(p.kind_flow(kind).get("integrate_decider") or decider)
            own = {"decider_team": p.team_of(decider), "attesters": attesters(gate, kind)}
            diff = {k: v for k, v in own.items() if v != base[k]}
            if diff:
                by_kind[kind] = diff
        contains = spec.get("contains")
        if isinstance(contains, dict):
            base["contains"] = {k: contains[k] for k in ("branch", "applies_to", "refuses") if k in contains}
        gates[gate] = {**base, **({"kinds": by_kind} if by_kind else {})}
        if isinstance(spec.get("merge"), dict):
            routes[gate] = {"from": spec["merge"]["from"], "into": spec["merge"]["into"],
                            **({"lane": spec["merge"]["lane"]} if spec["merge"].get("lane") else {})}
    posts = gh["workflows"]["policy"].get("posts") or []
    verifiers = p.verifiers if p.verifiers != "none" else ""
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_by": "prayog-skills",
        "contract": lock["contract"],
        "org": p.org,
        "repo": repo,
        "repo_role": role,
        "task_gate": p.task_gate(repo),
        "task_gate_needs": p.task_gate_needs(repo),
        **governance_fields(lock, p),
        "merge_commits": str(lock["independence"].get("merge_commits") or "count"),
        "merge_exempt_committers": list(lock["independence"].get("merge_exempt_committers") or []),
        # a merge counts as the code host's only with a signature it verified (fail closed until the lock says so)
        "merge_exempt_requires": str(lock["independence"].get("merge_exempt_requires") or "github-signature"),
        "wave_signoff": p.wave_signoff(repo),
        "wave_label": lock["wave_signoff"]["label"],
        "wave_gate": lock["wave_signoff"]["gate"],
        "verified_label": gh["policy_json"]["shape"]["verified_label"],
        "remove_on_push": list(gh["workflows"]["policy"].get("removes_on_synchronize") or []),
        "hold_label": str((lock.get("hold") or {}).get("label") or ""),
        "board_marker": str(lock["board"]["marker"]),
        "agents": agents,
        "autonomy": autonomy_table(lock, p),
        "gate_lanes": dict(lock.get("gate_lanes") or {}),
        **({"verifiers_team": verifiers} if verifiers else {}),
        "token_secret": gh["decider_source"]["token_secret"],
        "guarded_paths": [{"path": g["path"], "decider_team": p.team_of(str(g["decider"]))}
                          for g in (lock.get("task_gates") or {}).get("guarded_paths") or []],
        "gates": gates,
        "routes": routes,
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
            **patterns,
            "match_order": p.match_order(),
            "lanes": list(b.get("lanes") or []),
            "contract_id": next((rf"{x}-\d{{2,}}" for x, a in (lock.get("ids") or {}).get("artifact", {}).items()
                                 if a.get("name") == "contract"), r"(?!)"),
            "accepts": {r: list(s.get("accepts") or []) for r, s in b["roles"].items()},
            "accepts_shortcut": {r: list(s.get("accepts_shortcut") or []) for r, s in b["roles"].items()},
        },
        "role_checks": {r: [c for c in s.get("checks") or [] if c in posts] for r, s in gh["rulesets"]["roles"].items()},
        "audited": list((gh["policy_checks"].get("policy-audit") or {}).get("applies_to") or []),
        "provenance": dict(gh["provenance"]),
        "repair": lock["receipts"]["repair"],
        "attestation_digest": dict(lock["attestation_digest"]),
    }


# ── the rest of the manifest ─────────────────────────────────────────────────


def decider_teams(policy: dict[str, Any]) -> list[str]:
    """The teams policy.json reads its deciders and verifiers from."""
    entries = [*policy["guarded_paths"], *policy["gates"].values(),
               *[k for g in policy["gates"].values() for k in (g.get("kinds") or {}).values()]]
    return sorted({e["decider_team"] for e in entries if e.get("decider_team")} |
                  ({policy["verifiers_team"]} if policy.get("verifiers_team") else set()))


def change_request(lock: dict[str, Any], p: Programme) -> dict[str, str]:
    """The pull request the setup lands content through on a repo that exists: a `harness` work branch, its id
    one number per repo (`prayog ids propose --kind harness`, counted programme-wide)."""
    if SETUP_KIND not in lock["kinds"]:
        raise DeliveryError("render-setup", f"the contract has no {SETUP_KIND} kind", "pin a prayog-skills release")
    return {"kind": SETUP_KIND, "branch": p.branch_patterns()["work"].replace("{kind}", SETUP_KIND)}


def manual_steps(lock: dict[str, Any], policy: dict[str, Any]) -> list[dict[str, Any]]:
    """What the setup cannot do and a person must, each with its fix: the setup checks each one it can read."""
    secret = github.binding(lock)["decider_source"]["token_secret"]
    return [
        {"kind": "secret", "scope": "org", "name": secret,
         "fix": f"set the org secret {secret} to a token that reads the org's teams (read:org): the policy checks "
                f"read the deciders with it and fail closed without it"},
        {"kind": "team-members", "teams": decider_teams(policy),
         "fix": "add the people to each decider team in the code host: the policy checks read who may sign from the "
                "teams, and an empty team means no one may"},
    ]



def _profile(stack: str, role: str) -> tuple[str, list[str]]:
    """(the profile a repo mounts, warnings): its stack's, else the generic one (a meta repo: meta-pm)."""
    if (ROOT / "profiles" / f"{stack}.yaml").is_file():
        return stack, []
    fallback = "meta-pm" if role == "meta" else GENERIC_PROFILE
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


def labels(lock: dict[str, Any], profile: str) -> list[dict[str, str]]:
    """The contract's labels for the repo's profile (`app`: any profile but meta-pm)."""
    out = []
    for entry in github.binding(lock)["labels"]:
        scope = [str(x) for x in entry.get("profiles") or []]
        if not scope or profile in scope or ("app" in scope and profile != "meta-pm"):
            out.append({"name": entry["name"], "color": str(entry["color"]).lstrip("#"),
                        "description": str(entry.get("description") or "")})
    return out


def board(lock: dict[str, Any], p: Programme) -> dict[str, Any]:
    """What the board holds (the setup applies the union over the repos' pins): states and fields."""
    b = lock["board"]
    fields = {}
    for name, f in (b.get("fields") or {}).items():
        options = list(lock.get(f["options_from"]) or []) if f.get("options_from") else []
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
    profile, warnings = _profile(r["stack"], r["role"])
    policy = policy_json(lock, p, repo)
    files = {github.binding(lock)["policy_json"]["path"]: json.dumps(policy, indent=2) + "\n",
             **github.evaluator_files(lock), **github.workflow_files(lock, p),
             ".github/CODEOWNERS": github.render_codeowners(lock, p, repo), **github.form_files(lock, p, repo)}
    if r["role"] == "meta":
        files[PROGRAMME_JSON] = json.dumps(programme_json(p), indent=2) + "\n"
    else:
        files[".harness/profile.yaml"] = (ROOT / "profiles" / f"{profile}.yaml").read_text(encoding="utf-8")
    layout = (lock.get("repo_layout") or {}).get(r["role"]) or {}
    rulesets = github.rulesets(lock, p, repo)
    return {
        "manifest_schema": lock["manifest_schema"],
        "contract": lock["contract"],
        "repo": repo,
        "role": r["role"],
        "files": dict(sorted(files.items())),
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
        "labels": labels(lock, profile),
        "board": board(lock, p),
        "github": {"rulesets": rulesets, "event_policies": github.event_policies(lock)},
        "change_request": change_request(lock, p),
        "manual_steps": manual_steps(lock, policy),
        "warnings": list(p.delivery.warnings) + warnings,
    }
