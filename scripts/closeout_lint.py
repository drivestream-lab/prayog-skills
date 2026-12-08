#!/usr/bin/env python3
"""Validate a wave closeout (close-wave; contract artifact `closeout`, records.closeout).

Usage: closeout_lint.py docs/spec/{id}/closeout/W{wave}.md [...]

The closeout traces every requirement the wave implements to the task pull
requests that delivered it, records who did each act on each task (coded,
reviewed, verified: the actor and human or agent) and the leftover risk. It
is read against the work-manifest beside it (docs/spec/{id}/manifest.yaml;
for a kind whose path writes none, a chore, the wave's tasks are its task
records), the wave's task records, and the repo's policy file (.github/prayog/policy.json:
task_gate, independent, wave_signoff; contract defaults when absent).

Findings:
  missing-stamp         a stamp field is missing
  bad-stamp             act is not close, or actor-type is not human / agent
  bad-stamp-lane        the stamp names another skill or lane
  bad-manifest          the manifest lacks a records.closeout field or has the wrong shape
  bad-learning          a learnings row is not a records.learning row, or names the reviewer's
                        skill instead of the producer that missed
  wrong-repo            the record's repo is not the stamp's repo name
  unknown-wave          the wave is not in the work-manifest, or the file name is not W{wave}
  untraced-req          a requirement the wave implements has no task pull request
  bad-trace             a trace row names a task that does not implement it, or a pull
                        request that is not that task's
  missing-task          a wave task is not in the closeout
  missing-task-record   a wave task has no task record (docs/spec/{id}/tasks/{task}.md)
  unmerged-task         a task pull request is not merged (feature flow)
  unverified-task       a merged task has no verifier where the repo's task gate needs one
  unreviewed-task       a merged task has no reviewer where the task gate needs an approval
  bad-actor             an act's actor is blank or its actor-type is not human / agent
  not-independent       the reviewer or the verifier is the task's coder
  missing-risk          no leftover-risk section, or no risk line (write "none: <why>")
  missing-section       requirements-met or leftover-risk is missing
  wrong-flow            the outcome does not follow the kind's flow (shortcut or feature)
  open-escalation       an escalation question (spec-change, blocked, reclassify, …) is unanswered
  unanswered-blocking-question  a blocking question in a task record is unanswered
  policy-answered-escalation    an escalation answered by policy or by whoever is acting
  bad-handoff / bad-forge       the handoff and its forge baton (head_ref / base_ref branches)
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402
import questions_lint  # noqa: E402

SKILL = "close-wave"
ACTS = ("coded", "reviewed", "verified")
FILE = re.compile(r"^W(\d+)\.md$")


def policy(repo: Path) -> dict:
    """The repo's policy file (contract policy_json.path), with the contract defaults."""
    c = pm.contract()
    p = repo / c["policy_json"]["path"]
    data = pm.json_doc(p)[0] if p.is_file() else None
    data = data or {}
    return {"task_gate": data.get("task_gate") or c["task_gates"]["default"],
            "independent": data.get("independent", c["independence"]["verify_independent_default"]),
            "wave_signoff": data.get("wave_signoff") or c["wave_signoff"]["default"]}


def work_waves(repo: Path, iid: str, kind: str | None = None) -> dict[int, list[dict]]:
    """The item's waves: {wave: [task]} — the work-manifest's, or for a kind whose path writes none (a chore)
    the task records' (pm.item_waves); empty when neither is there."""
    return pm.item_waves(repo, iid, kind)


def flow(kind: str, waves: dict[int, list[dict]], repo: Path | None = None, iid: str = "") -> str:
    """feature or shortcut for this item (pm.item_flow; shortcut-if-single-task: one task in all and no
    feature/{id})."""
    return pm.item_flow(repo or Path("/nonexistent"), kind, iid, sum(len(t) for t in waves.values()))


def branch(name: str, **values) -> str:
    tpl = pm.contract()["branches"][name] if name != "integration" else \
        pm.contract()["branches"]["roles"]["integration"]["default"]
    return pm.PLACEHOLDER.sub(lambda m: str(values.get(m.group(1), m.group(0))), tpl)


def item_of(path: Path) -> tuple[Path, str]:
    """(repo root, item id) from docs/spec/{id}/closeout/W{wave}.md."""
    p = path.resolve()
    return p.parents[4], p.parents[1].name


