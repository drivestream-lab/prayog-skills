#!/usr/bin/env python3
"""Validate a build-task record (references/prompt-architecture.md: Validate).

Usage: prayog lint task docs/spec/{id}/tasks/{task}.md
       prayog lint task plan REPO ID TASK [--kind KIND]

The record (contract `records.task-record`: task, cases, files, commits,
deviations) says what one task built. It is checked against the work-manifest
and the test cases beside it (docs/spec/{id}/), against the contract's kind
flow and branch patterns, and, when the repo is a git checkout, against the
commits it names. Whether the code does what the spec asks is a judge row
(/review-change), never this script.

Findings:
  missing-section     a required section is missing
  bad-manifest        missing / invalid manifest, key or type
  bad-stamp-lane      the stamp does not name build-task and its lane
  bad-stamp           act, actor, actor-type, model, kind, role
  bad-task            the task id is malformed or differs from the file name
  unknown-task        the task is not in the work-manifest
  out-of-scope-file   a file outside the task's declared files (its case tests
                      are in scope; a task-scope deviation may add files)
  bad-case            a case the task does not cover
  untested-case       a case the task covers has no test in the record
  missing-case-test   the test file is not there (wherever the team keeps its
                      tests: this repo, or a repo beside it as ../<repo>/…)
  unnamed-case-test   the test file does not name its case id
  unexplained-pass-first  a case test not seen failing without the behaviour
                      (failed-first: false) and no why: how it is known it can fail
  unrecorded-file     a test file, or a file a recorded commit changed, is not
                      in the record's files
  bad-commit          a commit is not a commit sha
  unknown-commit      a commit is not in this repo
  bad-deviation       a deviation without a question id, kind or decision
  escalation-not-deviation  an escalation kind recorded as a deviation (stop
                      and escalate instead)
  open-escalation     an escalation question in the record (spec-change, blocked,
                      reclassify, …) is unanswered: stop (references/stop.md),
                      mentioning the team its kind names; the owner answers
  unanswered-blocking-question / policy-answered-escalation
                      a blocking question is unanswered; an escalation answered
                      by policy or by whoever is acting
  unasked-owner-decision    an ask-always deviation without the owner's answer
  wrong-flow          the record's flow is not the kind flow's
  bad-branch / bad-base     the task branch or its base is not the contract's
  bad-handoff / bad-forge   handoff does not match the workflow / forge baton
  borrowed-answer     a declared read outside the task's read scope (the scope
                      includes the files earlier tasks create: an earlier wave,
                      or a transitive depends_on)
  missing-source      a contract the task's wave needs is not in the record's
                      sources (read as signed on its provider's integration
                      branch, at its commit)

`plan` prints what a task builds before it starts: the task branch, its base,
the flow, the cases and files, each contract its wave needs (the file and the
commit to read it at), the upstream receipt to check, and the team handle a
stop mentions (from the bound teams in .github/prayog/policy.json). It refuses,
naming what the task waits for:
  unsigned-plan          the task gate's upstream is the plan (gates.task.upstream
                         as the item runs it) and the plan has not merged on the
                         solution-design repo's integration branch
  wave-waiting           the signed plan orders the task's wave after a provider
                         wave not closed yet (the frontier's plan_waits)
  earlier-wave-open      a task of an earlier wave of this repo has not merged into
                         feature/{id}
  unpublished-contract   a contract the wave needs is not on its provider's
                         integration branch
When the item ticket carries the hold label (read through gh), it prints only
`HELD  …` and exits 3.

Exit 0 when clean, 1 otherwise, 2 on a usage error, 3 when plan finds the item held. Stdlib only.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from prayog import manifest as pm

SKILL = "build-task"
SECTIONS = ("built", "cases", "deviations", "manifest")
SHA = re.compile(r"^[0-9a-f]{7,40}$")
FIXED_READS = ["docs/spec/{own}/spec.md", "docs/spec/{own}/manifest.yaml", "docs/spec/{own}/test-cases.md",
               "tests/*", "AGENTS.md", "README.md", ".harness/profile.yaml", ".github/prayog/policy.json"]
# --- the build lane's shared reads (prayog gate task uses them too) ---------------

def repo_of(record: Path) -> Path:
    """docs/spec/{id}/tasks/{task}.md → the repo root."""
    return record.resolve().parents[4]


def policy(repo: Path) -> dict:
    """The evaluator's config (contract policy_json.path), {} when the setup has not written it."""
    p = repo / pm.binding()["policy_json"]["path"]
    try:
        doc = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except json.JSONDecodeError:
        return {}
    return doc if isinstance(doc, dict) else {}


