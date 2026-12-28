"""Score one settle-paper run.

    python3 evals/score_settle.py <case.toml> <review.md>

Prints right or wrong. Compares only the first word of Settled on the open must-fix finding.
Whether the reason holds is read by a person.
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
    want = str(case.get("right") or "").strip().lower()
    try:
        review = read(Path(review_path))
    except Unreadable:
        return "wrong"
    findings = review.sections.get("findings")
    items = findings.items if findings else []
    for item in items:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        if weight != "must fix" or status != "open":
            continue
        settled = (item.fields.get("Settled") or "").strip().lower()
        word = settled.split(":", 1)[0].strip()
        return "right" if word == want else "wrong"
    return "wrong"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
