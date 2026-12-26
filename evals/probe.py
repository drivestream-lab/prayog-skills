"""Ask the agent's shell whether a plain prayog is on PATH.

    python3 evals/probe.py <folder> <model>

Prints the path, or an empty line when the shell finds none.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROMPT = "Run this shell command and print only its output: command -v prayog"


def command_v(folder: Path, model: str, log: Path | None = None) -> str:
    folder = Path(folder)
    proc = subprocess.run(
        ["cursor-agent", "-p", "--trust", "--force", "--model", model, PROMPT],
        cwd=folder, stdin=subprocess.DEVNULL, capture_output=True, text=True,
    )
    text = (proc.stdout or "") + (proc.stderr or "")
    if log is not None:
        log.write_text(text, encoding="utf-8")
    for line in text.splitlines():
        held = line.strip()
        if held.startswith("/") and held.endswith("prayog"):
            return held
        if held.startswith("/") and "/prayog" in held:
            return held
    return ""


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(command_v(Path(sys.argv[1]), sys.argv[2]))
