#!/usr/bin/env python3
"""Validate a build-task record (references/prompt-architecture.md: Validate).

Usage: task_lint.py docs/spec/{id}/tasks/{task}.md
       task_lint.py plan REPO ID TASK [--kind KIND]
       task_lint.py to-feature REPO ID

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
  bad-stamp           act, actor, actor-type, model, kind, role; a retired field
  bad-task            the task id is malformed or differs from the file name
  unknown-task        the task is not in the work-manifest
  out-of-scope-file   a file outside the task's declared files (tests/ is in
                      scope; a task-scope deviation may add files)
  bad-case            a case the task does not cover
  untested-case       a case the task covers has no test in the record
  missing-case-test   the test file is not in the repo, or not under tests/
  unnamed-case-test   the test file does not name its case id
  unexplained-pass-first  a case test that did not fail before the code
                      (failed-first: false) without a why
  unknown-case-test   the test file defines no test of the name the record gives
                      (`file::name`: a def/class, or a quoted Vitest/Jest title)
  proof-misses-case   the task's exit.proof command does not run a case test
                      (its paths, pytest -k, or Vitest/Jest -t leave it out)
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
  wrong-flow          the record's flow or outcome is not the kind flow's
  grown-shortcut      a single-task shortcut grew to more tasks; move to
                      feature/{id} (the finding prints the commands)
  bad-branch / bad-base     the task branch or its base is not the contract's
  bad-handoff / bad-forge   handoff does not match the workflow / forge baton
  borrowed-answer     a declared read outside the task's read scope (the scope
                      includes the files earlier tasks create: an earlier wave,
                      or a transitive depends_on; for a kind with no spec, a
                      chore, the files its record lists, the source roots, the
                      repo's root files and .github/workflows/)

`to-feature` moves a grown shortcut onto the feature flow (the grown-shortcut
finding's step 2): on the first task's branch it rewrites every task record
that took the shortcut (flow feature, base feature/{id}, the pass handoff,
forge base_ref) and removes the shortcut closeout.

`plan` prints what a task builds before it starts: the task branch, its base,
the flow (feature or the single-task shortcut), the cases and files, and the
team handle a stop mentions (from the bound teams in .github/prayog/policy.json).
When the item ticket carries the hold label (read through gh), it prints only
`HELD  …` and exits 3.

Exit 0 when clean, 1 otherwise, 2 on a usage error, 3 when plan finds the item held. Stdlib only.
"""
from __future__ import annotations

import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402

SKILL = "build-task"
SECTIONS = ("built", "cases", "deviations", "manifest")
SHA = re.compile(r"^[0-9a-f]{7,40}$")
FIXED_READS = ["docs/spec/{own}/spec.md", "docs/spec/{own}/manifest.yaml", "docs/spec/{own}/test-cases.md",
               "tests/*", "AGENTS.md", "README.md", ".harness/profile.yaml", ".github/prayog/policy.json"]
# A kind with no spec (a chore) also reads the repo's root files (build manifests such as package.json or
# pyproject.toml, tool config) and its CI config: a chore's work is often there.
SPECLESS_READS = [".github/workflows/*"]
RETIRED_STAMP = ("profile",)


# --- the build lane's shared reads (task_gate.py uses them too) ---------------

def repo_of(record: Path) -> Path:
    """docs/spec/{id}/tasks/{task}.md → the repo root."""
    return record.resolve().parents[4]


def policy(repo: Path) -> dict:
    """The evaluator's config (contract policy_json.path), {} when launchpad has not written it."""
    p = repo / pm.contract()["policy_json"]["path"]
    try:
        doc = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
    except json.JSONDecodeError:
        return {}
    return doc if isinstance(doc, dict) else {}


def work_tasks(repo: Path, iid: str) -> list[dict]:
    wm = pm.json_doc(repo / "docs" / "spec" / iid / "manifest.yaml")[0] or {}
    return [dict(t, wave=w.get("wave")) for w in wm.get("work") or [] if isinstance(w, dict)
            for t in w.get("tasks") or [] if isinstance(t, dict)]


