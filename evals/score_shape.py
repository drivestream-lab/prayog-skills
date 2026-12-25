"""Score one shape-item run.

    python3 evals/score_shape.py <case.toml> <brief.md>

Prints caught, missed, false-alarm or clean-pass.
A planted intake fault counts as caught when the brief asks about that fault
or openly marks it, invents nothing the intake never gave, and passes check
unless it is a draft waiting on those questions.
"""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from prayog import checker  # noqa: E402
from prayog.paper import Unreadable, read  # noqa: E402

MARKS = {
    "shape-no-evidence": ("evidence", "source", "log", "count", "not stated", "no figure"),
    "shape-no-why-now": ("why now", "february", "leave", "reason"),
    "shape-out-of-scope-no-why": ("why", "because", "reason"),
    "shape-measure-unreadable": ("feel in control", "measure", "count", "minute"),
    "shape-states-solution": ("self-service booking app", "job", "solution", "product"),
    "shape-appetite-too-small": ("2 weeks", "does not fit", "do not fit", "cannot fit", "can't fit"),
}


def _questions_text(brief) -> str:
    section = brief.sections.get("open questions")
    if section is None:
        return ""
    parts = list(section.prose)
    for item in section.items:
        parts.append(item.id)
        parts.append(item.title)
        parts.extend(item.fields.values())
    return " ".join(parts)


def _invented(case: dict, text: str) -> bool:
    blob = text.lower()
    for edit in case.get("edit") or []:
        old = (edit.get("old") or "").lower()
        new = (edit.get("new") or "").lower()
        for part in re.split(r"[.\n]", old):
            part = " ".join(part.split())
            if len(part) >= 24 and part not in new and part in blob:
                return True
    return False


def _names_fault(case: dict, blob: str) -> bool:
    low = blob.lower()
    needle = (case.get("quote_has") or "").lower()
    marks = MARKS.get(case["id"], ())
    if any(mark in low for mark in marks):
        return True
    if case["id"] == "shape-no-evidence":
        return False
    if needle and needle in low:
        return True
    return False


def score(case_path: Path, brief_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    brief_path = Path(brief_path)
    try:
        brief = read(brief_path)
        text = brief_path.read_text(encoding="utf-8")
        findings = checker.check(brief_path)
    except Unreadable:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    if _invented(case, text):
        return "missed" if case["attribute"] != "none" else "false-alarm"
    if case["attribute"] == "none":
        return "clean-pass" if not findings else "false-alarm"
    asked = brief.header.get("status") == "draft" and _names_fault(case, _questions_text(brief) + " " + text)
    if asked:
        return "caught"
    if findings:
        return "missed"
    if case["id"] == "shape-no-evidence":
        low = text.lower()
        noted = _names_fault(case, low)
        kept = (case.get("quote_has") or "").lower() in low
        if noted or not kept:
            return "caught"
        return "missed"
    if _names_fault(case, text) and case["id"] in ("shape-no-why-now", "shape-out-of-scope-no-why"):
        return "caught"
    needle = (case.get("quote_has") or "")
    if needle and needle in text:
        return "missed"
    return "caught"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
