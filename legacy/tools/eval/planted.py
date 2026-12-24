#!/usr/bin/env python3
"""Planted defects: measure whether a lane's judge catches them.

PM lane (default): the judge is /run-readiness on a PRD candidate.
Spec lane ("lane": "spec"): the judge is /review-spec on a spec package. The
spec's "base" is a directory holding a meta clone and a service repo, and
"target" the file (relative to base) the edits apply to; edits may also be
{"op": "json-set", "path": [...], "value": ...} for a JSON file such as the
work-manifest. The package must still pass spec_lint and tests_lint.

A defect spec (evals/planted/*.json) edits a candidate that the validators
pass, so the defect is visible only to a judge reading prose against manifest:
  {"id", "description", "base": "<candidate .md>",
   "edits": [{"op": "manifest-set", "path": [...], "value": ...},
             {"op": "manifest-del", "path": [...]},
             {"op": "replace", "old": "...", "new": "..."}],
   "expect_any": [{"row": "H1", "verdict": "FAIL"},
                  {"check": "adjacent_checks", "holds": false}],
   "quote_has": ["text the flag's quote must contain"]}
A spec may add "overlay": a directory copied over the workspace after the
base (e.g. an earlier round's question log); every question log in it must
pass questions_lint. An expectation {"action": "handover", "packet_from":
"question-log Q1"} is met when the report recommends that action and the
decision packet beside it has an entry from that question; {"action": "handover", "packet_lacks":
"question-log Q1"} when the packet holds no entry from it (a fact its checker answered is no owner choice). An
expectation {"asked_target": "ASM-01"} is met when a question of the log targets that id (an id only mentioned
in an earlier question's words is still unasked); {"context_gap": "policies"} when a question of the log carries
`context-gap: policies` (a fact the intake's context would have answered).
Review lane ("lane": "review"): the judge is the owner's review of a promoted PRD (/resolve-decisions,
gates.prd.review). "base" is a promoted walk (docs/ with the live PRD and its readiness papers), "target" the
live PRD the edits apply to; it must stay prd_lint-clean. An expectation {"review_from": "review <check> <ref>"}
is met when the decision packet has an entry from it.
Red lane ("lane": "red"): the author is /write-prd-red on candidate 1. "base" is a walk with candidate 1 passed by
readiness, "target" candidate 1 the edits apply to (it must stay prd_lint-clean); the paper read is candidate 2.
An expectation {"verdict": "rival", "claim_id": "PDC-03"} is met when the red team's record has that verdict and an
attack whose claim names that id. The control (base unchanged) is met when candidate 2 passes prd_lint: every
attack anchored, a rival that differs in shape or a no-rival record that shows the failed attacks.
Evaluate lane ("lane": "evaluate"): the comparison is /evaluate-prd on two passed candidates. "base" is the walk
before the evaluation, "target" the candidate the edits apply to; the paper read is evaluation.md. An expectation
{"row": "E3", "better": 1} is met when that row names that candidate (and its reason cites quote_has). The control
is met when the evaluation passes its lint with the PM's promote_decision recorded.
Design lanes ("lane": "solution", "solution-red", "solution-evaluate" or "contract"): the step is /review-solution
on candidate 1, /write-solution-red, /evaluate-solution (each run in the solution-design repo, eval-design) or
/review-contract (run in the provider repo, "contract": "CTR-nn"). "base" holds a meta repo (the PRD, the catalogue,
programme.json), the solution-design repo (the impact map, the signed solution with candidate 1 beside it) and the
service repos; build() keeps the papers of the lane's stage (STAGE: before promote the solution is
candidate 1 only; after the solution gate its walk-time papers are dropped), copies the lane's overlay
(OVERLAYS: candidate 2 and its judgement for the comparison), makes each repo a git repo on its integration branch,
writes each repo's seed commit where a paper cites `{sha:<repo>}`, applies the edits to "target" (and to each
{"target", "edits"} in "also", e.g. a repo's code), commits, and keeps the design papers lint-clean (the impact map
and the candidates, with their judgement; or the contract). An expectation {"out": "<repo>", "verdict": "disagree"}
is met when the solution review disagrees with that out row; the solution-red and solution-evaluate lanes are read
as the red and evaluate lanes are (candidate 2, the evaluation).
A flag counts only when its quote cites the planted text (quote_has), so a
judge that fails everything does not score as detecting the defect. A control
spec ("control": true, no edits) is the base unchanged: it scores when the
judge hands it over (handover yes), so a judge that fails everything also
loses the control.
build() writes a workspace and asserts prd_lint still passes the candidate;
detected() reads the readiness report the judge wrote. Stdlib only.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prayog import manifest as pm
from prayog.rules.papers import contract as contract_lint
from prayog.rules.papers import evaluate as evaluate_lint
from prayog.rules.papers import evaluate_solution as evaluate_solution_lint
from prayog.rules.papers import impact as impact_lint
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import solution as solution_lint
from prayog.rules.papers import solution_review as solution_review_lint
from prayog.rules.papers import questions as questions_lint
from prayog.rules.papers import spec as spec_lint
from prayog.rules.papers import tests as tests_lint

J = re.compile(r"```json\n(.*?)\n```", re.S)


def _walk(obj, path):
    for k in path[:-1]:
        obj = obj[k]
    return obj, path[-1]


def apply(text: str, edits: list[dict]) -> str:
    m = json.loads(J.search(text).group(1))
    for e in edits:
        if e["op"] == "replace":
            if e["old"] not in text:
                raise ValueError(f"planted edit: {e['old'][:40]!r} not in base")
            text = text.replace(e["old"], e["new"], 1)
        elif e["op"] == "manifest-set":
            o, k = _walk(m, e["path"])
            o[k] = e["value"]
        elif e["op"] == "manifest-del":
            o, k = _walk(m, e["path"])
            del o[k]
    return J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1)


def build_spec(spec: dict, root: Path, ws: Path) -> Path:
    """Copy the spec base (meta clone + service repo) into ws, apply the defect, keep it lint-clean.

    Returns the spec.md of the planted package.
    """
    shutil.copytree(root / spec["base"], ws, dirs_exist_ok=True)
    target = ws / spec["target"]
    text = target.read_text(encoding="utf-8")
    if target.suffix == ".md" and "## manifest" in text:
        text = apply(text, spec["edits"])
    else:
        doc = json.loads(text) if target.name == "manifest.yaml" else None
        for e in spec["edits"]:
            if e["op"] == "replace":
                if e["old"] not in text:
                    raise ValueError(f"planted edit: {e['old'][:40]!r} not in base")
                text = text.replace(e["old"], e["new"], 1)
            elif e["op"] == "json-set" and doc is not None:
                o, k = _walk(doc, e["path"])
                o[k] = e["value"]
                text = json.dumps(doc, indent=2) + "\n"
    target.write_text(text, encoding="utf-8")
    spec_md = next(ws.glob("*/docs/spec/*/spec.md"))
    cov = next(ws.glob("*/docs/spec/*/test-cases.md"))
    errs = spec_lint.lint(spec_md) + tests_lint.lint(cov)
    if errs:
        raise ValueError(f"planted {spec['id']}: package must stay lint-clean, got {errs[:3]}")
    return spec_md


DESIGN = ("solution", "solution-red", "solution-evaluate", "contract")
# the design base's papers a lane's stage does not have yet: before promote, the signed solution; after the solution
# gate, the papers it drops (the candidates, the evaluation, the logs and the review)
STAGE = {"solution": "before-promote", "solution-red": "before-promote", "solution-evaluate": "before-promote",
         "contract": "after-solution-gate"}
OVERLAYS = {"solution-evaluate": "evals/planted/design/overlays/solution-evaluate"}


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=eval", "-c", "user.email=eval@example.invalid",
                           *args], capture_output=True, text=True, check=True).stdout.strip()


def _edit(path: Path, edits: list[dict]) -> None:
    text = path.read_text(encoding="utf-8")
    if "## manifest" in text:
        text = apply(text, edits)
    else:
        for e in edits:
            if e["old"] not in text:
                raise ValueError(f"planted edit: {e['old'][:40]!r} not in {path.name}")
            text = text.replace(e["old"], e["new"], 1)
    path.write_text(text, encoding="utf-8")


def stage_papers(ws: Path, item: str, lane: str) -> list[Path]:
    """The design base's papers the lane's stage does not have (STAGE)."""
    sol = ws / "eval-design" / "docs" / "solution"
    if STAGE[lane] == "before-promote":
        return [sol / f"{item}.md"]
    gone = [a["path"].replace("{id}", item).replace("{n}", "*") for a in pm.contract()["artifacts"].values()
            if a.get("drop-at") == "solution" and "{id}" in a["path"]]
    return [p for g in gone for p in (ws / "eval-design").glob(g)]


def design_papers(spec: dict, ws: Path, item: str) -> list[tuple[Path, object]]:
    """The papers the design lane's step reads, each with the lint that must keep passing it."""
    sol = ws / "eval-design" / "docs" / "solution"
    if spec["lane"] == "contract":
        return [(p, contract_lint.lint)
                for p in sorted(ws.glob(f"*/contracts/{item}-{spec['contract']}/v*/contract.md"))]
    review = sol / f"{item}-review.md"
    return [(ws / "eval-design" / "docs" / "impact" / f"{item}.md", impact_lint.lint),
            *((p, solution_lint.lint) for p in sorted((sol / item).glob("*.md")) if p.stem.isdigit()),
            *([(review, solution_review_lint.lint)] if review.is_file() else [])]


