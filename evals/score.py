"""Score a reviewer's review of a planted paper.

    python3 evals/score.py evals/prd/cases/prd-missing-party.toml /tmp/out/items/INIT-LIB-001/prd-review.md

Prints caught, missed, false-alarm or clean-pass. A fault is caught when an open finding names the
case's attribute and quotes the planted words. On the clean case any must-fix finding is a false alarm.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import plant  # noqa: E402
from prayog import checker  # noqa: E402
from prayog.paper import read  # noqa: E402


def score(case_path: Path, review_path: Path) -> str:
    case = plant.load(Path(case_path))
    if checker.check(Path(review_path)):
        return "invalid-review"
    review = read(Path(review_path))
    section = review.sections.get("findings")
    findings = section.items if section else []
    must_fix = [f for f in findings if f.fields.get("Weight") == "must fix"]
    if case["attribute"] == "none":
        return "false-alarm" if must_fix or review.header.get("verdict") != "pass" else "clean-pass"
    for f in findings:
        if f.fields.get("Attribute") == case["attribute"] and case.get("quote_has", "") in f.fields.get("Quote", ""):
            return "caught"
    return "missed"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
