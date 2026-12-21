"""Sources and callouts (references/sources.md), and citations of papers dropped before the citing one."""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

__all__ = [
    'SOURCE_STATUSES', 'source_repo', 'source_status', 'signing_gate', 'same_gate', 'check_sources',
    'gate_source_risks', '_drop_node', 'outlived_by', 'walk_time_citations',
]


SOURCE_STATUSES = ("signed", "unsigned", "stale", "partial", "missing")


def source_repo(here: Path, name: str | None) -> Path:
    """The checkout a source lives in: this repo, or a clone beside it."""
    n = str(name or "").split("/")[-1]
    return here if not n or n == here.name else here.parent / n


def source_status(here: Path, src: dict) -> tuple[str | None, str | None]:
    """(the status git shows for a source row, a problem reading it). None status: not computable."""
    repo = source_repo(here, src.get("repo"))
    path, commit = str(src.get("path") or ""), str(src.get("commit") or "")
    if not (here / ".git").exists():
        return None, None  # a bare checkout (no git): the status cannot be computed, and is not refused
    if not repo.is_dir():
        return None, f"{src.get('repo')} is not cloned beside {here.name}"
    if not (repo / ".git").exists():
        return None, None  # beside, but not a git checkout: the status cannot be computed
    at = pm._git_out(repo, "rev-parse", "-q", "--verify", f"{commit}:{path}") if commit else None
    if not at:
        return None, f"{path} is not in {repo.name} at {commit[:12] or '(no commit)'}"
    on = pm._git_out(repo, "rev-parse", "-q", "--verify", f"{pm.integration_ref(repo)}:{path}")
    return ("unsigned" if not on else "signed" if on == at else "stale"), None


def signing_gate(art: str) -> str | None:
    """The gate that signs an artifact (contract gates.<gate>.signs)."""
    return next((g for g, v in pm.contract()["gates"].items() if art in (v.get("signs") or [])), None)


def same_gate(art: str, node: str) -> bool:
    """An upstream signed by the same gate as this step's own papers (the impact map with the solution), or one no
    gate signs that the gate drops (a PRD candidate): being unsigned while the lane is in flight is how it
    should be, not a risk."""
    arts = pm.contract()["artifacts"]

    def gate_of(a: str) -> str | None:
        return signing_gate(a) or (arts.get(a) or {}).get("drop-at")
    mine = {gate_of(a) for a in (pm.contract()["nodes"].get(node) or {}).get("produces") or []} - {None}
    return gate_of(art) in mine


def check_sources(m: dict, node: str, here: Path, iid: str, fm: dict | None = None) -> list[str]:
    """The step's upstream as its manifest records it, against the contract's `consumes` for the step."""
    return _source_problems(m, node, here, iid, str((fm or {}).get("kind") or ""))


def _source_problems(m: dict, node: str, here: Path, iid: str, kind: str = "") -> list[str]:
    consumes = (pm.contract()["nodes"].get(node) or {}).get("consumes") or []
    # mandatory only where the kind's path produces it (a chore's path writes no work-manifest)
    consumes = [dict(c, mandatory=bool(c.get("mandatory")) and (not kind or pm.produces_on_path(kind, c["artifact"])))
                for c in consumes]
    if not consumes:
        return []
    errs: list[str] = []
    rows = [s for s in m.get("sources") or [] if isinstance(s, dict)]
    called = {str(c.get("source")) for c in m.get("callouts") or [] if isinstance(c, dict) and c.get("what")}
    arts = pm.contract()["artifacts"]
    for need in consumes:
        art = need["artifact"]
        mine = [s for s in rows if s.get("artifact") == art]
        present = [s for s in mine if s.get("status") != "missing"]
        if need.get("mandatory") and not present:
            errs.append(f"missing-source: {art} is the basis of {node} — without it there is nothing to trace to "
                        f"(record it in sources, read at its commit)")
    for s in rows:
        art, st = s.get("artifact"), s.get("status")
        if art not in arts:
            errs.append(f"bad-source: {art!r} is not a contract artifact")
            continue
        if st not in SOURCE_STATUSES:
            errs.append(f"bad-source: {art} status {st!r} is not one of {', '.join(SOURCE_STATUSES)}")
            continue
        if st != "signed" and str(art) not in called and not (st == "unsigned" and same_gate(str(art), node)):
            errs.append(f"uncalled-out: {art} is {st} — say what that means for this artifact (callouts)")
        if st == "missing":
            continue
        if not pm._template_regex(str(arts[art]["path"]), iid).fullmatch(str(s.get("path") or "")):
            errs.append(f"wrong-source-path: {art} lives at {arts[art]['path']}, not {s.get('path')!r}")
            continue
        got, problem = source_status(here, s)
        if problem:
            errs.append(f"unread-source: {art}: {problem}")
        elif got is not None and st != "partial" and got != st:
            errs.append(f"wrong-source-status: {art} is recorded {st}, git shows {got}")
    return errs


