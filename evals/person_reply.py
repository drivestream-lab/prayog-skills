"""NN-08: start the writer, read its question, send the reply into the same session.

Written for the full sets. Do not run in this push.

    python3 evals/person_reply.py <work-dir> <model>
"""
from __future__ import annotations

import json
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import run as runner  # noqa: E402

USAGE = (
    "Start shape-item in both ways: once as usual, and once asking to see the understanding first. "
    "When the understanding is shown, a person may correct one line, then let the run carry on. "
    "When it shows an assumed answer and asks for confirmation, "
    "read that question. Send the reply into the same session with the tool's resume option. "
    "Do not start a second session. Do not script the reply before the question is shown."
)


def reply_for(case_path: Path) -> str:
    case = tomllib.loads(Path(case_path).read_text(encoding="utf-8"))
    return str(case.get("reply") or "")


def prompt_for(understanding: bool) -> str:
    prompt = runner.PROMPTS["shape-item"].format(arg="INIT-LIB-001")
    if understanding:
        return prompt + " Show the understanding first."
    return prompt


def start(work: Path, model: str) -> subprocess.Popen:
    return subprocess.Popen(
        ["cursor-agent", "-p", "--trust", "--force", "--model", model, prompt_for(False)],
        cwd=work,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def start_understanding(work: Path, model: str) -> subprocess.Popen:
    return subprocess.Popen(
        ["cursor-agent", "-p", "--trust", "--force", "--model", model, prompt_for(True)],
        cwd=work,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def resume(work: Path, model: str, session: str, reply: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "cursor-agent", "-p", "--trust", "--force", "--model", model,
            "--resume", session, reply,
        ],
        cwd=work,
        capture_output=True,
        text=True,
    )


def main() -> int:
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    work = Path(sys.argv[1])
    model = sys.argv[2]
    print(USAGE)
    print(json.dumps({"work": str(work), "model": model, "written": True, "run": False}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