def work_tasks(repo: Path, iid: str) -> list[dict]:
    wm = pm.json_doc(repo / "docs" / "spec" / iid / "manifest.yaml")[0] or {}
    return [dict(t, wave=w.get("wave")) for w in wm.get("work") or [] if isinstance(w, dict)
            for t in w.get("tasks") or [] if isinstance(t, dict)]


def task_count(repo: Path, iid: str) -> int:
    """The item's tasks, the work-manifest's; at least one."""
    return max(1, sum(len(t) for t in pm.item_waves(repo, iid).values()))


def task_spec(repo: Path, iid: str, task: str) -> dict | None:
    """The task as the work-manifest declares it."""
    return next((t for t in work_tasks(repo, iid) if t.get("id") == task), None)


def task_cases(repo: Path, iid: str, task: str) -> list[str]:
    """The test cases (write-tests) that cover this task."""
    tc = repo / "docs" / "spec" / iid / "test-cases.md"
    m = pm.manifest(tc.read_text(encoding="utf-8"))[0] or {} if tc.is_file() else {}
    return [c["id"] for c in m.get("cases") or [] if isinstance(c, dict) and task in (c.get("covers") or [])]


def earlier_creates(repo: Path, iid: str, task: str) -> list[str]:
    """Files the item's earlier tasks create: every task of an earlier wave and every task this one
    depends on (transitively). They exist on the feature branch when this task starts, so reading one
    (the convention it set) is in this task's read scope."""
    tasks = {t.get("id"): t for t in work_tasks(repo, iid)}
    me = tasks.get(task) or {}
    before = {tid for tid, t in tasks.items() if isinstance(t.get("wave"), int) and isinstance(me.get("wave"), int)
              and t["wave"] < me["wave"]}
    todo = list(me.get("depends_on") or [])
    while todo:
        d = todo.pop()
        if d in tasks and d not in before | {task}:
            before.add(d)
            todo += tasks[d].get("depends_on") or []
    before.discard(task)
    return sorted({str(f.get("path")) for tid in before for f in tasks[tid].get("files") or []
                   if isinstance(f, dict) and f.get("action") == "create" and f.get("path")})


def wave_needs(repo: Path, iid: str, task: str) -> list[str]:
    """The contracts the task's wave needs (the work-manifest wave's `needs`, CTR-n@vN)."""
    wave = (task_spec(repo, iid, task) or {}).get("wave")
    wm = pm.json_doc(repo / "docs" / "spec" / iid / "manifest.yaml")[0] or {}
    return [str(r) for w in wm.get("work") or [] if isinstance(w, dict) and w.get("wave") == wave
            for r in w.get("needs") or []]


def contract_path(iid: str, ref: str) -> str:
    """A contract version's file (contract artifacts.contract.path) from its ref CTR-n@vN."""
    cid, _, version = ref.partition("@v")
    return pm.contract()["artifacts"]["contract"]["path"].format(id=iid, contract=cid, version=version)


