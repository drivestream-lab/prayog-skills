"""Validate a solution review: the judge's record, checked for what must not rest on its word.

Usage: prayog lint solution-review docs/solution/{id}-review.md

The judge (a fresh chat or a sub-agent given only the files) scores eight rows on one paper and challenges
every `out` row of the impact map; the next step is derived from them. It runs at three workflow stages
(steps.review-solution.stages, the manifest's `stage`): `candidate-<n>` judges candidate n alone
(docs/solution/{id}/{n}.md, the latest on disk), `promoted` judges the promoted solution (docs/solution/{id}.md)
once its owner resolved the packet and reviewed it. It never compares two candidates (/evaluate-solution
does). One ledger: each history round names its stage and outcome, and rounds count per stage. On the promoted
solution, pass is minor (/write-solution folds the answers) and findings is major (it returns as candidate 1).

Manifest (```json under ## manifest):
  {item, stage, round, rows: [{id: D1..D8, verdict: PASS | FAIL | ACCEPTED, quote, question?, reason?}],
   outs: [{repo, verdict: agree | disagree, note, searched: [...] (agree), evidence: [...] (disagree)}],
   recommend: {action: pass | findings | impact | failed, reasons}, history: [{round, stage, outcome, failed}],
   carried, escalation?, judge, risks, read, code_access, sources,
   handoff: {stage: review-solution, outcome: pass | findings | impact | failed}}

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
  bad-stage         stage is not a stage of review-solution, names another candidate than the latest on disk (or
                    the no-rival record), or is promoted with no promoted solution
  missing-row       a row D1–D8 without a PASS / FAIL / ACCEPTED verdict and a quote
  unchallenged-out  an out row of the impact map is not in `outs`, an agreed out records no searches of the
                    judge's own, or a disagreed one cites no code
  out-contradicted  a search the judge agreed on finds the text in that repo (re-run here)
  unverified-evidence / harness-evidence   a disagreement's citation does not read back (references/code-access.md)
  unquoted-verdict  a row's quote does not occur in a source paper, and it cites no code that reads back
  bad-risk          a risk names no requirement it threatens (REQ-nn), or no decision/contract it comes from
  wrong-next-step   recommend.action differs from what the rows require (a disagreed out → impact; any FAIL →
                    findings; else pass)
  lost-history / dropped-finding / over-question-cap / unescalated-exhaustion   the loop, per stage
                    (references/escalation.md; the questions counted in docs/solution/{id}-questions.md): at the
                    cap the owner's choice decides — accept → pass, upstream (the PRD rejected) → failed, stop → failed
  decision-packet   the decision packet (docs/solution/{id}-decisions.md) fails questions_lint
  owner-decisions-unpacked   pass while an owner decision answered for the owner (acting, policy) is not in
                    the decision packet: every one waits there for its owner (decision_packet)
  judged-before-resolved   (stage promoted) the owner has not resolved the decision packet or reviewed the
                    promoted solution (/resolve-solution after promote)
  promoted-packet-cycle    (stage promoted) a packet cycle open past the one the owner resolved: a new owner
                    decision on the promoted solution is asked in the question log
  bad-handoff       handoff does not match the outcome and the workflow at the stage
Exit 0 when clean, 1 otherwise. Stdlib only.
"""
from __future__ import annotations

import re
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import questions as questions_lint
from prayog.rules.papers import solution as solution_lint

SKILL = "review-solution"
ROWS = ("D1", "D2", "D3", "D4", "D5", "D6", "D7", "D8")


def judged_paper(home: Path, item: str, stage: str) -> Path:
    """The one paper a stage judges: candidate n, or the promoted solution."""
    sol = home / "docs" / "solution"
    return sol / f"{item}.md" if stage == "promoted" else sol / item / f"{stage.split('-')[1]}.md"


def stage_round(m: dict) -> int:
    """The review's round in its own stage (rounds count per stage, since the last return)."""
    hist = [h for h in m.get("history") or [] if isinstance(h, dict)]
    return 1 + len(pm.stage_rounds(hist, str(m.get("stage") or "")))


def round_at(m: dict, r: int) -> tuple[int, int] | None:
    """Overall round r (a question's `round`) as the judge counts it against its cap: (its round within its
    stage, since the last return; the extra rounds the owner granted in that stage before it, as judge_loop
    counts them). None for a round the report does not record yet."""
    hist = [h for h in m.get("history") or [] if isinstance(h, dict)]
    if r == m.get("round"):
        before = pm.stage_rounds(hist, str(m.get("stage") or ""))
    else:
        i = next((i for i, h in enumerate(hist) if h.get("round") == r), None)
        if i is None:
            return None
        before = pm.stage_rounds(hist[:i], str(hist[i].get("stage") or ""))
    return 1 + len(before), pm.granted(before)


