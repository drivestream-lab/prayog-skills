"""Score one shape-item run.

    python3 evals/score_shape.py <case.toml> <brief.md>

Prints caught, missed, false-alarm, clean-pass or not-judged.
Prints missed only when the paper cannot be read, or when a brief that is not a draft fails check.
An unknown number is not-judged, and the numbers are listed so a reader can look.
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
UNKNOWN: list[str] = []


def _planted_intake(case_path: Path, case: dict) -> str:
    base = Path(case_path).parent.parent / "base"
    intake = next(base.rglob("intake.md"))
    text = intake.read_text(encoding="utf-8")
    if case.get("target") == "intake.md":
        for edit in case.get("edit") or []:
            text = text.replace(edit["old"], edit["new"])
    return text


def _context(case_path: Path) -> str:
    base = Path(case_path).parent.parent / "base"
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


def unknown_numbers(case_path: Path, brief_path: Path) -> list[str]:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    text = Path(brief_path).read_text(encoding="utf-8")
    extra = _numbers(text) - _numbers(_planted_intake(Path(case_path), case)) - _numbers(_context(Path(case_path)))
    return sorted(extra, key=lambda n: (len(n), n))


def score(case_path: Path, brief_path: Path) -> str:
    global UNKNOWN
    UNKNOWN = []
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    brief_path = Path(brief_path)
    try:
        brief = read(brief_path)
    except Unreadable:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    if brief.header.get("status") != "draft":
        try:
            findings = check(brief_path)
        except Unreadable:
            return "missed" if case["attribute"] != "none" else "false-alarm"
        if findings:
            return "missed" if case["attribute"] != "none" else "false-alarm"
    try:
        UNKNOWN = unknown_numbers(Path(case_path), brief_path)
    except OSError:
        UNKNOWN = []
    return "not-judged"


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    result = score(Path(sys.argv[1]), Path(sys.argv[2]))
    print(result)
    if UNKNOWN:
        print("unknown numbers: " + ", ".join(UNKNOWN))


if __name__ == "__main__":
    main()