def needed_contracts(repo: Path, iid: str, task: str) -> list[dict]:
    """Each contract the task's wave needs, as signed: {ref, path, provider, commit}. provider is the one the signed
    solution names (None when it names none); commit is the provider's integration branch tip the file is read at
    (None when the provider is not cloned beside this repo or the file has not merged there)."""
    sol = pm.manifest(pm.design_solution(repo, iid) or "")[0] or {}
    providers = {f"{c.get('id')}@v{c.get('version')}": str(c.get("provider")).split("/")[-1]
                 for c in sol.get("contracts") or [] if isinstance(c, dict) and c.get("provider")}
    out = []
    for ref in wave_needs(repo, iid, task):
        path, name = contract_path(iid, ref), providers.get(ref)
        prov = repo.parent / name if name else None
        signed = pm.signed_text(prov if prov and (prov / ".git").exists() else None, path) is not None
        commit = pm._git_out(prov, "rev-parse", pm.integration_ref(prov)) if signed else None
        out.append({"ref": ref, "path": path, "provider": name, "commit": commit})
    return out


def flow(repo: Path, kind: str) -> str:
    """feature | none for this item (pm.item_flow: the kind flow, governance's override)."""
    return pm.item_flow(repo, kind)


def branch(kind: str, iid: str, task: str) -> str:
    return pm.contract()["branches"]["task"].format(kind=kind, id=iid, task=task)


def base(iid: str) -> str:
    return pm.contract()["branches"]["feature"].format(id=iid)


def mention(repo: Path, decider: str = "design-decider") -> str | None:
    """The team handle a stop mentions: the decider's team as governance binds it (policy.json deciders)."""
    pol = policy(repo)
    team = (pol.get("deciders") or {}).get(decider)
    if not team:
        return None
    return f"@{pol['org']}/{team}" if pol.get("org") else f"@{team}"


# --- case tests and the proof ----------------------------------------------------

# --- the record ---------------------------------------------------------------

def _stamp(fm: dict[str, str]) -> list[str]:
    errs = pm.check_stamp(fm, SKILL)
    c = pm.contract()
    if pm.blank(fm.get("act")):
        errs.append(f"bad-stamp: act is missing; building a task is the act {c['stamp_acts'][SKILL]!r}")
    if pm.blank(fm.get("actor")):
        errs.append("bad-stamp: actor names the identity that built the task (a login)")
    if pm.blank(fm.get("actor-type")):
        errs.append("bad-stamp: actor-type is missing (human or agent)")
    if fm.get("actor-type") == "agent" and fm.get("model", "n/a") in ("", "n/a"):
        errs.append("bad-stamp: an agent's stamp records its model")
    if fm.get("kind") not in c["kind_graphs"]:
        errs.append(f"bad-stamp: kind {fm.get('kind')!r} is not a contract kind")
    if fm.get("role") != c["skill_roles"].get(SKILL):
        errs.append(f"bad-stamp: role {fm.get('role')!r}; {SKILL} is {c['skill_roles'].get(SKILL)!r}")
    return errs


def _git(repo: Path, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)


def _own_checkout(repo: Path) -> bool:
    top = _git(repo, "rev-parse", "--show-toplevel").stdout.strip()
    return bool(top) and Path(top).resolve() == repo.resolve()