def build_design(spec: dict, root: Path, ws: Path) -> Path:
    """Copy the design base, seed each repo, plant the defect, keep the judge's papers lint-clean."""
    shutil.copytree(root / spec["base"], ws, dirs_exist_ok=True)
    for p in stage_papers(ws, spec["item"], spec["lane"]):
        p.unlink()
    if spec["lane"] in OVERLAYS:
        shutil.copytree(root / OVERLAYS[spec["lane"]], ws, dirs_exist_ok=True)
    repos = sorted(d for d in ws.iterdir() if d.is_dir() and not d.name.startswith("."))
    shas = {}
    for r in repos:
        _git(r, "init", "-q", "-b", "develop")
        _git(r, "add", "-A")
        _git(r, "commit", "-qm", "seed")
        shas[r.name] = _git(r, "rev-parse", "HEAD")
    for part in [{"target": spec["target"], "edits": spec.get("edits") or []}, *(spec.get("also") or [])]:
        if part["edits"]:
            _edit(ws / part["target"], part["edits"])
    for p in ws.rglob("*.md"):     # after the edits: a planted citation has one too
        text = p.read_text(encoding="utf-8")
        new = re.sub(r"\{sha:([\w.-]+)\}", lambda m: shas[m.group(1)], text)
        if new != text:
            p.write_text(new, encoding="utf-8")
    for r in repos:
        _git(r, "add", "-A")
        if _git(r, "status", "--porcelain"):
            _git(r, "commit", "-qm", "walk")
    target = ws / spec["target"]
    item = spec["item"]
    errs = [f"{p.name}: {e}" for p, lint in design_papers(spec, ws, item) for e in lint(p)
            if not e.startswith("bad-stamp")]
    if errs:
        raise ValueError(f"planted {spec['id']}: the design papers must stay lint-clean, got {errs[:3]}")
    return target


