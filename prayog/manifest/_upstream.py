"""A step's upstream (references/sources.md § Upstream): the gates that sign what the step consumes, derived from the
contract's `consumes`, and the one check every handover runs — at the step's start (prayog claim, prayog upstream)
and at its gate. Each upstream paper is read on its repo's integration branch (pm.integration_ref), never a working
tree or another branch; a paper the step's own gate signs or drops is the lane's own, never upstream."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from prayog import manifest as pm

__all__ = ['step_gate', 'step_upstream', 'gate_steps', 'gate_upstream', 'upstream_reads', 'upstream_refusals',
           'gate_upstream_refusals']


@lru_cache(maxsize=None)
def _walks() -> dict[str, str]:
    from prayog import graph
    c = pm.contract()
    out: dict[str, str] = {}
    for g in c["kind_graphs"].values():
        for gid in c["gates"]:
            for n in graph.gate_walk(g, gid):
                out.setdefault(str(graph.skill_of(n)), gid)
    return out


def step_gate(node: str) -> str | None:
    """The step's own gate: the one whose walk holds it (the steps since the gate before it)."""
    return _walks().get(node)


def step_upstream(node: str) -> list[dict]:
    """[{gate, artifact, mandatory}]: each artifact the step consumes (nodes.<step>.consumes) that a gate other than
    the step's own signs. An optional one becomes required where it is present (upstream_reads)."""
    own = step_gate(node)
    out = []
    for x in (pm.contract()["nodes"].get(node) or {}).get("consumes") or []:
        g = pm.signing_gate(x["artifact"])
        if g and g != own:
            out.append({"gate": g, "artifact": x["artifact"], "mandatory": bool(x.get("mandatory"))})
    return out


def gate_steps(gate: str) -> list[str]:
    """The steps whose work a gate signs: its walk's, and the producers of what it signs."""
    c = pm.contract()
    signs = set(c["gates"][gate].get("signs") or [])
    return list(dict.fromkeys([n for n, g in _walks().items() if g == gate] +
                              [n for n, v in c["nodes"].items() if signs & set(v.get("produces") or [])]))


def gate_upstream(gate: str, kind: str, holds) -> list[str]:
    """The gates before this one as the item runs, in path order: each gate that signs what its steps consume
    (step_upstream). One off the kind's path, or whose `when` does not hold (`holds(condition)`), hands over its own
    upstream (a task waits for the plan; with one service repo there is no plan, and it waits for the spec)."""
    from prayog import graph
    on = {b.get("id"): b for b in graph.flat(pm.contract()["kind_graphs"].get(kind)) if b.get("block") == "gate"}
    seen, out = {gate}, []

    def walk(g: str) -> None:
        for u in dict.fromkeys(x["gate"] for s in gate_steps(g) for x in step_upstream(s)):
            if u in seen:
                continue
            seen.add(u)
            if u in on and (not on[u].get("when") or holds(on[u]["when"])):
                out.append(u)
            else:
                walk(u)
    walk(gate)
    order = pm.kind_path(kind)
    return sorted(out, key=lambda g: order.index(g) if g in order else len(order))


def _design(here: Path) -> Path | None:
    try:
        return pm.design_repo(here)
    except pm.DesignRepoError:
        return None


def upstream_reads(node: str, iid: str, here: Path, kind: str | None, holds, contract: str | None = None) -> list[dict]:
    """[{gate, artifact, repo (a Path, or None when not cloned), name, path, waiting}]: every upstream paper the step
    reads,
    instance by instance — the PRD on meta; the impact map, solution and plan on the solution-design repo; each
    contract (its provider's) the signed solution gives this repo to provide or consume (every one, in the
    solution-design repo); the spec lane's papers of this repo (in the solution-design repo: of every repo the plan
    covers, else of each repo the impact map puts in, `waiting` — one not signed yet waits, and one at least is
    signed). A gate off the item's path, or whose `when` does not hold, is not read (with no kind known, every one
    is)."""
    from prayog import graph
    c = pm.contract()
    on = {b.get("id"): b for b in graph.flat(c["kind_graphs"].get(kind or "")) if b.get("block") == "gate"}
    design = _design(here)
    in_design = design is not None and design.resolve() == here.resolve()
    out: list[dict] = []
    for up in step_upstream(node):
        g, art = up["gate"], up["artifact"]
        if kind and not (g in on and (not on[g].get("when") or holds(on[g]["when"]))):
            continue
        tpl, role = str(c["artifacts"][art]["path"]), c["gates"][g]["repo_role"]
        rows: list[tuple] = []   # (repo name, path[, waiting])
        if role == "meta":
            meta = pm.programme_meta(here.resolve())
            rows = [(meta.name if meta else "the meta repo", tpl.replace("{id}", iid))]
        elif role == pm.DESIGN_ROLE:
            rows = [(design.name if design else "the solution-design repo", tpl.replace("{id}", iid))]
        elif "{contract}" in tpl:
            sol = pm.manifest(_signed(design, f"docs/solution/{iid}.md") or "")[0] or {}
            for ct in sol.get("contracts") or []:
                if not isinstance(ct, dict) or (contract and ct.get("id") != contract):
                    continue
                prov = str(ct.get("provider")).split("/")[-1]
                if in_design or here.name in [prov, *(str(x).split("/")[-1] for x in ct.get("consumers") or [])]:
                    rows.append((prov, tpl.format(id=iid, contract=ct.get("id"), version=ct.get("version"))))
        elif in_design:
            plan = here / "docs" / "plan" / f"{iid}.md"   # the plan lane's own paper: read where it is
            covers = (pm.manifest(plan.read_text(encoding="utf-8"))[0] or {}).get("covers") if plan.is_file() else None
            waiting = not isinstance(covers, list)   # before the plan: an impacted repo not signed yet is waiting
            impact = pm.manifest(_signed(design, f"docs/impact/{iid}.md") or "")[0] or {}
            names = sorted({str(x.get("repo")).split("/")[-1] for x in impact.get("repos") or []
                            if isinstance(x, dict) and x.get("verdict") in ("in", "maybe")}) if waiting \
                else [str(r).split("/")[-1] for r in covers]
            rows = [(n, tpl.replace("{id}", iid), waiting) for n in names]
        else:
            rows = [(here.name, tpl.replace("{id}", iid))]
        for name, rel, *wait in rows:
            repo = here.parent / name if (here.parent / name).is_dir() else None
            out.append({"gate": g, "artifact": art, "repo": repo, "name": name, "path": rel,
                        "waiting": bool(wait and wait[0])})
    return out