def question_problems(paths: list[Path], repo: Path, rerun: str = "/close-wave") -> list[str]:
    """Open escalations and blocking questions, and escalations answered other than in person; each names the
    run to repeat once the owner answers (`rerun`)."""
    errs = []
    for p in paths:
        if not p.is_file():
            continue
        lane = questions_lint._lane(p.read_text(encoding="utf-8"), p)
        loop = pm.loop_node(lane)
        for b in pm.question_blocks(p.read_text(encoding="utf-8")):
            f, rel = b["fields"], p.resolve().relative_to(repo.resolve()).as_posix()
            esc = (pm.decision_kind(f.get("kind", "")) or {}).get("escalation") or questions_lint.capped(f, loop)
            if not f.get("answer") and esc:
                dk = pm.decision_kind(f.get("kind", "")) or {}
                errs.append(f"open-escalation: {rel} {b['id']} ({f.get('kind')}) is unanswered — the "
                            f"{dk.get('owner', 'owner')} answers it in person (the stop comment mentions the "
                            f"{dk.get('mention', 'decider')} team), then re-run {rerun}")
            elif not f.get("answer") and pm.is_blocking(f):
                errs.append(f"unanswered-blocking-question: {rel} {b['id']} — answer it, then re-run {rerun}")
            errs += [f"{e} ({rel})" for e in pm.escalation_problems(f, b["id"], capped_loop=questions_lint.capped(f, loop))]
    return errs


def _actor(t: dict, act: str) -> dict | None:
    a = t.get(act)
    return a if isinstance(a, dict) else None