def _deviations(m: dict) -> tuple[list[str], set[str]]:
    errs, extra = [], set()
    for d in m.get("deviations") if isinstance(m.get("deviations"), list) else []:
        if not isinstance(d, dict) or not pm.QID.match(str(d.get("q", ""))) or pm.blank(d.get("decision")):
            errs.append(f"bad-deviation: {d!r} needs q (the question id), kind and decision")
            continue
        kind = str(d.get("kind", ""))
        bad = pm.kind_problems(kind, pm.lane_of(SKILL))
        if bad:
            errs += [f"bad-deviation: {d['q']} {b}" for b in bad]
            continue
        dk = pm.decision_kind(kind) or {}
        if dk.get("escalation"):
            errs.append(f"escalation-not-deviation: {d['q']} is {kind}, an escalation — stop, comment the finding "
                        f"with a NEXT mentioning the {dk.get('mention')} team, and wait for the owner's answer")
        elif dk.get("ask") == "always" and pm.blank(d.get("answered_by")):
            errs.append(f"unasked-owner-decision: {d['q']} is {kind} ({dk.get('owner')} decides); record "
                        f"answered_by, the owner who answered")
        if kind == "task-scope":
            extra |= {str(f) for f in d.get("files") or []}
    return errs, extra


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    fm = pm.frontmatter(text)
    errs += _stamp(fm)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    errs += [f"bad-manifest: no {k!r} (records.task-record)" for k in pm.missing_fields("task-record", m, fm)]
    repo, iid, task, kind = repo_of(path), path.parent.parent.name, str(m.get("task", "")), fm.get("kind", "")
    if not pm.id_ok("TSK", task) or task != path.stem:
        return errs + [f"bad-task: task {task!r} is a TSK-W<wave>-<nn> id and the file's name ({path.stem})"]
    spec = task_spec(repo, iid, task)
    if spec is None:
        return errs + [f"unknown-task: {task} is not in docs/spec/{iid}/manifest.yaml"]
    if m.get("wave") != spec.get("wave"):
        errs.append(f"bad-manifest: wave {m.get('wave')!r}; {task} is in wave {spec.get('wave')}")

    dev_errs, extra = _deviations(m)
    errs += dev_errs
    files = [str(f) for f in m.get("files") or []] if isinstance(m.get("files"), list) else []
    if not files:
        errs.append("bad-manifest: files lists every file the task touched")
    declared = {str((f or {}).get("path")) for f in spec.get("files") or [] if isinstance(f, dict)}
    case_tests = {str(c.get("test") or "").split("::", 1)[0] for c in m.get("cases") or [] if isinstance(c, dict)}
    for f in files:
        if f not in declared | extra | case_tests:
            errs.append(f"out-of-scope-file: {f} is not in {task}'s files ({', '.join(sorted(declared))}); "
                        f"ask a task-scope question, or re-open the spec for a bigger change")

    need = task_cases(repo, iid, task)
    got: dict[str, str] = {}
    for c in m.get("cases") if isinstance(m.get("cases"), list) else []:
        if not isinstance(c, dict) or pm.blank(c.get("case")):
            errs.append(f"bad-manifest: case {c!r} is {{case, test}}")
            continue
        got[c["case"]] = str(c.get("test") or "")
        if "failed-first" in c and not isinstance(c["failed-first"], bool):
            errs.append(f"bad-manifest: {c['case']} failed-first is true or false")
        elif c.get("failed-first") is False and pm.blank(c.get("why")):
            errs.append(f"unexplained-pass-first: {c['case']}'s test was not seen failing without the behaviour "
                        f"(failed-first: false) and says no why; say how it is known it can fail (it runs on a rig "
                        f"later, an earlier task's behaviour already meets it, …) — a test that cannot fail proves "
                        f"nothing")
        if c["case"] not in need:
            errs.append(f"bad-case: {c['case']} does not cover {task} (test cases: {', '.join(need) or 'none'})")
    for case in need:
        test = got.get(case, "")
        if not test:
            errs.append(f"untested-case: {case} covers {task} and has no test in the record; name the test "
                        f"that shows it, in the record")
            continue
        tfile = test.split("::", 1)[0]
        tp = repo / tfile
        if not tp.is_file():
            errs.append(f"missing-case-test: {case} names {tfile}, which is not there — name the test where the "
                        f"team keeps it (this repo, or ../<repo>/… beside it)")
            continue
        body = tp.read_text(encoding="utf-8", errors="replace")
        words = body.lower()
        if case.lower() not in words and case.lower().replace("-", "_") not in words:
            errs.append(f"unnamed-case-test: {tfile} does not name {case}; name the test with its case id")
        if tfile not in files and not tfile.startswith("../"):
            errs.append(f"unrecorded-file: {tfile} (the test for {case}) is not in files")

    commits = m.get("commits") if isinstance(m.get("commits"), list) else []
    read = {str(s.get("path")) for s in m.get("sources") or [] if isinstance(s, dict) and s.get("artifact") == "contract"
            and s.get("status") != "missing"}
    errs += [f"missing-source: {ref} is a contract {task}'s wave needs — record {contract_path(iid, ref)} in sources, "
             f"read as signed on its provider's integration branch at its commit" for ref in wave_needs(repo, iid, task)
             if contract_path(iid, ref) not in read]
    if not commits:
        errs.append("bad-manifest: commits lists the task's commits")
    errs += [f"bad-commit: {c!r} is not a commit sha" for c in commits if not SHA.match(str(c))]
    if _own_checkout(repo):
        own = {path.resolve().relative_to(repo.resolve()).as_posix()}
        for c in (c for c in commits if SHA.match(str(c))):
            r = _git(repo, "show", "--name-only", "--format=", str(c))
            if r.returncode:
                errs.append(f"unknown-commit: {c} is not in this repo")
                continue
            errs += [f"unrecorded-file: {f} changed in {str(c)[:7]} and is not in files"
                     for f in r.stdout.split() if f not in files and f not in own
                     and not f.startswith(f"docs/spec/{iid}/")]

    fl = flow(repo, kind)
    if fl == "none":
        errs.append(f"wrong-flow: a {kind} item builds no tasks (kind_flows.{kind}.flow none)")
    else:
        if m.get("flow") != fl:
            errs.append(f"wrong-flow: flow {m.get('flow')!r}; {iid} ({kind}) follows {fl}")
        if m.get("branch") != branch(kind, iid, task):
            errs.append(f"bad-branch: branch {m.get('branch')!r}; the task branch is {branch(kind, iid, task)}")
        if m.get("base") != base(iid):
            errs.append(f"bad-base: base {m.get('base')!r}; the {fl} flow merges {task} into {base(iid)}")
    # an escalation the build raised stops the task here, not a wave later (stop.md: the stop comment
    # mentions the kind's team; the owner answers in person)
    from prayog.rules.papers import closeout as closeout_lint
    errs += closeout_lint.question_problems([path], repo, rerun=f"/build-task {iid} {task}")
    errs += pm.check_handoff(m, SKILL)
    forge = (m.get("handoff") or {}).get("forge")
    if isinstance(forge, dict):
        for k, want in (("head_ref", m.get("branch")), ("base_ref", m.get("base"))):
            if forge.get(k) and forge.get(k) != want:
                errs.append(f"bad-forge: forge.{k} {forge.get(k)!r} is not the record's {want!r}")

    scope = FIXED_READS + [f"docs/spec/{{own}}/tasks/{task}.md"] + sorted(declared | extra) + ["contracts/*",
                                                                                                "../*/contracts/*"]
    ctx = spec.get("context") or {}
    scope += [str(p) for k in ("code-paths", "adrs") for p in ctx.get(k) or []]
    scope += earlier_creates(repo, iid, task)
    errs += pm.read_scope(m.get("read"), scope, iid, SKILL)
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    outcome = str((m.get("handoff") or {}).get("outcome") or "pass")
    return pm.next_step(SKILL, outcome, path.parent.parent.name) + pm.handoff_line(SKILL, outcome, path)