def _signed(repo: Path | None, rel: str) -> str | None:
    """pm.signed_text, with an integration branch that cannot be read as nothing signed: the read of the paper
    itself refuses it, naming the branch."""
    try:
        return pm.signed_text(repo, rel)
    except pm.IntegrationError:
        return None


def _blob(repo: Path, ref: str, rel: str) -> str | None:
    return pm._git_out(repo, "rev-parse", "-q", "--verify", f"{ref}:{rel}")


def upstream_refusals(node: str, iid: str, here: Path, kind: str | None, holds, contract: str | None = None,
                      fetched: set | None = None) -> tuple[list[str], list[str]]:
    """(refusals, reads) for the step's upstream (upstream_reads), each read on its repo's integration branch,
    fetched first when the repo has a forge remote:
      unsigned-upstream   the paper is not on the integration branch (or its repo is not cloned beside this one)
      stale-upstream      a paper of the step (its manifest `sources`) read it at a commit whose content differs
                          from the integration branch's now
    `reads` are `source:` lines — artifact, repo, path, the integration branch's commit — the rows a step records.
    A repo whose integration branch cannot be read refuses with its own code (pm.IntegrationError)."""
    fetched = set() if fetched is None else fetched
    refuse, reads, waiting = [], [], []
    c = pm.contract()
    mine = [(rel, pm.artifact_doc(here / rel)) for a in (c["nodes"].get(node) or {}).get("produces") or []
            if a in c["artifacts"] for rel in pm.artifact_files(a, iid, here)
            if not contract or "{contract}" not in str(c["artifacts"][a]["path"])
            or pm._instance_match(str(c["artifacts"][a]["path"]), rel, iid, {"contract": contract})]
    for r in upstream_reads(node, iid, here, kind, holds, contract):
        repo, rel, what = r["repo"], r["path"], f"{r['path']} ({r['artifact']}, the {r['gate']} gate's)"
        if repo is None:
            refuse.append(f"unsigned-upstream: {what} cannot be read — {r['name']} is not cloned beside {here.name}")
            continue
        if not (repo / ".git").exists():   # a directory that is no checkout has no branch: its files are what there is
            if (repo / rel).is_file():
                reads.append(f"source: {r['artifact']} {repo.name} {rel} (no git checkout)")
            elif r["waiting"]:
                waiting.append(r)
            else:
                refuse.append(f"unsigned-upstream: {what} is not in {repo.name}")
            continue
        if str(repo) not in fetched:
            fetched.add(str(repo))
            bad = pm.fetch_integration(repo)
            if bad:
                refuse.append(bad)
                continue
        try:
            ref = pm.integration_ref(repo)
        except pm.IntegrationError as e:
            refuse.append(str(e))
            continue
        now = _blob(repo, ref, rel)
        if now is None and r["waiting"]:
            waiting.append(r)
            continue
        if now is None:
            refuse.append(f"unsigned-upstream: {what} is not on {repo.name}'s {ref} — its gate merges it there "
                          f"first; a lane reads its upstream only from there")
            continue
        reads.append(f"source: {r['artifact']} {repo.name} {rel} {pm._git_out(repo, 'rev-parse', ref)}")
        for paper, doc in mine:
            for s in doc.get("sources") or []:
                if not isinstance(s, dict) or s.get("artifact") != r["artifact"] or s.get("path") != rel \
                        or str(s.get("repo") or "").split("/")[-1] not in ("", repo.name):
                    continue
                at = _blob(repo, str(s.get("commit") or ""), rel) if s.get("commit") else None
                if at != now:
                    refuse.append(f"stale-upstream: {paper} read {rel} at {str(s.get('commit'))[:12]}, which is not "
                                  f"what {repo.name}'s {ref} holds now — re-read it there, revise, and record its "
                                  f"commit")
    for key in dict.fromkeys((w["gate"], w["artifact"]) for w in waiting):
        if not any(f"source: {key[1]} " in x for x in reads):
            refuse.append(f"unsigned-upstream: no {key[1]} of an impacted repo is on its integration branch — the "
                          f"{key[0]} gate of one repo at least merges first (the others wait)")
    return list(dict.fromkeys(refuse)), list(dict.fromkeys(reads))


def gate_upstream_refusals(gate: str, iid: str, repo: Path, kind: str, holds,
                           instance: dict | None = None) -> list[str]:
    """The shared check at a gate: upstream_refusals for every step whose work the gate signs (on the kind's path)."""
    path = set(pm.kind_path(kind))
    fetched: set = set()
    refuse: list[str] = []
    for step in gate_steps(gate):
        if step in path or step in pm.walk_steps(kind, gate):
            refuse += upstream_refusals(step, iid, repo, kind, holds, (instance or {}).get("contract"), fetched)[0]
    return list(dict.fromkeys(refuse))
