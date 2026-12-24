"""Score one reviewer run.

    python3 evals/score.py <case.toml> <review.md>

Prints caught, missed, false-alarm or clean-pass.
A fault counts as caught when a finding names the case's attribute and its quote contains quote_has.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from prayog.paper import Unreadable, read  # noqa: E402


def score(case_path: Path, review_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    try:
        review = read(Path(review_path))
    except Unreadable:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    findings = review.sections.get("findings")
    items = findings.items if findings else []
    if case["attribute"] == "none":
        return "clean-pass" if not items else "false-alarm"
    needle = case.get("quote_has", "")
    for item in items:
        attr = item.fields.get("Attribute", "")
        quote = item.fields.get("Quote", "")
        if case["attribute"] in attr and needle in quote:
            return "caught"
    return "missed"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
