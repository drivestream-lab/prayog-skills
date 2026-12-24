#!/usr/bin/env python3
"""Validate a spec and its work-manifest (references/prompt-architecture.md: Validate).

Usage: prayog lint spec docs/spec/{id}/spec.md

Reads, beside the spec: manifest.yaml (the work-manifest, JSON form) and
questions.md; in the repo: the grounding report and the ADR files; the signed PRD on meta and the signed
solution on the solution-design repo, as merged on their integration branches. Rules: skills/write-spec/references/.

Findings:
  bad-manifest           missing / invalid manifest, key, type or vocabulary
  missing-section        a required spec section is missing
  assumption-unregistered  an assumption handed to spec (by the PRD, impact map or solution), or open in the
                         grounding report's register, that the work-manifest's register (`assumptions`) does not
                         hold (references/assumptions.md); the spec gate refuses one still open
  bad-stamp-lane         the stamp does not name write-spec and its lane
  prd-not-from-meta      a docs/prd/{id}.md exists inside this service repo
  ungrounded-solution    no grounding report, or it fails ground_lint, or its
                         verdict / outcome is not in / pass
  untraced-req           an in-scope REQ without behaviour, task or acceptance test,
                         or a trace naming an undefined id
  missing-interface      a provided or consumed contract without an interface
  unresolved-item        a grounding engineering item no decision resolves
  misrouted              a decision of a PM kind
  unasked-owner-decision an adr decision without the tech lead's answer
  unasked-disposition    a decision a fact triggers (it touches a contract, shapes
                         stored data, or is an interface while the PRD declares
                         untrusted input or personal data) whose disposition the
                         tech lead has not answered
  bad-decision           a decision that states no decision, or a disposition without
                         its ADR, rationale, or risk/default/trigger
  overlapping-adr        two ADRs of this initiative record the same concern, or a
                         new ADR repeats an accepted ADR's concern without
                         superseding it
  adr                    an ADR file fails adr_lint
  bad-work-manifest      work-manifest identity or task shape
  malformed-weeks        an estimate {weeks, calendar} (each part optional: this repo's work) present and malformed:
                         not whole weeks, or not an ISO week range (a missing one reads "not estimated", never refused)
  unprovided-contract / undeclared-need / unknown-contract
                         a wave's provides / needs disagree with the signed solution
  bad-file-action        modify/delete/inspect of a path that neither exists nor is
                         created by an earlier task (an earlier wave, or listed
                         before it in the same wave), or create of an existing
                         one, or a path outside the repo
  thin-context           task context naming sections or paths that do not exist
                         (a path an earlier task creates counts as existing)
  bad-dependency         an unknown, later-wave or cyclic dependency
  no-proof               a task without exit criteria or a full proof
  question-log           questions.md fails questions_lint
  uncontextual-question  a question whose scenario and example cite nothing of
                         this initiative (a PRD or spec id or a repo path)
  missing-migration-plan a kind whose spec writes the migration plan (contract
                         artifacts.migration-plan.kinds) without docs/migration/{id}.md,
                         or one missing a stated steps / undo / check section
  bad-handoff            handoff does not match the workflow
  borrowed-answer        a declared read outside the read scope
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog.rules.papers import adr as adr_lint
from prayog.rules.papers import ground as ground_lint
from prayog import manifest as pm
from prayog.rules.papers import questions as questions_lint

SKILL = "write-spec"
SECTIONS = ("behaviour", "interfaces", "data", "decisions", "acceptance-tests", "waves", "manifest")
MIGRATION_SECTIONS = ("steps", "undo", "check")   # in the team's words; "undo" may say it cannot be undone and why
TASK = pm.TASK_ID
FIXED_READS = ["../{meta}/docs/prd/{own}.md"]  # inside the repo: anything but another item's papers (pm.read_scope)


def inside(rel) -> bool:
    return isinstance(rel, str) and rel.strip() != "" and not rel.startswith("/") and ".." not in Path(rel).parts


def contract_waves(wm: dict, own: str, repo: Path) -> list[str]:
    """when a signed solution names contracts for this repo (the solution-design clone beside it), each
    wave declares what it `provides` and `needs` as `CTR-n@vN`; every contract this repo provides is
    provided by a wave, every one it consumes is needed by one, and nothing else is named."""
    from prayog.rules.gates import contract as contract_gate
    design = contract_gate.design_solution(repo, own)[0]
    if design is None:
        return []
    sol = pm.manifest(pm.signed_text(design, f"docs/solution/{own}.md") or "")[0] or {}
    mine_p, mine_n = set(), set()
    for c in sol.get("contracts") or []:
        if not isinstance(c, dict):
            continue
        ref = f"{c.get('id')}@v{c.get('version')}"
        if str(c.get("provider")).split("/")[-1] == repo.name:
            mine_p.add(ref)
        if repo.name in [str(x).split("/")[-1] for x in c.get("consumers") or []]:
            mine_n.add(ref)
    got_p = {str(x) for w in wm.get("work") or [] if isinstance(w, dict) for x in w.get("provides") or []}
    got_n = {str(x) for w in wm.get("work") or [] if isinstance(w, dict) for x in w.get("needs") or []}
    errs = [f"unprovided-contract: no wave provides {r} (this repo is its provider in the signed solution)"
            for r in sorted(mine_p - got_p, key=pm.id_key)]
    errs += [f"undeclared-need: no wave needs {r} (this repo consumes it in the signed solution)"
             for r in sorted(mine_n - got_n, key=pm.id_key)]
    errs += [f"unknown-contract: a wave names {r}, which the signed solution does not give this repo"
             for r in sorted((got_p - mine_p) | (got_n - mine_n), key=pm.id_key)]
    return errs


def check_work_manifest(wm: dict, own: str, repo: Path, spec_secs: dict, prd_secs: dict,
                        in_reqs: set[str]) -> tuple[list[str], dict[str, dict]]:
    errs: list[str] = []
    if wm.get("apiVersion") != "prayog/v1" or wm.get("kind") != "WorkManifest" or wm.get("initiative") != own:
        errs.append(f"bad-work-manifest: identity must be prayog/v1 WorkManifest for {own}")
    errs += pm.estimate_problems(wm.get("estimate"), "the work-manifest's estimate")
    tasks: dict[str, dict] = {}
    wave_of: dict[str, int] = {}
    for w in wm.get("work") or []:
        wave = w.get("wave") if isinstance(w, dict) else None
        if not isinstance(wave, int):
            errs.append("bad-work-manifest: each work entry has an int wave")
            continue
        for t in w.get("tasks") or []:
            tid = t.get("id") if isinstance(t, dict) else None
            mt = TASK.match(tid or "")
            if not mt or int(mt.group(1)) != wave:
                errs.append(f"bad-work-manifest: task id {tid!r} is not TSK-W{wave}-nn")
                continue
            if tid in tasks:
                errs.append(f"bad-work-manifest: duplicate task id {tid}")
            tasks[tid], wave_of[tid] = t, wave
    if not tasks:
        errs.append("bad-work-manifest: no tasks")
    errs += contract_waves(wm, own, repo)
    # a path an earlier task (an earlier wave, or listed before it in the same wave) creates exists for every
    # later task: it may modify, delete, inspect or name it in its context
    order = sorted(tasks, key=lambda x: (wave_of[x], list(tasks).index(x)))
    planned: dict[str, set[str]] = {}
    made: set[str] = set()
    for tid in order:
        planned[tid] = set(made)
        made |= {f.get("path") for f in tasks[tid].get("files") or [] if isinstance(f, dict) and f.get("action") == "create"}
    for tid, t in tasks.items():
        exists = lambda rel: (repo / rel).exists() or rel in planned[tid]  # noqa: E731
        if pm.blank(t.get("title")) or pm.blank(t.get("kind")):
            errs.append(f"bad-work-manifest: {tid} needs title and kind")
        impl = t.get("implements") or []
        if not impl or not set(impl) <= in_reqs:
            errs.append(f"bad-work-manifest: {tid} implements {impl}; must be in-scope REQs {sorted(in_reqs, key=pm.id_key)}")
        for f in t.get("files") or []:
            path, action = (f or {}).get("path"), (f or {}).get("action")
            if action not in pm.vocab("file_action") or not inside(path):
                errs.append(f"bad-file-action: {tid} file {path!r} action {action!r}")
            elif action == "create" and (repo / path).exists():
                errs.append(f"bad-file-action: {tid} creates {path}, which already exists")
            elif action != "create" and not exists(path):
                errs.append(f"bad-file-action: {tid} action {action} on {path}, which does not exist and no "
                            f"earlier task creates")
        if not t.get("files"):
            errs.append(f"bad-file-action: {tid} names no files")
        ctx = t.get("context") or {}
        for s in ctx.get("spec-sections") or []:
            if s.lower() not in spec_secs:
                errs.append(f"thin-context: {tid} spec-section {s!r} is not a section of spec.md")
        for s in ctx.get("prd-sections") or []:
            if s.lower() not in prd_secs:
                errs.append(f"thin-context: {tid} prd-section {s!r} is not a section of the PRD")
        touched = {f.get("path") for f in t.get("files") or [] if f.get("action") in ("modify", "delete")}
        missing = sorted(touched - set(ctx.get("code-paths") or []))
        if missing:
            errs.append(f"thin-context: {tid} modifies {missing} but its context code-paths omit them")
        for p in (ctx.get("code-paths") or []) + (ctx.get("adrs") or []):
            if not inside(p) or not exists(p):
                creates = {f.get("path") for f in t.get("files") or [] if f.get("action") == "create"}
                if p not in creates:
                    errs.append(f"thin-context: {tid} context path {p!r} does not exist")
        if not ctx.get("spec-sections"):
            errs.append(f"thin-context: {tid} context names no spec-sections")
        for d in t.get("depends_on") or []:
            if d not in tasks:
                errs.append(f"bad-dependency: {tid} depends on unknown {d}")
            elif wave_of[d] > wave_of[tid]:
                errs.append(f"bad-dependency: {tid} (wave {wave_of[tid]}) depends on later {d}")
        ex = t.get("exit") or {}
        proof = ex.get("proof") or {}
        if not [c for c in ex.get("criteria") or [] if not pm.blank(c)] or pm.blank(proof.get("kind")) \
                or pm.blank(proof.get("expected")) or (pm.blank(proof.get("command")) and pm.blank(proof.get("where"))):
            errs.append(f"no-proof: {tid} needs exit criteria and proof {{kind, expected, and command or where}}: "
                        f"what shows it holds and where it runs, in the team's own words")
    # cycles
    state: dict[str, int] = {}

    def visit(n: str) -> bool:
        state[n] = 1
        for d in tasks[n].get("depends_on") or []:
            if d in tasks and (state.get(d) == 1 or (state.get(d) is None and visit(d))):
                return True
        state[n] = 2
        return False
    if any(state.get(n) is None and visit(n) for n in tasks):
        errs.append("bad-dependency: the task graph has a cycle")
    return errs, tasks


def trigger(d: dict, prd_m: dict) -> str:
    """Why a decision's disposition is the tech lead's call, from facts; '' when no fact triggers it."""
    ctr = [r for r in d.get("refs") or [] if pm.id_name(str(r)) == "contract"]
    if ctr:
        return f"touches {', '.join(ctr)} (crosses a service boundary)"
    if d.get("kind") == "data-model":
        return "shapes stored data"
    personal = any(isinstance(f, dict) and f.get("basis") != "not-personal" for f in prd_m.get("data_flows") or [])
    if d.get("kind") == "interface" and (prd_m.get("untrusted_input") or personal):
        return "is an interface and the PRD declares untrusted input or personal data"
    return ""


def migration_plan_problems(repo: Path, own: str, kind: str) -> list[str]:
    """A kind the contract names on artifacts.migration-plan writes its plan beside the spec."""
    art = pm.contract()["artifacts"]["migration-plan"]
    if kind not in (art.get("kinds") or []):
        return []
    rel = art["path"].format(id=own)
    f = repo / rel
    if not f.is_file():
        return [f"missing-migration-plan: a {kind} writes {rel} (## steps, ## undo, ## check)"]
    secs = pm.sections(f.read_text(encoding="utf-8"))
    return [f"missing-migration-plan: {rel} § {s} is not stated" for s in MIGRATION_SECTIONS
            if not (secs.get(s) or "").strip()]


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    repo = path.resolve().parents[3]
    if (repo / "docs" / "prd" / f"{own}.md").exists():
        errs.append(f"prd-not-from-meta: docs/prd/{own}.md exists inside this service repo")
    errs += migration_plan_problems(repo, own, str((pm.frontmatter(text) or {}).get("kind") or ""))

    # gate: grounding --------------------------------------------------------
    gpath = repo / "docs" / "grounding" / own / "report.md"
    if not gpath.is_file():
        return errs + [f"ungrounded-solution: no docs/grounding/{own}/report.md"]
    gerrs = ground_lint.lint(gpath)
    gm = pm.manifest(gpath.read_text(encoding="utf-8"))[0] or {}
    if gerrs or gm.get("verdict") != "in" or (gm.get("handoff") or {}).get("outcome") != "pass":
        return errs + [f"ungrounded-solution: grounding is not in / pass "
                       f"({gerrs[0] if gerrs else gm.get('verdict')})"]
    prd = pm.item_prd(repo, own) or ""
    prd_secs = pm.sections(prd)
    prd_m = pm.manifest(prd)[0] or {}
    from prayog.rules.gates import contract as contract_gate
    design = contract_gate.design_solution(repo, own)[0]
    upstream = [("the PRD", prd_m)] + pm.item_registers(own, "spec", design=design)
    register = (pm.json_doc(path.parent / "manifest.yaml")[0] or {}).get("assumptions")
    errs += pm.register_problems(register, "spec", "the work-manifest")
    grounding_open = [("the grounding report", a) for a in gm.get("assumptions") or []
                      if isinstance(a, dict) and a.get("status") == "open"]
    errs += pm.unregistered("spec", pm.handed_to("spec", upstream) + grounding_open, register)
    in_reqs = {r["id"] for r in gm.get("reqs") or [] if r.get("verdict") == "in"}
    contracts = {c["id"] for c in gm.get("contracts") or [] if c.get("role") in ("provider", "consumer")}
    eng_items = {i["id"] for i in gm.get("items") or [] if i.get("route") == "engineering"}

    # traceability ------------------------------------------------------------
    behaviour = {b.get("id"): b.get("req") for b in m.get("behaviour") or [] if isinstance(b, dict)}
    errs += pm.bad_ids("BEH", behaviour)
    errs += pm.bad_ids("ACT", [a.get("id") for a in m.get("acceptance") or [] if isinstance(a, dict)])
    errs += pm.bad_ids("SDC", [d.get("id") for d in m.get("decisions") or [] if isinstance(d, dict)])
    acceptance = {a.get("id"): a for a in m.get("acceptance") or [] if isinstance(a, dict)}
    for aid, a in acceptance.items():
        if pm.blank(a.get("proof")) or not isinstance(a.get("proof"), str):
            errs.append(f"bad-manifest: acceptance {aid} names its proof: how it is shown to hold, in the team's "
                        f"own words")
    for bid in behaviour:
        if bid not in secs.get("behaviour", ""):
            errs.append(f"untraced-req: behaviour {bid} is not in the behaviour section")
    for aid in acceptance:
        if aid not in secs.get("acceptance-tests", ""):
            errs.append(f"untraced-req: acceptance test {aid} is not in the acceptance-tests section")

    wm, why = pm.json_doc(path.parent / "manifest.yaml")
    tasks: dict[str, dict] = {}
    if wm is None:
        errs.append(f"bad-work-manifest: {why}")
    else:
        werrs, tasks = check_work_manifest(wm, own, repo, secs, prd_secs, in_reqs)
        errs += werrs
    traces = {t.get("req"): t for t in m.get("traces") or [] if isinstance(t, dict)}
    for req in sorted(in_reqs, key=pm.id_key):
        t = traces.get(req)
        if t is None:
            errs.append(f"untraced-req: {req} is in scope but has no trace")
            continue
        for key, defined in (("behaviour", behaviour), ("acceptance", acceptance), ("tasks", tasks)):
            ids = t.get(key) or []
            if not ids:
                errs.append(f"untraced-req: {req} trace has no {key}")
            for i in ids:
                if i not in defined:
                    errs.append(f"untraced-req: {req} trace names undefined {key} {i}")
        for i in t.get("tasks") or []:
            if i in tasks and req not in (tasks[i].get("implements") or []):
                errs.append(f"untraced-req: {req} trace names {i}, which does not implement it")
    errs += [f"untraced-req: trace for {r}, which the grounding does not put in scope"
             for r in sorted(set(traces) - in_reqs, key=pm.id_key)]

    # interfaces ----------------------------------------------------------------
    have = {i.get("ctr") for i in m.get("interfaces") or [] if isinstance(i, dict)}
    for c in sorted(contracts - have, key=pm.id_key):
        errs.append(f"missing-interface: {c} is provided or consumed here and has no interface")
    for c in sorted(have, key=pm.id_key):
        if c not in secs.get("interfaces", ""):
            errs.append(f"missing-interface: {c} is not described in the interfaces section")

    # decisions -------------------------------------------------------------------
    qpath = path.parent / "questions.md"
    qblocks = pm.question_blocks(qpath.read_text(encoding="utf-8")) if qpath.is_file() else []
    if qpath.is_file():
        errs += [f"question-log: {e}" for e in questions_lint.lint(qpath)]
        errs += pm.uncontextual_questions(qblocks, repo)
    answered = {q["id"] for q in qblocks if q["fields"].get("answer")}
    adr_dir = pm.layout(repo).get("adr_dir") or "docs/specification/adr"
    resolved: set[str] = set()
    mine: dict[str, dict] = {}
    for d in m.get("decisions") or []:
        if not isinstance(d, dict):
            errs.append("bad-manifest: each decision is an object")
            continue
        did, kind = d.get("id"), pm.decision_kind(d.get("kind", ""))
        if kind is None:
            errs.append(f"bad-manifest: {did} kind {d.get('kind')!r} is not a decision kind")
            continue
        if kind["lane"] != "spec":
            errs.append(f"misrouted: {did} decides a {kind['lane']} kind ({d['kind']}); it belongs to {kind['owner']}")
            continue
        if did not in secs.get("decisions", ""):
            errs.append(f"bad-decision: {did} is not in the decisions section")
        if pm.blank(d.get("decision")):
            errs.append(f"bad-decision: {did} states no decision; the spec holds it, an ADR only adds rationale")
        resolved |= set(d.get("resolves") or [])
        disp = d.get("disposition")
        if disp not in pm.vocab("adr_disposition"):
            errs.append(f"bad-decision: {did} disposition {disp!r} not in {pm.vocab('adr_disposition')}")
        elif disp == "adr-required":
            adr = d.get("adr")
            if not isinstance(adr, str) or not adr.startswith(adr_dir.rstrip("/") + "/") or not (repo / adr).is_file():
                errs.append(f"bad-decision: {did} is adr-required and names no ADR file under {adr_dir}/")
            else:
                errs += [f"adr: {adr}: {e}" for e in adr_lint.lint(repo / adr)]
                mine[adr] = pm.frontmatter((repo / adr).read_text(encoding="utf-8"))
        elif disp == "deferred-with-default" and any(pm.blank(d.get(k)) for k in ("risk", "default", "trigger")):
            errs.append(f"bad-decision: {did} is deferred-with-default and needs risk, default and trigger")
        elif disp == "spec-only" and pm.blank(d.get("rationale")):
            errs.append(f"bad-decision: {did} is spec-only and needs a rationale")
        if (kind["ask"] == "always" or disp == "adr-required") and d.get("q") not in answered:
            errs.append(f"unasked-owner-decision: {did} ({d['kind']}) is owned by {kind['owner']}; "
                        f"name the answered question in docs/spec/{own}/questions.md")
        elif d.get("q") not in answered:
            why = trigger(d, prd_m)
            if why:
                errs.append(f"unasked-disposition: {did} ({d['kind']}) {why}; put its disposition "
                            f"(adr-required or {disp}) to the tech lead as a question")
    by_concern: dict[str, list[str]] = {}
    for adr, fm in mine.items():
        by_concern.setdefault(fm.get("concern", ""), []).append(adr)
    for concern, adrs in by_concern.items():
        if len(adrs) > 1:
            errs.append(f"overlapping-adr: {', '.join(sorted(adrs))} all record {concern!r}; one ADR per concern")
    adr_root = repo / adr_dir
    for old in sorted(adr_root.glob("adr-*.md")) if adr_root.is_dir() else []:
        rel = str(old.relative_to(repo))
        ofm = pm.frontmatter(old.read_text(encoding="utf-8"))
        if rel in mine or ofm.get("status") != "accepted":
            continue
        for adr in by_concern.get(ofm.get("concern", ""), []):
            if mine[adr].get("supersedes") != old.name:
                errs.append(f"overlapping-adr: {adr} records {ofm.get('concern')!r}, already recorded by accepted "
                            f"{rel}; supersede it (supersedes: {old.name})")
    errs += [f"unresolved-item: grounding item {i} (engineering) is resolved by no decision"
             for i in sorted(eng_items - resolved, key=pm.id_key)]

    if not isinstance(m.get("round"), int) or m["round"] < 1:
        errs.append("bad-manifest: round must be an int >= 1 (bump it when revising after review findings)")
    errs += pm.check_handoff(m, SKILL, "pass")
    scope = FIXED_READS + pm.DESIGN_READS + pm.consumer_reads(repo, own)
    errs += pm.read_scope(m.get("read"), scope, own, SKILL, repo_wide=True, meta=pm.meta_name(repo),
                          design=pm.design_name(repo))
    return list(dict.fromkeys(errs))


def after_pass(path: Path) -> list[str]:
    return pm.next_step(SKILL, "pass", path.parent.name, path=path) + pm.handoff_line(SKILL, "pass", path)