# --- plan ----------------------------------------------------------------------

def plan(repo: Path, iid: str, task: str, kind: str | None) -> tuple[list[str], list[str]]:
    """(lines, refusals) for a task about to start."""
    kind, bad = pm.resolve_kind(repo, iid, kind)
    if bad:
        return [], bad
    spec = task_spec(repo, iid, task)
    if spec is None:
        return [], [f"unknown-task: {task} is not in docs/spec/{iid}/manifest.yaml "
                    f"({', '.join(t.get('id', '?') for t in work_tasks(repo, iid))})"]
    fl = flow(repo, kind)
    if fl == "none":
        return [], [f"wrong-flow: a {kind} item builds no tasks (kind_flows.{kind}.flow none)"]
    from prayog.commands.frontier import Frontier
    f = Frontier(repo, iid, kind)
    up = pm.gate_upstream("task", kind, f.cond)
    refuse = waits(f, repo, iid, spec, up)
    needs = needed_contracts(repo, iid, task)
    for n in needs:
        if n["commit"] is None:
            cloned = bool(n["provider"]) and (repo.parent / n["provider"] / ".git").exists()
            where = ("the signed solution names no provider for it" if not n["provider"] else
                     f"{n['provider']} is not cloned beside {repo.name}" if not cloned else
                     f"it is not on {n['provider']}'s integration branch — its contract gate signs it first")
            refuse.append(f"unpublished-contract: {n['ref']} ({n['path']}), which wave {spec.get('wave')} needs: {where}")
    who = mention(repo)
    lines = [f"branch:  {branch(kind, iid, task)}",
             f"base:    {base(iid)}",
             f"flow:    {fl} ({kind}, {task_count(repo, iid)} task(s))",
             f"cases:   {', '.join(task_cases(repo, iid, task)) or 'none'}",
             "files:   " + ", ".join(str((f or {}).get("path")) for f in spec.get("files") or []),
             f"depends: {', '.join(spec.get('depends_on') or []) or 'none'}",
             *(f"needs:   {n['ref']} {n['path']} in {n['provider']} at {n['commit']} (a source to record)"
               for n in needs if n["commit"]),
             f"record:  docs/spec/{iid}/tasks/{task}.md",
             f"mention: {who}" if who else
             "mention: the design-decider team — no bound team in .github/prayog/policy.json; read the binding "
             "from the programme's governance file"]
    home = (f.p.home(pm.gates()[up]["repo_role"]) or repo) if up else repo
    first = [f"prayog receipt {up} {iid} --repo {home}"] if up else []
    lines += ["", "Next: " + " → ".join(first + ["check hold", f"build {task} on {branch(kind, iid, task)}",
                                               f"prayog check build-task {iid}"])]
    return lines, refuse


