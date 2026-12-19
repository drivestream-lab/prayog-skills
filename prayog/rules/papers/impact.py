"""Validate an impact map: which repos an item touches, with evidence anyone can re-check.

Usage: prayog lint impact docs/impact/{id}.md

The impact map lives in the meta repo; the programme's repos are cloned beside it
(the layout the setup lays down). Every claim is re-checked here, without the agent
and without any MCP: what was cited is read back with git, and what was declared
absent is searched for again.

Manifest (```json under ## manifest):
  {item, sources: [...], callouts: [...]        (references/sources.md; the PRD is mandatory)
   code_access: [workspace | github-search | code-graph],
   repos: [{repo, verdict: in | maybe | out, why,
            link: call | event | data | library | pipeline,                 # in / maybe
            evidence: [{source, at: "<repo>@<commit>", path, line, quote}],   # in / maybe: a use site
            searched: ["<text searched for>", ...],                         # out
            q: "Q<n>",                                                      # maybe
            access: catalog-only}],                                         # an unreadable repo
   beyond_scope: [{repo, q, choice: cut | later | bring-in, cost: {repos, waves}}],     # beyond scope.repos
   catalog: {<repo>: "<fingerprint>"},   # each row's catalogue entry when the map was written ("none": no entry)
   amendments: [{n, repos: [...], why}],  # changes after the solution gate signed the map
   handoff: {stage: map-impact, outcome: pass | needs-input | failed, next}}

Findings:
  borrowed-answer     a declared read outside the read scope (another item's papers, the harness, transcripts)
  bad-manifest          missing / invalid manifest, repo row or vocabulary
  bad-stamp-lane        the stamp does not name map-impact and its lane
  no-code-access        no code-access source named (contract code_access.sources)
  missing-evidence      an in / maybe row cites nothing
  unverified-evidence   a citation does not read back: no such repo, commit, file or line, or
                        the line does not contain the quote, or the commit is not on the repo's
                        integration branch
  harness-evidence      a citation points into harness files (contract code_access.exclude)
  unsearched-out        an out row records no searches
  out-contradicted      a search an out row records finds the text in that repo
  unasked-maybe         a maybe row names no question, or its question is not in the log
  unknown-repo          a row names a repo that is not cloned beside the meta repo (and is not catalog-only)
  unmapped-repo         a planned or live service repo of the programme has no row
  archived-repo         an in or maybe row names an archived repo
  external-repo         an in or maybe row names an external repo (a reference only)
  missing-link          an in / maybe row names no link type (contract code_access.link_types)
  beyond-scope          an in / maybe repo outside the PRD's scope.repos without the PM's scope-change choice and
                        cost; a bring-in not called out; a cut or later that does not stop the lane (failed)
  unasked-owner-decision   that choice not answered by the PM in person (kind scope-change) in the questions log
  carried-unsettled     an assumption the PRD carried to impact (confirm_by.stage impact) the map never names
  catalog-drift         no catalog record, or a repo's catalogue entry changed since the map recorded it
  bad-amendment         an amendment without n (from 1), repos or why, or naming a repo with no row
  bad-access            a catalog-only row is out, or no callout names it
  bad-handoff           handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm

SKILL = "map-impact"
VERDICTS = ("in", "maybe", "out")


def beyond_scope(m: dict, rows: list, prd_m: dict, qlog: Path) -> list[str]:
    """A repo the change reaches beyond the signed PRD's scope (#246 D9) is the PM's: a scope-change question with
    its cost — bring in (the overrun is a callout the solution gate's decider sees) or cut / later (that changes
    the signed PRD: the lane stops, "PRD rejected: re-triage")."""
    scope = {str(r).split("/")[-1] for r in ((prd_m.get("scope") or {}).get("repos") or [])
             if isinstance(prd_m.get("scope"), dict)}
    if not scope:
        return []
    errs = []
    reached = sorted({str(r.get("repo")).split("/")[-1] for r in rows
                      if isinstance(r, dict) and r.get("verdict") in ("in", "maybe")} - scope)
    decided = {str(b.get("repo")).split("/")[-1]: b for b in m.get("beyond_scope") or [] if isinstance(b, dict)}
    asked = {q["id"]: q["fields"] for q in pm.question_blocks(qlog.read_text(encoding="utf-8"))} if qlog.is_file() else {}
    called = " ".join(str(c.get("what", "")) for c in m.get("callouts") or [] if isinstance(c, dict))
    choices = pm.vocab("scope_choice")
    for r in reached:
        b = decided.get(r)
        if not b or b.get("choice") not in choices:
            errs.append(f"beyond-scope: {r} is in or maybe but not in the PRD's scope.repos — ask the PM (kind "
                        f"scope-change) with its cost: {' / '.join(choices)} (beyond_scope: [{{repo, q, choice, cost}}])")
            continue
        q = asked.get(str(b.get("q")))
        if not q or q.get("kind") != "scope-change" or pm.blank(q.get("answer")) or q.get("answered-by") != "owner":
            errs.append(f"unasked-owner-decision: {r} beyond scope rests on {b.get('q')!r}; it is the PM's scope, a "
                        f"scope-change question answered by the PM in person in {qlog.name}")
        cost = b.get("cost") if isinstance(b.get("cost"), dict) else {}
        if not all(isinstance(cost.get(k), int) for k in ("repos", "waves")):
            errs.append(f"beyond-scope: {r} names its cost (cost: {{repos, waves}}) — the PM decides knowing it")
        if b["choice"] == "bring-in" and r not in called:
            errs.append(f"beyond-scope: {r} is brought in beyond the PRD's budget; call it out (callouts: source prd) "
                        f"so the solution gate's decider sees the overrun")
        if b["choice"] in ("cut", "later") and (m.get("handoff") or {}).get("outcome") != "failed":
            errs.append(f"beyond-scope: the PM chose {b['choice']} for {r}, which changes the signed PRD's scope — "
                        f"stop with \"PRD rejected: re-triage\" (handoff outcome failed)")
    return errs


def amendment_problems(m: dict, rows: list) -> list[str]:
    """A signed map changes only by an amendment (#218): {n, repos, why}, numbered from 1, each repo a row. The
    amended map is the solution gate's paper again (re-signed); what it re-opens downstream is derived."""
    errs, named = [], {str(r.get("repo")).split("/")[-1] for r in rows if isinstance(r, dict)}
    for i, a in enumerate(m.get("amendments") or [], 1):
        if not isinstance(a, dict) or a.get("n") != i or pm.blank(a.get("why")) \
                or not isinstance(a.get("repos"), list) or not a["repos"]:
            errs.append(f"bad-amendment: amendment {i} is {{n: {i}, repos: [...], why}} — what changed after the "
                        f"map was signed, and why it was missed: {a!r}")
            continue
        for r in a["repos"]:
            if str(r).split("/")[-1] not in named:
                errs.append(f"bad-amendment: amendment {i} names {r}, which has no row — add its row (in, maybe "
                            f"or out, with its evidence)")
    return errs


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    root = path.resolve().parents[3] if len(path.resolve().parents) > 3 else path.resolve().parent
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, str(m.get("item") or path.stem), SKILL)
    rows = m.get("repos")
    if not isinstance(rows, list) or not rows:
        return errs + ["bad-manifest: repos is a non-empty list of rows"]
    meta = path.resolve().parents[2]
    for name in sorted(pm.service_repos(meta) - {str(r.get("repo")).split("/")[-1] for r in rows
                                                  if isinstance(r, dict)}):
        errs.append(f"unmapped-repo: {name} is a service repo of the programme with no row — every repo is in, "
                    f"maybe or out")
    errs += pm.target_problems(meta, [str(r.get("repo")) for r in rows if isinstance(r, dict)
                                       and r.get("verdict") in ("in", "maybe")], "the impact map (in or maybe)")
    links = set((pm.contract().get("code_access") or {}).get("link_types") or {})
    called = " ".join(str(c.get("what", "")) for c in m.get("callouts") or [] if isinstance(c, dict))
    asked = {q["id"] for p in path.parent.glob(f"{path.stem}-questions.md")
             for q in pm.question_blocks(p.read_text(encoding="utf-8"))}
    for r in rows:
        if not isinstance(r, dict) or r.get("verdict") not in VERDICTS or not r.get("repo") or not r.get("why"):
            errs.append(f"bad-manifest: each row has repo, verdict ({' | '.join(VERDICTS)}) and why: {r}")
            continue
        name = str(r["repo"]).split("/")[-1]
        repo = root / name
        if r["verdict"] in ("in", "maybe") and r.get("link") not in links:
            errs.append(f"missing-link: {name} is {r['verdict']}; name how it is linked to the change "
                        f"({' | '.join(sorted(links))})")
        if r.get("access") == "catalog-only":
            if r["verdict"] == "out" or name not in called:
                errs.append(f"bad-access: {name} could not be read — it cannot be out, and a callout names it")
            if r["verdict"] == "maybe" and (not r.get("q") or r["q"] not in asked):
                errs.append(f"unasked-maybe: {name} is a maybe; name its question (q) in the impact questions log")
            continue
        if not (repo / ".git").exists():
            errs.append(f"unknown-repo: {r['repo']} is not cloned beside the meta repo ({root})")
            continue
        if r["verdict"] in ("in", "maybe"):
            evs = r.get("evidence") or []
            if not evs:
                errs.append(f"missing-evidence: {name} is {r['verdict']} but cites no code")
            errs += pm.citation_problems(root, evs, name)
        if r["verdict"] == "out":
            searched = [s for s in r.get("searched") or [] if str(s).strip()]
            if not searched:
                errs.append(f"unsearched-out: {name} is out but records no searches — list what you searched for")
            for s in searched:
                hit = pm.search_code(repo, str(s))
                if hit:
                    errs.append(f"out-contradicted: {name} is out, but {s!r} is at {name}/{hit} — re-judge it "
                                f"(in, or a maybe question for its owner)")
        if r["verdict"] == "maybe" and (not r.get("q") or r["q"] not in asked):
            errs.append(f"unasked-maybe: {name} is a maybe; name its question (q) and write it to the "
                        f"impact questions log for its owner")
    prd = meta / "docs" / "prd" / f"{m.get('item') or path.stem}.md"
    prd_m = pm.manifest(prd.read_text(encoding="utf-8"))[0] or {} if prd.is_file() else {}
    qlog = path.parent / f"{path.stem}-questions.md"
    said = text + (qlog.read_text(encoding="utf-8") if qlog.is_file() else "")
    errs += [f"carried-unsettled: {aid} was carried to impact by the PM lane (the first step that reads the code); "
             f"settle it here — check it against the code and record the close, or ask it (kind: assumption) in "
             f"{qlog.name}" for aid in pm.carried_unsettled(prd_m, "impact", said)]
    errs += beyond_scope(m, rows, prd_m, qlog)
    errs += pm.catalog_drift(meta, str(m.get("item") or path.stem))
    errs += amendment_problems(m, rows)
    outcome = (m.get("handoff") or {}).get("outcome")
    errs += pm.check_handoff(m, SKILL, outcome)
    return errs
