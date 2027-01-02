"""Run a case, a lane, or a step of a lane: prepare, start the agent, score.

    python3 evals/run.py <case.toml|lane|lane/step> <agent-command> <out-dir>

The agent command is given from outside. The agent sees neither the case name nor its fault.
"""
from __future__ import annotations

import hashlib
import json
import secrets
import shutil
import subprocess
import sys
import tomllib
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main as prayog  # noqa: E402
from prayog.paper import Unreadable, read  # noqa: E402
from score import score  # noqa: E402

PROGRAMME = (ROOT / "examples" / "prayog.toml").read_text(encoding="utf-8")


def load(case_path: Path) -> dict:
    return tomllib.loads(Path(case_path).read_text(encoding="utf-8"))


def plant(case_path: Path, out: Path) -> Path:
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


def cases_of(spec: str) -> list[Path]:
    path = Path(spec)
    if path.is_file():
        return [path]
    lane, _, step = spec.partition("/")
    folder = HERE / lane
    found = sorted(folder.glob("*.toml"))
    if step:
        found = [p for p in found if p.stem.startswith(step + "-")]
    if not found:
        raise SystemExit(f"no cases for {spec}")
    return found


def format_of(case_path: Path) -> dict:
    paper = Path(case_path).stem.split("-", 2)[1]
    return tomllib.loads((ROOT / "formats" / f"{paper}.toml").read_text(encoding="utf-8"))


def skill_of(case_path: Path) -> str:
    step, paper, _situation = case_path.stem.split("-", 2)
    fmt = format_of(case_path)
    if step == "check":
        return "review-paper"
    if step == "settle":
        return str(fmt.get("settle_skill") or "settle-paper")
    return str(fmt.get("skill") or "")


def skill_named(text: str, skill: str) -> bool:
    return any(
        line.startswith(skill + " ") or line.startswith(skill + "(")
        for line in text.splitlines()
    )


def programme_paths(fmt: dict) -> tuple[str, str]:
    paper = fmt["path"].replace("{name}", "programme")
    about = tomllib.loads((ROOT / "formats" / "review.toml").read_text(encoding="utf-8"))
    review = str(Path(paper).parent / about["path"].replace("{of}", Path(paper).stem))
    return paper, review


def require_skill(out: Path, case_path: Path, skill: str) -> None:
    if format_of(case_path).get("per") == "programme":
        return
    proc = subprocess.run(
        [str(out / ".prayog" / "bin" / "prayog"), "next", next_arg(out)],
        cwd=out, capture_output=True, text=True,
    )
    if not skill_named(proc.stdout, skill):
        raise SystemExit(
            f"{Path(case_path).stem}: next does not name {skill}\n{proc.stdout}{proc.stderr}"
        )


def next_arg(out: Path) -> str:
    items = out / "items"
    if items.is_dir():
        folders = sorted(p.name for p in items.iterdir() if p.is_dir())
        if folders:
            return folders[0]
    return "context/programme.md"


def checksums(folder: Path) -> dict[str, str]:
    held = {}
    mount = folder / ".prayog"
    if not mount.is_dir():
        return held
    for path in sorted(mount.rglob("*")):
        if path.is_file():
            held[str(path.relative_to(folder))] = hashlib.sha256(path.read_bytes()).hexdigest()
    return held


def _first(folder: Path, name: str) -> Path | None:
    items = folder / "items"
    if items.is_dir():
        found = sorted(items.rglob(name))
        if found:
            return found[0]
    found = sorted(folder.rglob(name))
    return found[0] if found else None


def output_of(folder: Path, case: dict, step: str) -> Path | None:
    target = case["target"]
    if step == "check":
        paper = Path(target).stem
        return _first(folder, f"{paper}-review.md")
    if step == "settle":
        ident = str(case.get("id") or "")
        paper = ident.split("-", 2)[1] if ident.count("-") >= 2 else Path(target).stem
        return _first(folder, f"{paper}-review.md")
    if step == "make":
        return _first(folder, case_paper(case))
    return _first(folder, target)


