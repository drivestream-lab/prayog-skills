"""Send-back: a version sent back to its producer."""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'send_back_name', 'send_back_path', 'send_back_gate', 'send_back_drops', 'send_back_route',
    'file_digest', 'send_back_state', '_item_folder',
]


def send_back_name(gate: str, at: dict | None = None) -> str:
    """The record's name for a gate and instance: `prd`, `contract-CTR-02`, `task-TSK-W1-01`, `wave-W2`."""
    at = at or {}
    if at.get("contract"):
        return f"{gate}-{at['contract']}"
    if at.get("task"):
        return f"{gate}-{at['task']}"
    if at.get("wave"):
        return f"{gate}-W{at['wave']}"
    return gate


def send_back_path(repo: Path, iid: str, gate: str, at: dict | None = None) -> Path:
    tpl = str(pm.contract()["artifacts"]["send-back"]["path"])
    return repo / tpl.replace("{id}", iid).replace("{gate}", send_back_name(gate, at))


def send_back_gate(name: str) -> str | None:
    """The gate a record's name belongs to (the longest gate id it starts with)."""
    hits = [g for g in pm.gates() if name == g or name.startswith(g + "-")]
    return max(hits, key=len) if hits else None


def send_back_drops(gate: str, iid: str, kind: str, repo: Path, instance: dict | None = None) -> list[str]:
    """A passing gate drops its own send-back record, and any left by a gate before it on the kind's path."""
    from prayog import graph
    before = {graph.skill_of(n) for n in graph.ancestors(pm.contract()["kind_graphs"].get(kind), gate)} \
        if gate in pm.kind_path(kind) else set()
    own = send_back_name(gate, instance)
    out = []
    for rel in pm.artifact_files("send-back", iid, repo):
        name = Path(rel).stem
        g = send_back_gate(name)
        if name == own or (not instance and name == gate) or g in before:
            out.append(rel)
    return out


def send_back_route(kind: str, gate: str, at_stage: str) -> tuple[str | None, str | None]:
    """(producer, review) a send-back returns to: the producer is the `revise` outcome of the pull request step
    (`at: pr`) or of the gate (`at: gate`); the review is the last review block between them on the kind's graph."""
    from prayog import graph
    node = pm.pr_step(gate) if at_stage == "pr" else gate
    producer = ((pm.contract()["nodes"].get(node) or {}).get("outcomes") or {}).get("revise") if node else None
    if not producer:
        return None, None
    order = [graph.node_name(b) for b in graph.flat(pm.contract()["kind_graphs"].get(kind) or [])]
    blocks = {graph.node_name(b): b for b in graph.flat(pm.contract()["kind_graphs"].get(kind) or [])}
    if gate not in order:
        return producer, None
    runs = [i for i, n in enumerate(order[:order.index(gate)]) if graph.skill_of(n) == producer]
    if not runs:  # the producer's last run before the gate (a staged skill runs several times)
        return producer, None
    between = order[runs[-1] + 1:order.index(gate)]
    review = next((n for n in reversed(between) if (blocks.get(n) or {}).get("block") == "review"), None)
    return producer, review


def file_digest(path: Path | None) -> str:
    import hashlib
    return hashlib.sha256(path.read_bytes()).hexdigest() if path and path.is_file() else ""


def send_back_state(kind: str, gate: str, iid: str, repo: Path, at: dict | None = None) -> dict | None:
    """Where a gate's send-back stands: None with no record; else the last round, `pending` (`work`: the
    producer has not revised since; `review`: the review has not re-run since; None: back at the gate),
    the refusals so far, the cap (defaults.gate_rounds, +1 once the owner extends) and the escalation."""
    from prayog.commands import check
    path = send_back_path(repo, iid, gate, at)
    if not path.is_file():
        return None
    m = pm.artifact_doc(path)
    rounds = [r for r in m.get("rounds") or [] if isinstance(r, dict)]
    if not rounds:
        return None
    last = rounds[-1]
    esc = m.get("escalation") if isinstance(m.get("escalation"), dict) else None
    cap = int(pm.contract()["gate_rounds"]) + (1 if esc and esc.get("decision") == "extend" else 0)
    hp = lambda node: check.handoff_path(node, iid, repo, at or {})[0] if node else None  # noqa: E731
    pending = None
    if last.get("work") and file_digest(hp(last["work"])) == last.get("work-digest"):
        pending = "work"
    elif last.get("review") and last.get("review-digest") and \
            file_digest(hp(last["review"])) == last.get("review-digest"):
        pending = "review"
    return {"path": path, "last": last, "pending": pending, "cap": cap, "escalation": esc,
            "refusals": sum(1 for r in rounds if r.get("at") == "gate"), "rounds": len(rounds)}


def _item_folder(tpl: str) -> str | None:
    """The folder an item owns in an artifact path (`docs/readiness/{id}/`), or None."""
    parts = tpl.split("/")
    for i, part in enumerate(parts[:-1]):
        if part == "{id}":
            return "/".join(parts[:i + 1]) + "/"
    return None
