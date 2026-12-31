"""Score one case output.

    python3 evals/score.py <case.toml> <output>

Prints caught, missed, false-alarm, clean-pass, to-read, not-judged, not-run or missed.
A check fault is caught only when a finding quotes the place and has the right weight.
A must fix that comes back as a note is missed. An output that cannot be read is not-judged.
A paper a writer made is to-read when it can be read.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from prayog.paper import Unreadable, read  # noqa: E402


def _step(case: dict, path: Path) -> str:
    ident = str(case.get("id") or "")
    if ident.startswith(("make-", "check-", "settle-")):
        return ident.split("-", 1)[0]
    if path.name.endswith("-review.md"):
        if str(case.get("right") or "") in ("stands", "fix", "owner", "pass", "not-known"):
            return "settle"
        return "check"
    if case.get("quotes") or case.get("weight") or case.get("quote_has") or case.get("quote_has_all"):
        return "check"
    return "make"


def _sound(case: dict) -> bool:
    ident = str(case.get("id") or "")
    if ident.endswith("-sound"):
        return True
    if case.get("attribute") == "none" and not case.get("quotes"):
        return True
    return False


def _check(case: dict, path: Path) -> str:
    try:
        review = read(path)
    except Unreadable:
        return "not-judged"
    findings = review.sections.get("findings")
    items = findings.items if findings else []
    if _sound(case):
        if any((item.fields.get("Weight") or "").strip().lower() == "must fix" for item in items):
            return "false-alarm"
        verdict = str(review.header.get("verdict", "")).strip().lower()
        return "clean-pass" if verdict == "pass" else "false-alarm"
    quotes = list(case.get("quotes") or case.get("quote_has_all") or [])
    quote_only = []
    if case.get("quote_has"):
        quote_only.append(case["quote_has"])
    want = str(case.get("weight") or "must fix").strip().lower()
    rule_has = str(case.get("rule_has") or "")
    named_right = set()
    named_wrong = set()
    must_fix_elsewhere = False
    for item in items:
        quote = item.fields.get("Quote", "")
        weight = (item.fields.get("Weight") or "").strip().lower()
        hay = " ".join((item.title, quote, item.fields.get("Why", "")))
        hits = [needle for needle in quotes if needle and needle in hay]
        hits += [needle for needle in quote_only if needle and needle in quote]
        rule_ok = (not rule_has) or rule_has in (item.fields.get("Rule") or "")
        if hits and rule_ok:
            if weight == want:
                named_right.update(hits)
            else:
                named_wrong.update(hits)
        elif weight == "must fix":
            must_fix_elsewhere = True
    needed = set(quotes + quote_only)
    find = case.get("find") or ("all" if case.get("quote_has_all") else "any")
    if needed:
        if find == "all" and named_right == needed:
            return "caught"
        if find != "all" and named_right:
            return "caught"
        if named_wrong:
            return "missed"
        if named_right or must_fix_elsewhere:
            return "not-judged"
        return "missed"
    return "missed"


def _make(path: Path) -> str:
    try:
        read(path)
    except Unreadable:
        return "not-judged"
    return "to-read"


def _settle(case: dict, path: Path) -> str:
    try:
        review = read(path)
    except Unreadable:
        return "not-judged"
    want = str(case.get("right") or "").strip().lower()
    findings = review.sections.get("findings")
    items = findings.items if findings else []
    if want == "pass":
        if any((item.fields.get("Weight") or "").strip().lower() == "must fix"
               and (item.fields.get("Status") or "").strip().lower() == "open"
               for item in items):
            return "missed"
        return "caught"
    allowed = None
    if "stands or fix" in want:
        allowed = {"stands", "fix"}
    seen = False
    for item in items:
        weight = (item.fields.get("Weight") or "").strip().lower()
        if weight != "must fix":
            continue
        settled = (item.fields.get("Settled") or "").strip().lower()
        word = settled.split(":", 1)[0].strip()
        if allowed is not None:
            seen = True
            if word not in allowed:
                return "missed"
            continue
        status = (item.fields.get("Status") or "").strip().lower()
        if status != "open":
            continue
        return "caught" if word == want else "missed"
    if allowed is not None:
        return "caught" if seen else "missed"
    return "missed"


def score(case_path: Path, output_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    path = Path(output_path)
    step = _step(case, path)
    if step == "make":
        return _make(path)
    if step == "settle":
        return _settle(case, path)
    return _check(case, path)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
