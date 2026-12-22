"""The contract (the lock) and the lookups that read only it: vocabularies, lanes, outcomes, gates, kind paths, rule modules, caps."""
from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path

__all__ = [
    'ROOT', 'LOCK', 'contract', 'binding', 'vocab', 'lane_of', 'outcome_target', 'outcome_stage', 'decision_kind', 'source_stages',
    'handoff_outcome', 'loop_cap', 'question_cap', 'loop_node', 'escalation_kinds', 'answered_by',
    'dependency_field', 'PLACEHOLDER', 'gates', 'kind_path', 'gate_upstream', 'walk_steps',
    'gate_decider', '_layout_keys', 'item_scoped', 'pr_step', 'rule', 'rule_exists', 'gate_script',
    'registry_roles',
]


ROOT = Path(__file__).resolve().parents[2]


LOCK = ROOT / "delivery-contract.lock.json"


@lru_cache(maxsize=1)
def contract() -> dict:
    return json.loads(LOCK.read_text(encoding="utf-8"))


def binding(c: dict | None = None) -> dict:
    """The code host's binding of the contract (labels, rulesets, the `prayog` check, policy.json): github, the only
    host today."""
    return (c or contract())["bindings"]["github"]


def vocab(name: str) -> list[str]:
    return list(contract()["manifest"]["vocab"][name])


def lane_of(skill: str) -> str | None:
    return (contract()["skills"].get(skill) or {}).get("lane")


def outcome_target(skill: str, outcome: str, stage: str | None = None) -> str | None:
    """Where the skill's outcome leads: at a stage the skill runs in (steps.<skill>.stages), that stage's own
    target, else the skill's (steps.<skill>.outcomes); with no stage named, the one stage that declares the
    outcome (outcome_stage)."""
    stages = (contract()["nodes"].get(skill) or {}).get("stages") or {}
    staged = stages.get(stage if stage is not None else outcome_stage(skill, outcome)) or {}
    return staged.get(outcome) or ((contract()["skills"].get(skill) or {}).get("outcomes") or {}).get(outcome)


def outcome_stage(skill: str, outcome: str | None) -> str | None:
    """The stage whose own outcomes name this one, when exactly one does (a write-prd paper handed on as
    `promoted` was written at stage promote); None when the outcome is shared or no stage names it."""
    stages = (contract()["nodes"].get(skill) or {}).get("stages") or {}
    named = [st for st, outs in stages.items() if outcome in (outs or {})]
    return named[0] if len(named) == 1 else None


def decision_kind(kind: str) -> dict | None:
    return contract()["decision_kinds"].get(kind)


def source_stages() -> list[str]:
    return list(contract()["manifest"]["source_stages"])


def handoff_outcome(table: str, key: str) -> str | None:
    return (contract()["handoff"].get(table) or {}).get(key)


def loop_cap(node: str) -> int:
    """The loop's max-rounds from the workflow node (lock)."""
    return int(((contract()["nodes"].get(node) or {}).get("loop") or {}).get("max-rounds") or 5)


def question_cap(node: str) -> int | None:
    """The loop's max-questions from the workflow node (lock): the most questions one round asks."""
    q = ((contract()["nodes"].get(node) or {}).get("loop") or {}).get("max-questions")
    return int(q) if q else None


def loop_node(lane: str) -> str | None:
    """The workflow node whose author-judge loop the lane runs (`loop:` on a node of that lane)."""
    return next((n for n, v in contract()["nodes"].items() if v.get("loop") and v.get("lane") == lane), None)


def escalation_kinds(lane: str | None = None) -> list[str]:
    """Decision kinds marked `escalation: true` (of one lane, when given)."""
    return [k for k, v in contract()["decision_kinds"].items()
            if v.get("escalation") and (lane is None or v.get("lane") == lane)]


