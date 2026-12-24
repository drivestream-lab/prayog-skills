#!/usr/bin/env python3
"""Validate an outline's manifest (references/prompt-architecture.md: Validate).

Usage: prayog lint outline docs/outline/{id}.md [...]

Every rule is a lookup over the `## manifest` json block, the stamp and the
contract (delivery-contract.lock.json); nothing here judges the prose.

Findings:
  missing-section        a required prose section heading is absent
  bad-manifest           no manifest, invalid json, missing key, or a value
                         outside its contract vocabulary
  bad-stamp-lane         the stamp does not name write-outline and its lane
  bad-handoff            handoff.next is not the workflow target of the outcome
  questions-open         manifest status is questions-open
  unasked-owner-decision a decision the PM owns (contract decision_kinds,
                         ask: always) was not put to the PM:
                           shape        two or more shapes and C3 not asked
                           adjacent     an effect other than stands, C5 not asked
                           exposure     any exposure, C4 not asked
                           data-flow    any data flow, C4 not asked
                           success      any kill / success / guardrail threshold, C6/C7 not asked
                           problem-evidence  the problem's evidence not settled by the
                                        brief (C11), or a why-now with no trigger (C2)
                           domain-state a state whose meaning or mover the brief does
                                        not settle (C8), unless C8 is parked
                           scope        a lifecycle stage marked in or out (C9)
                           budget       the PM sets the appetite: the total weeks the
                                        item is worth (C10)
                           scope-change the PM decides what is in, out and later (C12),
                                        unless the brief names every in, out and later
                                        item (settled_by: brief); and every scope item
                                        the brief does not settle
                         or the item names no answered question
  state-without-entity   lifecycle.entity is null (no durable entity, with a why) but states
                         or lifecycle stages are named
  missing-budget         no budget: the appetite in whole weeks (weeks, at least 1); `by`
                         (a date or event) is optional, information only
  repos-in-pm-lane       a shape or the budget names repos: the PM lane is about the experience;
                         where the work lands is the design lane's
  missing-objective      no objective, or a part of it missing or malformed (references/objective.md):
                         every part for a kind in the intake's context_kinds, else outcome and must_hold
  unserved-job           objective.serves.jobs does not name every job (or names one that is not a job)
  objective-outside-scope  first_release_must is not in scope.in, or may_flex neither in scope.in nor later
  shape-short-of-objective the chosen shape's scope does not cover first_release_must
  bad-target             a question targets something other than a check row (C1–C12) or an objective
                         line (OBJ-nn) the objective defines
  bad-context-gap        a question's context_gap (a fact the intake's context would have answered) is not a
                         context part, names no round, is on a kind that brings no context, or is on a
                         question that rests on the intake's context; or context_gaps ({"<round>": n}) does
                         not count the tagged questions per round. A gap itself is a warning, never refused;
                         an objective that serves no stated programme objective is the gap `objective`
  bad-intake-cite        a question cites `[observed: intake § Context, <line>]` and the intake's ## context
                         holds no such line
  uncarried-reshape      a readiness answer supersedes an outline question (supersedes: outline Q<n>) and no
                         outline question carries it (questions[].carried_from: readiness Q<m>)
  malformed-weeks        the appetite's weeks are not whole weeks (at least 1), or its calendar is not an
                         ISO week range
  missing-scope          no scope: an intent, in-scope items (SCP ids) and at least one
                         out-of-scope item with its why (a non-empty later[] is a phased scope)
  out-of-scope-item      a chosen shape, a state or a lifecycle stage in scope cites no
                         in-scope item (scope: [SCP-nn])
  missing-guardrail      no guardrail threshold (what must not get worse)
  kill-without-behaviour the kill threshold names no wrong behaviour of the chosen shape
  bad-rests-on           a question's rests_on does not name its facts with a status
  unrecorded-assumption  a fact a question rests on is assumed or unchecked (or the
                         problem's evidence is) and is not in `assumptions` or `parked`
  unrecorded-policy      a question answered by policy (an outline question is the PM's:
                         answered by the PM, or by whoever is acting for them, which the
                         decision packet then puts to the PM)
  asked-without-answer   an asked check or trigger item points at a question
                         that does not list that check, or has no answer
  short-question / thin-option / bare-recommendation
                         a question without scenario and example, two options with pros and
                         cons, or a recommendation with a why
  bundle-undecided       two or more jobs and C1 is not asked (the PM decides the bundle)
  bundle-unsplit         two or more jobs but no shape does a strict subset of them
  all-or-nothing         one question covers several items (exposures, data flows,
                         changed adjacent lines) with fewer than three options, so the
                         decider cannot accept part of it
  parked-without-owner   a parked check without who, by when and what if no
  borrowed-answer        a declared read outside the read scope
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm

SKILL = "write-outline"
# one heading set; an alias (the #50 standard's name) is accepted in place of the canonical heading
SECTIONS = ["job", "actors", "outcome", "why-now", "non-goals", "adjacent", "kill-assumption",
            "success-measure", "states", "budget", "scope", "assumptions", "challenge", "questions", "manifest"]
ALIASES = {"job": "problem", "actors": "users", "non-goals": "out-of-scope"}
CHECKS = pm.check_rows("C")
THRESHOLD_CHECK = {"success": "C7", "kill": "C6", "guardrail": "C7"}
BRIEF = "brief"  # settled_by: the brief says it (quoted in the prose), so nobody had to be asked
READ_SCOPE = ["brief", "docs/prd/*.md", "docs/prd/*/*.md",
              ".prayog/service-catalog*.yaml", ".prayog/programme.json",
              "docs/readiness/{own}/questions.md"]   # a reshape carries this item's readiness answers
EMPTY = {"", "-", "—", "tbd", "pending", "none", "n/a"}


def empty(v) -> bool:
    return pm.blank(v) or v.strip().strip('"').lower() in EMPTY


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs: list[str] = []
    have = pm.sections(text)
    for name in SECTIONS:
        if name not in have and ALIASES.get(name) not in have:
            errs.append(f"missing-section: {name}" + (f" (or its alias {ALIASES[name]})" if name in ALIASES else ""))
    errs += pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]

    def need(key: str, typ: type):
        v = m.get(key)
        if not isinstance(v, typ):
            errs.append(f"bad-manifest: `{key}` must be a {typ.__name__}")
            return typ()
        return v

    status = m.get("status")
    if status not in pm.vocab("outline_status"):
        errs.append(f"bad-manifest: status {status!r} not in {pm.vocab('outline_status')}")
    elif status == "questions-open":
        errs.append("questions-open: answer every question, then set status complete")
    errs += pm.check_handoff(m, SKILL, "needs-input" if status == "questions-open" else "pass")

    jobs = need("jobs", list)
    shapes, adjacent = need("shapes", list), need("adjacent", list)
    exposures, data_flows = need("exposures", list), need("data_flows", list)
    thresholds, parked = need("thresholds", list), need("parked", list)
    challenge, questions = need("challenge", dict), need("questions", list)

    objective = m.get("objective")
    obj_lines = pm.objective_lines(objective)
    kind = pm.frontmatter(text).get("kind")
    intake = path.resolve().parent.parent / "intake" / f"{path.stem}.md"
    qs: dict[str, dict] = {}
    for q in questions:
        if not isinstance(q, dict) or not isinstance(q.get("id"), str):
            errs.append("bad-manifest: each question needs an id")
            continue
        qs[q["id"]] = q
        if empty(q.get("answer")):
            errs.append(f"asked-without-answer: {q['id']} has no answer")
        by = q.get("answered_by", "owner")
        if by not in pm.answered_by():
            errs.append(f"bad-manifest: {q['id']} answered_by {by!r} not in {pm.answered_by()}")
        elif by == "policy":
            errs.append(f"unrecorded-policy: {q['id']} is answered by policy, but an outline question is the PM's "
                        f"decision — the PM answers (owner), or whoever is acting for them (acting), and the "
                        f"decision packet puts it to the PM")
        for f in ("question", "scenario", "example"):
            if empty(q.get(f)):
                errs.append(f"short-question: {q['id']} has no {f}")
        opts = q.get("options")
        if not isinstance(opts, list) or len(opts) < 2:
            errs.append(f"thin-option: {q['id']} needs at least two options")
        else:
            for o in opts:
                if not isinstance(o, dict) or any(empty(o.get(k)) for k in ("id", "text", "pros", "cons")):
                    errs.append(f"thin-option: {q['id']} option {o.get('id') if isinstance(o, dict) else o!r} needs id, text, pros, cons")
        rm = re.match(r"^([A-E])\b\s*[—\-:]?\s*(.*)$", (q.get("recommendation") or "").strip())
        if not rm or len(rm.group(2).split()) < 4:
            errs.append(f"bare-recommendation: {q['id']} recommendation needs an option and a why")
        targets = q.get("targets")
        if not isinstance(targets, list) or not targets:
            errs.append(f"bad-target: {q['id']} names no targets (the check rows and objective lines it settles)")
        else:
            errs += [f"bad-target: {q['id']} targets {x!r}, neither a check row ({CHECKS[0]}–{CHECKS[-1]}) nor an "
                     f"objective line the objective defines (OBJ-nn)" for x in targets
                     if x not in CHECKS and x not in obj_lines]
        facts, rerrs = pm.rests_on(q.get("rests_on") or "")
        errs += [f"{e} ({q['id']})" for e in rerrs]
        errs += pm.intake_cite_problems(q["id"], q.get("rests_on") or "", bool(q.get("context_gap")), intake)
        q["_unsure"] = [f["fact"] for f in facts if f["status"] != "observed"]

    def answered(qid, check: str, what: str) -> None:
        if not isinstance(qid, str) or qid not in qs:
            errs.append(f"unasked-owner-decision: {what} has no question (q: {qid!r})")
        elif check not in (qs[qid].get("targets") or []):
            errs.append(f"asked-without-answer: {what} points at {qid}, which does not list {check}")

    verdict: dict[str, str] = {}
    for c in CHECKS:
        row = challenge.get(c)
        v = row.get("verdict") if isinstance(row, dict) else None
        if v not in pm.vocab("challenge_verdict"):
            errs.append(f"bad-manifest: challenge.{c}.verdict {v!r} not in {pm.vocab('challenge_verdict')}")
            continue
        verdict[c] = v
        if v == "asked":
            answered(row.get("q"), c, f"challenge.{c}")

    def must_ask(check: str, kind: str, why: str) -> None:
        if verdict.get(check) and verdict[check] != "asked":
            errs.append(f"unasked-owner-decision: {check} is {verdict[check]} but {why} "
                        f"({kind} is owned by {pm.decision_kind(kind)['owner']})")

    job_names = []
    for j in jobs:
        if not isinstance(j, dict) or empty(j.get("name")) or empty(j.get("actor")):
            errs.append(f"bad-manifest: job {j!r} needs name and actor")
        else:
            job_names.append(j["name"])
    if not job_names:
        errs.append("bad-manifest: `jobs` names at least one job and its actor")
    for s in shapes:
        if not isinstance(s, dict) or s.get("verdict") not in pm.vocab("shape_verdict"):
            errs.append(f"bad-manifest: shape {s!r} needs verdict in {pm.vocab('shape_verdict')}")
        elif not isinstance(s.get("jobs"), list) or any(j not in job_names for j in s["jobs"]):
            errs.append(f"bad-manifest: shape {s.get('name')!r} jobs must be names from `jobs`")
    if len(job_names) >= 2:
        if verdict.get("C1") != "asked":
            errs.append(f"bundle-undecided: {len(job_names)} jobs ({', '.join(job_names)}) and C1 is "
                        f"{verdict.get('C1')}; the PM decides split or keep together")
        whole = set(job_names)
        if not any(isinstance(s, dict) and isinstance(s.get("jobs"), list)
                   and 0 < len(set(s["jobs"])) < len(whole) for s in shapes):
            errs.append("bundle-unsplit: no shape does a strict subset of the jobs; name the split")
    if len(shapes) >= 2:
        must_ask("C3", "shape", f"{len(shapes)} shapes were considered")
        for s in shapes:
            if isinstance(s, dict) and s.get("verdict") == "chosen":
                answered(s.get("q"), "C3", f"chosen shape {s.get('name')!r}")
    for a in adjacent:
        eff = a.get("effect") if isinstance(a, dict) else None
        if eff not in pm.vocab("adjacent_effect"):
            errs.append(f"bad-manifest: adjacent effect {eff!r} not in {pm.vocab('adjacent_effect')}")
        elif eff != "stands":
            must_ask("C5", "adjacent-change", f"adjacent {a.get('prd')} is {eff}")
            answered(a.get("q"), "C5", f"adjacent {a.get('prd')} ({eff})")
    for e in exposures:
        if not isinstance(e, dict):
            errs.append(f"bad-manifest: exposure {e!r} must be an object")
            continue
        must_ask("C4", "exposure", f"exposure {e.get('what')!r}")
        answered(e.get("q"), "C4", f"exposure {e.get('what')!r}")
    for f in data_flows:
        if not isinstance(f, dict) or empty(f.get("to")) or empty(f.get("data")):
            errs.append(f"bad-manifest: data flow {f!r} needs data and to (where it goes, in the team's words)")
            continue
        must_ask("C4", "data-flow", f"data flow {f.get('data')!r} to {f.get('to')}")
        answered(f.get("q"), "C4", f"data flow {f.get('data')!r}")
    for t in thresholds:
        c = THRESHOLD_CHECK.get(t.get("for")) if isinstance(t, dict) else None
        if c is None or t.get("for") not in pm.vocab("threshold_for"):
            errs.append(f"bad-manifest: threshold {t!r} needs for in {pm.vocab('threshold_for')}")
            continue
        must_ask(c, "success", f"a {t['for']} threshold ({t.get('value')!r})")
        answered(t.get("q"), c, f"{t['for']} threshold")
        if t["for"] == "kill" and empty(t.get("behaviour")):
            errs.append("kill-without-behaviour: the kill threshold names no wrong behaviour of the chosen shape "
                        "(`behaviour`: what the shape does wrong if it fails, besides nobody using it)")
    if not any(isinstance(t, dict) and t.get("for") == "guardrail" for t in thresholds):
        errs.append("missing-guardrail: no guardrail threshold — what must not get worse while success is chased "
                    "(thresholds[].for: guardrail, asked with C7)")

    def settled(item: dict, check: str, kind: str, what: str) -> None:
        """An item the brief settles is quoted; anything else was asked (its question lists the check), or the
        check is parked."""
        by = item.get("settled_by")
        if by == BRIEF:
            return
        if by == "parked":
            if verdict.get(check) != "parked":
                errs.append(f"bad-manifest: {what} is parked but {check} is {verdict.get(check)}")
            return
        must_ask(check, kind, f"{what} is not settled by the brief")
        answered(by, check, what)

    problem = need("problem", dict)
    if problem:
        for k in ("frequency", "cost", "source", "workaround"):
            if empty(problem.get(k)):
                errs.append(f"bad-manifest: problem.{k} is empty (C11: how often, what it costs, the source, "
                            f"what people do today)")
        if problem.get("evidence") not in pm.vocab("assumption_evidence"):
            errs.append(f"bad-manifest: problem.evidence not in {pm.vocab('assumption_evidence')}")
        settled(problem, "C11", "problem-evidence", "the problem's evidence")
    why_now = need("why_now", dict)
    if why_now and empty(why_now.get("trigger")):
        if why_now.get("settled_by") == BRIEF:
            errs.append("unasked-owner-decision: C2 why-now has no trigger; going on without one is the PM's "
                        "choice (problem-evidence), never settled from the brief")
        else:
            settled(why_now, "C2", "problem-evidence", "a why-now with no trigger")
    for s in need("states", list):
        if not isinstance(s, dict) or any(empty(s.get(k)) for k in ("name", "meaning", "mover")):
            errs.append(f"bad-manifest: state {s!r} needs name, meaning and mover (C8)")
            continue
        settled(s, "C8", "domain-state", f"state {s['name']!r}")
    life = need("lifecycle", dict)
    if life and pm.no_entity(m):
        # no durable entity: no stages to decide, and no state to give a meaning or a mover (C8 / C9 settled)
        if life.get("stages") or m.get("states"):
            errs.append("state-without-entity: lifecycle.entity is null (the shape keeps nothing durable) but the "
                        "outline names states or lifecycle stages; name the entity, or drop them")
    elif life:
        if empty(life.get("entity")):
            errs.append("bad-manifest: lifecycle.entity names the primary entity (C9)")
        stages = life.get("stages") if isinstance(life.get("stages"), dict) else {}
        for st in pm.vocab("lifecycle_stage"):
            row = stages.get(st)
            scope = row.get("scope") if isinstance(row, dict) else None
            if scope not in pm.vocab("stage_scope"):
                errs.append(f"bad-manifest: lifecycle.stages.{st}.scope {scope!r} not in {pm.vocab('stage_scope')}")
            elif scope == "n/a":
                if empty(row.get("why")):
                    errs.append(f"bad-manifest: lifecycle stage {st} is n/a without a why")
            else:
                must_ask("C9", "scope", f"lifecycle stage {st} is {scope}")
                answered(row.get("q"), "C9", f"lifecycle stage {st}")
    budget = m.get("budget")
    errs += [pm.repos_in_pm_lane(f"shape {s.get('name')!r}") for s in shapes if isinstance(s, dict) and "repos" in s]
    if isinstance(budget, dict) and "repos" in budget:
        errs.append(pm.repos_in_pm_lane("the budget"))
    elif not isinstance(budget, dict) or "weeks" not in budget or set(budget) - {"weeks", "calendar", "by", "q"}:
        errs.append("missing-budget: budget is the appetite — weeks (the total whole weeks the item is worth), "
                    "the PM's answer (C10); calendar (the ISO week range the PM gives it) and by (a date or event) "
                    "are optional, information only")
    elif p := pm.weeks_problem(budget["weeks"], "budget.weeks") or pm.estimate_problems(
            {"calendar": budget.get("calendar")}, "budget"):
        errs += [p] if isinstance(p, str) else p
    else:
        must_ask("C10", "budget", "the budget is the PM's")
        answered(budget.get("q"), "C10", "budget")

    scope = m.get("scope") if isinstance(m.get("scope"), dict) else {}
    scope_in = [i for i in scope.get("in") or [] if isinstance(i, dict)]
    in_ids = {i.get("id") for i in scope_in if pm.ID.fullmatch(str(i.get("id") or "")) and str(i["id"]).startswith("SCP-")}
    outs, later = scope.get("out") or [], scope.get("later") or []
    if empty(scope.get("intent")) or not in_ids or len(in_ids) != len(scope_in) \
            or any(empty(i.get("what")) for i in scope_in) or not outs:
        errs.append("missing-scope: scope names the intent, in-scope items ({id: SCP-nn, what}) and at least one "
                    "out-of-scope item with its why (C12)")
    for it in [*outs, *later]:
        if not isinstance(it, dict) or empty(it.get("what")) or empty(it.get("why")):
            errs.append(f"missing-scope: out-of-scope and later items name what and why ({it!r})")
    for i in [*scope_in, *[x for x in [*outs, *later] if isinstance(x, dict)]]:
        settled(i, "C12", "scope-change", f"scope item {i.get('id') or i.get('what')!r}")
    brief_scope = scope.get("settled_by") == BRIEF and all(
        isinstance(i, dict) and i.get("settled_by") == BRIEF for i in [*scope_in, *outs, *later])
    if scope.get("settled_by") == BRIEF and not brief_scope:
        errs.append("unasked-owner-decision: the scope is settled by the brief only when the brief names "
                    "every in, out and later item (settled_by: brief); otherwise the PM decides it (C12)")
    elif scope and not brief_scope:
        must_ask("C12", "scope-change", "what the item takes on is the PM's")
        answered(scope.get("q"), "C12", "scope")

    def cites_scope(item, what: str) -> None:
        cited = item.get("scope") if isinstance(item, dict) else None
        if not isinstance(cited, list) or not cited or any(c not in in_ids for c in cited):
            errs.append(f"out-of-scope-item: {what} cites no in-scope item (scope: [SCP-nn]); cut it, or put it "
                        f"in scope with the PM")
    for sh in shapes:
        if isinstance(sh, dict) and sh.get("verdict") == "chosen":
            cites_scope(sh, f"chosen shape {sh.get('name')!r}")
    errs += pm.context_gap_problems("the outline", kind, [(q["id"], q["context_gap"], q.get("round"))
                                                         for q in qs.values() if q.get("context_gap")],
                                    m.get("context_gaps"))
    serves = objective.get("serves") if isinstance(objective, dict) else None
    if pm.full_objective(kind) and isinstance(serves, dict) and serves.get("programme") == pm.NOT_STATED:
        pm._WARNINGS.append(f"context-gap: objective — the objective serves no stated programme objective "
                            f"(serves.programme {pm.NOT_STATED!r}): a fact to supply next time")
    errs += pm.objective_problems(objective, pm.full_objective(kind), in_ids,
                                  in_ids | {str(i.get("what")) for i in later if isinstance(i, dict)}, job_names)
    frm = objective.get("first_release_must") if isinstance(objective, dict) else None
    for sh in shapes:
        if isinstance(sh, dict) and sh.get("verdict") == "chosen" and isinstance(frm, list):
            short = [x for x in frm if x not in (sh.get("scope") if isinstance(sh.get("scope"), list) else [])]
            if short:
                errs.append(f"shape-short-of-objective: the chosen shape {sh.get('name')!r} does not cover "
                            f"first_release_must {short}: the first release cannot ship without them")
    for st in m.get("states") or []:
        if isinstance(st, dict):
            cites_scope(st, f"state {st.get('name')!r}")
    for stg, row in (((life or {}).get("stages") or {}) if isinstance(life, dict) else {}).items():
        if isinstance(row, dict) and row.get("scope") == "in":
            cites_scope({"scope": row.get("scp")}, f"lifecycle stage {stg}")

    assumptions = need("assumptions", list)
    for a in assumptions:
        if not isinstance(a, dict) or empty(a.get("fact")) or a.get("evidence") not in ("assumed", "none"):
            errs.append(f"bad-manifest: assumption {a!r} needs fact and evidence (assumed or none)")
        elif "id" in a:
            errs.append(f"bad-manifest: assumption {a['fact']!r} has an id ({a['id']!r}); an outline assumption has "
                        f"none — the PRD gives each the ASM id that carries it (from_outline)")
    carried = {str(a.get("fact")) for a in assumptions if isinstance(a, dict)}
    carried |= {str(p.get("fact")) for p in parked if isinstance(p, dict)}
    carried_of = {a.get("of") for a in assumptions if isinstance(a, dict)}
    for q in qs.values():
        for fact in q.get("_unsure") or []:
            if fact not in carried:
                errs.append(f"unrecorded-assumption: {q['id']} rests on {fact!r}, which is not observed; carry it "
                            f"into `assumptions` (or `parked`) so the PRD keeps it")
    if problem and problem.get("evidence") in ("assumed", "none") and "problem" not in carried_of:
        errs.append("unrecorded-assumption: the problem's evidence is not observed; carry it into `assumptions` "
                    "(of: problem)")

    items_by_q: dict[str, int] = {}
    stage_items = [r for r in ((life or {}).get("stages") or {}).values()
                   if isinstance(r, dict) and r.get("scope") in ("in", "out")] if isinstance(life, dict) else []
    for lst in (exposures, data_flows, [a for a in adjacent if isinstance(a, dict) and a.get("effect") != "stands"],
                stage_items):
        for it in lst:
            if isinstance(it, dict) and isinstance(it.get("q"), str):
                items_by_q[it["q"]] = items_by_q.get(it["q"], 0) + 1
    for qid, count in items_by_q.items():
        opts = (qs.get(qid) or {}).get("options")
        if count >= 2 and isinstance(opts, list) and len(opts) < 3:
            errs.append(f"all-or-nothing: {qid} decides {count} items with {len(opts)} options; "
                        f"offer partial acceptance or ask per item")

    for c, v in verdict.items():
        if v == "parked":
            entry = next((p for p in parked if isinstance(p, dict) and p.get("check") == c), None)
            if not entry or any(empty(entry.get(k)) for k in ("who", "by", "if_no")):
                errs.append(f"parked-without-owner: {c} needs a parked entry with who, by, if_no")

    errs += pm.read_scope(need("read", list), READ_SCOPE, path.stem, SKILL)
    errs += uncarried_reshape(path, m)
    return list(dict.fromkeys(errs))


def uncarried_reshape(path: Path, m: dict) -> list[str]:
    """A reshape is carried (SKILL.md § Reshaping): every answered readiness question that supersedes an outline
    question is an outline question with `carried_from: readiness Q<m>`."""
    log = path.resolve().parent.parent / "readiness" / path.stem / "questions.md"
    if not log.is_file():
        return []
    carried = {str(q.get("carried_from") or "").strip() for q in m.get("questions") or [] if isinstance(q, dict)}
    return [f"uncarried-reshape: readiness {q['id']} supersedes {q['fields']['supersedes'].strip()} and no outline "
            f"question carries it — add it with carried_from: \"readiness {q['id']}\" (SKILL.md § Reshaping)"
            for q in pm.question_blocks(log.read_text(encoding="utf-8"))
            if re.fullmatch(r"outline Q\d+", str(q["fields"].get("supersedes") or "").strip())
            and not pm.blank(q["fields"].get("answer")) and f"readiness {q['id']}" not in carried]


def after_pass(path: Path) -> list[str]:
    return pm.ending(path, SKILL, path.stem)