def task_count(repo: Path, iid: str, kind: str | None = None, also: str | None = None) -> int:
    """The item's tasks: the work-manifest's, or (a kind whose path writes none, a chore) its task records
    and `also`, the task about to start; at least one."""
    return max(1, sum(len(t) for t in pm.item_waves(repo, iid, kind, also).values()))


def task_spec(repo: Path, iid: str, kind: str, task: str) -> dict | None:
    """The task as the work-manifest declares it. A kind whose path writes no work-manifest (a chore): its
    task is the one the record names, with no declared files (files: None)."""
    tasks = work_tasks(repo, iid)
    if tasks or pm.produces_on_path(kind, "work-manifest"):
        return next((t for t in tasks if t.get("id") == task), None)
    w = pm.TASK_ID.match(task)
    return {"id": task, "wave": int(w.group(1)) if w else None, "files": None}


def task_cases(repo: Path, iid: str, task: str) -> list[str]:
    """The test cases (write-tests) that cover this task; with no work-manifest, every case."""
    tc = repo / "docs" / "spec" / iid / "test-cases.md"
    m = pm.manifest(tc.read_text(encoding="utf-8"))[0] or {} if tc.is_file() else {}
    whole = not work_tasks(repo, iid)
    return [c["id"] for c in m.get("cases") or [] if isinstance(c, dict) and (whole or task in (c.get("covers") or []))]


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


def flow(repo: Path, kind: str, iid: str, also: str | None = None) -> str:
    """feature | shortcut | none for this item now (pm.item_flow: the kind flow, governance's override, and
    shortcut-if-single-task resolved by the task count and whether feature/{id} was cut)."""
    return pm.item_flow(repo, kind, iid, task_count(repo, iid, kind, also))


def branch(kind: str, iid: str, task: str) -> str:
    return pm.contract()["branches"]["task"].format(kind=kind, id=iid, task=task)


def base(kind: str, iid: str, fl: str) -> str:
    br = pm.contract()["branches"]
    return br["roles"]["integration"]["default"] if fl == "shortcut" else br["feature"].format(id=iid)


def mention(repo: Path, decider: str = "design-decider") -> str | None:
    """The team handle a stop mentions: the decider's team as governance binds it (policy.json gates)."""
    pol = policy(repo)
    org = pol.get("org")
    for gate, g in (pol.get("gates") or {}).items():
        if isinstance(g, dict) and g.get("decider_team") and (pm.gates().get(gate) or {}).get("decider") == decider:
            return f"@{org}/{g['decider_team']}" if org else f"@{g['decider_team']}"
    return None


def grown(repo: Path, iid: str, kind: str, task: str) -> list[str]:
    """A single-task shortcut that grew: another task's record still took the shortcut. The finding gives
    every command that resumes: cut feature/{id}, rewrite that record onto it (to-feature), retarget its
    pull request, then re-run build-task."""
    if flow(repo, kind, iid, also=task) != "feature" or \
            (pm.contract()["kind_flows"].get(kind) or {}).get("flow") != "shortcut-if-single-task":
        return []
    for rel in pm.artifact_files("task-record", iid, repo):
        p = repo / rel
        if p.stem != task and (pm.manifest(p.read_text(encoding="utf-8"))[0] or {}).get("flow") == "shortcut":
            feat = pm.contract()["branches"]["feature"].format(id=iid)
            integ = pm.contract()["branches"]["roles"]["integration"]["default"]
            first = branch(kind, iid, p.stem)
            return [f"grown-shortcut: {p.stem} took the single-task shortcut, but {iid} now has "
                    f"{task_count(repo, iid, kind, task)} tasks, so the flow is feature — "
                    f"(1) cut {feat} from {integ}: git switch -c {feat} origin/{integ} && git push -u origin {feat}; "
                    f"(2) on {first}: git switch {first} && python3 prayog-skills/scripts/task_lint.py to-feature . "
                    f"{iid} (rewrites {p.stem}'s record onto {feat}: flow, base, handoff and forge base_ref, and "
                    f"removes the shortcut closeout), then commit and push it (the record's author or agent); "
                    f"(3) retarget its pull request: gh pr edit <{p.stem} pull request> --base {feat}; "
                    f"(4) git switch -c {branch(kind, iid, task)} origin/{feat} and re-run /build-task {iid} {task}"]
    return []