def answered_by() -> list[str]:
    """Who may answer a question (records.question `answered-by`; manifest.vocab.answered_by).
    An `escalation: true` kind, and any question raised on a capped loop, is answered by `owner`."""
    return vocab("answered_by")


def dependency_field(kind: str) -> str | None:
    """The question field a kind names its dependency in (decision_kinds.<kind>.dependency)."""
    return (decision_kind(kind) or {}).get("dependency")


PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")


def gates() -> dict:
    return contract()["gates"]


def _flat(blocks) -> list[dict]:
    """Every block of a kind graph in order, nested bodies and fork branches included (prayog/graph.py)."""
    from prayog import graph
    return graph.flat(blocks)


def kind_path(kind: str) -> list[str]:
    """The item's path: its kind graph's steps and gates in order, nested blocks included."""
    return [b.get("skill") or b.get("id") for b in _flat(contract()["kind_graphs"].get(kind))
            if b.get("block") in ("step", "review", "gate")]


def gate_upstream(gate: str, kind: str, holds) -> str | None:
    """The gate's upstream as the item runs: `gates.<gate>.upstream`, or, when that gate is not on the kind's path or
    its `when` does not hold (`holds(condition)`), that gate's own upstream, and so on. None when none is."""
    on = {b.get("id"): b for b in _flat(contract()["kind_graphs"].get(kind)) if b.get("block") == "gate"}
    up = gates()[gate].get("upstream")
    while up and not (up in on and (not on[up].get("when") or holds(on[up]["when"]))):
        up = gates()[up].get("upstream")
    return up


def walk_steps(kind: str, gate: str) -> list[str]:
    """The steps on the kind path since the previous gate: the walk record a gate checks (a skill that runs in
    several stages, once)."""
    from prayog import graph
    if gate not in kind_path(kind):
        return []
    return list(dict.fromkeys(graph.skill_of(n) for n in graph.gate_walk(contract()["kind_graphs"].get(kind), gate)))


def gate_decider(gate: str, kind: str) -> str:
    """The gate's decider, or the kind's own when the gate has `decider_from` (kind_flows.<key>)."""
    g = gates()[gate]
    src = g.get("decider_from")
    if src:
        table, key = src.split(".", 1)
        return (contract()[table].get(kind) or {}).get(key) or g.get("decider", "")
    return g.get("decider", "")


def _layout_keys() -> set[str]:
    return {k for lay in contract()["profiles"].values() for k in lay}


def item_scoped(art: str) -> bool:
    """An artifact the item owns: its path is built from the item id."""
    return "{id}" in str(contract()["artifacts"][art]["path"])


def pr_step(gate: str) -> str | None:
    """The pull request step whose pass is the gate, or a review whose pass is the gate (a task's pull request
    opens before its review)."""
    nodes = contract()["nodes"]
    nxt = lambda n: ((nodes.get(n) or {}).get("outcomes") or {}).get("pass")  # noqa: E731
    return next((n for n, s in nodes.items() if (s.get("forge") or {}).get("action") == "open_pr"
                 and (nxt(n) == gate or (nxt(n) not in gates() and nxt(nxt(n)) == gate))), None)


def rule(ref: str):
    """The rule module a contract key names: `papers.<paper>` (a step's validator), `gates.<gate>` (a gate's
    script) — prayog/rules/<ref>.py."""
    import importlib
    return importlib.import_module(f"prayog.rules.{ref}")


def rule_exists(ref: str) -> bool:
    """Whether the rule module a contract key names is in this release."""
    return (ROOT / "prayog" / "rules" / (ref.replace(".", "/") + ".py")).is_file()


def gate_script(gate: str):
    """The gate's script module (gates.<gate>.script), or None for a gate without one."""
    name = gates()[gate].get("script")
    return rule(name) if name else None


def registry_roles() -> list[str]:
    """Every role the contract names: who works (core, optional) and who signs (deciders)."""
    r = contract()["roles"]
    return [x for k in ("core", "optional", "deciders") for x in r.get(k) or []]
