"""Run the product-lane chain from intake, started only from next.

    python3 evals/chain.py <out-dir> <model>

The runner may write a scripted sponsor answer into a question's Answer field.
It does not edit any other paper text. It lists each answer it gave.
"""
from __future__ import annotations

import datetime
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

from keep import keep_mount_only  # noqa: E402
from prayog import formats  # noqa: E402
from prayog.paper import Unreadable, read  # noqa: E402
from probe import command_v  # noqa: E402
from t3_batch import mounted_check, run_names_in, snapshot, usage_error  # noqa: E402

ITEM = "INIT-LIB-001"
INTAKE = (HERE / "shape" / "base" / "items" / ITEM / "intake.md").read_text(encoding="utf-8")
CONTEXT = (HERE / "shape" / "base" / "context" / "programme.md").read_text(encoding="utf-8")
PROGRAMME = (ROOT / "examples" / "prayog.toml").read_text(encoding="utf-8")
REC = re.compile(r"\*\*Recommendation:\*\*\s*(.+)")
OWNER = re.compile(r"\*\*Owner:\*\*\s*(.+)")
HEAD = re.compile(r"^### (\S+)\b")
OPTION = re.compile(r"\(([a-d])\)", re.I)


def prayog(cwd: Path, *args: str) -> subprocess.CompletedProcess:
    cwd = cwd.resolve()
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [str(cwd / ".prayog" / "bin" / "prayog"), *args],
        cwd=cwd, capture_output=True, text=True, env=env,
    )