def lint(path: Path, gate: str | None = None) -> list[str]:
    text = path.read_text(encoding="utf-8")
    fm = pm.frontmatter(text)
    repo, iid = item_of(path)
    errs = [f"missing-stamp: stamp field {f} is missing" for f in pm.contract()["stamp_fields"] if pm.blank(fm.get(f))]
    errs += pm.check_stamp(fm, SKILL)
    secs = pm.sections(text)
    errs += [f"missing-section: ## {s} is required" for s in ("requirements-met", "leftover-risk") if s not in secs]
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    missing = pm.missing_fields("closeout", m, fm)
    if missing:
        return errs + [f"bad-manifest: the closeout record lacks {', '.join(missing)} (records.closeout)"]
    wave, kind = m.get("wave"), fm.get("kind", "")
    fname = FILE.match(path.name)
    waves = work_waves(repo, iid, kind)
    if not isinstance(wave, int) or not fname or int(fname.group(1)) != wave:
        errs.append(f"unknown-wave: {path.name} records wave {wave!r}; the file is W{{wave}}.md for an int wave")
    if not waves:
        return errs + [f"missing-artifact: no work-manifest docs/spec/{iid}/manifest.yaml beside the closeout"
                       + ("" if pm.produces_on_path(kind, "work-manifest") else
                          f" and no task record under docs/spec/{iid}/tasks/ (a {kind} path writes no manifest: "
                          f"the wave's tasks are its task records)")]
    if wave not in waves:
        return errs + [f"unknown-wave: the item has waves {sorted(waves)}, not {wave!r}"]
    stamped_repo = fm.get("repo", "").split("/")[-1]
    if stamped_repo and m.get("repo") != stamped_repo:
        errs.append(f"wrong-repo: the record names repo {m.get('repo')!r}; the stamp is for {stamped_repo!r} "
                    f"(the repository name without the owner)")

    h = m.get("handoff") if isinstance(m.get("handoff"), dict) else {}
    outcome = h.get("outcome")
    want = flow(kind, waves, repo, iid)
    shortcut = outcome == "shortcut"
    if outcome in ("pass", "shortcut") and shortcut != (want == "shortcut"):
        errs.append(f"wrong-flow: the {kind} item flows {want}; the outcome is {outcome!r} "
                    f"({'shortcut' if want == 'shortcut' else 'pass'} — kind_flows.{kind})")
    errs += pm.check_handoff(m, SKILL)
    f = h.get("forge") if isinstance(h.get("forge"), dict) else {}
    tasks_here = [t.get("id") for t in waves[wave]]
    if f and outcome == "pass":
        exp = {"head_ref": branch("closeout", kind=kind, id=iid, wave=wave), "base_ref": branch("feature", id=iid)}
    elif f and shortcut and len(tasks_here) == 1:
        exp = {"head_ref": branch("task", kind=kind, id=iid, task=tasks_here[0]), "base_ref": branch("integration")}
    else:
        exp = {}
    errs += [f"bad-forge: forge.{k} is {f.get(k)!r}; the {outcome} closeout uses {v!r} (branches)"
             for k, v in exp.items() if f.get(k) != v]

    needs = set(pm.contract()["task_gates"]["levels"].get(policy(repo)["task_gate"], {}).get("needs") or [])
    independent = bool(policy(repo)["independent"])
    rec = {t.get("task"): t for t in m.get("tasks") or [] if isinstance(t, dict)}
    by_task = {t.get("id"): t for t in waves[wave]}
    for tid in tasks_here:
        if tid not in rec:
            errs.append(f"missing-task: {tid} (wave {wave}) is not in the closeout's tasks")
        if not (repo / "docs" / "spec" / iid / "tasks" / f"{tid}.md").is_file():
            errs.append(f"missing-task-record: {tid} has no docs/spec/{iid}/tasks/{tid}.md (build-task writes it)")
    for tid, t in rec.items():
        if tid not in by_task:
            errs.append(f"bad-trace: {tid} is not a wave {wave} task in the work-manifest")
            continue
        pr, merged = t.get("pull-request"), t.get("merged") is True
        if shortcut:
            if pr is not None and not isinstance(pr, int):
                errs.append(f"bad-manifest: {tid} pull-request is a number, or null before the shortcut PR opens")
        elif not isinstance(pr, int):
            errs.append(f"untraced-req: {tid} names no task pull request (pull-request: <number>)")
        elif not merged:
            errs.append(f"unmerged-task: {tid} pull request #{pr} is not merged; merge it (or take it out of the "
                        f"wave through a spec-change) before closing the wave")
        for act in ACTS:
            a = _actor(t, act)
            if a is not None and (pm.blank(a.get("actor")) or a.get("actor-type") not in pm.contract()["autonomy"]["values"]):
                errs.append(f"bad-actor: {tid} {act} needs {{actor: <login>, actor-type: human|agent}}")
        if _actor(t, "coded") is None:
            errs.append(f"bad-actor: {tid} records no coded actor")
        if merged and "verified" in needs and _actor(t, "verified") is None:
            errs.append(f"unverified-task: {tid} merged without a verifier; the repo's task gate "
                        f"({policy(repo)['task_gate']}) needs task/verified — record who verified it, or verify it now")
        if merged and needs & {"approval", "code-owner-approval"} and _actor(t, "reviewed") is None:
            errs.append(f"unreviewed-task: {tid} merged without a reviewer; the task gate "
                        f"({policy(repo)['task_gate']}) needs an approval")
        coder = (_actor(t, "coded") or {}).get("actor")
        for act, applies in (("reviewed", pm.contract()["independence"]["reviewer"] == "not-an-author"),
                             ("verified", independent and pm.contract()["independence"]["verifier"] == "not-an-author")):
            who = (_actor(t, act) or {}).get("actor")
            if applies and coder and who == coder:
                errs.append(f"not-independent: {tid} was {act} by its coder {coder}; the {act[:-2]}er is not an author")
    for r in m.get("reqs") or []:
        if not isinstance(r, dict):
            errs.append("bad-manifest: reqs rows are {req, tasks, pull-requests}")
            continue
        for tid in r.get("tasks") or []:
            if req_not_in(r.get("req"), by_task.get(tid)):
                errs.append(f"bad-trace: {r.get('req')} cites {tid}, which does not implement it")
        prs = {(rec.get(tid) or {}).get("pull-request") for tid in r.get("tasks") or []} - {None}
        stray = [p for p in r.get("pull-requests") or [] if p not in prs]
        if stray:
            errs.append(f"bad-trace: {r.get('req')} cites pull request(s) {stray}, not its tasks' {sorted(prs)}")
    traced = {r.get("req"): r for r in m.get("reqs") or [] if isinstance(r, dict)}
    for req in sorted({q for t in waves[wave] for q in t.get("implements") or []}):
        row = traced.get(req)
        if not row or not row.get("tasks") or (not shortcut and not row.get("pull-requests")):
            errs.append(f"untraced-req: {req} (implemented in wave {wave}) traces to no merged task pull request; "
                        f"add {{req: {req}, tasks: [...], pull-requests: [...]}}")
    risks = m.get("risks")
    if not isinstance(risks, list) or not [x for x in risks if isinstance(x, str) and x.strip()]:
        errs.append("missing-risk: risks lists the leftover risk, one line each (\"none: <why>\" when there is none)")
    if "learnings" in m:  # absent only where stamp.since lets it be (missing_fields warned)
        errs += learning_problems(m.get("learnings"))
    errs += question_problems([repo / "docs" / "spec" / iid / "tasks" / f"{t}.md" for t in tasks_here] + [path], repo)
    return list(dict.fromkeys(errs))


