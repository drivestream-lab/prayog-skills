"""Graph v2: the kind graph as a DAG (rc.9, #203).

A kind graph is a list of blocks (workflow.yaml `kinds.<kind>.graph`):
  step | review   one skill
  gate            a gate id
  parallel | loop the same body per instance (`of`, `from`)
  fork            different branches (`branches: [{lane, when, body}]`), joined
  stop            the end

The DAG answers what a flattened line cannot once a graph forks: a gate's walk is
the steps between the gate and its nearest upstream gates on its own branch, and
"what comes before X" is X's ancestors, not everything listed earlier.
Stdlib only.
"""
from __future__ import annotations

NODE_BLOCKS = ("step", "review", "gate")


def node_name(b: dict) -> str | None:
    return b.get("skill") or b.get("id")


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
    """Every node that runs before `node` on some path to it, in graph order."""
    preds, _, order = _index(graph)
    seen: set[str] = set()
    stack = list(preds.get(node, ()))
    while stack:
        n = stack.pop()
        if n not in seen:
            seen.add(n)
            stack += preds.get(n, ())
    return [n for n in order if n in seen]


def gate_walk(graph, gate: str) -> list[str]:
    """The steps a gate checks: between the gate and its nearest upstream gates, on its own branch(es)."""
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