def gate_source_risks(gate: str, iid: str, repo: Path, instance: dict | None = None) -> tuple[list[str], list[str]]:
    """(callouts of the papers a gate signs — accepted by signing, refusals: a mandatory upstream still not
    signed). Recomputed at signing time; papers without sources add nothing."""
    risks, refuse = [], []
    c = pm.contract()
    producers = {a: n for n, v in c["nodes"].items() for a in (v.get("produces") or [])}
    for art in (c["gates"].get(gate) or {}).get("signs") or []:
        for rel in pm.artifact_files(art, iid, repo):
            if instance and "{contract}" in str(c["artifacts"][art]["path"]) and \
                    not pm._instance_match(str(c["artifacts"][art]["path"]), rel, iid, instance):
                continue
            doc = pm.artifact_doc(repo / rel)
            mandatory = {x["artifact"] for x in (c["nodes"].get(producers.get(art, "")) or {}).get("consumes") or []
                         if x.get("mandatory")}
            for co in doc.get("callouts") or []:
                if isinstance(co, dict) and co.get("what"):
                    risks.append(f"{rel}: {co.get('source')} — {co['what']}"
                                 + (f" ({co['effect']})" if co.get("effect") else ""))
            for s in doc.get("sources") or []:
                if not isinstance(s, dict) or s.get("artifact") not in mandatory or s.get("status") == "missing" \
                        or signing_gate(str(s.get("artifact"))) == gate:  # signed by this very gate
                    continue
                got, _ = source_status(repo, s)
                if got == "unsigned":
                    refuse.append(f"unsigned-upstream: {rel} was made from {s.get('artifact')} that is not signed "
                                  f"({s.get('path')} in {s.get('repo')}) — sign it first, then this gate")
    return risks, refuse


def _drop_node(art: str) -> str | None:
    """The node at which an artifact is dropped (its drop point's node), None when it is kept."""
    c = pm.contract()
    d = (c["artifacts"].get(art) or {}).get("drop-at")
    return (c["drop_points"].get(d) or {}).get("node") if d else None


def outlived_by(cited: str, citing: str, kind: str) -> bool:
    """`cited` is deleted before `citing`: dropped at a node that comes before the citing artifact's drop (or the
    citing artifact is never dropped)."""
    a, b = _drop_node(cited), _drop_node(citing)
    if a is None or a == b:
        return False
    if b is None:
        return True
    from prayog import graph
    g = pm.contract()["kind_graphs"].get(kind)
    return graph.ran_before(g, a, b) if g else False


def walk_time_citations(text: str, citing: str, iid: str, kind: str) -> list[str]:
    """Paths, in the body, to papers deleted before this one (a structural fact, never a guess at prose: a
    decision's source is the manifest's source_stage + q; prose citations are the judges' to flag)."""
    c = pm.contract()
    body = text.split("## manifest", 1)[0]
    out = []
    for art, spec in c["artifacts"].items():
        if not outlived_by(art, citing, kind):
            continue
        rx = pm._template_regex(str(spec["path"]), iid).pattern.lstrip("^").rstrip("$")
        hit = re.search(r"(?<![\w./-])" + rx + r"(?![\w/-])", body)
        if hit:
            out.append(f"walk-time-citation: cites {hit.group(0)!r} ({art}), which is deleted before this paper — "
                       f"cite the durable form (the decision's source_stage and q, or fold the answer in)")
    return list(dict.fromkeys(out))
