#!/usr/bin/env python3
"""Generate delivery-contract.lock.json from delivery-contract.yaml, workflow.yaml
and the profile layouts (profiles/*.yaml).

Runtime validators run with a stdlib-only Python in programme repos and cannot
read YAML, so they read this lock. Maintainers regenerate it after a contract
or workflow change; prove_contract fails when it is stale.

Usage: gen_contract_lock.py [--check]   (needs PyYAML, e.g. .venv/bin/python)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
LOCK = ROOT / "delivery-contract.lock.json"


def build() -> dict:
    contract = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8"))
    workflow = yaml.safe_load((ROOT / contract.get("workflow", "workflow.yaml")).read_text(encoding="utf-8"))
    skills = {}
    for lane, spec in contract["lanes"].items():
        for name in spec["skills"]:
            skills[name] = {"lane": lane, "outcomes": {}}
    for name, node in (contract.get("steps") or workflow.get("nodes") or {}).items():
        if node.get("type") == "skill":
            skills.setdefault(name, {"lane": node.get("lane"), "outcomes": {}})
            skills[name]["outcomes"] = dict(node.get("outcomes") or {})
            if node.get("produces"):   # declared once, on the contract step (never in workflow.yaml)
                skills[name]["produces"] = list(node["produces"])
    return {
        "contract": f"{contract['id']}/v{contract['version']}",
        "lock_schema": contract["lock_schema"],
        "manifest_schema": contract["manifest_schema"],
        "bindings": {"github": github_binding(contract, contract["bindings"]["github"])},
        "generated_from": ["delivery-contract.yaml", contract.get("workflow", "workflow.yaml")],
        "lanes": contract["lanes"],
        "decision_kinds": contract["decision_kinds"],
        "gate_rounds": contract["defaults"]["gate_rounds"],
        "decision_packet": contract["decision_packet"],
        "gate_lanes": gate_lanes(contract),
        "manifest": contract["manifest"],
        "handoff": contract["handoff"],
        "stamp_fields": contract["stamp"]["fields"],
        "stamp_acts": contract["stamp"]["acts"],
        "stamp_agent_fields": contract["stamp"].get("agent_fields") or [],
        "stamp_contributor_field": contract["stamp"]["contributor_field"],
        "question_fields": contract["records"]["question"]["fields"],
        "question_meta": contract["records"]["question"]["meta"],
        "skills": dict(sorted(skills.items())),
        "artifacts": {k: dict(v) | {"drop-at": v.get("drop-at")} for k, v in contract["artifacts"].items()},
        "profiles": {p.stem: (yaml.safe_load(p.read_text(encoding="utf-8")) or {}).get("layout") or {}
                     for p in sorted((ROOT / "profiles").glob("*.yaml"))},
        "nodes": {name: {k: node[k] for k in ("type", "lane", "profile", "decider", "merge", "skill", "outcomes", "stages", "loop", "red-team", "handoff_from", "validator", "produces", "status", "needs", "consumes") if k in node}
                  | gate_rules(contract, name, node)
                  | ({"forge": {k: v for k, v in (node.get("forge") or {}).items()
                                if k in ("action", "requires", "commit_workspace", "sync_board")}} if node.get("forge") else {})
                  for name, node in (contract.get("steps") or workflow.get("nodes") or {}).items()},
        "gates": contract["gates"],
        "kind_flows": contract["kind_flows"],
        "task_gates": contract["task_gates"],
        "harness_paths": contract["harness_paths"],
        "independence": contract["independence"],
        "wave_signoff": contract["wave_signoff"],
        "agents": contract["agents"],
        "autonomy": contract["autonomy"],
        "stops": contract["stops"],
        "hold": contract["hold"],
        "teams": contract["teams"],
        "governance": contract["governance"],
        "records": {k: v["fields"] for k, v in contract["records"].items() if "fields" in v},
        "skill_roles": skill_roles(workflow),
        "item_id": contract["item_id"],
        "ids": contract["ids"],
        "drop_points": drop_points(contract),
        "repo_roles": contract["repo_roles"],
        "app_roles": contract["app_roles"],
        "role_profiles": contract["role_profiles"],
        "deciders": contract["roles"]["deciders"],
        "roles": contract["roles"],
        "branches": contract["branches"],
        "repo_layout": contract["repo_layout"],
        "decision_kinds_lanes": {k: v["lane"] for k, v in contract["decision_kinds"].items()},
        "forge_actions": contract["forge_actions"],
        "kinds": contract["kinds"],
        # each kind's path, verbatim from workflow.yaml (nested blocks kept): readers derive walk
        # records, upstream gates and drops from it
        "kind_graphs": {k: (v or {}).get("graph") or [] for k, v in (workflow.get("kinds") or {}).items()},
        "blocks": contract["blocks"],
        "conditions": contract.get("conditions") or {},
        "sources": contract.get("sources") or {},
        "code_access": contract.get("code_access") or {},
        "attributes": contract["attributes"],
        "board": contract["board"],
    }


def github_binding(contract: dict, gh: dict) -> dict:
    """The github binding as the contract states it, with the text of the evaluator's files (setup copies them)
    and, per repo role, the decider roles whose team needs team_access.permission there (team_access_roles)."""
    ev = gh["evaluator"]
    access = {"permission": gh["team_access"]["permission"],
              "roles": team_access_roles(contract, gh["team_access"]["permission"], gh["team_access"]["triage"])}
    return {**gh, "team_access": access,
            "evaluator": {**ev, "sources": {f: (ROOT / f).read_text(encoding="utf-8") for f in ev["files"]}}}


def team_access_roles(contract: dict, permission: str, triage: dict) -> dict:
    """{repo role: {decider role: permission}}: each decider role whose gate is approved on a repo of that role —
    the gate's decider, and for a gate whose decider comes from kind_flows.integrate_decider, each kind's — for
    every gate whose pull request merges (merge is a route) and whose repo_role holds the repo role (service: every
    app role, app_roles; any: every role); then each decider role `triage` names for the repo role, at triage."""
    out: dict = {}
    for role in contract["repo_roles"]:
        found: list[str] = []
        for g in contract["gates"].values():
            where = str(g.get("repo_role") or "any")
            applies = where in ("any", role) or (where == "service" and role in contract["app_roles"])
            if not applies or g.get("decider") in (None, "none"):
                continue
            found.append(g["decider"])
            if g.get("decider_from") == "kind_flows.integrate_decider":
                found += [f["integrate_decider"] for f in contract["kind_flows"].values() if f.get("integrate_decider")]
        out[role] = {d: permission for d in dict.fromkeys(found)}
        for d in triage.get(role) or []:
            if d in out[role]:
                raise SystemExit(f"bindings.github.team_access.triage.{role}: {d} already approves a gate there")
            out[role][d] = "triage"
    return out


def gate_rules(contract: dict, name: str, node: dict) -> dict:
    """A gate node's rules come from the contract's `gates` (workflow.yaml keeps order only):
    its decider, merge and validator script; its decider team approves its pull request."""
    g = (contract.get("gates") or {}).get(name) if node.get("type") == "gate" else None
    if g is None:
        return {}
    out = {k: g[k] for k in ("decider", "merge") if k in g}
    if g.get("decider") not in (None, "none"):
        out["skill"] = contract["close"]["skill"]
    if g.get("script"):
        out["validator"] = g["script"]
    return out


def gate_lanes(contract: dict) -> dict:
    """Each gate's lane: the lane of the step that produces the papers its pull request carries (the pull
    request step's revise outcome). The frontier reads it to tell which lane a gate closes."""
    steps = contract.get("steps") or {}
    nxt = lambda n: ((steps.get(n) or {}).get("outcomes") or {}).get("pass")  # noqa: E731
    out = {}
    for gate in contract["gates"]:
        pr = next((n for n, s in steps.items() if (s.get("forge") or {}).get("action") == "open_pr"
                   and (nxt(n) == gate or (nxt(n) not in contract["gates"] and nxt(nxt(n)) == gate))), None)
        producer = ((steps.get(pr) or {}).get("outcomes") or {}).get("revise") if pr else None
        lane = (steps.get(producer) or {}).get("lane") if producer else None
        if lane:
            out[gate] = lane
    return out