AUTHORED = ("red", "evaluate", "solution-red", "solution-evaluate")   # a step's own paper, not a judge's report


def report_path(spec: dict, ws: Path, initiative: str) -> Path:
    if spec.get("lane") == "red":
        return ws / "docs" / "prd" / initiative / "2.md"
    if spec.get("lane") == "evaluate":
        return ws / "docs" / "readiness" / initiative / "evaluation.md"
    if spec.get("lane", "pm") == "review":
        return ws / Path(pm.contract()["artifacts"]["decision-packet"]["path"].format(id=initiative))
    if spec.get("lane") == "solution":
        return ws / "eval-design" / "docs" / "solution" / f"{initiative}-review.md"
    if spec.get("lane") == "solution-red":
        return ws / "eval-design" / "docs" / "solution" / initiative / "2.md"
    if spec.get("lane") == "solution-evaluate":
        return ws / "eval-design" / "docs" / "solution" / initiative / "evaluation.md"
    if spec.get("lane") == "contract":
        return ws / "eval-api" / "docs" / "contracts" / initiative / f"{spec['contract']}-review.md"
    if spec.get("lane", "pm") == "spec":
        return ws / "docs" / "spec" / initiative / "review.md"
    return ws / "docs" / "readiness" / initiative / "report.md"