def passed(m: dict) -> set[int]:
    """The candidates this pass's judge handed on (the latest round at candidate-n passed)."""
    hist = [h for h in m.get("history") or [] if isinstance(h, dict)]
    last = max((i for i, h in enumerate(hist) if h.get("stage") == "promoted" and h.get("outcome") == "findings"),
               default=-1)
    rounds = [*hist[last + 1:], {"stage": m.get("stage"), "outcome": (m.get("handoff") or {}).get("outcome")}]
    out: dict[int, bool] = {}
    for h in rounds:
        st = str(h.get("stage") or "")
        if re.fullmatch(r"candidate-\d+", st):
            out[int(st.split("-")[1])] = h.get("outcome") == "pass"
    return {n for n, ok in out.items() if ok}


def lint(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    errs = pm.check_stamp(pm.frontmatter(text), SKILL)
    m, why = pm.manifest(text)
    if m is None:
        return errs + [f"bad-manifest: {why}"]
    item = str(m.get("item") or path.stem.replace("-review", ""))
    home = pm.docs_root(path)
    stage = str(m.get("stage") or "")
    stages = list(pm.contract()["nodes"][SKILL].get("stages") or {})
    if stage not in stages:
        return errs + [f"bad-stage: stage {stage!r} is not one of {stages} (the workflow stage this judgement ran in)"]
    cand_dir = home / "docs" / "solution" / item
    on_disk = sorted(int(p.stem) for p in cand_dir.glob("*.md") if p.stem.isdigit()) if cand_dir.is_dir() else []
    paper = judged_paper(home, item, stage)
    if stage == "promoted" and not paper.is_file():
        return errs + [f"bad-stage: stage promoted, but the promoted solution docs/solution/{item}.md does not exist"]
    if stage != "promoted" and (stage != f"candidate-{max(on_disk, default=1)}" or solution_lint.no_rival_file(paper)):
        errs.append(f"bad-stage: stage {stage} — the judge runs on the latest candidate on disk "
                    f"({max(on_disk, default=1)}), never on the no-rival record")
    verdicts, problems = pm.judge_rows(m, ROWS, path, "solution", SKILL)
    errs += problems
    impact = home / "docs" / "impact" / f"{item}.md"
    outs = set()
    if impact.is_file():
        im = pm.manifest(impact.read_text(encoding="utf-8"))[0] or {}
        outs = {str(r.get("repo")).split("/")[-1] for r in im.get("repos") or []
                if isinstance(r, dict) and r.get("verdict") == "out"}
    judged = {str(o.get("repo")).split("/")[-1]: o for o in m.get("outs") or [] if isinstance(o, dict)}
    for r in sorted(outs - set(judged)):
        errs.append(f"unchallenged-out: {r} is out in the impact map; challenge it (agree | disagree, why)")
    errs += out_challenges(judged, home.parent)
    errs += packet_findings("solution", item, home, m)
    if stage == "promoted":
        errs += pm.unresolved_before_judged("solution", item, home, paper, "solution")
    if any(o.get("verdict") == "disagree" for o in judged.values()):
        want = "impact"
    elif "FAIL" in verdicts.values():
        want = "findings"
    else:
        want = "pass"
    failing = [r for r, v in verdicts.items() if v == "FAIL"]
    lerrs, want = pm.judge_loop(m, SKILL, want, home / "docs" / "solution" / f"{item}-questions.md", failing,
                                "failed", paper, stage=stage)
    errs += lerrs
    for r in m.get("risks") or []:
        if not isinstance(r, dict) or not pm.id_regex("REQ").match(str(r.get("threatens"))) or not r.get("from") \
                or not r.get("why"):
            errs.append(f"bad-risk: a risk is {{from: <SLD-nn | CTR-nn>, threatens: REQ-nn, why}}: {r}")
    errs += pm.code_access_problems(m)
    errs += pm.design_reads(m, item, SKILL)
    errs += pm.judge_context(m, SKILL, item)
    errs += pm.judge_close(m, ROWS, SKILL, want, stage=stage)
    return list(dict.fromkeys(errs))


def stale(path: Path) -> str:
    """For the walk record (prayog check <gate> --record, through reached_nodes): a judgement of the promoted solution once
    it returned as candidate 1 (no promoted solution) counts for nothing — '' when it stands."""
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {} if path.is_file() else {}
    gone = m.get("stage") == "promoted" and not (path.resolve().parent / f"{m.get('item')}.md").is_file()
    return f"{solution_lint.RETURNED}; candidate 1 is judged at candidate-1" if gone else ""


def after_pass(path: Path) -> list[str]:
    m = pm.manifest(path.read_text(encoding="utf-8"))[0] or {}
    return pm.ending(path, SKILL, str(m.get("item") or path.stem.replace("-review", "")), stage=m.get("stage"))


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
    errs = [f"decision-packet: {e}" for e in questions_lint.lint(packet, review=False)] \
        if packet and packet.is_file() else []
    unpacked = pm.packet_owed(gate, item, repo, contract)
    if (m.get("recommend") or {}).get("action") == "pass" and unpacked:
        errs.append(f"owner-decisions-unpacked: {', '.join(unpacked)} answered for the owner (acting or policy) and "
                    f"not in the decision packet; every one waits there for its owner (prayog ask record "
                    f"{packet.relative_to(repo).as_posix()} --open)")
    return errs