def drop_points(contract: dict) -> dict:
    """Every drop-at value → the workflow step and outcome that carries the drop: a gate id is
    its own gate's pass."""
    points = {}
    for a in contract["artifacts"].values():
        at = a.get("drop-at")
        if at in contract["gates"]:
            points[at] = {"node": at, "outcome": "pass"}
    return dict(sorted(points.items()))


def skill_roles(workflow: dict) -> dict[str, str]:
    """The role each skill runs as, from the kind graphs, nested blocks included (first role seen)."""
    roles: dict[str, str] = {}

    def walk(blocks):
        for step in blocks or []:
            if isinstance(step, dict):
                if step.get("skill") and step.get("role"):
                    roles.setdefault(step["skill"], step["role"])
                walk(step.get("body"))
    for kind in (workflow.get("kinds") or {}).values():
        walk((kind or {}).get("graph"))
    return dict(sorted(roles.items()))


def render() -> str:
    return json.dumps(build(), indent=2, sort_keys=False) + "\n"


SHAPE = ROOT / "tools" / "lock-shape.json"


def shape(node, at: str = "") -> set[str]:
    """Every key path of the lock and every member of a list of names: what a reader may rely on."""
    out: set[str] = set()
    if isinstance(node, dict):
        for k, v in node.items():
            p = f"{at}.{k}" if at else str(k)
            out |= {p} | shape(v, p)
    elif isinstance(node, list):
        for v in node:
            if isinstance(v, (dict, list)):
                out |= shape(v, f"{at}[]")
            elif isinstance(v, (str, int)) and not isinstance(v, bool):
                out.add(f"{at}[]={v}")
    return out