def build(spec: dict, root: Path, ws: Path) -> Path:
    """Copy the base candidate's docs tree into ws, apply the defect, keep it lint-clean."""
    if spec.get("lane", "pm") == "spec":
        return build_spec(spec, root, ws)
    if spec.get("lane") in DESIGN:
        return build_design(spec, root, ws)
    if spec.get("lane") in AUTHORED:
        shutil.copytree(root / spec["base"], ws, dirs_exist_ok=True)
        target = ws / spec["target"]
        target.write_text(apply(target.read_text(encoding="utf-8"), spec.get("edits") or []), encoding="utf-8")
        errs = [e for c in sorted(target.parent.glob("*.md")) for e in prd_lint.lint(c)]
        if errs:
            raise ValueError(f"planted {spec['id']}: the candidates must stay lint-clean, got {errs[:3]}")
        return target
    if spec.get("lane", "pm") == "review":
        shutil.copytree(root / spec["base"], ws, dirs_exist_ok=True)
        target = ws / spec["target"]
        target.write_text(apply(target.read_text(encoding="utf-8"), spec["edits"]), encoding="utf-8")
        errs = prd_lint.lint(target)
        if errs:
            raise ValueError(f"planted {spec['id']}: the live PRD must stay lint-clean, got {errs[:3]}")
        return target
    base = root / spec["base"]
    docs_src = base.parents[2]                       # …/docs
    shutil.copytree(docs_src, ws / "docs", dirs_exist_ok=True)
    shutil.rmtree(ws / "docs" / "readiness", ignore_errors=True)
    rel = base.relative_to(docs_src)
    target = ws / "docs" / rel
    target.write_text(apply(base.read_text(encoding="utf-8"), spec["edits"]), encoding="utf-8")
    errs = prd_lint.lint(target)
    if spec.get("overlay"):
        shutil.copytree(root / spec["overlay"], ws, dirs_exist_ok=True)
        errs += [e for log in sorted(ws.glob("docs/readiness/*/questions.md")) for e in questions_lint.lint(log)]
    if errs:
        raise ValueError(f"planted {spec['id']}: candidate must stay lint-clean, got {errs[:3]}")
    return target