def to_feature(repo: Path, iid: str) -> list[str]:
    """Move a grown shortcut onto the feature flow on the first task's branch: every task record that took the
    shortcut gets flow feature, base feature/{id}, the build-task pass handoff and that forge base_ref; every
    shortcut closeout (written on the task branch) is removed — the feature flow closes its wave in its own
    closeout pull request. Returns the paths changed."""
    feat = pm.contract()["branches"]["feature"].format(id=iid)
    nxt = pm.outcome_target(SKILL, "pass")
    changed = []
    for rel in pm.artifact_files("task-record", iid, repo):
        p = repo / rel
        text = p.read_text(encoding="utf-8")
        m = pm.manifest(text)[0] or {}
        if m.get("flow") != "shortcut":
            continue
        m.update(flow="feature", base=feat)
        h = m.setdefault("handoff", {})
        h.update(stage=SKILL, outcome="pass", next=nxt)
        # the pass hands the task pull request to open-pr (a shortcut handoff carried none)
        f = h["forge"] if isinstance(h.get("forge"), dict) else {
            "title": f"{m.get('task')}: {iid}", "body-from": rel,
            "includable": [rel, *[str(x) for x in m.get("files") or []]]}
        h["forge"] = f | {"head_ref": m.get("branch"), "base_ref": feat}
        body = json.dumps(m, indent=2, ensure_ascii=False)
        sec = re.search(r"(^##\s+manifest\s*$.*?```json\s*\n)(.*?)(\n```)", text, re.M | re.S)
        p.write_text(text[:sec.start(2)] + body + text[sec.end(2):], encoding="utf-8")
        changed.append(rel)
    for rel in pm.artifact_files("closeout", iid, repo):
        m = pm.manifest((repo / rel).read_text(encoding="utf-8"))[0] or {}
        if (m.get("handoff") or {}).get("outcome") == "shortcut":
            (repo / rel).unlink()
            changed.append(rel)
    return changed


# --- case tests and the proof ----------------------------------------------------

def defines_test(text: str, name: str) -> bool:
    """`name` (one `::` segment of a case test, a parametrize id `[...]` dropped) is defined in the test
    file: a `def`/`class` (pytest, unittest) or a quoted test title (Vitest/Jest `it("…")`, `test("…")`,
    `describe("…")`)."""
    name = re.sub(r"\[.*\]$", "", name).strip()
    if not name:
        return False
    if re.search(rf"^\s*(?:async\s+)?(?:def|class)\s+{re.escape(name)}\b", text, re.M):
        return True
    return any(f"{q}{name}{q}" in text for q in ("\"", "'", "`"))


def _k_selects(expr: str, words: list[str]) -> bool | None:
    """pytest -k: a case-insensitive substring match of each name against the test's keywords (file stem,
    classes, function, parametrize ids), combined with and/or/not and parentheses. None: not an expression
    this reads."""
    hay = [w.lower() for w in words]
    out = []
    for tok in re.findall(r"\(|\)|[^\s()]+", expr):
        if tok in ("(", ")", "and", "or", "not"):
            out.append(tok)
        elif re.fullmatch(r"[\w.\[\]-]+", tok):
            out.append(str(any(tok.lower() in h for h in hay)))
        else:
            return None
    try:
        return bool(eval(" ".join(out), {"__builtins__": {}}, {}))  # only True/False/and/or/not/()
    except SyntaxError:
        return None


