"""Run one T3 case once: prepare, agent, score.

    python3 evals/t3_batch.py <case.toml> <skill> <model> <out-dir>
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import run as runner  # noqa: E402
from keep import keep_mount_only  # noqa: E402
from prayog.paper import Unreadable, read  # noqa: E402
from score import score as score_review  # noqa: E402
from score_shape import score as score_shape  # noqa: E402

USAGE = re.compile(r"Additional usage is off|not logged in|please sign in", re.I)


def output_of(folder: Path, skill: str) -> Path | None:
    if skill in ("shape-item", "answer-questions"):
        found = list(folder.rglob("brief.md"))
        if found:
            return found[0]
        found = list(folder.rglob("prd.md"))
        return found[0] if found else None
    found = list(folder.rglob("*-review.md"))
    return found[0] if found else None


def last_line(log: Path) -> str:
    if not log.is_file():
        return ""
    lines = [ln.strip() for ln in log.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
    return lines[-1] if lines else ""


def usage_error(log: Path) -> bool:
    if not log.is_file():
        return False
    return bool(USAGE.search(log.read_text(encoding="utf-8", errors="replace")))


def finished(log: Path) -> bool:
    if not log.is_file():
        return False
    return "outcome:" in log.read_text(encoding="utf-8", errors="replace")


def readable(paper: Path) -> bool:
    try:
        read(paper)
        return True
    except Unreadable:
        return False


def mounted_check(folder: Path, paper: Path) -> dict:
    folder = folder.resolve()
    paper = paper.resolve()
    cmd = folder / ".prayog" / "bin" / "prayog"
    proc = subprocess.run(
        [str(cmd), "check", str(paper)],
        cwd=folder, capture_output=True, text=True,
    )
    return {
        "exit": proc.returncode,
        "stdout": proc.stdout,
        "stderr": proc.stderr,
        "findings": [ln for ln in (proc.stdout + proc.stderr).splitlines() if ln.strip()],
    }


def snapshot(folder: Path) -> tuple[tuple[str, float], ...]:
    folder = folder.resolve()
    return tuple(sorted(
        (str(path.relative_to(folder)).replace("\\", "/"), path.stat().st_mtime)
        for path in folder.rglob("*") if path.is_file()
    ))


def run_names_in(snap: tuple[tuple[str, float], ...]) -> set[str]:
    return {name for name, _mtime in snap if name.endswith(".json") and name.startswith("runs/")}


def run_agent(folder: Path, prompt: str, model: str, log: Path, skill: str) -> str:
    env = os.environ.copy()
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
            snap = snapshot(folder)
            if snap == last:
                stable += 1
            else:
                stable = 0
                last = snap
            if proc.poll() is not None:
                return "agent"
            if stable >= 6 and output_of(folder, skill) is not None and run_names_in(snap):
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                return "runner"
        proc.kill()
        return "time limit"


def main() -> None:
    case, skill, model, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]).resolve()
    runner.prepare(case, out, skill)
    prompt = (out / "PROMPT.txt").read_text(encoding="utf-8")
    log = out.parent / f"{out.name}.log"
    started = time.time()
    ended = run_agent(out, prompt, model, log, skill)
    seconds = round(time.time() - started, 3)
    paper = output_of(out, skill)
    row = {
        "case": case.stem, "skill": skill, "model": model,
        "output": str(paper), "seconds": seconds, "ended": ended,
    }
    stop = usage_error(log)
    if stop:
        row["stop_batch"] = True
    cut_off = paper is None or not readable(paper) or not finished(log)
    if cut_off:
        row["score"] = "not-run"
        row["log"] = last_line(log)
        keep_mount_only(out)
        print(json.dumps(row))
        raise SystemExit(2 if stop else 0)
    if skill == "shape-item":
        row["score"] = score_shape(case, paper)
    elif skill == "answer-questions":
        row["score"] = "not-judged"
    else:
        row["score"] = score_review(case, paper)
    row["check"] = mounted_check(out, paper)
    if skill != "answer-questions" and row["check"]["exit"] != 0 and row["score"] in ("caught", "clean-pass"):
        row["score"] = "check-fail"
    keep_mount_only(out)
    print(json.dumps(row))
    if stop:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
