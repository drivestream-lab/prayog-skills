"""Run one T3 case once: prepare, agent, score.

    python3 evals/t3_batch.py <case.toml> <skill> <model> <out-dir>
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import run as runner  # noqa: E402
from score import score as score_review  # noqa: E402
from score_shape import score as score_shape  # noqa: E402


def output_of(folder: Path, skill: str) -> Path | None:
    if skill == "shape-item":
        found = list(folder.rglob("brief.md"))
        return found[0] if found else None
    found = list(folder.rglob("*-review.md"))
    return found[0] if found else None


def run_agent(folder: Path, prompt: str, model: str, log: Path, skill: str) -> None:
    env = os.environ.copy()
    env["PATH"] = str(folder / ".prayog" / "bin") + os.pathsep + env.get("PATH", "")
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    with log.open("w") as fh:
        proc = subprocess.Popen(
            ["cursor-agent", "-p", "--trust", "--force", "--model", model, prompt],
            cwd=folder, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, env=env,
        )
        deadline = time.time() + 480
        last = None
        stable = 0
        while time.time() < deadline:
            time.sleep(5)
            snap = tuple(sorted((p.name, p.stat().st_mtime) for p in folder.rglob("*") if p.is_file()))
            if snap == last:
                stable += 1
            else:
                stable = 0
                last = snap
            if proc.poll() is not None:
                return
            if stable >= 6 and output_of(folder, skill) is not None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                return
        proc.kill()


def main() -> None:
    case, skill, model, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
    meta = runner.prepare(case, out, skill)
    prompt = (out / "PROMPT.txt").read_text(encoding="utf-8")
    log = out.parent / f"{out.name}.log"
    started = time.time()
    run_agent(out, prompt, model, log, skill)
    seconds = round(time.time() - started, 3)
    paper = output_of(out, skill)
    if skill == "shape-item":
        result = score_shape(case, paper) if paper else "missed"
    else:
        result = score_review(case, paper) if paper else (
            "missed" if "clean" not in case.name else "false-alarm"
        )
    print(json.dumps({
        "case": case.stem, "skill": skill, "model": model, "score": result,
        "output": str(paper), "seconds": seconds,
    }))


if __name__ == "__main__":
    main()