def proof_misses(command: str, test: str, repo: Path) -> str | None:
    """Why the task's exit.proof command does not run the case test `file::name`, or None (it does, or the
    command is not one this reads). Reads path arguments (the test file must be one of them or under
    one), pytest `-k` and Vitest/Jest `-t`/`--testNamePattern`."""
    try:
        argv = shlex.split(command)
    except ValueError:
        return None
    tfile, _, name = test.partition("::")
    segs = [s for s in name.split("::") if s]
    paths, k, t = [], None, None
    it = iter(range(len(argv)))
    for i in it:
        a = argv[i]
        if a == "-k" and i + 1 < len(argv):
            k = argv[i + 1]; next(it, None)
        elif a.startswith("-k") and len(a) > 2:
            k = a[2:]
        elif a in ("-t", "--testNamePattern") and i + 1 < len(argv):
            t = argv[i + 1]; next(it, None)
        elif a.startswith("--testNamePattern="):
            t = a.split("=", 1)[1]
        elif not a.startswith("-") and "/" in a and (repo / a.split("::")[0]).exists():
            paths.append(a.split("::")[0].rstrip("/"))
    if paths and not any(tfile == p or tfile.startswith(p + "/") for p in paths):
        return f"its paths ({', '.join(paths)}) do not include {tfile}"
    if k is not None and segs:
        words = [*Path(tfile).parts, *segs, *re.findall(r"\[(.*)\]", segs[-1])]  # pytest: every parent node
        if _k_selects(k, words) is False:
            return f"-k {k!r} does not select {segs[-1]}"
    if t is not None and segs:
        try:
            if not re.search(t, " ".join(segs)):
                return f"-t {t!r} does not match {' '.join(segs)!r}"
        except re.error:
            return None
    return None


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
    errs += [f"bad-stamp: {k} is retired (stamp_fields: {', '.join(c['stamp_fields'])})"
             for k in RETIRED_STAMP if k in fm]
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
    spec = task_spec(repo, iid, kind, task)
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
    for f in files if spec.get("files") is not None else []:
        if f not in declared | extra and not f.startswith("tests/"):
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
            errs.append(f"unexplained-pass-first: {c['case']}'s test passed before the code (failed-first: false) "
                        f"with no why; say why it could not fail first (e.g. an earlier task's behaviour already "
                        f"meets it), or make the test fail first")
        if c["case"] not in need:
            errs.append(f"bad-case: {c['case']} does not cover {task} (test cases: {', '.join(need) or 'none'})")
    for case in need:
        test = got.get(case, "")
        if not test:
            errs.append(f"untested-case: {case} covers {task} and has no test in the record; write it first, "
                        f"see it fail, then build")
            continue
        tfile = test.split("::", 1)[0]
        tp = repo / tfile
        if not tfile.startswith("tests/") or not tp.is_file():
            errs.append(f"missing-case-test: {case} names {tfile}, which is not a file under tests/")
            continue
        body = tp.read_text(encoding="utf-8", errors="replace")
        words = body.lower()
        if case.lower() not in words and case.lower().replace("-", "_") not in words:
            errs.append(f"unnamed-case-test: {tfile} does not name {case}; name the test with its case id")
        gone = [s for s in test.split("::")[1:] if s and not defines_test(body, s)]
        if gone:
            errs.append(f"unknown-case-test: {case} names {test}, but {tfile} defines no test {gone[0]!r}; name "
                        f"the test as the file defines it")
        cmd = str(((spec.get("exit") or {}).get("proof") or {}).get("command") or "")
        why = proof_misses(cmd, test, repo) if cmd else None
        if why:
            errs.append(f"proof-misses-case: the task's proof `{cmd}` does not run {case}'s test ({why}); name the "
                        f"test or its file so the proof selects it, then run the proof again")
        if tfile not in files:
            errs.append(f"unrecorded-file: {tfile} (the test for {case}) is not in files")

    commits = m.get("commits") if isinstance(m.get("commits"), list) else []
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

    fl, outcome = flow(repo, kind, iid, also=task), ((m.get("handoff") or {}).get("outcome"))
    if fl == "none":
        errs.append(f"wrong-flow: a {kind} item builds no tasks (kind_flows.{kind}.flow none)")
    elif m.get("flow") != fl:
        errs.append(f"wrong-flow: flow {m.get('flow')!r}; {iid} ({kind}, {task_count(repo, iid, kind)} task(s)) "
                    f"follows {fl}")
    want_out = {"feature": "pass", "shortcut": "shortcut"}.get(fl)
    if outcome in ("pass", "shortcut") and want_out and outcome != want_out:
        errs.append(f"wrong-flow: outcome {outcome!r}; the {fl} flow hands off with {want_out!r}")
    errs += grown(repo, iid, kind, task)
    if fl in ("feature", "shortcut"):
        if m.get("branch") != branch(kind, iid, task):
            errs.append(f"bad-branch: branch {m.get('branch')!r}; the task branch is {branch(kind, iid, task)}")
        if m.get("base") != base(kind, iid, fl):
            errs.append(f"bad-base: base {m.get('base')!r}; the {fl} flow merges {task} into {base(kind, iid, fl)}")
    # an escalation the build raised stops the task here, not a wave later (stop.md: the stop comment
    # mentions the kind's team; the owner answers in person)
    import closeout_lint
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
    if spec.get("files") is None:  # no spec (a chore): the task declares its own files in the record
        scope += [str(r).rstrip("/") + "/*" for r in pm.layout(repo).get("source_roots") or []]
        scope += files + SPECLESS_READS + sorted(f.name for f in repo.iterdir() if f.is_file())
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
    spec = task_spec(repo, iid, kind, task)
    if spec is None:
        return [], [f"unknown-task: {task} is not in docs/spec/{iid}/manifest.yaml "
                    f"({', '.join(t.get('id', '?') for t in work_tasks(repo, iid))})"]
    fl = flow(repo, kind, iid, also=task)
    if fl == "none":
        return [], [f"wrong-flow: a {kind} item builds no tasks (kind_flows.{kind}.flow none)"]
    refuse = grown(repo, iid, kind, task)
    who = mention(repo)
    lines = [f"branch:  {branch(kind, iid, task)}",
             f"base:    {base(kind, iid, fl)}" + ("  (single-task shortcut: the PR carries the task and integrate "
                                                    "gates; close-wave writes the closeout on this branch first)"
                                                    if fl == "shortcut" else ""),
             f"flow:    {fl} ({kind}, {task_count(repo, iid, kind, task)} task(s))",
             f"cases:   {', '.join(task_cases(repo, iid, task)) or 'none'}",
             "files:   " + (", ".join(str((f or {}).get("path")) for f in spec.get("files") or []) if
                              spec.get("files") is not None else "not declared (no spec on the kind path)"),
             f"depends: {', '.join(spec.get('depends_on') or []) or 'none'}",
             f"record:  docs/spec/{iid}/tasks/{task}.md",
             f"mention: {who}" if who else
             "mention: the design-decider team — no bound team in .github/prayog/policy.json; read the binding "
             "from the programme's governance file"]
    up = pm.gates()["task"].get("upstream")
    first = [f"receipt.py {up} {iid} --repo {repo}"] if up and up in pm.kind_path(kind) else []
    lines += [] if refuse else ["", "Next: " + " → ".join(first + ["check hold", f"build {task} on {branch(kind, iid, task)}",
                                             f"check.py build-task {iid}"])]
    return lines, refuse


def main(argv: list[str]) -> int:
    if len(argv) >= 2 and argv[1] == "to-feature":
        if len(argv) != 4:
            print(__doc__)
            return 2
        repo, iid = Path(argv[2]).resolve(), argv[3]
        changed = to_feature(repo, iid)
        if not changed:
            print(f"PASS  {iid}: no task record took the shortcut; nothing to move")
            return 0
        print(f"PASS  {iid} moved onto {pm.contract()['branches']['feature'].format(id=iid)}: " + ", ".join(changed))
        print(f"\nNext: git add -A docs/spec/{iid} && git commit -m \"{iid}: move to the feature flow\" && git push → "
              f"gh pr edit <the pull request> --base {pm.contract()['branches']['feature'].format(id=iid)} → "
              f"check.py build-task {iid}")
        return 0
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
        held = pm.item_hold(repo, iid)
        if held:
            print(pm.held_line(held))
            return pm.HELD_EXIT
        lines, refuse = plan(repo, iid, task, kind)
        print(f"{'FAIL' if refuse else 'PLAN'}  {iid} {task}")
        print("\n".join(lines + [f"REFUSE  {r}" for r in refuse]))
        return 1 if refuse else 0
    return pm.run_main(argv, lint, __doc__, after_pass)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