def prepare(out: Path) -> None:
    if out.exists():
        subprocess.run(["rm", "-rf", str(out)], check=True)
    out.mkdir(parents=True)
    (out / "items" / ITEM).mkdir(parents=True)
    (out / "context").mkdir()
    (out / "runs").mkdir()
    (out / "items" / ITEM / "intake.md").write_text(INTAKE, encoding="utf-8")
    (out / "context" / "programme.md").write_text(CONTEXT, encoding="utf-8")
    (out / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
    subprocess.run(["git", "init"], cwd=out, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.name", "chain"], cwd=out, check=True, capture_output=True)
    subprocess.run(["git", "config", "user.email", "chain@example.com"], cwd=out, check=True, capture_output=True)
    code = subprocess.run(
        [str(ROOT / "bin" / "prayog"), "mount", str(out), "--role", "meta"],
        cwd=ROOT, capture_output=True, text=True,
    )
    if code.returncode != 0:
        raise SystemExit(code.stderr or code.stdout)


def _option(text: str) -> str:
    match = OPTION.search(text or "")
    return f"({match.group(1).lower()})" if match else text.strip()


def _questions_title(paper: Path) -> str:
    try:
        kind = read(paper).header.get("paper")
        return formats.section_title(formats.load(kind), "questions")
    except (Unreadable, Exception):
        return "Open questions"


def fill_answers(paper: Path) -> list[str]:
    text = paper.read_text(encoding="utf-8")
    lines = text.splitlines()
    answers = []
    current = None
    rec = None
    owner = None
    out = []
    i = 0
    today = datetime.date.today().isoformat()
    in_questions = False
    questions_title = _questions_title(paper)
    while i < len(lines):
        line = lines[i]
        if line.startswith("## "):
            in_questions = line[3:].strip() == questions_title
            current = None
        head = HEAD.match(line) if in_questions else None
        if head:
            current = head.group(1)
            rec = None
            owner = None
        own = OWNER.search(line)
        if own and current:
            owner = own.group(1).strip()
        match = REC.search(line)
        if match and current:
            rec = match.group(1).strip()
        out.append(line)
        if current and rec and line.startswith("- **Recommendation:**"):
            nxt = lines[i + 1] if i + 1 < len(lines) else ""
            if not nxt.startswith("- **Answer:**"):
                written = (
                    f"{_option(rec)}. Answered by {owner or 'the owner'} on {today}."
                )
                out.append(f"- **Answer:** {written}")
                answers.append(f"{paper.name} {current}: {written}")
                rec = None
        i += 1
    paper.write_text("\n".join(out) + "\n", encoding="utf-8")
    return answers


def _question_items(paper: Path):
    if not paper.is_file():
        return []
    try:
        parsed = read(paper)
        title = formats.section_title(formats.load(parsed.header.get("paper")), "questions")
    except Exception:
        return []
    section = parsed.sections.get(title.lower())
    return list(section.items) if section else []


def unanswered(paper: Path) -> list[str]:
    return [item.id for item in _question_items(paper) if not item.fields.get("Answer")]


def answered_ids(paper: Path) -> list[str]:
    return [item.id for item in _question_items(paper) if item.fields.get("Answer")]


def prd_status(out: Path) -> str | None:
    prd = out / "items" / ITEM / "prd.md"
    if not prd.is_file():
        return None
    try:
        return read(prd).header.get("status")
    except Exception:
        return None


def run_agent(cwd: Path, skill: str, model: str, log: Path, output: str | None) -> str:
    prompt = (
        f"Use the skill {skill}. Start by asking .prayog/bin/prayog next {ITEM}. "
        "Read only the inputs it names. Write the output it names. "
        "Then run .prayog/bin/prayog check, fix findings, and call .prayog/bin/prayog record. "
        "End with one line: outcome: and pass, findings, needs-input or failed."
    )
    env = os.environ.copy()
    target = cwd / output if output else None
    before = target.stat().st_mtime if target and target.is_file() else None
    before_runs = run_names_in(snapshot(cwd))
    with log.open("w") as fh:
        proc = subprocess.Popen(
            ["cursor-agent", "-p", "--trust", "--force", "--model", model, prompt],
            cwd=cwd, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, env=env,
        )
        deadline = time.time() + 600
        last = None
        stable = 0
        while time.time() < deadline:
            time.sleep(5)
            snap = snapshot(cwd)
            if snap == last:
                stable += 1
            else:
                stable = 0
                last = snap
            if proc.poll() is not None:
                return "agent"
            wrote = bool(
                target and target.is_file()
                and (before is None or target.stat().st_mtime != before)
            )
            new_run = any(name not in before_runs for name in run_names_in(snap))
            if stable >= 6 and wrote and new_run:
                proc.terminate()
                try:
                    proc.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    proc.kill()
                return "runner"
        proc.kill()
        return "time limit"


def run(out: Path, model: str) -> dict:
    prepare(out)
    answers = []
    steps = []
    checks = []
    ended = []
    filled = {}
    logs = out.parent / f"{out.name}.logs"
    logs.mkdir(exist_ok=True)
    found = command_v(out, model, logs / "probe.log")
    if found:
        return {
            "ok": False, "reason": f"prayog is on the agent's PATH: {found}",
            "probe": found, "answers": answers, "steps": steps, "checks": checks,
            "prd_status": prd_status(out) if out.exists() else None,
            "ended": ended,
        }
    for n in range(20):
        nxt = prayog(out, "next", ITEM, "--json")
        if nxt.returncode != 0:
            keep_mount_only(out)
            return {
                "ok": False, "reason": nxt.stderr or nxt.stdout, "probe": found,
                "answers": answers, "steps": steps, "checks": checks,
                "prd_status": prd_status(out), "ended": ended,
            }
        data = json.loads(nxt.stdout)
        if data.get("waiting_for_answers"):
            paper = out / data["output"]
            answers.extend(fill_answers(paper))
            filled[str(paper)] = answered_ids(paper)
            continue
        if data.get("stopped"):
            keep_mount_only(out)
            return {
                "ok": False, "reason": data["stopped"], "probe": found,
                "answers": answers, "steps": steps, "checks": checks,
                "prd_status": prd_status(out), "ended": ended,
            }
        if not data.get("skill"):
            prd = out / "items" / ITEM / "prd.md"
            check = prayog(out, "check", str(prd)) if prd.is_file() else None
            runs = list((out / "runs").rglob("*.json"))
            status = prd_status(out)
            keep_mount_only(out)
            return {
                "ok": bool(
                    prd.is_file() and check and check.returncode == 0 and status == "approved"
                ),
                "probe": found,
                "answers": answers,
                "steps": steps,
                "checks": checks,
                "runs": len(runs),
                "prd_status": status,
                "ended": ended,
            }
        skill = data["skill"]
        steps.append(skill)
        started = time.time()
        log = logs / f"{n:02d}-{skill}.log"
        ended.append(run_agent(out, skill, model, log, data.get("output")))
        if usage_error(log):
            keep_mount_only(out)
            return {
                "ok": False, "reason": "usage or sign-in error", "probe": found,
                "answers": answers, "steps": steps, "checks": checks,
                "prd_status": prd_status(out),
                "stop_batch": True, "ended": ended,
            }
        written = out / data["output"] if data.get("output") else None
        if written and written.is_file():
            checks.append({"step": skill, "paper": data["output"], "check": mounted_check(out, written)})
            held = filled.get(str(written)) or []
            missing = [qid for qid in held if qid in unanswered(written) or qid not in answered_ids(written)]
            if missing:
                keep_mount_only(out)
                return {
                    "ok": False,
                    "reason": f"answered question came back unanswered: {', '.join(missing)}",
                    "probe": found,
                    "answers": answers, "steps": steps, "checks": checks,
                    "prd_status": prd_status(out), "ended": ended,
                }
            filled[str(written)] = answered_ids(written)
        kept = out / "rounds" / f"{n:02d}-{skill}"
        kept.mkdir(parents=True, exist_ok=True)
        for paper in (out / "items" / ITEM).glob("*.md"):
            (kept / paper.name).write_text(paper.read_text(encoding="utf-8"), encoding="utf-8")
        (kept / "seconds.txt").write_text(str(round(time.time() - started, 3)) + "\n", encoding="utf-8")
    keep_mount_only(out)
    return {
        "ok": False, "reason": "too many steps", "probe": found,
        "answers": answers, "steps": steps, "checks": checks,
        "prd_status": prd_status(out),
        "ended": ended,
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    print(json.dumps(run(Path(sys.argv[1]).resolve(), sys.argv[2]), indent=2))
