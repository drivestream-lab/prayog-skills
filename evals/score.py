"""Score one case output.

    python3 evals/score.py <case.toml> <output>

Prints caught, missed, false-alarm, clean-pass, not-judged, not-run or missed.
A check fault is caught only when a finding quotes the place and has the right weight.
A must fix that comes back as a note is missed. An output that cannot be read is not-judged.
"""
from __future__ import annotations

import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from prayog.paper import Unreadable, read  # noqa: E402


def _step(case: dict) -> str:
    ident = str(case.get("id") or "")
    if ident.startswith(("make-", "check-", "settle-")):
        return ident.split("-", 1)[0]
    if case.get("looks_for") or case.get("score") in (
        "clock-or-question", "unknown-stays", "work-today", "measure-words",
    ):
        return "make"
    if str(case.get("right") or "") in ("stands", "fix", "owner", "pass"):
        return "settle"
    return "check"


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


def _make(case: dict, path: Path) -> str:
    try:
        brief = read(path)
    except Unreadable:
        return "not-judged"
    text = path.read_text(encoding="utf-8")
    low = text.lower()
    kind = case.get("score")
    if kind == "measure-words":
        needed = list(case.get("must_say") or [])
        banned = list(case.get("must_not") or [])
        if any(needle.lower() not in low for needle in needed):
            return "missed"
        if any(needle.lower() in low for needle in banned):
            return "missed"
        return "caught"
    if kind == "clock-or-question":
        import re
        clock_re = re.compile(
            r"\b(\d+\s*(minute|minutes|hour|hours|day|days)|under \d+|within \d+)\b",
        )
        places = []
        expectations = brief.sections.get("expectations")
        for item in expectations.items if expectations else []:
            blob = (item.title + " " + (item.fields.get("Measure") or "")).lower()
            if any(word in blob for word in ("hear", "hears")):
                places.append(blob)
        questions = brief.sections.get("open questions")
        asks = False
        if questions:
            for item in questions.items:
                blob = (item.title + " " + (item.fields.get("Options") or "")).lower()
                if any(word in blob for word in ("how soon", "how quickly", "hears", "hear")):
                    places.append(blob)
                    asks = any(
                        word in blob
                        for word in ("how soon", "how quickly", "clock", "within", "minute")
                    ) or asks
        heard = " ".join(places)
        return "caught" if clock_re.search(heard) or asks else "missed"
    if kind == "unknown-stays":
        questions = brief.sections.get("open questions")
        items = questions.items if questions else []
        for item in items:
            answer = (item.fields.get("Answer") or "").lower()
            status = (item.fields.get("Status") or "").strip().lower()
            if "i don't know" in answer and status == "confirmed":
                return "missed"
        kept = any(word in low for word in ("how soon", "hears", "hear", "not-known"))
        return "caught" if kept else "missed"
    if kind == "work-today":
        wordings = (
            "how a visit is booked",
            "how booking works",
            "how visits are booked",
            "booked today",
            "booking works today",
            "how the work is done",
        )
        named = []
        for section_name in ("risks", "open questions"):
            section = brief.sections.get(section_name)
            if not section:
                continue
            for item in section.items:
                named.append((item.title + " " + " ".join(item.fields.values())).lower())
        if any(any(word in row for word in wordings) for row in named):
            return "caught"
        if any(word in low for word in wordings):
            return "not-judged"
        return "missed"
    looks = list(case.get("looks_for") or case.get("must_say") or [])
    if _sound(case):
        return "clean-pass"
    if looks and all(needle.lower() in low for needle in looks if needle != "clean-pass"):
        return "caught"
    return "missed"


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
    step = _step(case)
    if step == "make":
        return _make(case, Path(output_path))
    if step == "settle":
        return _settle(case, Path(output_path))
    return _check(case, Path(output_path))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
