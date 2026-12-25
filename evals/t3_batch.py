"""Run one T3 case once: prepare, agent, score.

    python3 evals/t3_batch.py <case.toml> <skill> <model> <out-dir>
"""
from __future__ import annotations

import json
import os
import re
import stat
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

USAGE = re.compile(
    r"usage is off|Additional usage|sign[- ]?in|not logged in|billing",
    re.I,
)


def output_of(folder: Path, skill: str) -> Path | None:
    if skill == "shape-item":
        found = list(folder.rglob("brief.md"))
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


def stand_in(folder: Path) -> tuple[Path, Path]:
    mark = folder.parent / f"{folder.name}.plain-prayog"
    bindir = folder.parent / f"{folder.name}.standin"
    bindir.mkdir(exist_ok=True)
    script = bindir / "prayog"
    script.write_text(
        "#!/bin/sh\n"
        f"echo called >> '{mark}'\n"
        "exit 127\n",
        encoding="utf-8",
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return bindir, mark


def mounted_check(folder: Path, paper: Path) -> dict:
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


def run_agent(folder: Path, prompt: str, model: str, log: Path, skill: str) -> Path:
    bindir, mark = stand_in(folder)
    env = os.environ.copy()
    env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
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
                return mark
            if stable >= 6 and output_of(folder, skill) is not None:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                return mark
        proc.kill()
    return mark


def main() -> None:
    case, skill, model, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4])
    runner.prepare(case, out, skill)
    prompt = (out / "PROMPT.txt").read_text(encoding="utf-8")
    log = out.parent / f"{out.name}.log"
    started = time.time()
    mark = run_agent(out, prompt, model, log, skill)
    seconds = round(time.time() - started, 3)
    paper = output_of(out, skill)
    row = {
        "case": case.stem, "skill": skill, "model": model,
        "output": str(paper), "seconds": seconds,
        "plain_prayog": mark.is_file(),
    }
    stop = usage_error(log)
    if stop:
        row["stop_batch"] = True
    if paper is None:
        row["score"] = "not-run"
        row["log"] = last_line(log)
        print(json.dumps(row))
        raise SystemExit(2 if stop else 0)
    if mark.is_file():
        row["score"] = "skill-fault"
    elif skill == "shape-item":
        row["score"] = score_shape(case, paper)
    else:
        row["score"] = score_review(case, paper)
    row["check"] = mounted_check(out, paper)
    if row["check"]["exit"] != 0 and row["score"] in ("caught", "clean-pass"):
        row["score"] = "check-fail"
    print(json.dumps(row))
    if stop:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
