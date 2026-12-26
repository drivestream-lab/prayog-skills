"""The module of next: the one next step for an item or a standing paper."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from prayog import formats, programme, steps
from prayog.paper import Unreadable, read

QUESTION = "What is the one next step for this item or standing paper?"
READS = "Paper headers, reviews, records, formats, the programme file"
WRITES = "Nothing"


def _fmts():
    return steps.load_all()


def _about(all_fmts):
    return steps.about_format(all_fmts)


def _about_path(paper: Path, about: dict) -> Path:
    return steps.review_path(paper, about)


def _open_findings(path: Path) -> bool:
    if not path.is_file():
        return False
    paper = read(path)
    findings = paper.sections.get("findings")
    if findings is None:
        header = paper.header
        return header.get("verdict") == "send-back"
    for item in findings.items:
        weight = item.fields.get("Weight", "")
        status = item.fields.get("Status", "")
        if weight == "must fix" and status == "open":
            return True
    return False


def _passed(path: Path) -> bool:
    return path.is_file() and read(path).header.get("verdict") == "pass" and not _open_findings(path)


def _rounds_used(path: Path) -> int:
    if not path.is_file():
        return 0
    value = read(path).header.get("round", 0)
    return int(value) if isinstance(value, int) else 0


def _overrides(root: Path, item: str | None, topic: str | None, paper: str | None) -> int:
    runs = root / "runs"
    if not runs.is_dir():
        return 0
    count = 0
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if not data.get("override"):
            continue
        if paper and data.get("paper") != paper:
            continue
        if item and data.get("item") == item:
            count += 1
        elif topic and data.get("topic") == topic:
            count += 1
    return count


def _question_items(paper):
    kind = paper.header.get("paper")
    if not kind:
        return []
    try:
        fmt = formats.load(kind)
        title = formats.section_title(fmt, "questions")
    except Unreadable:
        return []
    section = paper.sections.get(title.lower())
    return list(section.items) if section else []


def _questions(path: Path) -> list[dict]:
    paper = read(path)
    if paper.header.get("status") != "draft":
        return []
    rows = []
    for item in _question_items(paper):
        if not item.fields.get("Answer"):
            rows.append({"id": item.id, "owner": item.fields.get("Owner", "")})
    return rows


def _answering_recorded(root: Path, item: str | None, paper: str | None, skill: str) -> bool:
    runs = root / "runs"
    if not runs.is_dir() or not skill:
        return False
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if data.get("skill") == skill and data.get("item") == item and data.get("paper") == paper:
            return True
    return False


def _listed_questions(path: Path) -> list[dict]:
    paper = read(path)
    rows = []
    for item in _question_items(paper):
        status = item.fields.get("Status", "")
        if not item.fields.get("Answer") or status == "provisional":
            rows.append({"id": item.id, "owner": item.fields.get("Owner", "")})
    return rows


def _answers_for(root: Path, path: Path, fmt: dict, prog: dict) -> dict | None:
    skill = fmt.get("answers")
    if not skill or not path.is_file():
        return None
    rows = _listed_questions(path)
    if not rows:
        return None
    role = rows[0]["owner"]
    holders = prog.get("roles", {}).get(role, [])
    paper = read(path)
    item = paper.header.get("id")
    kind = paper.header.get("paper")
    holder = "person"
    if isinstance(holders, list) and "agent" in holders and not _answering_recorded(root, item, kind, skill):
        holder = "agent"
    return {"skill": skill, "role": role, "holder": holder}


def _answer(skill, role, paper, inputs, output, waiting=False, stopped=None, capabilities=None, questions=None, answers=None) -> dict:
    return {
        "skill": skill,
        "role": role,
        "paper": paper,
        "inputs": inputs,
        "output": output,
        "capabilities": list(capabilities or []),
        "waiting_for_answers": waiting,
        "answers": answers,
        "stopped": stopped,
        "questions": list(questions or []),
        "override": (
            f'.prayog/bin/prayog record {output} --override "<reason>"' if stopped and output else
            ('.prayog/bin/prayog record <paper> --override "<reason>"' if stopped else None)
        ),
    }


def _ids(path: Path) -> tuple[str | None, str | None]:
    header = steps.header_of(path) or {}
    return header.get("id"), header.get("topic")


def _allowed(prog: dict, extra: int) -> int:
    return prog["limits"]["review_rounds"] + extra


def _offer_about(root, paper_path: Path, about: dict, prog: dict, all_fmts) -> dict:
    written = _about_path(paper_path, about)
    used = _rounds_used(written)
    item, topic = _ids(paper_path)
    header = steps.header_of(paper_path) or {}
    extra = _overrides(root, item, topic, header.get("paper"))
    allowed = _allowed(prog, extra)
    if used >= allowed and written.is_file() and read(written).header.get("verdict") != "pass":
        return _answer(
            None, None, about["paper"], [],
            str(written.relative_to(root)), stopped="review_rounds",
        )
    inputs = steps.inputs_for(about, root, None, paper_path, all_fmts)
    folder = steps.standing_folder(all_fmts)
    if folder and folder not in inputs:
        inputs.append(folder)
    return _answer(
        about["skill"], about["role"], about["paper"], inputs,
        str(written.relative_to(root)), capabilities=about.get("needs"),
    )


def _offer_writer(fmt, root, item, all_fmts) -> dict:
    inputs = steps.inputs_for(fmt, root, item, None, all_fmts)
    return _answer(
        fmt["skill"], fmt["role"], fmt["paper"], inputs,
        steps.paper_path(fmt, item=item), capabilities=fmt.get("needs"),
    )


def _item_known(root: Path, item: str, writers: list[dict]) -> bool:
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if path.is_file() or path.parent.is_dir():
            return True
        start = fmt.get("starts_from")
        if start and (root / steps.fill(start, id=item)).is_file():
            return True
    return False


def decide(root: Path, arg: str) -> dict:
    root = root.resolve()
    prog = programme.load(root)
    all_fmts = _fmts()
    about = _about(all_fmts)
    if "/" in arg:
        path = (root / arg).resolve()
        if not path.is_file():
            raise Unreadable("no-file", f"{arg} is not there")
        header = read(path).header
        if header.get("status") == "in-review" and about:
            written = _about_path(path, about)
            if _passed(written):
                return _answer(None, None, header.get("paper"), [], None)
            return _offer_about(root, path, about, prog, all_fmts)
        return _answer(None, None, header.get("paper"), [], None)

    item = arg
    writers = steps.writer_formats(all_fmts)
    if not _item_known(root, item, writers):
        raise Unreadable("no-file", f"{item} is not there")
    by_name = {fmt["paper"]: fmt for fmt in all_fmts}

    def approved(name: str) -> bool:
        fmt = by_name[name]
        path = root / steps.paper_path(fmt, item=item)
        header = steps.header_of(path)
        return bool(header and header.get("status") == "approved")

    for fmt in writers:
        if fmt.get("home") not in ("meta", "same"):
            continue
        path = root / steps.paper_path(fmt, item=item)
        header = steps.header_of(path)
        start = fmt.get("starts_from")
        if header is None:
            if start:
                started = root / steps.fill(start, id=item)
                if not started.is_file():
                    continue
            elif fmt.get("after") and not all(approved(name) for name in fmt.get("after") or []):
                continue
            return _offer_writer(fmt, root, item, all_fmts)
        status = header.get("status")
        if status == "draft":
            questions = _questions(path)
            answer = _offer_writer(fmt, root, item, all_fmts)
            answer["waiting_for_answers"] = bool(questions)
            answer["questions"] = questions
            answer["answers"] = _answers_for(root, path, fmt, prog)
            if answer["answers"] and answer["answers"]["holder"] == "person":
                answer["questions"] = _listed_questions(path)
            return answer
        if status == "in-review" and about:
            written = _about_path(path, about)
            used = _rounds_used(written)
            item_id, topic = _ids(path)
            extra = _overrides(root, item_id or item, topic, fmt["paper"])
            allowed = _allowed(prog, extra)
            if _open_findings(written):
                if used >= allowed:
                    return _answer(
                        None, None, fmt["paper"], [],
                        str(written.relative_to(root)), stopped="review_rounds",
                    )
                return _offer_writer(fmt, root, item, all_fmts)
            if not written.is_file() or read(written).header.get("verdict") != "pass":
                return _offer_about(root, path, about, prog, all_fmts)
            return _offer_writer(fmt, root, item, all_fmts)
        if status != "approved":
            return _offer_writer(fmt, root, item, all_fmts)
    for fmt in writers:
        start = fmt.get("starts_from")
        if not start:
            continue
        path = root / steps.paper_path(fmt, item=item)
        started = root / steps.fill(start, id=item)
        if path.parent.is_dir() and not path.is_file() and not started.is_file():
            raise Unreadable("no-file", f"{steps.fill(start, id=item)} is not there")
    return _answer(None, None, None, [], None)


def run(arg: str, as_json: bool) -> int:
    try:
        root = programme.find_root()
        answer = decide(root, arg)
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps(answer))
        return 0
    if answer["stopped"]:
        print(f"stopped: {answer['stopped']}")
        if answer.get("paper"):
            print(f"paper: {answer['paper']}")
        if answer.get("override"):
            print(f"override: {answer['override']}")
        return 0
    answers = answer.get("answers")
    if answer["waiting_for_answers"] or (answers and answers.get("holder") == "person"):
        if answer["waiting_for_answers"]:
            print("waiting for answers")
        if answer.get("paper"):
            print(f"paper: {answer['paper']}")
        if answers:
            print(f"answers: {answers['skill']} ({answers['role']}) holder: {answers['holder']}")
        for row in answer.get("questions") or []:
            print(f"{row['id']} owner: {row['owner']}")
        return 0
    if not answer["skill"]:
        print("nothing to do")
        return 0
    print(f"{answer['skill']} ({answer['role']})")
    print("inputs: " + ", ".join(answer["inputs"]))
    print("output: " + str(answer["output"]))
    print("capabilities: " + (", ".join(answer["capabilities"]) or "none"))
    return 0
