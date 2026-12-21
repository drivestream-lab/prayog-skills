#!/usr/bin/env python3
"""Check one workflow step or gate — the same check for a person and a walker.

Usage: prayog check <step-or-gate> [<id>] [--repo DIR] [--ref SHA] [--kind KIND]
                [--task TSK-W{wave}-{nn}] [--wave N] [--record] [--json]

  <step-or-gate>  a step that names a validator (contract `steps:` `validator:`),
                  or any contract gate (`gates:`)
  <id>            optional: inferred from the checked-out branch, else the only
                  item in the repo; several → the choices are listed (exit 2)
  --repo DIR      the repo the step works in (default: .); a gate runs in the
                  repo its `repo_role` names
  --ref SHA       check the repo as it was at that commit (a gate re-run after
                  its drop: the attestation's facts-head)
  --kind KIND     the item's kind (default: the `kind:` stamp on its
                  artifacts; an unstamped item without --kind is refused
                  as unknown-kind)
  --task, --wave  which task record / wave closeout to read; default: the
                  one the checked-out branch names (`branches`, e.g.
                  {kind}/{id}-{task}), else the only one. Several tasks (a
                  parallel block) and none named is refused (ambiguous-task);
                  several waves (a sequential loop) read the latest
  --record        on a gate: add the walk record — how far the walk to the gate
                  has got (phase) and what its steps' papers say (questions and
                  rounds, candidates, the promote decision, the review loop,
                  where the lane stands), from the files alone
  --json          print the result as JSON (schema_version 1) instead of text

The contract decides which validator judges the node (`validator`) and which
artifact it reads (`handoff_from`); this script only looks them up, runs the
validator and renders its one result — as text for people, as JSON for
walkers. Both renderings come from the same run, so they never disagree.

A gate is checked from its contract declaration alone (references/gate-script.md):
the item's kind path, the gate's repo role, the walk (the steps since the
previous gate, each by its validator), the gate script's refusals, the signed
artifacts and their stamps, and the drop paths derived from `drop-at` — each
confined to its artifact's declared folder. No gate name is written here.

JSON (schema_version 1):
  {schema_version, node, kind: step|gate, id, validator, verdict: PASS|FAIL|HELD|N/A|UNCHECKED,
   findings: [{code, message}], outcome, handoff: {path, artifact} | null,
   next: [lines], drop: [paths], accepted_risks: [lines], warnings: [lines],
   frontier: the item's frontier (bin/prayog frontier) after a PASS, or null,
   unchecked: [what this session could not read], record: the walk record (--record on a gate) or null}
  On a PASS the text ends with the next steps from the frontier; a step's own
  skill-to-skill Next line gives way to it; a gate's check states its facts and drops — signing is
  /sign-gate's procedure (the --ref re-check at the drop's head prints where to sign).
  warnings: a rule newer than the artifact's stamp (stamp.since) — not a finding

When the item ticket carries the hold label (read through gh; contract
`hold`), nothing is checked: it prints only `HELD  …` (JSON: verdict HELD,
`held`) and exits 3.

Exit 0 on PASS, 1 on FAIL, 2 on a usage error, 3 on HELD (a pause: never read it as PASS). Stdlib only.
"""
from __future__ import annotations

import inspect
import json
import re
import shutil
from pathlib import Path

from prayog import graph
from prayog import manifest as pm

SCHEMA_VERSION = 1


def _finding(e: str) -> dict:
    code = re.match(r"([a-z][a-z0-9-]*):", e)
    return {"code": code.group(1) if code else "finding", "message": e}


def _wrong_repo(path: Path, repo: Path) -> list[str]:
    """The artifact's stamp names the repo it is in (a package copied from another repo is not)."""
    import subprocess
    stamped = pm.frontmatter(path.read_text(encoding="utf-8")).get("repo", "")
    top = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True).stdout.strip()
    if not top or Path(top).resolve() != repo.resolve():  # a folder inside another repo (a fixture)
        return []
    url = subprocess.run(["git", "-C", str(repo), "config", "--get", "remote.origin.url"],
                         capture_output=True, text=True).stdout.strip()
    here = re.sub(r"\.git$", "", re.sub(r"^.*github\.com[:/]", "", url))
    if stamped and here and stamped != here:
        return [f"wrong-repo: {path.name} is stamped for {stamped}, but this repo is {here}"]
    return []


INSTANCE_FLAGS = ("--task", "--wave", "--contract", "--version")  # several per item ({task}, {wave}, {contract} v{version})