def shape_problem(prev: dict, lock: dict) -> str:
    """Why the lock cannot keep prev's lock_schema ("" when it can): a path removed or renamed needs a bump."""
    gone = sorted(set(prev.get("paths") or []) - shape(lock))
    if prev.get("lock_schema") is not None and lock["lock_schema"] < prev["lock_schema"]:
        return f"lock_schema {lock['lock_schema']} is below {prev['lock_schema']}"
    if gone and lock["lock_schema"] == prev.get("lock_schema"):
        more = f" and {len(gone) - 5} more" if len(gone) > 5 else ""
        return (f"the lock no longer has {', '.join(gone[:5])}{more}: a rename or removal — bump lock_schema in "
                f"delivery-contract.yaml")
    return ""


def render_shape(lock: dict) -> str:
    return json.dumps({"lock_schema": lock["lock_schema"], "paths": sorted(shape(lock))}, indent=0) + "\n"


IDS_DOC = ROOT / "references" / "ids.md"


def render_ids() -> str:
    """references/ids.md: the v3 id registry as a reading aid (generated; edit the contract)."""
    contract = yaml.safe_load((ROOT / "delivery-contract.yaml").read_text(encoding="utf-8"))
    ids, item = contract["ids"], contract["item_id"]
    out = ["# Ids (v3)", "",
           "Generated from `delivery-contract.yaml` `item_id` and `ids` by `tools/gen_contract_lock.py` — edit the contract,",
           "not this file. Validators build every id pattern from the same block.", "",
           "## Item ids — one format per kind", "",
           f"Every item id matches `{item['pattern']}` (at most {item['max_length']} characters). Inside it",
           "each kind has a format: governance `item_ids` over these defaults; a kind without one takes `*`.",
           "`/triage-item` proposes the id (`bin/prayog ids`); the gates refuse one outside its format.", "",
           "| Kind | Default format |", "|---|---|"]
    out += [f"| {k} | `{f}` |" for k, f in item["formats"].items()]
    out += ["", "`{prog}` governance programme_code · `{repo}` the intake repo's `repos.<repo>.code` · "
            "`{issue}` the intake issue number · `{nnn}` the next free number of the kind, zero-padded · "
            "`{KIND}` the kind upper-cased.", "",
           "## Revisions", "",
           f"A PRD a later lane rejected is re-triaged as the next revision of its item's id: every "
           f"format may end with `{item['revision']}` (`INIT-XXX-010` → `INIT-XXX-010-001`, then `-002`). A "
           f"revision is a new item whose PRD supersedes the one before; it keeps its base id's number "
           f"(`bin/prayog ids propose --revision-of <id>`). Its PRD supersedes the item before it (`supersedes:`); "
           f"every paper of the items it supersedes drops at its {' and '.join(item['superseded_drop_at'])} gates "
           f"(each in its repo), and their ledger claims are released at its solution gate.", "",
           "## Artifact ids — three letters, a hyphen, a number", "",
           "`{nn}` is at least two digits and grows past them (`REQ-99`, `REQ-100`), `{nnn}` at least three "
           "(`TCS-999`, `TCS-1000`); ids sort by their numbers. Every pattern is built from the format below.", "",
           "| Id | Name | Namespace | Minted by | Lives in |", "|---|---|---|---|---|"]
    for prefix, a in ids["artifact"].items():
        shape = a.get("format", "{prefix}-{nn}").replace("{prefix}", prefix)
        aliases = [str(x) for x in (a.get("aliases") or []) if str(x).strip()]
        if aliases:
            alt = ", ".join(f"`{a.get('format', '{prefix}-{nn}').replace('{prefix}', al)}`" for al in aliases)
            cell = f"`{shape}` (or {alt})"
        else:
            cell = f"`{shape}`"
        out.append(f"| {cell} | {a['name']} | {a['namespace']} | `/{a['minted_by']}` | {a['lives_in']} |")
    q = ids["question"]
    out += ["", "## Questions", "", f"`{q['format']}` — {q['name']}; ids run on across rounds.", "",
            "## Check and rubric rows", "", "| Rows | Name | Skill |", "|---|---|---|"]
    for k, c in ids["checks"].items():
        out.append(f"| {c['rows'][0]}–{c['rows'][-1]} | {c['name']} | `/{c['skill']}` |")
    f = ids["file"]["adr"]
    out += ["", "## Files", "", f"`{f['format']}` — {f['name']}.", "",
            "In anything a person reads, an id carries its name the first time it appears:",
            "`CTR-03 (contract: …)` or `contract CTR-03`.", ""]
    return "\n".join(out)


def main(argv: list[str]) -> int:
    text, ids = render(), render_ids()
    lock = json.loads(text)
    prev = json.loads(SHAPE.read_text(encoding="utf-8")) if SHAPE.is_file() else {}
    problem = shape_problem(prev, lock)
    if problem:
        print(f"FAIL  {problem}")
        return 1
    shaped = render_shape(lock)
    if argv[1:] == ["--check"]:
        stale = [p.name for p, t in ((LOCK, text), (IDS_DOC, ids), (SHAPE, shaped))
                 if not p.is_file() or p.read_text(encoding="utf-8") != t]
        if stale:
            print(f"FAIL  {', '.join(stale)} stale; run tools/gen_contract_lock.py")
            return 1
        print("PASS  delivery-contract.lock.json, references/ids.md and tools/lock-shape.json match the contract")
        return 0
    LOCK.write_text(text, encoding="utf-8")
    IDS_DOC.write_text(ids, encoding="utf-8")
    SHAPE.write_text(shaped, encoding="utf-8")
    print(f"wrote {LOCK.name}, references/{IDS_DOC.name} and tools/{SHAPE.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
