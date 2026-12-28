"""Send a case's reply into the same writer session.

    python3 evals/person_reply.py <case.toml> <work-dir> <model>
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import run as runner  # noqa: E402

SESSION = re.compile(r'"session_id"\s*:\s*"([^"]+)"')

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
        ["cursor-agent", "-p", "--trust", "--force", "--output-format", "json", "--model", model, prompt_for(False)],
        cwd=work,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    )


def start_understanding(work: Path, model: str) -> subprocess.Popen:
    return subprocess.Popen(
        ["cursor-agent", "-p", "--trust", "--force", "--output-format", "json", "--model", model, prompt_for(True)],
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


def session_of(text: str) -> str:
    raw = (text or "").strip()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        data = None
    if isinstance(data, dict):
        for key in ("session_id", "sessionId", "session"):
            if data.get(key):
                return str(data[key])
    match = SESSION.search(raw)
    if match:
        return match.group(1)
    raise SystemExit("the writer printed no session id")


def main() -> int:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    case_path = Path(sys.argv[1])
    work = Path(sys.argv[2])
    model = sys.argv[3]
    runner.prepare(case_path, work, "shape-item")
    started = start(work, model)
    out, _ = started.communicate()
    session = session_of(out or "")
    reply = reply_for(case_path)
    resumed = resume(work, model, session, reply)
    print(USAGE)
    print(json.dumps({
        "work": str(work),
        "model": model,
        "session": session,
        "reply": reply,
        "written": True,
        "run": True,
        "resume_code": resumed.returncode,
    }))
    return 0 if resumed.returncode == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