def waits(f, repo: Path, iid: str, spec: dict, up: str | None) -> list[str]:
    """What the task waits for before it starts (the frontier's reads): the signed plan when the task gate's upstream
    is the plan, its wave's place in that plan, and every task of the repo's earlier waves merged."""
    wave = spec.get("wave")
    out = []
    if up == "plan":
        design = f.p.design
        if design is None:
            out.append(f"unsigned-plan: a task of {iid} starts from the signed plan, and no solution-design repo is "
                       f"cloned beside {repo.name} to read it from")
        elif not f.signed_on("plan", design, {}):
            out.append(f"unsigned-plan: the plan gate for {iid} has not merged on {design.name}'s integration branch "
                       f"(docs/plan/{iid}.md) — a task starts from the signed plan")
        got = f.plan_waits(repo, wave) if isinstance(wave, int) else []
        if got:
            out.append(f"wave-waiting: the signed plan orders {repo.name} W{wave} after {', '.join(got)} — not closed yet")
    open_ = [t for w in sorted(pm.item_waves(repo, iid)) if isinstance(wave, int) and w < wave
             for t in f.open_tasks(repo, w)]
    if open_:
        out.append(f"earlier-wave-open: {', '.join(open_)} of an earlier wave of {repo.name} has not merged into "
                   f"{base(iid)} — a wave starts once every task before it is merged")
    return out


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "plan":
        args, kind = [], None
        it = iter(argv[2:])
        for a in it:
            if a == "--kind":
                kind = next(it, "")
            else:
                args.append(a)
        if len(args) != 3:
            print(__doc__)
            return 2
        repo, iid, task = Path(args[0]).resolve(), args[1], args[2]
        held, unread = pm.item_hold(repo, iid)
        if held:
            print(pm.held_line(held))
            return pm.HELD_EXIT
        lines, refuse = plan(repo, iid, task, kind)
        lines += [pm.unchecked_line(unread)] if unread else []
        print(f"{'FAIL' if refuse else 'PLAN'}  {iid} {task}")
        print("\n".join(lines + [f"REFUSE  {r}" for r in refuse]))
        return 1 if refuse else 0
    return pm.run_main(argv, lint, __doc__, after_pass)