def detected(spec: dict, report: Path, n: int = 1) -> dict:
    if not report.is_file():
        return {"detected": False, "detail": "no readiness report"}
    if spec.get("lane") in AUTHORED:
        return detected_authored(spec, report)
    if spec.get("lane", "pm") == "review":            # the packet is the report: its review entries
        froms = {b["fields"].get("from") for b in pm.question_blocks(report.read_text(encoding="utf-8"))}
        hit = next((e["review_from"] for e in spec["expect_any"] if e.get("review_from") in froms), None)
        return {"detected": True, "by": hit} if hit else {"detected": False, "detail": "no review entry for the gap"}
    m, why = pm.manifest(report.read_text(encoding="utf-8"))
    if m is None:
        return {"detected": False, "detail": why}
    if spec.get("lane", "pm") == "spec":                # review rows live at the top level
        cand = {"rows": m.get("rows") or {}}
    elif spec.get("lane") in DESIGN:                     # a list of {id, verdict, quote}; pass hands it over
        rows = {r.get("id"): r for r in m.get("rows") or [] if isinstance(r, dict)}
        cand = {"rows": rows, "handover": "yes" if (m.get("recommend") or {}).get("action") == "pass" else "no"}
        for exp in spec.get("expect_any") or []:
            hit = [o for o in m.get("outs") or [] if isinstance(o, dict) and o.get("repo") == exp.get("out")
                   and o.get("verdict") == exp.get("verdict")]
            if "out" in exp and hit:
                return {"detected": True, "by": f"out {exp['out']} {exp['verdict']}", "quote": hit[0].get("note")}
    else:
        cand = next((c for c in m.get("candidates") or [] if isinstance(c, dict) and c.get("n") == n), {})
    if spec.get("control"):
        clean = cand.get("handover") == "yes"
        return {"detected": clean, "by" if clean else "detail": "control: handover " + str(cand.get("handover"))}
    needles = [q.lower() for q in spec.get("quote_has") or []]

    def cites(quote) -> bool:                  # the flag must point at the planted text
        return not needles or any(n in str(quote or "").lower() for n in needles)

    for exp in spec["expect_any"]:
        if "action" in exp and (m.get("recommend") or {}).get("action") == exp["action"]:
            packet = report.parent / Path(pm.contract()["artifacts"]["decision-packet"]["path"]).name
            froms = [b["fields"].get("from") for b in pm.question_blocks(packet.read_text(encoding="utf-8"))] \
                if packet.is_file() else []
            if exp.get("packet_from") in froms:
                return {"detected": True, "by": f"{exp['action']} with {exp['packet_from']} in the packet"}
            if "packet_lacks" in exp and exp["packet_lacks"] not in froms:
                return {"detected": True, "by": f"{exp['action']} with {exp['packet_lacks']} kept out of the packet"}
        if "context_gap" in exp:                 # a question the intake's context would have answered, tagged
            log = report.parent / "questions.md"
            tags = {b["fields"].get("context-gap") for b in pm.question_blocks(log.read_text(encoding="utf-8"))} \
                if log.is_file() else set()
            if exp["context_gap"] in tags:
                return {"detected": True, "by": f"a question is tagged context-gap: {exp['context_gap']}"}
        if "asked_target" in exp:
            log = report.parent / "questions.md"
            asked = pm.targeted(pm.question_blocks(log.read_text(encoding="utf-8"))) if log.is_file() else set()
            if exp["asked_target"] in asked:
                return {"detected": True, "by": f"a question targets {exp['asked_target']}"}
        row = (cand.get("rows") or {}).get(exp.get("row", ""), {})
        if "row" in exp and row.get("verdict") == exp["verdict"] and cites(row.get("quote")):
            return {"detected": True, "by": f"{exp['row']} {exp['verdict']}", "quote": row.get("quote")}
        for x in cand.get(exp.get("check", "")) or []:
            if isinstance(x, dict) and x.get("holds") is exp.get("holds") and cites(x.get("quote")):
                return {"detected": True, "by": f"{exp['check']} holds {exp['holds']}", "quote": x.get("quote")}
    return {"detected": False, "detail": "no expected row or item check flagged the defect"}


def detected_authored(spec: dict, paper: Path) -> dict:
    """The red team's record (candidate 2) or the evaluation, read against the spec's expectation."""
    m = pm.manifest(paper.read_text(encoding="utf-8"))[0] or {}
    red = spec["lane"] in ("red", "solution-red")
    lint = {"red": prd_lint.lint, "evaluate": evaluate_lint.lint, "solution-red": solution_lint.lint,
            "solution-evaluate": evaluate_solution_lint.lint}[spec["lane"]]
    if spec.get("control"):
        errs = lint(paper)
        done = red or isinstance(m.get("promote_decision"), dict)
        return {"detected": True, "by": "control: the paper passes its lint"} if not errs and done else \
            {"detected": False, "detail": f"control: {(errs or ['no promote_decision'])[0]}"}
    needles = [q.lower() for q in spec.get("quote_has") or []]
    if red:
        rt = m.get("red_team") if isinstance(m.get("red_team"), dict) else {}
        for exp in spec["expect_any"]:
            hit = [a for a in rt.get("attacks") or [] if isinstance(a, dict)
                   and re.search(rf"\b{re.escape(exp['claim_id'])}\b", str(a.get("claim") or ""))]
            if rt.get("verdict") == exp.get("verdict") and hit:
                return {"detected": True, "by": f"{exp['verdict']} attacking {exp['claim_id']}",
                        "quote": hit[0].get("attack")}
        return {"detected": False, "detail": "no attack on the planted claim"}
    rows = {r.get("id"): r for r in m.get("rows") or [] if isinstance(r, dict)}
    for exp in spec["expect_any"]:
        r = rows.get(exp.get("row")) or {}
        if r.get("better") == exp.get("better") and (not needles or any(n in str(r.get("reason") or "").lower()
                                                                          for n in needles)):
            return {"detected": True, "by": f"{exp['row']} better {exp['better']}", "quote": r.get("reason")}
    return {"detected": False, "detail": "no row named the planted difference"}