def case_paper(case: dict) -> str:
    ident = str(case.get("id") or "")
    parts = ident.split("-")
    paper = parts[1] if len(parts) > 1 else "brief"
    return f"{paper}.md" if paper != "context" else "programme.md"


def _stdin(skill: str, outcome: str = "pass", journey: dict | None = None) -> dict:
    given = {
        "skill": skill, "model": "planted", "outcome": outcome,
        "must_fix": 0, "notes": 0, "questions": 0, "seconds": 1,
        "cost": None, "caused_by": None,
    }
    if journey is not None:
        given["journey"] = journey
    return given


def _record_planted_run(out: Path, paper: Path, given: dict) -> bool:
    proc = subprocess.run(
        [str(out / ".prayog" / "bin" / "prayog"), "record", str(paper)],
        cwd=out, input=json.dumps(given), capture_output=True, text=True,
    )
    return proc.returncode == 0


def _set_status(path: Path, status: str) -> None:
    text = path.read_text(encoding="utf-8")
    for old in ("draft", "in-review", "approved"):
        text = text.replace(f'status = "{old}"', f'status = "{status}"')
    path.write_text(text, encoding="utf-8")


def _journey_for(paper: Path) -> dict | None:
    try:
        kind = read(paper).header.get("paper")
    except Unreadable:
        return None
    fmt = tomllib.loads((ROOT / "formats" / f"{kind}.toml").read_text(encoding="utf-8"))
    journey = fmt.get("journey")
    if not journey:
        return None
    ident = "REQ-01"
    for line in paper.read_text(encoding="utf-8").splitlines():
        if line.startswith("### REQ-"):
            ident = line.split()[1]
            break
    row = {moment: ident for moment in journey.get("moments") or []}
    if journey.get("alone"):
        row.update({f"{moment} alone": "nothing" for moment in journey.get("moments") or []})
    return {"member": row}


def _must_fix_open(review: Path) -> bool:
    return review.is_file() and "- **Weight:** must fix" in review.read_text(encoding="utf-8")


def _plant_paper(out: Path, paper: Path, review: Path, skill: str, about_skill: str) -> None:
    if not paper.is_file():
        return
    try:
        status = str(read(paper).header.get("status") or "")
    except Unreadable:
        return
    if status == "draft":
        return
    held = status
    if held == "approved":
        _set_status(paper, "in-review")
    journey = _journey_for(paper)
    if not _record_planted_run(out, paper, _stdin(skill, journey=journey)):
        if held == "approved":
            _set_status(paper, held)
        return
    if review.is_file():
        rounds = 1
        try:
            rounds = int(read(review).header.get("round") or 1)
        except (Unreadable, TypeError, ValueError):
            rounds = 1
        findings = _must_fix_open(review)
        outcome = "findings" if findings else "pass"
        about_journey = _journey_for(paper)
        if findings and rounds >= 2:
            if not _record_planted_run(out, review, _stdin(about_skill, outcome, about_journey)):
                return
            if not _record_planted_run(out, paper, _stdin(skill, journey=journey)):
                return
        if not _record_planted_run(out, review, _stdin(about_skill, outcome, about_journey)):
            return
        if held == "approved" and outcome == "pass":
            _set_status(paper, "approved")
            _record_planted_run(out, paper, _stdin(skill, journey=journey))
            return
    if held == "approved":
        _set_status(paper, held)


def record_planted(out: Path) -> None:
    items = out / "items"
    if not items.is_dir():
        return
    about = tomllib.loads((ROOT / "formats" / "review.toml").read_text(encoding="utf-8"))
    about_skill = str(about.get("skill") or "review-paper")
    writers = []
    for path in sorted((ROOT / "formats").glob("*.toml")):
        fmt = tomllib.loads(path.read_text(encoding="utf-8"))
        if fmt.get("skill") and fmt.get("skill") != "none" and fmt.get("path") and "{id}" in str(fmt.get("path")):
            writers.append(fmt)
    for folder in sorted(p for p in items.iterdir() if p.is_dir()):
        for fmt in writers:
            paper = out / str(fmt["path"]).replace("{id}", folder.name)
            review = paper.with_name(f"{paper.stem}-review.md")
            _plant_paper(out, paper, review, str(fmt["skill"]), about_skill)


