"""Score one reviewer run.

    python3 evals/score.py <case.toml> <review.md>

Prints caught, missed, false-alarm, clean-pass or not-judged.
A fault counts as caught when a finding's quote contains quote_has, under any attribute.
When quote_has_all is set, one review must name every listed quote.
When a finding has the right attribute but the words do not match, the score is not-judged.
A clean paper is clean-pass when the verdict is pass. Notes are allowed.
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
        verdict = str(review.header.get("verdict", "")).strip().lower()
        return "clean-pass" if verdict == "pass" else "false-alarm"
    rule_has = case.get("rule_has")
    if rule_has:
        want_weight = str(case.get("weight") or "note").strip().lower()
        saw_attribute = False
        for item in items:
            attr = item.fields.get("Attribute", "")
            weight = item.fields.get("Weight", "").strip().lower()
            rule = item.fields.get("Rule", "")
            if case["attribute"] in attr:
                saw_attribute = True
            if weight == want_weight and rule_has in rule:
                return "caught"
        return "not-judged" if saw_attribute else "missed"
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
        if named == set(needed):
            return "caught"
        if any(case["attribute"] in item.fields.get("Attribute", "") for item in items):
            return "not-judged"
        return "missed"
    needle = case.get("quote_has", "")
    saw_attribute = False
    for item in items:
        attr = item.fields.get("Attribute", "")
        quote = item.fields.get("Quote", "")
        if needle and needle in quote:
            return "caught"
        if case["attribute"] in attr:
            saw_attribute = True
    return "not-judged" if saw_attribute else "missed"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