def learning_problems(rows) -> list[str]:
    """The LEARN rows copied from the wave's review blocks: records.learning rows whose skill is the
    producer that missed (never the reviewer's skill) and whose human-artifact is the review."""
    if not isinstance(rows, list):
        return ["bad-learning: learnings lists the LEARN rows of the wave's review-change reviews ([] when none "
                "had a blocking finding)"]
    errs, fields = [], pm.contract()["records"]["learning"]
    for i, r in enumerate(rows):
        if not isinstance(r, dict) or [f for f in fields if pm.blank(r.get(f))]:
            missing = [f for f in fields if not isinstance(r, dict) or pm.blank(r.get(f))]
            errs.append(f"bad-learning: learnings[{i}] lacks {', '.join(missing)} (records.learning)")
        elif r.get("skill") in ("review-change", SKILL):
            errs.append(f"bad-learning: learnings[{i}] names {r['skill']}; skill is the producer that missed "
                        f"(build-task), never the reviewer or this skill")
    return errs


def req_not_in(req, task: dict | None) -> bool:
    return task is None or req not in (task.get("implements") or [])


def after_pass(path: Path) -> list[str]:
    """The run ending: the closeout pull request and how the wave closes (wave_signoff), or the
    shortcut task pull request; then the next wave or the integrate pull request."""
    repo, iid = item_of(path)
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    fm = pm.frontmatter(path.read_text(encoding="utf-8"))
    f = (m.get("handoff") or {}).get("forge") or {}
    wave, kind = m.get("wave"), fm.get("kind", "")
    if (m.get("handoff") or {}).get("outcome") == "shortcut":
        line = (f"Next: /commit-workspace → /open-pr (task PR {f.get('head_ref')} → {f.get('base_ref')}; it carries "
                f"the task and the integrate gates) → /review-change {iid} (code-reviewer) → /sign-gate integrate "
                f"{iid} ({pm.gate_decider('integrate', kind)})")
        return [line] + pm.handoff_line(SKILL, "shortcut", path)
    sign = policy(repo)["wave_signoff"]
    close = {"none": "merge on the required checks (wave_signoff none)",
             "label": f"{pm.contract()['wave_signoff']['label']} on the wave ticket {iid}/{m.get('repo')}/W{wave} "
                      f"({pm.gate_decider('wave', kind)} team, or an agent autonomy.accept allows) → merge",
             "gate": f"/sign-gate wave {iid} ({pm.gate_decider('wave', kind)}) → merge"}[sign]
    last = wave == max(work_waves(repo, iid, kind), default=wave)
    integ = branch("integrate", kind=kind, id=iid)
    then = (f"cut {integ} from the tip of {branch('feature', id=iid)} → /open-pr (integrate PR {integ} → "
            f"{branch('integration')}) → /sign-gate integrate {iid} ({pm.gate_decider('integrate', kind)})") \
        if last else f"/build-task {iid} (software-engineer, wave {wave + 1})"
    line = (f"Next: /commit-workspace → /open-pr (closeout PR {f.get('head_ref')} → {f.get('base_ref')}) → {close} "
            f"→ /sync-board {iid} → {then}")
    return [line] + pm.handoff_line(SKILL, "pass", path)


def record(path: Path, item: str, repo: Path, checks: list[dict]) -> dict:
    """The walk record: the wave, its trace, who did each act, and the leftover risk."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    trace = [f"{r.get('req')} → {', '.join('#' + str(p) for p in r.get('pull-requests') or []) or 'to be opened'}"
             for r in m.get("reqs") or [] if isinstance(r, dict)]
    actors = [f"{t.get('task')}: " + ", ".join(f"{a} {(t.get(a) or {}).get('actor-type', '—')}" for a in ACTS)
              for t in m.get("tasks") or [] if isinstance(t, dict)]
    return {"wave": m.get("wave"), "trace": trace, "actors": actors, "risks": m.get("risks") or []}


if __name__ == "__main__":
    sys.exit(pm.run_main(sys.argv, lint, __doc__, after_pass))