def _branch(repo: Path) -> str:
    import subprocess
    r = subprocess.run(["git", "-C", str(repo), "symbolic-ref", "--short", "-q", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def _from_branch(repo: Path, iid: str, key: str) -> str | None:
    """The {key} value named by the checked-out branch, from the contract's branch patterns (`{kind}/{id}-{task}`)."""
    br = _branch(repo)
    if pm.item_from_branch(br or "", repo) != iid:  # another item's branch (INIT-X-010-001 is not INIT-X-010's)
        return None
    for pat in pm.contract()["branches"].values():
        if not (isinstance(pat, str) and "{" + key + "}" in pat):
            continue
        rx, pos = "", 0
        for m in pm.PLACEHOLDER.finditer(pat):
            rx += re.escape(pat[pos:m.start()])
            name = m.group(1)
            rx += re.escape(iid) if name == "id" else "(?P<v>.+)" if name == key else "[^/]+"
            pos = m.end()
        hit = re.fullmatch(rx + re.escape(pat[pos:]), br)
        if hit:
            return hit.group("v")
    return None


def _parallel_over(node: str) -> set[str]:
    """What the node runs in parallel over: the `of` of every `parallel` block holding it in a kind graph
    (a task-loop: several records at once). A sequential `loop` (the wave loop) has one current instance."""
    out: set[str] = set()

    def walk(blocks, over: set[str]) -> None:
        for b in blocks or []:
            if isinstance(b, dict):
                if node in (b.get("skill"), b.get("id")):
                    out.update(over)
                walk(b.get("body"), over | ({b.get("of")} if b.get("block") == "parallel" else set()))
    for graph in pm.contract()["kind_graphs"].values():
        walk(graph, set())
    return out


def handoff_path(node: str, iid: str, repo: Path,
                 at: dict | None = None) -> tuple[Path | None, list[str], str | None]:
    """The step's handoff artifact, (path, artifacts, problem): the live one over a candidate ({n}: the latest
    candidate). An artifact with a {task} or {wave} is the one `at` names (--task / --wave), else the one the
    checked-out branch names, else the only one. Several in a parallel block (tasks) is a problem naming the
    fix; several of a sequential loop (waves) is the latest."""
    c = pm.contract()
    hf = c["nodes"][node].get("handoff_from")
    arts = sorted(set(hf.values()) if isinstance(hf, dict) else {hf},
                  key=lambda a: "{n}" in str(c["artifacts"][a]["path"]))
    for art in arts:
        tpl = str(c["artifacts"][art]["path"])
        keys = [m.group(1) for m in pm.PLACEHOLDER.finditer(tpl) if f"--{m.group(1)}" in INSTANCE_FLAGS]
        found = pm.artifact_files(art, iid, repo)
        if "{n}" in tpl:  # a numbered paper is its own author's (candidate 2 is /write-prd-red's)
            found = [f for f in found if stamp_skill(repo / f) in (node, None)]
        if not keys:
            if found:
                return repo / found[-1], arts, None
            continue
        given = {k: (at or {}).get(k) for k in keys}
        vals = {k: given[k] or _from_branch(repo, iid, k) for k in keys}
        if all(vals.values()):
            rel = tpl.replace("{id}", iid)
            for k, v in vals.items():
                rel = rel.replace("{" + k + "}", v)
            if rel in found:
                return repo / rel, arts, None
            if any(given.values()):  # asked for by name: that one or nothing
                return None, arts, None
        if len(found) == 1 or (found and not set(keys) & _parallel_over(node)):
            return repo / found[-1], arts, None  # one, or the current one of a sequential loop (the latest)
        if found:
            names = ", ".join(Path(f).stem for f in found)
            k = keys[0]
            return None, arts, (f"ambiguous-{k}: {len(found)} {art} files for {iid} ({names}) and the branch "
                                f"names none of them; pass --{k} <one of them>, or run on its branch "
                                f"({c['branches'].get(k, '')})")
    return None, arts, None


def _lint(mod, path: Path, gate: str | None) -> list[str]:
    """A validator whose lint takes `gate` is told which gate's walk it is checked in."""
    return mod.lint(path, gate=gate) if gate and "gate" in inspect.signature(mod.lint).parameters else mod.lint(path)


def check_step(node: str, iid: str, repo: Path, gate: str | None = None, at: dict | None = None,
               kind: str | None = None) -> dict:
    c = pm.contract()
    n = c["nodes"][node]
    res = {"node": node, "kind": "step", "id": iid, "validator": n["validator"]}
    empty = {"outcome": None, "handoff": None, "next": [], "drop": [], "accepted_risks": [], "forge_refs": None}
    if not pm.rule_exists(n["validator"]):
        return res | empty | {"verdict": "FAIL", "findings": [_finding(
            f"missing-validator: {node} names {n['validator']}, which is not in prayog-skills/prayog/rules/ — "
            f"the harness is not mounted here; Next: apply the programme setup to this repo, then run the step again")]}
    mod = pm.rule(n["validator"])
    harness = pm.harness_problem(repo)
    if harness:  # the rules this check runs are not the pinned ones: nothing it says can be trusted
        return res | empty | {"verdict": "FAIL", "findings": [_finding(harness)]}
    if not n.get("handoff_from"):  # a step with no handoff file checks its record where it lives (triage: the forge)
        errs, unread = mod.check_item(repo, iid)
        if unread:
            return res | empty | {"verdict": "UNCHECKED", "findings": [], "unchecked": [unread]}
        return res | empty | {"verdict": "FAIL" if errs else "PASS", "findings": [_finding(e) for e in errs],
                              "outcome": "failed" if errs else "pass"}
    path, arts, problem = handoff_path(node, iid, repo, at)
    if problem:
        return res | empty | {"verdict": "FAIL", "findings": [_finding(problem)]}
    if path is None:
        dropped = sorted({c["artifacts"][a].get("drop-at") for a in arts if c["artifacts"][a].get("drop-at")})
        passed = _passed_since(node, iid, repo, at)
        if passed:  # the papers were dropped by a gate that passed — the step is done, not missing
            return res | empty | {"verdict": "N/A", "findings": [], "next": [
                f"N/A: {node} for {iid} is done — its papers were dropped at the {passed} gate, which passed "
                f"(check the gate, or this step at a commit before the drop: --ref <sha>)"]}
        hint = (f" — if the {', '.join(dropped)} gate already dropped it (by design), check the step at a commit "
                f"before the drop: --ref <sha>") if dropped else ""
        return res | empty | {"verdict": "FAIL", "findings": [_finding(
            f"missing-artifact: no {' / '.join(arts)} for {iid} in {repo.name}{hint}")]}
    errs = _lint(mod, path, gate) + _wrong_repo(path, repo)
    fm = pm.frontmatter(path.read_text(encoding="utf-8")) if path.suffix == ".md" else {}
    errs += pm.check_sources(pm.artifact_doc(path), node, repo, iid, fm)  # the upstream it used (sources.md)
    art_name = (pm.contract()["nodes"].get(node) or {}).get("handoff_from")
    kind_ = pm.resolve_kind(repo, iid, None)[0] or ""
    if isinstance(art_name, str) and path.suffix == ".md" and kind_:
        for e in pm.walk_time_citations(path.read_text(encoding="utf-8"), art_name, iid, kind_):
            errs.append(e)  # nothing cites what is deleted before it
    fm_ = pm.frontmatter(path.read_text(encoding="utf-8")) if path.suffix == ".md" else {}
    if fm_.get("actor"):  # everyone who wrote the paper is in its stamp (stamp.contributor_field)
        for who in sorted(pm.git_contributors(repo, path) - pm.stamp_people(fm_)):
            pm._WARNINGS.append(f"uncredited-contributor: {who} committed to {path.relative_to(repo).as_posix()} but "
                                f"its stamp does not name them — add `contributors: [{who}]` (they never sign it)")
    integ = pm.integration_ref(repo).removeprefix("origin/")
    kind_ = kind_ or kind or ""
    if kind_ and _branch(repo) == integ and art_name and \
            (pm.contract()["artifacts"].get(art_name) or {}).get("lifecycle") == "walk-time":
        work = str(pm.contract()["branches"]["work"]).format(kind=kind_, id=iid)
        pm._WARNINGS.append(f"on-integration: {path.relative_to(repo).as_posix()} is on the integration branch "
                            f"{integ}; walk papers live on the work branch {work} and reach {integ} through a gate — "
                            f"git switch -c {work} (or git switch {work}) before you commit")
    if pm.uncommitted(path):  # a step is done when its papers are committed; the check passes, the walk waits
        pm._WARNINGS.append(f"uncommitted: {path.relative_to(repo).as_posix()} has changes not committed — commit "
                            f"the papers; until then the step is not done")
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    outcome = (m.get("handoff") or {}).get("outcome")
    lines = mod.after_pass(path) if not errs and hasattr(mod, "after_pass") else []
    art = pm.handoff_artifact(node, str(outcome or ""))
    fr = None
    if not errs and outcome:  # the pull request's branches, from the contract (never typed in a manifest)
        kind_ = pm.resolve_kind(repo, iid, None)[0] or ""
        head, base = pm.forge_refs(node, str(outcome), iid, kind_, {k: str(v) for k, v in (at or {}).items()} |
                                   ({"contract": str(m["contract"])} if m.get("contract") else {}), repo)
        if head and base:
            lines = [*lines, f"Forge: {head} → {base}"]
            fr = {"head_ref": head, "base_ref": base}
    return res | empty | {"verdict": "FAIL" if errs else "PASS", "findings": [_finding(e) for e in errs],
                          "outcome": outcome, "handoff": {"path": path.relative_to(repo).as_posix(), "artifact": art}
                          if art else None, "next": [ln for ln in lines if not ln.startswith("Handoff:")],
                          "forge_refs": fr}


def _passed_since(node: str, iid: str, repo: Path, at: dict | None) -> str | None:
    """The gate after the node whose signed artifacts are on the branch it merges into, or None."""
    try:
        from prayog.commands import frontier
        f = frontier.Frontier(repo, iid)
        if not f.kind or f.kind not in pm.contract()["kind_graphs"]:
            return None
        f.graph = pm.contract()["kind_graphs"][f.kind]
        from prayog import graph
        for g in pm.gates():
            if graph.ran_before(f.graph, node, g) and f.signed_on(g, repo, at or {}):
                return g
    except Exception:
        return None
    return None


def stamp_skill(path: Path) -> str | None:
    """The skill a paper's stamp names, or None for an unstamped paper."""
    return pm.frontmatter(path.read_text(encoding="utf-8")).get("skill") or None if path.is_file() else None


def paper_stage(node: str, path: Path) -> str | None:
    """The workflow stage a staged skill's paper was written in: the stage it records (a judge's `stage`), else
    the one stage whose own outcomes name the outcome it hands on (pm.outcome_stage)."""
    doc = pm.artifact_doc(path)
    return doc.get("stage") or pm.outcome_stage(node, (doc.get("handoff") or {}).get("outcome"))


def first_producer(art: str) -> str | None:
    """The step that first writes an artifact (steps.<step>.produces, in contract order): an unstamped paper of
    an artifact several steps write is its (the judge's decision packet, before the owner resolves it)."""
    return next((n for n, v in pm.contract()["nodes"].items() if art in (v.get("produces") or [])), None)


def own_papers(node: str, iid: str, repo: Path) -> list[Path]:
    """The papers this step wrote: its handoff artifacts' files whose stamp names it, or unstamped ones of an
    artifact it is the first to write — none its validator calls stale (an earlier pass's, after a return)."""
    n = pm.contract()["nodes"].get(node) or {}
    hf = n.get("handoff_from")
    arts = set(hf.values()) if isinstance(hf, dict) else {hf} if hf else set()
    rule = pm.rule(n["validator"]) if n.get("validator") else None
    return [repo / f for a in sorted(arts) for f in pm.artifact_files(a, iid, repo)
            if (stamp_skill(repo / f) == node or (stamp_skill(repo / f) is None and first_producer(a) in (node, None)))
            and not (hasattr(rule, "stale") and rule.stale(repo / f))]   # an earlier pass's paper counts for nothing


def node_blocks(kind: str) -> list[dict]:
    """The kind graph's step and review blocks, in walk order."""
    return [b for b in graph.flat(pm.contract()["kind_graphs"].get(kind) or [])
            if b.get("block") in ("step", "review") and b.get("skill")]


def reached_nodes(kind: str, iid: str, repo: Path) -> list[str]:
    """The nodes (skill@stage) whose papers exist, in walk order: an unstaged step once it wrote its paper; a
    staged one once its skill's papers reach its stage (a later stage of the same skill reached it too)."""
    blocks = node_blocks(kind)
    order: dict[str, list[str]] = {}
    for b in blocks:
        if b.get("stage"):
            order.setdefault(b["skill"], []).append(b["stage"])
    out = []
    for b in blocks:
        papers = own_papers(b["skill"], iid, repo)
        if not papers:
            continue
        if b.get("stage"):
            got = [order[b["skill"]].index(st) for st in (paper_stage(b["skill"], p) for p in papers)
                   if st in order[b["skill"]]]
            if not got or max(got) < order[b["skill"]].index(b["stage"]):
                continue
        out.append(graph.node_name(b))
    return out


def walk_checks(gate: str, iid: str, kind: str, repo: Path, at: dict | None = None) -> list[dict]:
    """The walk a gate checks: every step on the kind path since the previous gate that names a validator and
    hands off a paper, each checked in the gate's walk: {step, check: the validator, path: its artifact or None,
    pass, findings}. A step whose record lives on the forge (triage) is its own check, never re-read by a gate."""
    nodes = pm.contract()["nodes"]
    out = []
    for step in pm.walk_steps(kind, gate):
        if (nodes.get(step) or {}).get("validator") and (nodes.get(step) or {}).get("handoff_from"):
            r = check_step(step, iid, repo, gate, at)
            out.append({"step": step, "check": nodes[step]["validator"], "path": handoff_path(step, iid, repo, at)[0],
                        "pass": r["verdict"] in ("PASS", "N/A"), "findings": [f["message"] for f in r["findings"]]})
    return out


def gate_refusals(gate: str, iid: str, kind: str, repo: Path, at: dict | None = None,
                  steps: list[dict] | None = None) -> tuple[list[str], list[str], list[str]]:
    """(refusals, drops, accepted risks) of a gate, from its contract declaration; steps: the walk's
    checks (walk_checks), when the caller has them already."""
    g = pm.gates()[gate]
    bad_id = pm.item_id_problems(iid, kind, pm.id_policy(repo))
    if bad_id:
        return bad_id, [], []
    path = pm.kind_path(kind)
    if gate not in path:
        return [f"gate-not-on-path: the {kind} path has no {gate} gate ({' → '.join(path)})"], [], []
    refuse: list[str] = []
    role, want = pm.repo_role(repo), g.get("repo_role", "any")
    if want != "any" and role and role != want:
        refuse.append(f"wrong-repo: the {gate} gate runs in a {want} repo; {repo.name} is a {role} repo "
                      f"(run it there: --repo <the {want} repo>)")
    walked = [f for s in (walk_checks(gate, iid, kind, repo, at) if steps is None else steps) for f in s["findings"]]
    mod = pm.gate_script(gate)
    own = mod.gate(iid, kind, repo, gate) if mod else []
    refuse += [f for f in walked if not any(r.endswith(": " + f) for r in own)] + own
    signed = pm.signed_paths(gate, iid, repo)
    for a in g.get("signs") or []:
        if pm.item_scoped(a) and not pm.artifact_files(a, iid, repo) and \
                not any(pm.confined(repo, a, iid, p) for p in signed):
            refuse.append(f"missing-artifact: the {gate} gate signs {a} "
                          f"({pm.contract()['artifacts'][a]['path'].replace('{id}', iid)}), which is missing")
    drops, unconfined = pm.gate_drops(gate, iid, kind, repo)
    refuse += unconfined
    for rel in signed + [d for d in drops if not d.endswith("/")]:
        p = repo / rel
        if p.is_file() and p.suffix == ".md":
            refuse += _wrong_repo(p, repo)
    risks = mod.accepted_risks(iid, kind, repo, gate) if mod and hasattr(mod, "accepted_risks") else []
    return list(dict.fromkeys(refuse)), drops, risks


def walk_record(gate: str, iid: str, kind: str, repo: Path, steps: list[dict], refuse: list[str]) -> dict:
    """The walk record (--record): how far the walk to the gate has got (`phase`: the last node reached, a staged
    one by its stage — run-readiness@candidate-2), the steps' validators in walk
    order (`walked`), and what the reached steps'
    validators add (`record(path, item, repo, checks)`: questions and rounds, candidates, the promote decision,
    waves and tasks, the review loop, where the lane stands) — from the files alone, no transcript."""
    signs = pm.gates()[gate].get("signs") or []
    reached = [s for s in steps if s["path"] is not None]
    at_gate = all(pm.artifact_files(a, iid, repo) or not pm.item_scoped(a) for a in signs) and \
        (not steps or (bool(reached) and reached[-1]["step"] == steps[-1]["step"]))
    walked = {f for s in steps for f in s["findings"]}
    checks = [{k: s[k] for k in ("check", "pass", "findings")} for s in steps] + \
        [{"check": pm.gates()[gate].get("script") or f"{gate} gate", "gate": True,
          "pass": not refuse, "findings": [r for r in refuse if r not in walked]}]
    walk = set(pm.walk_steps(kind, gate))
    at_node = [n for n in reached_nodes(kind, iid, repo) if graph.skill_of(n) in walk]
    out: dict = {"phase": f"at the {gate} gate" if at_gate else (at_node[-1] if at_node else "not started"),
                 "walked": [s["check"] for s in steps]}
    if not steps:
        out["walk"] = (f"gate only: no validated step since the previous gate; the {gate} gate checks "
                       f"{', '.join(signs) or 'its rules'}")
    for s in reached:
        mod = pm.rule(s["check"])
        if hasattr(mod, "record"):
            out |= mod.record(s["path"], iid, repo, checks)
    return out


def check_gate(node: str, iid: str, repo: Path, kind: str | None, bad_kind: list[str],
               at: dict | None = None, record: bool = False) -> dict:
    n = pm.contract()["nodes"][node]
    steps = [] if bad_kind else walk_checks(node, iid, kind, repo, at)
    refuse, drop, risks = (bad_kind, [], []) if bad_kind else gate_refusals(node, iid, kind, repo, at, steps)
    ok = not refuse
    nxt = (n.get("outcomes") or {}).get("pass")
    return {"node": node, "kind": "gate", "id": iid, "validator": pm.gates()[node].get("script") or "",
            "verdict": "PASS" if ok else "FAIL", "findings": [_finding(e) for e in refuse],
            "outcome": "pass" if ok else None, "handoff": None,
            # signing is /sign-gate's procedure (§ Drop, then sign); a plain check names it only where no one
            # signs (its policy check merges) — the --ref re-check at the drop's head prints "sign on HEAD"
            "next": [_gate_next(node, n, nxt, iid, kind, repo)]
            if ok and pm.gate_decider(node, kind) in ("", "none") else [],
            "drop": drop if ok else [],  # nothing is dropped from a gate that fails
            "accepted_risks": risks,
            "record": walk_record(node, iid, kind, repo, steps, refuse) if record and not bad_kind else None}


def _gate_next(node: str, n: dict, nxt: str | None, iid: str, kind: str, repo: Path,
               dropped_at: tuple[str, str, Path] | None = None) -> str:
    """sign-gate § Drop, then sign — and the board where the gate carries it. A gate no decider signs
    (decider none) names what its policy check needs instead: the repo's level (`level_from`).
    dropped_at = (head, facts-head, the live clone) when the drop is already committed at head: sign there."""
    g = pm.gates()[node]
    if pm.gate_decider(node, kind) in ("", "none"):
        table = g.get("level_from")
        key = next((k for k, v in pm.contract()["governance"].items() if v.get("values") == f"{table}.levels"), None)
        pol = repo / pm.binding()["policy_json"]["path"]
        try:
            doc = json.loads(pol.read_text(encoding="utf-8")) if pol.is_file() else {}
        except json.JSONDecodeError:
            doc = {}
        level = str((doc if isinstance(doc, dict) else {}).get(key) or pm.contract()["governance"][key]["default"]) \
            if key else ""
        needs = ((pm.contract().get(table) or {}).get("levels") or {}).get(level, {}).get("needs") if table else None
        what = (f"level {level}: " + (", ".join(needs) if needs else "the required checks only")
                if needs is not None else "its required checks")
        steps = [f"no one signs the {node} gate; {g.get('enforced_by', 'its policy check')} merges the pull request "
                 f"once it has {what} ({table}.levels.{level}.needs)" if needs is not None else
                 f"no one signs the {node} gate; {g.get('enforced_by', 'its policy check')} merges it on {what}"]
    elif dropped_at:
        head, facts, live = dropped_at
        steps = [f"sign on HEAD {head[:12]} ({pm.gate_decider(node, kind)}, not an author of the change): "
                 f"prayog attest {node} {iid} --pr <number> --facts-ref {facts} --signer <login> "
                 f"--actor-type human|agent{_attest_flags(node, iid, kind, live, facts)}"]
    else:
        steps = ["commit the drop (the pull request's opener or its agent, never the signer: a commit author "
                 "cannot sign)", f"prayog check {node} {iid} --ref <this head>",
                 f"sign on the new head ({pm.gate_decider(node, kind)}): prayog attest {node} {iid} --pr <number> "
                 f"--facts-ref <this head> --signer <login> --actor-type human|agent"
                 f"{_attest_flags(node, iid, kind, repo, None)}"]
    gone = [_branch_of(b, iid, kind) for b in g.get("deletes_after_merge") or [] if _has_branch(b, iid, kind, repo)]
    if gone:
        steps.append("after the merge: delete " + ", ".join(f"{b} (git push origin --delete {b})" for b in gone))
    if (n.get("forge") or {}).get("sync_board"):
        steps.append(f"/sync-board {iid}")
    if nxt and nxt in pm.kind_path(kind):
        steps.append(f"/{nxt} {iid}")
    return "Next: " + " → ".join(steps)


def _attest_flags(node: str, iid: str, kind: str, repo: Path, facts: str | None) -> str:
    """The prayog attest flags the sign still needs: --kind when prayog attest cannot tell the kind after the drop
    on its own (pm.resolve_kind with the facts-head), and --upstream when the gate's upstream gate is on
    the kind path (the merged upstream pull request and its attested head: prayog receipt prints it)."""
    out = ""
    if facts is not None:
        hint = {f"facts-head {facts[:7]}": pm.kind_at(repo, facts, iid)}
        if pm.resolve_kind(repo, iid, None, hint)[0] != kind:
            out += f" --kind {kind}"
    else:
        out += f" --kind {kind}" if pm.kind_from_branch(_branch(repo), iid, repo) != kind else ""
    up, alt = pm.gates()[node].get("upstream"), pm.gates()[node].get("upstream_else")
    if up and up in pm.kind_path(kind):
        out += (f" --upstream <owner/name>#<PR>@<head> (the merged {up} pull request and its attested head: "
                f"prayog receipt {up} {iid} --repo <its repo> prints it)")
    elif up and alt:
        src = _intake_source(repo, iid, facts)
        out += (f" --upstream {src} (the triaged intake issue the spec grounded on: the {kind} path has no {up} gate)"
                if src else f" --upstream <owner/name>#<issue> (the triaged intake issue the spec grounded on: the "
                            f"grounding's intake_source; the {kind} path has no {up} gate)")
    return out


def _intake_source(repo: Path, iid: str, facts: str | None) -> str | None:
    """owner/name#issue from the grounding report's intake_source (at facts-head when given), or None."""
    import subprocess
    rel = f"docs/grounding/{iid}/report.md"
    if facts:
        r = subprocess.run(["git", "-C", str(repo), "show", f"{facts}:{rel}"], capture_output=True, text=True)
        text = r.stdout if r.returncode == 0 else ""
    else:
        text = (repo / rel).read_text(encoding="utf-8") if (repo / rel).is_file() else ""
    src = (pm.manifest(text)[0] or {}).get("intake_source") if text else None
    ok = isinstance(src, dict) and re.fullmatch(r"[\w.-]+/[\w.-]+", str(src.get("repo", ""))) \
        and isinstance(src.get("issue"), int)
    return f"{src['repo']}#{src['issue']}" if ok else None


def _branch_of(name: str, iid: str, kind: str) -> str:
    return pm.PLACEHOLDER.sub(lambda m: {"id": iid, "kind": kind}.get(m.group(1), m.group(0)),
                              pm.contract()["branches"][name])


def _has_branch(name: str, iid: str, kind: str, repo: Path) -> bool:
    """The item's flow has this branch: the feature branch exists on the feature flow only."""
    if name != "feature":
        return True
    from prayog.rules.papers import closeout as cl
    return cl.flow(kind, cl.work_waves(repo, iid, kind), repo, iid) == "feature"


def _cell(v) -> str:
    if isinstance(v, dict):
        return ", ".join(f"{k} {_cell(x)}" for k, x in v.items()) or "—"
    if isinstance(v, list):
        return "; ".join(map(str, v)) or "—"
    return "—" if v is None else str(v)


def record_text(rec: dict | None) -> list[str]:
    """The walk record as a table, then where the lane stands and the way out."""
    if not rec:
        return []
    rows = {k: v for k, v in rec.items() if k not in ("state", "unblock")}
    out = ["", "| Walk | |", "|---|---|"] + [f"| {k.replace('_', ' ')} | {_cell(v)} |" for k, v in rows.items()]
    return out + [f"\n**{k.capitalize()}:** {rec[k]}" for k in ("state", "unblock") if rec.get(k)]


def render_text(r: dict) -> str:
    out = [f"{r['verdict']}  {r['node']} {r['id']}  ({r['validator']})"]
    out += [f"      {f['message']}" for f in r["findings"]]
    out += [f"WARN  {w}" for w in r.get("warnings") or []]
    out += [pm.unchecked_line(u) for u in r.get("unchecked") or []]
    if any(f["code"] in ("unknown-kind", "ambiguous-kind") for f in r["findings"]):
        out += ["", f"Next: prayog check {r['node']} {r['id']} --kind <kind>"]
    out += [f"drop: {d}" for d in r["drop"]]
    out += [f"ACCEPTED RISK  {a} — signing this gate accepts it" for a in r["accepted_risks"]]
    out += record_text(r.get("record"))
    if r["next"] or r["handoff"]:
        out.append("")
        out += r["next"]
        if r["handoff"]:
            out.append(f"Handoff: {r['handoff']['path']} (manifest; {r['handoff']['artifact']})")
    return "\n".join(out)


def _relative(text: str, repo: Path) -> str:
    """Paths inside the repo are shown relative to it (also through /private on macOS)."""
    for root in {str(repo), str(repo.resolve()), str(repo.resolve()).removeprefix("/private")}:
        text = text.replace(root.rstrip("/") + "/", "")
    return text


def check(node: str, iid: str, repo: Path, kind: str | None = None, at: dict | None = None,
          record: bool = False) -> dict:
    repo = repo.resolve()
    pm.warnings()  # start clean: the warnings below are this run's (stamp.since)
    if node in pm.gates():
        k, bad = pm.resolve_kind(repo, iid, kind)
        r = check_gate(node, iid, repo, k, bad, at, record)
        dropped = pm.dropped_kind(repo, iid) if r["verdict"] == "FAIL" and not bad else None
        if dropped and pm.item_kind(repo, iid) == (None, []):
            r["next"] = [f"Next: the papers left in {dropped[1][:12]} (the drop): check the gate where they were, "
                         f"prayog check {node} {iid} --ref {dropped[1][:12]}^"]
    elif (pm.contract()["nodes"].get(node) or {}).get("validator"):
        r = check_step(node, iid, repo, at=at, kind=kind) | {"record": None}
    else:
        raise KeyError(node)
    r["findings"] = [f | {"message": _relative(f["message"], repo)} for f in r["findings"]]
    r["drop"] = [_relative(str(d), repo) for d in r["drop"]]
    r["accepted_risks"] = [_relative(x, repo) for x in r["accepted_risks"]]
    r["warnings"] = [_relative(w, repo) for w in pm.warnings()]
    return {"schema_version": SCHEMA_VERSION} | r


def _dropped_at_head(repo: Path, ref: str | None, r: dict) -> str | None:
    """HEAD's sha when a gate checked at --ref passed and HEAD is a later commit on which every drop
    path is already gone (sign-gate § Drop, then sign: the drop is committed; sign on HEAD)."""
    import subprocess

    def git(*a: str) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True)
    if not ref or r.get("kind") != "gate" or r["verdict"] != "PASS" or not r["drop"]:
        return None
    head, at = git("rev-parse", "HEAD").stdout.strip(), git("rev-parse", ref + "^{commit}").stdout.strip()
    if not head or not at or head == at or git("merge-base", "--is-ancestor", at, head).returncode:
        return None
    if any(git("cat-file", "-e", f"HEAD:./{d.rstrip('/')}").returncode == 0 for d in r["drop"]):
        return None
    return head


def main(argv: list[str]) -> int:
    args = argv[1:]
    as_json, record = "--json" in args, "--record" in args
    args = [a for a in args if a not in ("--json", "--record")]
    opts = {}
    for flag in ("--repo", "--ref", "--kind", *INSTANCE_FLAGS):
        if flag in args:
            i = args.index(flag)
            opts[flag] = args[i + 1]
            args = args[:i] + args[i + 2:]
    if len(args) == 1:  # the item is optional: inferred from the branch, else the only item here
        from prayog.commands import frontier
        found, choices = frontier.infer_item(Path(opts.get("--repo", ".")).resolve())
        if not found:
            print(f"Which item? {', '.join(choices) if choices else 'none found here'} — "
                  f"prayog check {args[0]} <id>")
            return 2
        args.append(found)
    if len(args) != 2:
        print(__doc__)
        return 2
    node, iid = args
    repo = live = Path(opts.get("--repo", ".")).resolve()
    held, unread = pm.item_hold(live, iid)
    if held:
        print(json.dumps({"schema_version": SCHEMA_VERSION, "node": node, "id": iid, "verdict": "HELD",
                          "held": held, "findings": []}, indent=2) if as_json else pm.held_line(held))
        return pm.HELD_EXIT
    tmp, kind = None, None
    try:
        if opts.get("--ref"):
            repo, tmp = pm.tree_at(repo, opts["--ref"])
        if tmp and node in pm.gates() and not opts.get("--kind") and pm.item_kind(repo, iid) == (None, []):
            kind = pm.resolve_kind(live, iid)[0]  # no stamp at --ref: the branch or the drop names the kind
        r = check(node, iid, repo, kind or opts.get("--kind"),
                  {f[2:]: opts[f] for f in INSTANCE_FLAGS if opts.get(f)}, record)
        head = _dropped_at_head(live, opts.get("--ref"), r)
        if head:
            n = pm.contract()["nodes"][node]
            r["next"] = [_gate_next(node, n, (n.get("outcomes") or {}).get("pass"), iid,
                                    pm.resolve_kind(repo, iid, kind or opts.get("--kind"))[0], repo,
                                    (head, opts["--ref"], live))]
    except KeyError:
        names = sorted({k for k, v in pm.contract()["nodes"].items() if v.get("validator")} | set(pm.gates()))
        print(f"no validator for {node!r} — one of: {', '.join(names)}")
        return 2
    finally:
        if tmp:
            shutil.rmtree(tmp, ignore_errors=True)
    if r["verdict"] == "PASS" and not opts.get("--ref") and r.get("kind") != "gate":
        from prayog.commands import claim  # the step is done: its claim is released
        claim.release(live, iid, node, opts.get("--contract") or _from_branch(live, iid, "contract"))
    box = _frontier(live, iid, kind or opts.get("--kind")) if r["verdict"] == "PASS" and not opts.get("--ref") else None
    if box and r.get("kind") != "gate":  # a step's skill-to-skill hop is the frontier's job now
        r["next"] = [ln for ln in r["next"] if not ln.startswith("Next:")]
    r["frontier"] = box
    r.setdefault("forge_refs", None)
    r["unchecked"] = ([unread] if unread else []) + (r.get("unchecked") or [])
    print(json.dumps(r, indent=2, ensure_ascii=False) if as_json else
          render_text(r) + (("\n\n" + _frontier_text(box, live)) if box else ""))
    if r["verdict"] == "UNCHECKED":
        return pm.UNCHECKED_EXIT
    return 0 if r["verdict"] in ("PASS", "N/A") else 1


def _frontier(repo: Path, iid: str, kind: str | None) -> dict | None:
    """The item's frontier after this check (bin/prayog frontier), or None when it cannot be computed here."""
    try:
        from prayog.commands import frontier
        fr = frontier.Frontier(repo, iid, kind).run()
        return None if fr.get("error") else fr
    except Exception:  # the check's own result stands; the box is extra
        return None


def _frontier_text(fr: dict, repo: Path | None = None) -> str:
    from prayog.commands import frontier
    me = frontier._git(repo, "config", "user.name") if repo else None
    return frontier.render(fr, me=me or None)
