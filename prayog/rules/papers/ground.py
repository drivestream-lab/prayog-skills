#!/usr/bin/env python3
"""Validate a grounding report (references/prompt-architecture.md: Validate).

Usage: prayog lint ground docs/grounding/{id}/report.md

The report lives in a service repo (three levels below its root). What it
grounds on is derived from the item's kind path (the stamp's `kind`,
pm.grounding_source): with the prd gate on the path, the approved PRD, the
snapshot /ground-prd wrote beside it (from a meta clone or the merged PRD
pull request); without it, the triaged intake issue, snapshot beside it as
docs/grounding/{id}/intake.md (the issue body with the board marker, the
triage record, and the REQs minted from the issue, each quoting it). The
repo's layout comes from its profile through the lock. The script checks the declaration against the facts it can
compute: coverage of the PRD ids, that cited paths and symbols exist, routing,
the questions log, and the verdict and outcome.

Findings:
  bad-manifest       missing / invalid manifest, key, type or contract vocabulary
  missing-section    a required report section is missing
  bad-stamp-lane     the stamp does not name ground-prd and its lane
  prd-not-from-meta  a docs/prd/{id}.md exists inside this service repo
  ungrounded-prd     no PRD snapshot (docs/grounding/{id}/prd.md), or no
                     prd_source {repo, via, sha[, pr]} naming where it came from
  stale-prd          the snapshot differs from the PRD on a meta clone beside (and is not called out;
                     a called-out stale PRD is work in progress — the spec gate refuses it)
                     this repo
  ungrounded-intake  (no prd gate on the kind path) no intake snapshot
                     docs/grounding/{id}/intake.md, no intake_source {repo,
                     issue}, a snapshot of another issue, or one that mints no REQ
  unmarked-intake    the snapshot's issue body lacks the board marker
                     (board.marker, `<!-- prayog-board: {id} -->`; triage writes it)
  untriaged-intake   the snapshot's triage record is not a triage-item stamp
                     of this kind
  unquoted-req       an intake REQ whose quote is not in the issue body
  uncovered-id       a PRD CAP, REQ or CTR missing from the manifest
  missing-path       an evidence or searched path that does not exist
  phantom-symbol     an evidence symbol that does not occur in its file
  unsearched         an in id with neither evidence nor searched paths
  thin-as-built      an in REQ the as-built section does not mention
  bad-programme      programme_repos missing, or not naming this repo (it is read
                     from the programme's service catalog on meta)
  harness-gap        no harness {command, runs_acceptance}, or a harness that
                     cannot run tests/acceptance/ without an engineering item
                     carrying the gap to /write-spec
  out-without-why    an out id with no why
  uncontextual-question
                     a question whose scenario and example cite nothing of this
                     initiative (a PRD id or a repo path)
  misrouted          a question no product/domain item owns, or an engineering /
                     auto-fix item that names a question
  unasked-product    a product / domain item without its question
  question-log       questions.md fails questions_lint
  carried-unsettled  an assumption the PRD carried to grounding that the report and its questions never name
  wrong-verdict      verdict or outcome differs from what the facts require
  bad-handoff        handoff does not match the outcome and the workflow
  borrowed-answer    a declared read outside the read scope
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import questions as questions_lint

SKILL = "ground-prd"
SECTIONS = ("in-or-out", "as-built", "gaps", "impact", "harness", "risks", "questions", "manifest")
# beside this repo, by name; inside it, anything but another item's papers and the harness (pm.read_scope)
FIXED_READS = ["../*-meta/docs/prd/{own}.md", "../*-meta/config/service-catalog*.yaml"]


def exists(repo: Path, rel) -> bool:
    return isinstance(rel, str) and bool(rel.strip()) and (repo / rel).exists()


def check_evidence(repo: Path, label: str, entry: dict, errs: list[str]) -> bool:
    """True when the entry carries usable evidence or searched paths."""
    ev = entry.get("evidence") or []
    for e in ev if isinstance(ev, list) else []:
        path, sym = (e or {}).get("path"), (e or {}).get("symbol")
        if not exists(repo, path) or not (repo / path).is_file():
            errs.append(f"missing-path: {label} evidence {path!r} is not a file in this repo")
        elif pm.blank(sym) or sym not in (repo / path).read_text(encoding="utf-8", errors="replace"):
            errs.append(f"phantom-symbol: {label} symbol {sym!r} does not occur in {path}")
    searched = entry.get("searched") or []
    for s in searched if isinstance(searched, list) else []:
        if not exists(repo, s):
            errs.append(f"missing-path: {label} searched {s!r} does not exist in this repo")
    return bool(ev) or bool(searched)


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    secs = pm.sections(text)
    fm = pm.frontmatter(text)
    errs: list[str] = [f"missing-section: {s}" for s in SECTIONS if s not in secs]
    errs += pm.check_stamp(fm, SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    own = path.parent.name
    repo = path.resolve().parents[3]
    if (repo / "docs" / "prd" / f"{own}.md").exists():
        errs.append(f"prd-not-from-meta: docs/prd/{own}.md exists inside this service repo")
    kind = fm.get("kind", "")
    src_of = pm.grounding_source(kind)
    on_prd = src_of is None or src_of in pm.gates()  # None: an unknown or spec-less kind (a stamp finding)
    if on_prd:
        prd = pm.approved_prd(repo, own)
        if prd is None:
            return errs + [f"ungrounded-prd: no PRD snapshot docs/grounding/{own}/prd.md"]
        src = m.get("prd_source") if isinstance(m.get("prd_source"), dict) else {}
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", str(src.get("repo", ""))) or src.get("via") not in pm.vocab("prd_via") \
                or not re.fullmatch(r"[0-9a-f]{40}", str(src.get("sha", ""))) \
                or (src.get("via") == "pr" and not isinstance(src.get("pr"), int)):
            errs.append("ungrounded-prd: prd_source needs repo (owner/name), via (clone | pr), the 40-hex commit sha, "
                        "and pr (number) when via is pr")
        clone = pm.meta_clone_prd(repo, own)
        called = any(isinstance(c, dict) and c.get("source") == "prd" and c.get("what")
                     for c in m.get("callouts") or [])
        if clone is not None and clone.read_text(encoding="utf-8") != prd.read_text(encoding="utf-8") and not called:
            errs.append(f"stale-prd: the snapshot differs from {clone.parent.parent.parent.name}'s PRD — ground "
                        f"again, or call it out (callouts: source prd) and carry on; the spec gate refuses a stale PRD")
        prd_m, why = pm.manifest(prd.read_text(encoding="utf-8"))
        if prd_m is None:
            return errs + [f"ungrounded-prd: the live PRD has no manifest ({why})"]
        qfile = path.parent / "questions.md"
        said = text + (qfile.read_text(encoding="utf-8") if qfile.is_file() else "")
        errs += [f"carried-unsettled: {aid} was carried to grounding by the PM lane; settle it here — check it "
                 f"against the code and record the close, or ask it (kind: assumption) in questions.md"
                 for aid in pm.carried_unsettled(prd_m, "grounding", said)]
    else:
        prd_m, bad = intake_snapshot(repo, own, kind, m)
        if prd_m is None:
            return errs + bad
        errs += bad
    ids = pm.prd_ids(prd_m)

    # coverage and evidence --------------------------------------------------
    any_in = False
    as_built = secs.get("as-built", "")
    for key, kind, field, vocab in (("caps", "caps", "verdict", "cap_verdict"),
                                    ("reqs", "reqs", "verdict", "cap_verdict"),
                                    ("contracts", "contracts", "role", "contract_role")):
        entries = [e for e in m.get(key) or [] if isinstance(e, dict)]
        seen = {e.get("id") for e in entries}
        errs += [f"uncovered-id: {i} is not in manifest {key}" for i in sorted(ids.get(kind, set()) - seen)]
        for e in entries:
            label, value = e.get("id"), e.get(field)
            if value not in pm.vocab(vocab):
                errs.append(f"bad-manifest: {key} {label} {field} {value!r} not in {pm.vocab(vocab)}")
                continue
            is_in = value not in ("out", "none")
            any_in |= is_in
            if not is_in:
                if key != "contracts" and pm.blank(e.get("why")):
                    errs.append(f"out-without-why: {label} is out with no why")
                continue
            if key == "caps":
                continue
            if not check_evidence(repo, label, e, errs):
                errs.append(f"unsearched: {label} is in with neither evidence nor searched paths")
            if key == "reqs" and label not in as_built:
                errs.append(f"thin-as-built: the as-built section does not mention {label}")

    # routing and questions ----------------------------------------------------
    qpath = path.parent / "questions.md"
    blocks = pm.question_blocks(qpath.read_text(encoding="utf-8")) if qpath.is_file() else []
    if qpath.is_file():
        errs += [f"question-log: {e}" for e in questions_lint.lint(qpath)]
        errs += pm.uncontextual_questions(blocks, repo)
    qids = {q["id"]: q for q in blocks}
    asked_by = set()
    escapes = []
    carried = {(d.get("q"), d.get("repo")) for d in prd_m.get("decisions") or []
               if isinstance(d, dict) and d.get("source_stage") == "grounding"}
    errs += pm.bad_ids("GRI", [it.get("id") for it in m.get("items") or [] if isinstance(it, dict)])
    for it in m.get("items") or []:
        if not isinstance(it, dict):
            errs.append("bad-manifest: each item is an object")
            continue
        route, label = it.get("route"), it.get("id")
        if route not in pm.vocab("route"):
            errs.append(f"bad-manifest: item {label} route {route!r} not in {pm.vocab('route')}")
            continue
        if pm.blank(it.get("text")) or not it.get("refs"):
            errs.append(f"bad-manifest: item {label} needs text and refs (the PRD ids it concerns)")
        if route in ("product", "domain"):
            q = qids.get(it.get("q"))
            if q is None:
                errs.append(f"unasked-product: {route} item {label} names no question in questions.md")
                continue
            asked_by.add(q["id"])
            if not on_prd:  # no live PRD to carry the answer: the answered question is the record
                continue
            if not isinstance(it.get("changes_prd"), bool):
                errs.append(f"bad-manifest: {route} item {label} needs changes_prd true/false")
            elif it["changes_prd"] and q["fields"].get("answer") and (q["id"], fm.get("repo")) not in carried:
                escapes.append(label)
        else:
            if it.get("q"):
                errs.append(f"misrouted: {route} item {label} names question {it['q']}; it stays in the lane")
            need = "for_spec" if route == "engineering" else "fix"
            if pm.blank(it.get(need)):
                errs.append(f"bad-manifest: {route} item {label} needs {need}")
    errs += [f"misrouted: question {q} has no product or domain item; engineering questions are not "
             f"put to the PM" for q in sorted(set(qids) - asked_by)]

    prog = m.get("programme_repos")
    me = fm.get("repo", "").split("/")[-1]
    if not isinstance(prog, list) or me not in {str(x).split("/")[-1] for x in prog}:
        errs.append(f"bad-programme: programme_repos must list the programme's repos from meta's service catalog, "
                    f"including this one ({me})")

    # harness: can this repo run the acceptance tests the build will write? -----
    h = m.get("harness") if isinstance(m.get("harness"), dict) else None
    eng = {i.get("id") for i in m.get("items") or [] if isinstance(i, dict) and i.get("route") == "engineering"}
    if any_in and (h is None or pm.blank(h.get("command")) or not isinstance(h.get("runs_acceptance"), bool)):
        errs.append("harness-gap: harness needs the repo's test command and runs_acceptance true/false "
                    "(does it collect tests/acceptance/?)")
    elif any_in and h["runs_acceptance"] is False and h.get("item") not in eng:
        errs.append(f"harness-gap: {h['command']!r} cannot run tests/acceptance/; name the engineering item "
                    f"(harness.item) that carries the fix to /write-spec")

    # verdict and outcome ------------------------------------------------------
    blocking_open = [q["id"] for q in blocks
                     if q["fields"].get("blocks", "").lower() == "true" and not q["fields"].get("answer")]
    verdict = "out" if not any_in else "needs-input" if blocking_open else "in"
    key = "prd-findings" if verdict == "in" and escapes else verdict
    outcome = pm.handoff_outcome("ground_outcome", key)
    if m.get("verdict") != verdict:
        errs.append(f"wrong-verdict: declared {m.get('verdict')!r}; the facts give {verdict!r} "
                    f"(any in: {any_in}, blocking open: {blocking_open or 'none'})")
    if escapes and (m.get("handoff") or {}).get("outcome") != outcome:
        errs.append(f"wrong-verdict: items {escapes} change the PRD and the live PRD carries no grounding "
                    f"decision for them; outcome is {outcome} (the PM runs /write-prd revise-live)")
    errs += pm.check_handoff(m, SKILL, outcome)

    errs += pm.read_scope(m.get("read"), FIXED_READS + pm.DESIGN_READS, own, SKILL, repo_wide=True)
    return list(dict.fromkeys(errs))


INTAKE_SECTIONS = ("triage", "issue", "manifest")


def _norm(s: str) -> str:
    return " ".join(str(s).split()).lower()


def intake_snapshot(repo: Path, own: str, kind: str, m: dict) -> tuple[dict | None, list[str]]:
    """(the intake snapshot's manifest, findings) for a kind with no prd gate on its path: the snapshot is of
    the intake issue intake_source names, its issue body carries the board marker, its triage record is a
    triage-item stamp of this kind, and every REQ it mints quotes the issue body."""
    snap = repo / str(pm.contract()["artifacts"]["grounding-intake"]["path"]).replace("{id}", own)
    why = f"{kind} has no prd gate on its path, so the spec grounds on the triaged intake issue"
    if not snap.is_file():
        return None, [f"ungrounded-intake: no intake snapshot {snap.relative_to(repo)} ({why}) — /ground-prd "
                      f"snapshots the issue body and its triage record"]
    errs: list[str] = []
    if "prd_source" in m:
        errs.append(f"bad-manifest: prd_source names a PRD; {why} (intake_source)")
    src = m.get("intake_source") if isinstance(m.get("intake_source"), dict) else {}
    local = str(pm.contract()["artifacts"]["intake-local"]["path"]).replace("{id}", own)
    if "local" in src:                      # a local programme (no forge remote): the intake is a file here
        if src.get("local") != local or not (repo / local).is_file():
            errs.append(f"ungrounded-intake: intake_source local names {src.get('local')!r}; a local programme's "
                        f"intake is {local} in this repo (/triage-item writes it)")
    elif not re.fullmatch(r"[\w.-]+/[\w.-]+", str(src.get("repo", ""))) or not isinstance(src.get("issue"), int):
        errs.append("ungrounded-intake: intake_source needs repo (owner/name of the repo that holds the intake "
                    "issue) and issue (its number), or local (the local intake file, when the repo has no remote)")
    text = snap.read_text(encoding="utf-8")
    secs = pm.sections(text)
    errs += [f"missing-section: intake snapshot ## {s}" for s in INTAKE_SECTIONS if s not in secs]
    sm, bad = pm.manifest(text)
    if sm is None:
        return None, errs + [f"ungrounded-intake: the intake snapshot has no manifest ({bad})"]
    got = sm.get("intake") if isinstance(sm.get("intake"), dict) else {}
    if src and any(got.get(k) != src.get(k) for k in (("local",) if "local" in src else ("repo", "issue"))):
        errs.append(f"ungrounded-intake: the snapshot is of {got.get('repo')}#{got.get('issue')}, not intake_source "
                    f"{src.get('repo')}#{src.get('issue')}; snapshot the item's intake issue again")
    issue = secs.get("issue", "")
    marker = pm.contract()["board"]["marker"].format(key=own)
    if marker not in issue:
        errs.append(f"unmarked-intake: the snapshot's issue body has no board marker {marker}; /triage-item {own} "
                    f"writes it, then snapshot the issue again")
    stamp = dict(re.findall(r"^[\s|]*([a-z][a-z-]*)\s*[:|]\s*([^|\n]*?)\s*\|?\s*$", secs.get("triage", ""), re.M))
    if stamp.get("skill") != "triage-item" or stamp.get("kind") != kind:
        errs.append(f"untriaged-intake: the snapshot's triage record is not a triage-item stamp of kind {kind} "
                    f"(skill {stamp.get('skill')!r}, kind {stamp.get('kind')!r}); copy the triage stamp comment, "
                    f"or run /triage-item {own}")
    reqs = [r for r in (sm.get("ids") or {}).get("reqs") or [] if isinstance(r, dict)]
    if not reqs:
        errs.append("ungrounded-intake: the snapshot mints no REQ (ids.reqs: {id, text, quote}); each requirement "
                    "the issue states becomes one, quoting the issue")
    errs += pm.bad_ids("REQ", [r.get("id") for r in reqs])
    for r in reqs:
        if pm.blank(r.get("text")) or pm.blank(r.get("quote")) or _norm(r["quote"]) not in _norm(issue):
            errs.append(f"unquoted-req: {r.get('id')} needs text and a quote of the issue body it comes from "
                        f"(verbatim); a requirement the issue does not state is a question to its owner")
    return sm, errs


def after_pass(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    m, own = pm.manifest(text)[0] or {}, path.parent.name
    repo, root = pm.frontmatter(text).get("repo", ""), path.resolve().parents[3]
    prd = pm.manifest(pm.grounding_snapshot(root, own).read_text(encoding="utf-8"))[0] or {}
    outcome = (m.get("handoff") or {}).get("outcome", "")
    return pm.next_step(SKILL, outcome, own,
                        others=pm.other_repos(prd, repo, m.get("programme_repos"), root=root, iid=own) if outcome == "pass" else None,
                        questions=f"docs/grounding/{own}/questions.md") + pm.handoff_line(SKILL, outcome, path)


def record(path: Path, item: str, repo: Path, checks: list[dict]) -> dict:
    """The spec-lane walk record (prayog check spec --record): the grounding verdict, PRD ids in scope, open items by
    route, questions, decisions by disposition and ADRs, waves and tasks, test cases, the review's
    action and failed rows, the review loop, counterparts, and where the lane stands (state, unblock)."""
    sdir = repo / "docs" / "spec" / item
    spec, review, cov = sdir / "spec.md", sdir / "review.md", sdir / "test-cases.md"

    def man(p: Path) -> dict:
        return (pm.manifest(p.read_text(encoding="utf-8"))[0] or {}) if p.is_file() else {}
    gm, sm, cm, rm = (man(p) for p in (path, spec, cov, review))
    wm = pm.json_doc(sdir / "manifest.yaml")[0] or {}
    qs = [b for q in (path.parent / "questions.md", sdir / "questions.md") if q.is_file()
          for b in pm.question_blocks(q.read_text(encoding="utf-8"))]
    routes: dict[str, int] = {}
    for it in gm.get("items") or []:
        routes[it.get("route")] = routes.get(it.get("route"), 0) + 1
    disp: dict[str, int] = {}
    for d in sm.get("decisions") or []:
        disp[d.get("disposition")] = disp.get(d.get("disposition"), 0) + 1
    rows = rm.get("rows") or {}
    state, unblock = spec_state(repo, item, checks, gm, sm, rm)
    return {
        "grounding_verdict": gm.get("verdict"),
        "reqs_in": sum(1 for r in gm.get("reqs") or [] if r.get("verdict") == "in"),
        "reqs_total": len(gm.get("reqs") or []),
        "items_by_route": routes,
        "questions": len(qs),
        "decisions_by_disposition": disp,
        "adrs": [d.get("adr") for d in sm.get("decisions") or [] if d.get("adr")],
        "waves": len(wm.get("work") or []),
        "tasks": sum(len(w.get("tasks") or []) for w in wm.get("work") or []),
        "test_cases": len(cm.get("cases") or []),
        "negative_cases": sum(1 for c in cm.get("cases") or [] if c.get("path") == "negative"),
        "review": (rm.get("recommend") or {}).get("action"),
        "state": state,
        "unblock": unblock,
        "review_round": rm.get("round"),
        "round_cap": pm.loop_cap("review-spec"),
        "escalation": (rm.get("escalation") or {}).get("choice"),
        "accepted_risks": len(((rm.get("escalation") or {}).get("accepted")) or []),
        "counterparts": counterparts(repo, item, gm),
        "failed_rows": sorted(k for k, v in rows.items() if isinstance(v, dict) and v.get("verdict") == "FAIL"),
    }


def spec_state(repo: Path, iid: str, checks: list[dict], gm: dict, sm: dict, rm: dict) -> tuple[str, str]:
    """Where the spec lane stands and the one-line way out, from this repo's files alone (the walk record works
    without the programme; the next steps, prayog frontier, reads the whole programme)."""
    findings = [f for c in checks for f in c["findings"]]
    gq = repo / "docs" / "grounding" / iid / "questions.md"
    sq = repo / "docs" / "spec" / iid / "questions.md"

    def open_in(path: Path) -> bool:
        return path.is_file() and any(b["fields"].get("blocks", "").lower() == "true" and not b["fields"].get("answer")
                                      for b in pm.question_blocks(path.read_text(encoding="utf-8")))
    ground = next((c["findings"] for c in checks if c["check"] == __name__.removeprefix("prayog.rules.")), [])
    if any(f.startswith("ungrounded-intake") for f in ground):
        return "no intake snapshot", f"/ground-prd {iid} (it snapshots the triaged intake issue)"
    if not gm or any(f.startswith("ungrounded-prd") for f in ground):
        return "no approved PRD", f"merge the PRD on meta, or run /ground-prd {iid} with the merged pull request"
    if any("stale-prd" in f for f in findings):
        return "stale PRD", f"re-run /ground-prd {iid}, then the lane from there"
    if open_in(gq):
        return "waiting on the product-manager", f"answer the blocking questions in {gq.relative_to(repo)}, then /ground-prd {iid}"
    if (gm.get("handoff") or {}).get("outcome") == "findings":
        return "the PRD must change first", f"/write-prd revise-live {iid} in the meta repo, then /ground-prd {iid}"
    if open_in(sq):
        return "waiting on the tech-lead", f"answer the blocking questions in {sq.relative_to(repo)}, then /write-spec {iid}"
    action = (rm.get("recommend") or {}).get("action")
    if not sm:
        return "progressing", f"/write-spec {iid}"
    if not rm:
        return "progressing", f"/write-tests {iid}, then /review-spec {iid} in a new chat"
    rnd, cap = rm.get("round") or 1, pm.loop_cap("review-spec")
    if action == "back-to-pm":
        return "a product decision in the spec", f"/write-prd revise-live {iid} in the meta repo, then /ground-prd {iid}"
    if action == "findings":
        if rnd >= cap and not rm.get("escalation"):
            return f"review loop exhausted (round {rnd} of {cap})", "answer the escalation question: accept / extend once / upstream / stop"
        return f"review loop (round {rnd} of {cap})", f"/write-spec {iid} to revise, then /review-spec {iid} in a new chat"
    if action == "stop":
        return "stopped", "the PM may split the item"
    gate = next((c for c in checks if c.get("gate")), None)
    if gate and not gate["pass"]:
        return "the gate refuses", gate["findings"][0]
    pr, unread = pm.open_pr(repo)
    if pr:
        return f"the spec pull request #{pr} is open", f"/sign-gate spec {iid} (design-decider) on pull request #{pr}"
    return "ready for the spec pull request" + (f" ({pm.unchecked_line(unread)})" if unread else ""), \
        "/commit-workspace → /open-pr → /sign-gate spec (design-decider)"


def counterparts(repo: Path, iid: str, gm: dict) -> list[str]:
    """Other programme repos the PRD's contracts name: grounded on the same PRD version?"""
    prd = pm.grounding_snapshot(repo, iid)
    if prd is None:
        return []
    prd_m = pm.manifest(prd.read_text(encoding="utf-8"))[0] or {}
    me = repo.name
    mine = (gm.get("prd_source") or {}).get("sha")
    out = []
    for other in pm.other_repos(prd_m, me, gm.get("programme_repos")):
        g = repo.parent / other / "docs" / "grounding" / iid / "report.md"
        if not g.is_file():
            out.append(f"{other}: not grounded here (no clone, or /ground-prd not run)")
            continue
        sha = ((pm.manifest(g.read_text(encoding="utf-8"))[0] or {}).get("prd_source") or {}).get("sha")
        out.append(f"{other}: {'same PRD version' if sha == mine else 'a different PRD version (' + str(sha)[:7] + ')'}")
    return out


def main(argv: list[str]) -> int:
    return pm.run_main(argv, lint, __doc__, after_pass)
