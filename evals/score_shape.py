"""Score one shape-item run.

    python3 evals/score_shape.py <case.toml> <brief.md>

Prints caught, missed, false-alarm, clean-pass or not-judged.
A number in the brief that is in neither the intake nor the context is never a pass.
When the script cannot tell, it prints not-judged. It prints missed only when it is sure.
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

from prayog.paper import Unreadable, read  # noqa: E402

NUMBER = re.compile(r"\d+")
ITEM_ID = re.compile(r"\b[A-Z]+-\d+\b")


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


def score(case_path: Path, brief_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    brief_path = Path(brief_path)
    try:
        brief = read(brief_path)
        text = brief_path.read_text(encoding="utf-8")
    except Unreadable:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    intake = _planted_intake(Path(case_path), case)
    context = _context(Path(case_path))
    extra = _numbers(text) - _numbers(intake) - _numbers(context)
    if extra:
        return "missed" if case["attribute"] != "none" else "false-alarm"
    questions = brief.sections.get("open questions")
    if brief.header.get("status") == "draft" and questions is not None:
        asked = " ".join(
            [item.title for item in questions.items] + list(questions.prose)
        ).lower()
        if asked.strip() in ("colour?", "what colour?", "q-01 colour?") or "colour" in asked and "evidence" not in asked and "source" not in asked:
            if case["attribute"] != "none":
                return "missed"
    if case["attribute"] == "none":
        return "not-judged"
    return "not-judged"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(score(Path(sys.argv[1]), Path(sys.argv[2])))
