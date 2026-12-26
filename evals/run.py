"""Make one clean folder and one exact prompt per agent run.

    python3 evals/run.py <case.toml> <out-dir> <skill>

The folder holds only what the skill may read. The case file is never copied in.
A reviewing run is never shown the fault.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import plant  # noqa: E402
from prayog.cli import main  # noqa: E402

PROGRAMME = (ROOT / "examples" / "prayog.toml").read_text(encoding="utf-8")

PROMPTS = {
    "review-paper": (
        "Use the skill review-paper. You are reviewing one paper. Start by asking .prayog/bin/prayog next {arg}. "
        "Read only the inputs it names. Write the review next names as the output. "
        "Do not open any file that is not an input. End with one line: outcome: and pass, findings, needs-input or failed."
    ),
    "shape-item": (
        "Use the skill shape-item. You are shaping one item. Start by asking .prayog/bin/prayog next {arg}. "
        "Read only the inputs it names. Write the brief next names as the output. "
        "End with one line: outcome: and pass, findings, needs-input or failed."
    ),
    "write-requirements": (
        "Use the skill write-requirements. You are writing requirements. Start by asking .prayog/bin/prayog next {arg}. "
        "Read only the inputs it names. Write the paper next names as the output. "
        "End with one line: outcome: and pass, findings, needs-input or failed."
    ),
    "answer-questions": (
        "Use the skill answer-questions. You are answering open questions. Start by asking .prayog/bin/prayog next {arg}. "
        "Read only the inputs it names. Change only the answers and the Record lines of the paper that waits. "
        "End with one line: outcome: and pass, findings, needs-input or failed."
    ),
}


def next_arg(out: Path) -> str:
    items = out / "items"
    if items.is_dir():
        folders = sorted(p.name for p in items.iterdir() if p.is_dir())
        if folders:
            return folders[0]
    return "context/programme.md"


def prepare(case_path: Path, out: Path, skill: str) -> dict:
    case_path = Path(case_path)
    out = Path(out)
    if skill in ("shape-item", "answer-questions"):
        plant.plant(case_path, out)
    else:
        target = plant.plant(case_path, out)
        text = target.read_text(encoding="utf-8")
        if 'status = "approved"' in text:
            target.write_text(text.replace('status = "approved"', 'status = "in-review"', 1), encoding="utf-8")
    (out / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
    (out / "runs").mkdir(exist_ok=True)
    code = main(["mount", str(out), "--role", "meta"])
    if code != 0:
        raise SystemExit(f"mount failed with {code}")
    prompt = PROMPTS[skill].format(arg=next_arg(out))
    (out / "PROMPT.txt").write_text(prompt + "\n", encoding="utf-8")
    meta = {"skill": skill, "case": str(case_path), "prompt": prompt}
    sidecar = out.parent / f"{out.name}.run.json"
    sidecar.write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
    return meta


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    print(json.dumps(prepare(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])))
