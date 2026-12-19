"""Validate a contract review: the judge's record of a contract version.

Usage: prayog lint contract-review docs/contracts/{id}/{contract}-review.md

Rows: I1 each consumer's real use (its call sites, handlers or spec) fits the contract · I2 fields,
errors, examples, spec and stub agree · I3 every example, re-run against the stub, gives what it
promises · I4 compatibility follows the rules (computed against the previous version of the interface) ·
I5 nothing internal to the provider is part of the promise (and the programme's API style ruleset passes,
when it has one).

Manifest: {item, contract, version, round, rows: [{id: I1..I5, verdict: PASS | FAIL | ACCEPTED, quote, question?, reason?}],
           consumers: [{repo, verdict: fits | misfits | unread, evidence: {at, path, line, quote} | null, note}],
           stub_rerun: {examples: <n>, passed: <n>},
           history, carried, escalation?,
           recommend: {action: pass | findings | solution | failed}, handoff: {stage: review-contract, outcome, next,
           forge?}}

Findings:
  no-code-access      no code-access source named (references/code-access.md; contract code_access.sources)
  bad-manifest / bad-stamp-lane / missing-row / wrong-next-step / bad-handoff (as review-solution)
  unchecked-consumer  a consumer of the contract without a verdict, or a fit / misfit without evidence
  unrun-stub          the examples were not re-run against the stub (I3 rests on running them, not reading)
  lost-history / dropped-finding / over-question-cap / unescalated-exhaustion (as review-solution; the questions
                      counted in docs/contracts/{id}/{contract}-questions.md; upstream → solution, /write-solution)
  decision-packet / owner-decisions-unpacked (as review-solution; the packet is
                      docs/contracts/{id}/{contract}-decisions.md); an owner's changed answer the contract has
                      not folded (`folded`) → findings
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers.solution_review import packet_findings

SKILL = "review-contract"
ROWS = ("I1", "I2", "I3", "I4", "I5")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    verdicts, problems = pm.judge_rows(m, ROWS, path, "contract", SKILL)
    errs += problems
    cpath = path.resolve().parents[3] / "contracts" / f"{m.get('item')}-{m.get('contract')}" / f"v{m.get('version')}" \
        / "contract.md"
    cm = pm.manifest(cpath.read_text(encoding="utf-8"))[0] or {} if cpath.is_file() else {}
    checked = {str(c.get("repo")).split("/")[-1]: c for c in m.get("consumers") or [] if isinstance(c, dict)}
    for repo in [str(r).split("/")[-1] for r in cm.get("consumers") or []]:
        c = checked.get(repo)
        if not c or c.get("verdict") not in ("fits", "misfits", "unread"):
            errs.append(f"unchecked-consumer: {repo} consumes this contract; check its real use (fits | misfits | "
                        f"unread, with the call site or handler as evidence)")
        elif c["verdict"] != "unread" and not (isinstance(c.get("evidence"), dict) and c["evidence"].get("quote")):
            errs.append(f"unchecked-consumer: {repo} is {c['verdict']} with no evidence from its code or spec")
    n_ex = len(cm.get("examples") or [])
    rerun = m.get("stub_rerun") if isinstance(m.get("stub_rerun"), dict) else {}
    if n_ex and rerun.get("examples") != n_ex:
        errs.append(f"unrun-stub: re-run all {n_ex} examples against the stub and record it (stub_rerun)")
    repo, item, cid = path.resolve().parents[3], str(m.get("item")), str(m.get("contract"))
    errs += packet_findings("contract", item, repo, m, cid)
    unfolded = pm.packet_unfolded("contract", item, repo, cm.get("folded"), cid)
    want = "findings" if "FAIL" in verdicts.values() or unfolded else "pass"
    failing = [r for r, v in verdicts.items() if v == "FAIL"]
    lerrs, want = pm.judge_loop(m, SKILL, want, repo / "docs" / "contracts" / item / f"{cid}-questions.md", failing,
                                "solution", cpath)
    errs += lerrs
    errs += pm.code_access_problems(m)
    errs += pm.judge_close(m, ROWS, SKILL, want)
    return errs
