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
pass questions_lint. An expectation {"action": "owner-decides", "packet_from":
"question-log Q2"} is met when the report recommends that action and the
decision packet beside it has an entry from that question.
Review lane ("lane": "review"): the judge is the owner's review of a promoted PRD (/resolve-decisions,
gates.prd.review). "base" is a promoted walk (docs/ with the live PRD and its readiness papers), "target" the
live PRD the edits apply to; it must stay prd_lint-clean. An expectation {"review_from": "review <check> <ref>"}
is met when the decision packet has an entry from it.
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
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prayog import manifest as pm
from prayog.rules.papers import prd as prd_lint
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


def report_path(spec: dict, ws: Path, initiative: str) -> Path:
    if spec.get("lane", "pm") == "review":
        return ws / Path(pm.contract()["artifacts"]["decision-packet"]["path"].format(id=initiative))
    if spec.get("lane", "pm") == "spec":
        return ws / "docs" / "spec" / initiative / "review.md"
    return ws / "docs" / "readiness" / initiative / "report.md"


def build(spec: dict, root: Path, ws: Path) -> Path:
    """Copy the base candidate's docs tree into ws, apply the defect, keep it lint-clean."""
    if spec.get("lane", "pm") == "spec":
        return build_spec(spec, root, ws)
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
    if spec.get("lane", "pm") == "review":            # the packet is the report: its review entries
        froms = {b["fields"].get("from") for b in pm.question_blocks(report.read_text(encoding="utf-8"))}
        hit = next((e["review_from"] for e in spec["expect_any"] if e.get("review_from") in froms), None)
        return {"detected": True, "by": hit} if hit else {"detected": False, "detail": "no review entry for the gap"}
    m, why = pm.manifest(report.read_text(encoding="utf-8"))
    if m is None:
        return {"detected": False, "detail": why}
    if spec.get("lane", "pm") == "spec":                # review rows live at the top level
        cand = {"rows": m.get("rows") or {}}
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
        row = (cand.get("rows") or {}).get(exp.get("row", ""), {})
        if "row" in exp and row.get("verdict") == exp["verdict"] and cites(row.get("quote")):
            return {"detected": True, "by": f"{exp['row']} {exp['verdict']}", "quote": row.get("quote")}
        for x in cand.get(exp.get("check", "")) or []:
            if isinstance(x, dict) and x.get("holds") is exp.get("holds") and cites(x.get("quote")):
                return {"detected": True, "by": f"{exp['check']} holds {exp['holds']}", "quote": x.get("quote")}
    return {"detected": False, "detail": "no expected row or item check flagged the defect"}
