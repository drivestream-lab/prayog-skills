"""Build a copy of the clean base with one case's fault planted in it.

    python3 evals/plant.py evals/prd/cases/prd-missing-party.toml /tmp/out

The copy in /tmp/out is what a reviewer is given. The case file says which attribute the fault
breaks, so the reviewer's findings can be scored. Never show the case file to the reviewer.
"""
from __future__ import annotations

import shutil
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(case_path: Path) -> dict:
    return tomllib.loads(Path(case_path).read_text(encoding="utf-8"))


def plant(case_path: Path, out: Path) -> Path:
    """Copy the base beside the case into `out`, apply the case, return the planted paper's path."""
    case_path = Path(case_path)
    case = load(case_path)
    if case.get("sample"):
        base = case_path.parent / "samples" / case["sample"]
    else:
        base = case_path.parent.parent / "base"
    out = Path(out)
    if out.exists():
        shutil.rmtree(out)
    shutil.copytree(base, out)
    for place in case.get("place") or []:
        dest = out / place["path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(place["text"], encoding="utf-8")
        if not dest.read_text(encoding="utf-8").endswith("\n"):
            dest.write_text(dest.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    matches = list(out.rglob(case["target"]))
    if len(matches) != 1:
        raise SystemExit(f"{case['id']}: expected one {case['target']} in the planted copy")
    target = matches[0]
    text = target.read_text(encoding="utf-8")
    for edit in case.get("edit", []):
        if text.count(edit["old"]) != 1:
            raise SystemExit(f"{case['id']}: the text to replace must occur exactly once in {case['target']}")
        text = text.replace(edit["old"], edit["new"])
    if case.get("pad_words"):
        text += "\n" + " ".join(["filler"] * case["pad_words"]) + "\n"
    target.write_text(text, encoding="utf-8")
    return target


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(plant(Path(sys.argv[1]), Path(sys.argv[2])))
