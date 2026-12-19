"""Validate a solution review: the judge's record, checked for what must not rest on its word.

Usage: prayog lint solution-review docs/solution/{id}-review.md

The judge (a fresh chat or a sub-agent given only the files) scores five rows and
challenges every `out` row of the impact map; the next step is derived from them.

Manifest (```json under ## manifest):
  {item, round, rows: [{id: D1..D8, verdict: PASS | FAIL | ACCEPTED, quote, question?, reason?}],
   outs: [{repo, verdict: agree | disagree, note, searched: [...] (agree), evidence: [...] (disagree)}],
   recommend: {action: pass | findings | impact | failed}, history, carried, escalation?,
   handoff: {stage: review-solution, outcome: pass | findings | impact | failed, next}}

Rows: D1 every PRD requirement lands in an impacted repo · D2 one provider per contract ·
D3 no cycle in the order · D4 in/maybe evidence is a use site that reads back · D5 every out challenged ·
D6 every PRD contract adopted by its CTR id · D7 compatibility and rollout fit the change ·
D8 risks and sensitivity points (each risk names the requirement it threatens).

Findings:
  borrowed-answer     a declared read outside the read scope (another item's papers, the harness, transcripts)
  leaked-brief        no judge {mode: new-chat | sub-agent}, or a sub-agent brief carrying more than the fixed one
  no-code-access      no code-access source named (references/code-access.md; contract code_access.sources)
  bad-manifest      missing / invalid manifest or vocabulary
  bad-stamp-lane    the stamp does not name review-solution and its lane
  missing-row       a row D1–D5 without a PASS / FAIL verdict and a quote
  unchallenged-out  an out row of the impact map is not in `outs`, an agreed out records no searches of the
                    judge's own, or a disagreed one cites no code
  out-contradicted  a search the judge agreed on finds the text in that repo (re-run here)
  unverified-evidence / harness-evidence   a disagreement's citation does not read back (references/code-access.md)
  unquoted-verdict  a row's quote does not occur in a source paper, and it cites no code that reads back
  bad-risk          a risk names no requirement it threatens (REQ-nn), or no decision/contract it comes from
  wrong-next-step   recommend.action differs from what the rows require (a disagreed out → impact;
                    any FAIL, or an owner's changed answer the solution has not folded → findings; else pass)
  lost-history / dropped-finding / over-question-cap / unescalated-exhaustion   the loop
                    (references/escalation.md; the questions counted in docs/solution/{id}-questions.md): at the
                    cap the owner's choice decides — accept → pass, upstream (the PRD rejected) → failed, stop → failed
  decision-packet   the decision packet (docs/solution/{id}-decisions.md) fails questions_lint
  owner-decisions-unpacked   pass while an owner decision answered for the owner (acting, policy) is not in
                    the decision packet: every one waits there for its owner (decision_packet)
  bad-handoff       handoff does not match the outcome and the workflow
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import questions as questions_lint

SKILL = "review-solution"
ROWS = ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8")


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or path.stem.replace("-review", ""))
    verdicts, problems = pm.judge_rows(m, ROWS, path, "solution", SKILL)
    errs += problems
    impact = path.resolve().parents[1] / "impact" / f"{item}.md"
    outs = set()
    if impact.is_file():
        im = pm.manifest(impact.read_text(encoding="utf-8"))[0] or {}
        outs = {str(r.get("repo")).split("/")[-1] for r in im.get("repos") or []
                if isinstance(r, dict) and r.get("verdict") == "out"}
    judged = {str(o.get("repo")).split("/")[-1]: o for o in m.get("outs") or [] if isinstance(o, dict)}
    for r in sorted(outs - set(judged)):
        errs.append(f"unchallenged-out: {r} is out in the impact map; challenge it (agree | disagree, why)")
    errs += out_challenges(judged, path.resolve().parents[3])
    meta = path.resolve().parents[2]
    sol = meta / "docs" / "solution" / f"{item}.md"
    folded = (pm.manifest(sol.read_text(encoding="utf-8"))[0] or {}).get("folded") if sol.is_file() else []
    errs += packet_findings("solution", item, meta, m)
    if any(o.get("verdict") == "disagree" for o in judged.values()):
        want = "impact"
    elif "FAIL" in verdicts.values() or pm.packet_unfolded("solution", item, meta, folded):
        want = "findings"
    else:
        want = "pass"
    failing = [r for r, v in verdicts.items() if v == "FAIL"]
    lerrs, want = pm.judge_loop(m, SKILL, want, meta / "docs" / "solution" / f"{item}-questions.md", failing,
                                "failed", sol)
    errs += lerrs
    for r in m.get("risks") or []:
        if not isinstance(r, dict) or not pm.id_regex("REQ").match(str(r.get("threatens"))) or not r.get("from") \
                or not r.get("why"):
            errs.append(f"bad-risk: a risk is {{from: <SLD-nn | CTR-nn>, threatens: REQ-nn, why}}: {r}")
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, item, SKILL)
    errs += pm.judge_context(m, SKILL, item)
    errs += pm.judge_close(m, ROWS, SKILL, want)
    return errs


def out_challenges(judged: dict[str, dict], root: Path) -> list[str]:
    """The judge's challenge of each out, read back (#246 D12): an agreement records the judge's own searches, run
    again here on the repo's integration branch; a disagreement cites the code that links the repo."""
    errs = []
    for name, o in sorted(judged.items()):
        repo = root / name
        if o.get("verdict") == "agree":
            searched = [str(s) for s in o.get("searched") or [] if str(s).strip()]
            if not searched:
                errs.append(f"unchallenged-out: {name} is agreed out with no searches of the judge's own; record "
                            f"what you searched for (searched)")
            elif (repo / ".git").exists():
                for s in searched:
                    hit = pm.search_code(repo, s)
                    if hit:
                        errs.append(f"out-contradicted: the judge agrees {name} is out, but {s!r} is at {name}/{hit}")
        elif o.get("verdict") == "disagree":
            if not o.get("evidence"):
                errs.append(f"unchallenged-out: {name} is disagreed with no citation; cite the code that links it")
            errs += pm.citation_problems(root, o.get("evidence") or [], name)
    return errs


def packet_findings(gate: str, item: str, repo: Path, m: dict, contract: str = "") -> list[str]:
    """The judge's half of the decision packet (decision_packet): it lints, and at handover (pass) it holds every
    owner decision answered for the owner."""
    packet = pm.lane_packet(gate, item, repo, contract)
    errs = [f"decision-packet: {e}" for e in questions_lint.lint(packet)] if packet and packet.is_file() else []
    unpacked = pm.packet_owed(gate, item, repo, contract)
    if (m.get("recommend") or {}).get("action") == "pass" and unpacked:
        errs.append(f"owner-decisions-unpacked: {', '.join(unpacked)} answered for the owner (acting or policy) and "
                    f"not in the decision packet; every one waits there for its owner (prayog ask record "
                    f"{packet.relative_to(repo).as_posix()} --open)")
    return errs
