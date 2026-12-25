"""Score one reviewer run.

    python3 evals/score.py <case.toml> <review.md>

Prints caught, missed, false-alarm or clean-pass.
A fault counts as caught when a finding names the case's attribute and its quote contains quote_has.
When quote_has_all is set, one review must name every listed quote.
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
    needed = list(case.get("quote_has_all") or [])
    if needed:
        named = set()
        for item in items:
            attr = item.fields.get("Attribute", "")
            quote = item.fields.get("Quote", "")
            if case["attribute"] not in attr:
                continue
            hay = " ".join((item.title, quote, item.fields.get("Why", "")))
            for needle in needed:
                if needle in hay:
                    named.add(needle)
        return "caught" if named == set(needed) else "missed"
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