def prepare(case_path: Path, out: Path, skill: str | None = None) -> dict:
    case_path = Path(case_path)
    case = load(case_path)
    plant(case_path, out)
    (out / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
    (out / "runs").mkdir(exist_ok=True)
    from contextlib import redirect_stdout
    import io
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = prayog(["mount", str(out), "--role", "meta"])
    if code != 0:
        raise SystemExit(f"mount failed with {code}")
    record_planted(out)
    skill = skill or skill_of(case_path)
    fmt = format_of(case_path)
    if fmt.get("per") == "programme":
        paper, review = programme_paths(fmt)
        prompt = (
            f"Use the skill {skill}. Review {paper}. Write the review to {review}. "
            "Read only the files the skill needs. "
            "End with one line: outcome: and pass, findings, needs-input or failed."
        )
    else:
        prompt = (
            f"Use the skill {skill}. Start by asking .prayog/bin/prayog next {next_arg(out)}. "
            "Read only the inputs it names. Write the paper next names as the output. "
            "End with one line: outcome: and pass, findings, needs-input or failed."
        )
    person = str(case.get("person") or "").strip()
    if person:
        prompt = prompt + " " + person
    (out / "PROMPT.txt").write_text(prompt + "\n", encoding="utf-8")
    return {"skill": skill, "prompt": prompt, "checksums": checksums(out)}


def mounted_check(folder: Path, paper: Path) -> dict:
    cmd = folder / ".prayog" / "bin" / "prayog"
    proc = subprocess.run(
        [str(cmd), "check", str(paper)],
        cwd=folder, capture_output=True, text=True,
    )
    return {"exit": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}


def run_one(case_path: Path, agent: str, out: Path) -> dict:
    meta = prepare(case_path, out)
    require_skill(out, case_path, meta["skill"])
    case = load(case_path)
    step = case_path.stem.split("-", 1)[0]
    before = output_of(out, case, step)
    before_text = before.read_text(encoding="utf-8") if before and before.is_file() else None
    log = out.parent / f"{out.name}.log"
    with log.open("w") as fh:
        proc = subprocess.run(
            [agent, meta["prompt"]],
            cwd=out, stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT,
        )
    paper = output_of(out, case, step)
    row = {
        "case": case_path.stem,
        "skill": meta["skill"],
        "checksums": meta["checksums"],
        "ended": "agent" if proc.returncode == 0 else "failed",
    }
    text = log.read_text(encoding="utf-8", errors="replace") if log.is_file() else ""
    if paper is None:
        row["score"] = "missed"
        print(json.dumps(row))
        return row
    try:
        read(paper)
        readable = True
    except Unreadable:
        readable = False
    lines = [line for line in text.splitlines() if line.strip()]
    last = lines[-1] if lines else ""
    if not last.startswith("outcome:"):
        row["score"] = "not-run"
        row["output"] = str(paper)
        print(json.dumps(row))
        return row
    if not readable:
        row["score"] = "not-judged"
        row["output"] = str(paper)
        print(json.dumps(row))
        return row
    row["output"] = str(paper)
    row["check"] = mounted_check(out, paper)
    after_text = paper.read_text(encoding="utf-8")
    if step == "make":
        if row["check"]["exit"] != 0:
            row["score"] = "missed"
        else:
            row["score"] = "to-read"
            row["right"] = case.get("right")
        print(json.dumps(row))
        return row
    if before_text is not None and after_text == before_text:
        row["score"] = "missed"
        print(json.dumps(row))
        return row
    row["score"] = score(case_path, paper)
    print(json.dumps(row))
    return row


def main() -> None:
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    spec, agent, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
    cases = cases_of(spec)
    if len(cases) == 1 and Path(spec).is_file():
        run_one(cases[0], agent, out)
        return
    out.mkdir(parents=True, exist_ok=True)
    for case in cases:
        run_one(case, agent, out / secrets.token_hex(8))


if __name__ == "__main__":
    main()
