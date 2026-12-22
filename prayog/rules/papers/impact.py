"""Validate an impact map: which repos an item touches, with evidence anyone can re-check.

Usage: prayog lint impact docs/impact/{id}.md

The impact map lives in the solution-design repo; the meta repo (the PRD, the catalogue,
programme.json) and the programme's repos are cloned beside it (the layout the setup lays down). Every claim is re-checked here, without the agent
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
   waves: n,                              # the waves the mapped change needs, against the PRD's appetite
   over_appetite: {q, choice: cut | later | bring-in, cost: {waves}},   # more waves than the appetite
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
  unknown-repo          a row names a repo that is not cloned beside the design repo (and is not catalog-only)
  unmapped-repo         a planned or live service repo of the programme has no row
  archived-repo         an in or maybe row names an archived repo
  external-repo         an in or maybe row names an external repo (a reference only)
  missing-link          an in / maybe row names no link type (contract code_access.link_types)
  over-appetite         no waves named against the PRD's appetite; more waves than the appetite without the PM's
                        scope-change choice and cost; a bring-in not called out; a cut or later that does not
                        stop the lane (failed)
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


def appetite_fit(m: dict, prd_m: dict, qlog: Path) -> list[str]:
    """The mapped change against the PM's appetite (walk 216, L8): the PRD's budget is waves and a date, never
    repos; this map, the first step that reads the code, names the waves the change needs (`waves`). More than the
    appetite is the PM's call — a scope-change question with its cost: bring in (the overrun is a callout the
    solution gate's decider sees) or cut / later (that changes the signed PRD: the lane stops, "PRD rejected:
    re-triage")."""
    budget = prd_m.get("budget") if isinstance(prd_m.get("budget"), dict) else {}
    appetite = budget.get("waves")
    if not isinstance(appetite, int):
        return []
    need = m.get("waves")
    if not isinstance(need, int) or isinstance(need, bool) or need < 1:
        return [f"over-appetite: name the waves the mapped change needs (waves: n, at least 1) — the PRD's appetite "
                f"is {appetite} wave(s) by {budget.get('by')!r}, and the fit is checked here"]
    if need <= appetite:
        return []
    o = m.get("over_appetite") if isinstance(m.get("over_appetite"), dict) else {}
    choices = pm.vocab("scope_choice")
    if o.get("choice") not in choices:
        return [f"over-appetite: the change needs {need} waves against an appetite of {appetite} — ask the PM (kind "
                f"scope-change) with its cost: {' / '.join(choices)} (over_appetite: {{q, choice, cost: {{waves}}}})"]
    errs = []
    asked = {q["id"]: q["fields"] for q in pm.question_blocks(qlog.read_text(encoding="utf-8"))} if qlog.is_file() else {}
    q = asked.get(str(o.get("q")))
    if not q or q.get("kind") != "scope-change" or pm.blank(q.get("answer")) or q.get("answered-by") != "owner":
        errs.append(f"unasked-owner-decision: the overrun rests on {o.get('q')!r}; it is the PM's scope, a "
                    f"scope-change question answered by the PM in person in {qlog.name}")
    cost = o.get("cost") if isinstance(o.get("cost"), dict) else {}
    if not isinstance(cost.get("waves"), int) or "repos" in cost:
        errs.append("over-appetite: name the overrun's cost in waves (cost: {waves}) — the PM decides knowing it")
    called = " ".join(str(c.get("what", "")) for c in m.get("callouts") or [] if isinstance(c, dict))
    if o["choice"] == "bring-in" and "appetite" not in called:
        errs.append("over-appetite: the overrun is brought in beyond the PRD's appetite; call it out (callouts: "
                    "source prd, naming the appetite) so the solution gate's decider sees it")
    if o["choice"] in ("cut", "later") and (m.get("handoff") or {}).get("outcome") != "failed":
        errs.append(f"over-appetite: the PM chose {o['choice']}, which changes the signed PRD's scope — stop with "
                    f"\"PRD rejected: re-triage\" (handoff outcome failed)")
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
    meta = pm.programme_meta(path.resolve().parents[2])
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
            errs.append(f"unknown-repo: {r['repo']} is not cloned beside the design repo ({root})")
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
    prd = meta / "docs" / "prd" / f"{m.get('item') or path.stem}.md" if meta is not None else None
    prd_m = pm.manifest(prd.read_text(encoding="utf-8"))[0] or {} if prd is not None and prd.is_file() else {}
    qlog = path.parent / f"{path.stem}-questions.md"
    said = text + (qlog.read_text(encoding="utf-8") if qlog.is_file() else "")
    errs += [f"carried-unsettled: {aid} was carried to impact by the PM lane (the first step that reads the code); "
             f"settle it here — check it against the code and record the close, or ask it (kind: assumption) in "
             f"{qlog.name}" for aid in pm.carried_unsettled(prd_m, "impact", said)]
    errs += appetite_fit(m, prd_m, qlog)
    errs += pm.catalog_drift(meta, path.resolve().parents[2], str(m.get("item") or path.stem))
    errs += amendment_problems(m, rows)
    outcome = (m.get("handoff") or {}).get("outcome")
    errs += pm.check_handoff(m, SKILL, outcome)
    return errs
