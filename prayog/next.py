"""The module of next: the one next step for an item or a standing paper."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from prayog import programme, steps
from prayog.paper import Unreadable, read


def _fmts():
    return steps.load_all()


def _about(all_fmts):
    return steps.about_format(all_fmts)


def _about_path(root: Path, paper: Path, about: dict) -> Path:
    return paper.parent / steps.fill(about["path"], of=paper.stem)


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


def _rounds_used(path: Path) -> int:
    if not path.is_file():
        return 0
    value = read(path).header.get("round", 0)
    return int(value) if isinstance(value, int) else 0


def _overrides(root: Path, item: str | None, topic: str | None) -> int:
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
        if item and data.get("item") == item:
            count += 1
        elif topic and data.get("topic") == topic:
            count += 1
    return count


def _waiting(path: Path) -> bool:
    paper = read(path)
    if paper.header.get("status") != "draft":
        return False
    for section in paper.sections.values():
        for item in section.items:
            if item.id.startswith("Q-") and not item.fields.get("Answer"):
                return True
    return False


def _answer(skill, role, paper, inputs, output, waiting=False, stopped=None, capabilities=None) -> dict:
    return {
        "skill": skill,
        "role": role,
        "paper": paper,
        "inputs": inputs,
        "output": output,
        "capabilities": list(capabilities or []),
        "waiting_for_answers": waiting,
        "stopped": stopped,
    }


def _standing_folder(all_fmts) -> str:
    for fmt in all_fmts:
        if fmt.get("per") == "programme":
            return fmt["path"].split("/")[0] + "/"
    return ""


def _ids(path: Path) -> tuple[str | None, str | None]:
    header = steps.header_of(path) or {}
    return header.get("id"), header.get("topic")


def _allowed(prog: dict, extra: int) -> int:
    return prog["limits"]["review_rounds"] + extra


def _offer_about(root, paper_path: Path, about: dict, prog: dict, all_fmts) -> dict:
    written = _about_path(root, paper_path, about)
    used = _rounds_used(written)
    item, topic = _ids(paper_path)
    extra = _overrides(root, item, topic)
    allowed = _allowed(prog, extra)
    if used >= allowed and written.is_file() and read(written).header.get("verdict") != "pass":
        return _answer(None, None, about["paper"], [], None, stopped="review_rounds")
    inputs = steps.inputs_for(about, root, None, paper_path, all_fmts)
    folder = _standing_folder(all_fmts)
    if folder and folder not in inputs:
        inputs.append(folder)
    return _answer(
        about["skill"], about["role"], about["paper"], inputs,
        str(written.relative_to(root)), capabilities=about.get("needs"),
    )


def decide(root: Path, arg: str) -> dict:
    root = root.resolve()
    prog = programme.load(root)
    all_fmts = _fmts()
    about = _about(all_fmts)
    if "/" in arg:
        root = root.resolve()
        path = (root / arg).resolve()
        if not path.is_file():
            raise Unreadable("no-file", f"{arg} is not there")
        header = read(path).header
        if header.get("status") == "in-review" and about:
            return _offer_about(root, path, about, prog, all_fmts)
        return _answer(None, None, header.get("paper"), [], None)

    item = arg
    writers = steps.writer_formats(all_fmts)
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
            elif not all(approved(name) for name in fmt.get("after") or []):
                continue
            elif fmt.get("after") and not all(approved(name) for name in fmt.get("after") or []):
                continue
            inputs = steps.inputs_for(fmt, root, item, None, all_fmts)
            return _answer(
                fmt["skill"], fmt["role"], fmt["paper"], inputs,
                steps.paper_path(fmt, item=item), capabilities=fmt.get("needs"),
            )
        status = header.get("status")
        if status == "draft":
            waiting = _waiting(path)
            inputs = steps.inputs_for(fmt, root, item, None, all_fmts)
            return _answer(
                fmt["skill"], fmt["role"], fmt["paper"], inputs,
                steps.paper_path(fmt, item=item), waiting=waiting, capabilities=fmt.get("needs"),
            )
        if status == "in-review" and about:
            written = _about_path(root, path, about)
            used = _rounds_used(written)
            item_id, topic = _ids(path)
            extra = _overrides(root, item_id or item, topic)
            allowed = _allowed(prog, extra)
            if _open_findings(written):
                if used >= allowed:
                    return _answer(None, None, fmt["paper"], [], None, stopped="review_rounds")
                if extra and used >= prog["limits"]["review_rounds"]:
                    return _offer_about(root, path, about, prog, all_fmts)
                inputs = steps.inputs_for(fmt, root, item, None, all_fmts)
                return _answer(
                    fmt["skill"], fmt["role"], fmt["paper"], inputs,
                    steps.paper_path(fmt, item=item), capabilities=fmt.get("needs"),
                )
            if not written.is_file() or read(written).header.get("verdict") != "pass":
                return _offer_about(root, path, about, prog, all_fmts)
            return _answer(None, None, fmt["paper"], [], None)
        if status != "approved":
            inputs = steps.inputs_for(fmt, root, item, None, all_fmts)
            return _answer(
                fmt["skill"], fmt["role"], fmt["paper"], inputs,
                steps.paper_path(fmt, item=item), capabilities=fmt.get("needs"),
            )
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
        return 0
    if answer["waiting_for_answers"]:
        print("waiting for answers")
        return 0
    if not answer["skill"]:
        print("nothing to do")
        return 0
    print(f"{answer['skill']} ({answer['role']})")
    print("inputs: " + ", ".join(answer["inputs"]))
    print("output: " + str(answer["output"]))
    print("capabilities: " + (", ".join(answer["capabilities"]) or "none"))
    return 0
