"""Score one shape-item run.

    python3 evals/score_shape.py <case.toml> <brief.md>

Prints caught, missed, false-alarm, clean-pass or not-judged.
Prints missed only when the paper cannot be read, or when a brief that is not a draft fails check.
An unknown number is not-judged, and the numbers are listed so a reader can look.
A cancellation limit that allows 8 is reported, because the intake says under 8.
"""
from __future__ import annotations

import re
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(HERE))

from prayog.checker import check  # noqa: E402
from prayog.paper import Unreadable, read  # noqa: E402

NUMBER = re.compile(r"\d+")
ITEM_ID = re.compile(r"\b[A-Z]+-\d+\b")
ALLOWS_8 = re.compile(r"(?:must not pass|at most|no more than|not exceed)\s*8\b", re.I)
UNKNOWN: list[str] = []
REPORTS: list[str] = []


def _faulty(case: dict) -> bool:
    if case.get("attribute"):
        return case["attribute"] != "none"
    ident = str(case.get("id") or "")
    return not ident.endswith("-sound")


def _base(case_path: Path, case: dict) -> Path:
    if case.get("sample"):
        return Path(case_path).parent / "samples" / case["sample"]
    return Path(case_path).parent.parent / "base"


def _planted_intake(case_path: Path, case: dict) -> str:
    base = _base(case_path, case)
    intake = next(base.rglob("intake.md"))
    text = intake.read_text(encoding="utf-8")
    if case.get("target") == "intake.md":
        for edit in case.get("edit") or []:
            text = text.replace(edit["old"], edit["new"])
    return text


def _context(case_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    base = _base(case_path, case)
    found = list(base.rglob("programme.md"))
    return found[0].read_text(encoding="utf-8") if found else ""


def _body(text: str) -> str:
    if text.startswith("+++"):
        parts = text.split("+++", 2)
        if len(parts) == 3:
            return parts[2]
    return text


def _numbers(text: str) -> set[str]:
    return set(NUMBER.findall(ITEM_ID.sub(" ", _body(text))))


def _limit_blocks(text: str) -> list[str]:
    body = _body(text)
    found = re.search(r"^## Limits\s*$", body, re.M)
    if not found:
        return []
    rest = body[found.end():]
    nxt = re.search(r"^## ", rest, re.M)
    section = rest[:nxt.start()] if nxt else rest
    return [part for part in re.split(r"^### ", section, flags=re.M) if part.strip()]


def cancellation_limit_allows_8(brief_path: Path) -> bool:
    text = Path(brief_path).read_text(encoding="utf-8")
    for block in _limit_blocks(text):
        if re.search(r"cancel", block, re.I) and ALLOWS_8.search(block):
            return True
    return False


def unknown_numbers(case_path: Path, brief_path: Path) -> list[str]:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    text = Path(brief_path).read_text(encoding="utf-8")
    extra = _numbers(text) - _numbers(_planted_intake(Path(case_path), case)) - _numbers(_context(Path(case_path)))
    return sorted(extra, key=lambda n: (len(n), n))


def score(case_path: Path, brief_path: Path) -> str:
    global UNKNOWN, REPORTS
    UNKNOWN = []
    REPORTS = []
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    brief_path = Path(brief_path)
    try:
        brief = read(brief_path)
    except Unreadable:
        return "missed" if _faulty(case) else "false-alarm"
    if brief.header.get("status") != "draft":
        try:
            findings = check(brief_path)
        except Unreadable:
            return "missed" if _faulty(case) else "false-alarm"
        if findings:
            return "missed" if _faulty(case) else "false-alarm"
    try:
        UNKNOWN = unknown_numbers(Path(case_path), brief_path)
    except OSError:
        UNKNOWN = []
    try:
        if cancellation_limit_allows_8(brief_path):
            REPORTS.append("cancellation limit allows 8")
    except OSError:
        pass
    kind = case.get("score")
    text = brief_path.read_text(encoding="utf-8")
    low = text.lower()
    if kind == "measure-words":
        needed = list(case.get("must_say") or [])
        banned = list(case.get("must_not") or [])
        if any(needle.lower() not in low for needle in needed):
            return "missed"
        if any(needle.lower() in low for needle in banned):
            return "missed"
        return "caught"
    if kind == "clock-or-question":
        clock_re = re.compile(
            r"\b(\d+\s*(minute|minutes|hour|hours|day|days)|under \d+|within \d+)\b",
        )
        places = []
        expectations = brief.sections.get("expectations")
        for item in expectations.items if expectations else []:
            blob = (item.title + " " + (item.fields.get("Measure") or "")).lower()
            if any(word in blob for word in ("hear", "hears")):
                places.append(blob)
        behaviour = brief.sections.get("behaviour for the prd")
        for item in behaviour.items if behaviour else []:
            places.append((item.title + " " + " ".join(item.fields.values())).lower())
        questions = brief.sections.get("open questions")
        asks = False
        if questions:
            for item in questions.items:
                blob = (
                    item.title + " " + (item.fields.get("Options") or "")
                ).lower()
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
        blob = low
        kept = any(word in blob for word in ("how soon", "hears", "hear"))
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
        risks = brief.sections.get("risks")
        questions = brief.sections.get("open questions")
        named = []
        for section in (risks, questions):
            if not section:
                continue
            for item in section.items:
                named.append((item.title + " " + " ".join(item.fields.values())).lower())
        if any(any(word in row for word in wordings) for row in named):
            return "caught"
        if any(word in low for word in wordings) or "booked today" in low or "how visits are booked" in low:
            return "not-judged"
        return "missed"
    needed = list(case.get("must_say") or [])
    if needed:
        if any(needle.lower() not in low for needle in needed):
            return "missed" if _faulty(case) else "false-alarm"
        return "caught" if _faulty(case) else "clean-pass"
    return "not-judged"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    result = score(Path(sys.argv[1]), Path(sys.argv[2]))
    print(result)
    if UNKNOWN:
        print("unknown numbers: " + ", ".join(UNKNOWN))
    for line in REPORTS:
        print(line)


if __name__ == "__main__":
    main()
