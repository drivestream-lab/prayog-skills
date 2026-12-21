"""Graph v2: the kind graph as a DAG.

A kind graph is a list of blocks (workflow.yaml `kinds.<kind>.graph`):
  step | review   one skill
  gate            a gate id
  parallel | loop the same body per instance (`of`, `from`)
  fork            different branches (`branches: [{lane, when, body}]`), joined
  stop            the end

The DAG answers what a flattened line cannot once a graph forks: a gate's walk is
the steps between the gate and its nearest upstream gates on its own branch, and
"what comes before X" is X's ancestors, not everything listed earlier.

A skill that runs more than once in a kind (the PM lane's author and judge) names a
`stage` on every one of its blocks: the node is `skill@stage`, so each run is its
own node. A repeat without its stage is refused (validate).
Stdlib only.
"""
from __future__ import annotations

NODE_BLOCKS = ("step", "review", "gate")


def node_name(b: dict) -> str | None:
    """The node's identity: `skill@stage` for a staged block, else its skill or gate id."""
    if b.get("skill") and b.get("stage"):
        return f"{b['skill']}@{b['stage']}"
    return b.get("skill") or b.get("id")


def skill_of(name: str | None) -> str | None:
    """The skill (or gate id) a node name runs: `write-prd@candidate-1` → `write-prd`."""
    return name.split("@", 1)[0] if name else name


def flat(blocks) -> list[dict]:
    """Every block, nested bodies and fork branches included, in graph order."""
    out: list[dict] = []
    for b in blocks or []:
        if isinstance(b, dict):
            out.append(b)
            for br in b.get("branches") or []:
                out += flat((br or {}).get("body"))
            out += flat(b.get("body"))
    return out


def dag(blocks, preds=()) -> tuple[list[tuple[str, str, tuple[str, ...]]], list[str]]:
    """The graph's nodes as (name, 'gate'|'step', predecessors), and its exits. A fork's branches and a
    parallel/loop body all start from the entry predecessors; their exits are the union of the branches'."""
    nodes: list[tuple[str, str, tuple[str, ...]]] = []
    cur = list(preds)
    for b in blocks or []:
        if not isinstance(b, dict):
            continue
        t = b.get("block")
        if t in NODE_BLOCKS:
            name = node_name(b)
            nodes.append((name, "gate" if t == "gate" else "step", tuple(cur)))
            cur = [name]
        elif t in ("parallel", "loop"):
            sub, cur = dag(b.get("body"), cur)
            nodes += sub
        elif t == "fork":
            exits: list[str] = []
            for br in b.get("branches") or []:
                sub, ex = dag((br or {}).get("body"), cur)
                nodes += sub
                exits += ex
            cur = exits or cur
    return nodes, cur


def _index(graph):
    nodes, _ = dag(graph)
    preds: dict[str, set[str]] = {}
    kinds: dict[str, str] = {}
    order: list[str] = []
    for n, t, p in nodes:
        preds.setdefault(n, set()).update(p)
        kinds[n] = t
        if n not in order:
            order.append(n)
    return preds, kinds, order


def ancestors(graph, node: str) -> list[str]:
    """Every node that runs before `node` on some path to it, in graph order (node names: `skill@stage` for a
    staged node)."""
    preds, _, order = _index(graph)
    seen: set[str] = set()
    stack = list(preds.get(node, ()))
    while stack:
        n = stack.pop()
        if n not in seen:
            seen.add(n)
            stack += preds.get(n, ())
    return [n for n in order if n in seen]


def ran_before(graph, skill: str, node: str) -> bool:
    """The skill runs before `node` in some stage: one of its nodes is an ancestor of `node`."""
    return skill in {skill_of(n) for n in ancestors(graph, node)}


def gate_walk(graph, gate: str) -> list[str]:
    """The steps a gate checks: between the gate and its nearest upstream gates, on its own branch(es) (node
    names: a staged skill once per stage)."""
    preds, kinds, order = _index(graph)
    seen: set[str] = set()
    out: set[str] = set()
    stack = list(preds.get(gate, ()))
    while stack:
        n = stack.pop()
        if n in seen:
            continue
        seen.add(n)
        if kinds.get(n) == "gate":
            continue
        out.add(n)
        stack += preds.get(n, ())
    return [n for n in order if n in out]


def validate(graph, blocks: list[str], conditions: dict, sources: dict) -> list[str]:
    """Grammar errors in one kind graph: unknown block types, `when` outside the condition vocabulary, `from`
    outside the sources, `needs`/`covers` naming no parallel block, a fork without branches or lanes, a skill that
    repeats without its stage (or two runs of one skill@stage), a stage on a block that runs no skill."""
    errs: list[str] = []
    parallels = {b.get("id") for b in flat(graph) if b.get("block") == "parallel"}
    runs: dict[str, list[dict]] = {}
    for b in flat(graph):
        if b.get("block") in ("step", "review") and b.get("skill"):
            runs.setdefault(b["skill"], []).append(b)
        elif "stage" in b:
            errs.append(f"{node_name(b) or b.get('block')}: a stage names a run of a skill; a "
                        f"{b.get('block')} block runs none")
    for skill, bs in runs.items():
        if len(bs) < 2:
            continue
        if any(not b.get("stage") for b in bs):
            errs.append(f"{skill}: runs {len(bs)} times in the kind; every run names its stage (node {skill}@stage)")
        stages = [b.get("stage") for b in bs if b.get("stage")]
        for st in sorted({x for x in stages if stages.count(x) > 1}):
            errs.append(f"{skill}@{st}: two runs of one stage; each run is its own stage")
    for b in flat(graph):
        t = b.get("block")
        where = node_name(b) or b.get("id") or t
        if t not in blocks:
            errs.append(f"{where}: unknown block {t!r}")
        whens = [b.get("when")] + [(br or {}).get("when") for br in b.get("branches") or []]
        for w in [w for w in whens if w]:
            if w not in conditions:
                errs.append(f"{where}: when {w!r} is not a declared condition")
        if t == "fork":
            brs = b.get("branches") or []
            if len(brs) < 2:
                errs.append(f"{where}: a fork needs at least two branches")
            for br in brs:
                if not (br or {}).get("lane"):
                    errs.append(f"{where}: every fork branch names its lane")
            if b.get("join", "all") != "all":
                errs.append(f"{where}: a fork joins all its branches (join: all)")
        if t == "parallel":
            if b.get("from") and b["from"] not in sources:
                errs.append(f"{where}: from {b['from']!r} is not a declared source")
            if b.get("join", "all") not in ("all", "incremental"):
                errs.append(f"{where}: join is all or incremental (a per-instance wait is `needs` downstream)")
        needs = b.get("needs")
        if needs and (not isinstance(needs, dict) or needs.get("each") not in parallels or not needs.get("match")):
            errs.append(f"{where}: needs names a parallel block (`each`) and the instance fields to match")
        if b.get("covers") and b["covers"] not in parallels:
            errs.append(f"{where}: covers {b['covers']!r} names no parallel block")
    return errs
