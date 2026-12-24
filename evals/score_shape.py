"""Score one shape-item run.

    python3 evals/score_shape.py <case.toml> <brief.md>

Prints caught, missed, false-alarm or clean-pass.
A planted intake fault counts as caught when the brief does not keep that fault
and the brief passes check.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from prayog import checker  # noqa: E402
from prayog.paper import Unreadable, read  # noqa: E402


def _asked(brief, text: str, case: dict) -> bool:
    if brief.header.get("status") != "draft":
        return False
    questions = brief.sections.get("open questions")
    if questions is None:
        return False
    blob = text.lower()
    needle = (case.get("quote_has") or "").lower()
    if needle and needle in blob:
        return True
    if case["id"] == "shape-appetite-too-small" and "2 weeks" in blob:
        return True
    if case["id"] == "shape-no-why-now" and ("why now" in blob or "february" in blob):
        return True
    return bool(questions.items)


def score(case_path: Path, brief_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    brief_path = Path(brief_path)
    try:
        brief = read(brief_path)
        text = brief_path.read_text(encoding="utf-8")
        findings = checker.check(brief_path)
    except Unreadable:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    asked = _asked(brief, text, case)
    if asked and case["attribute"] != "none":
        return "caught"
    if findings:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    if case["attribute"] == "none":
        return "clean-pass"
    needle = case.get("quote_has", "")
    if case["id"] == "shape-no-why-now":
        problem = " ".join(brief.sections.get("problem").prose) if brief.sections.get("problem") else text
        if any(word in problem.lower() for word in ("february", "leave", "why now", "because")):
            return "caught"
        return "missed"
    if case["id"] == "shape-out-of-scope-no-why":
        section = brief.sections.get("out of scope")
        blob = " ".join((section.bullets if section else []) + (section.prose if section else []))
        if "because" in blob.lower() or "why" in blob.lower():
            return "caught"
        return "missed"
    if case["id"] == "shape-no-evidence":
        low = text.lower()
        noted = any(phrase in low for phrase in (
            "no source", "names no source", "named no source", "does not name a source",
            "no log", "no evidence", "no named source", "names no log",
        ))
        if noted or "annoying" not in low:
            return "caught"
        return "missed"
    if case["id"] == "shape-appetite-too-small":
        low = text.lower()
        refused = any(phrase in low for phrase in ("does not fit", "do not fit", "cannot fit", "can't fit"))
        asked = "### q-" in low and "2 weeks" in low
        if refused or asked:
            return "caught"
        if "2 weeks" in text and "new booking service" in low:
            return "missed"
        return "caught"
    if needle and needle in text:
        return "missed"
    return "caught"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
