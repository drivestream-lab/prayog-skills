"""The module of record: one run file, and an item-record file when the format defines a status and the paper belongs to an item."""
from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from prayog import formats, programme, steps
from prayog.paper import Unreadable, read

QUESTION = "What just happened?"
READS = "The paper, and one JSON object on standard input"
WRITES = "One run file, and the item-record file when the paper's format defines a status and the paper belongs to an item"

NEEDED = (
    "skill", "model", "outcome", "must_fix", "notes", "questions",
    "seconds", "cost", "caused_by",
)
OUTCOMES = ("pass", "findings", "needs-input", "failed")
BRACKET = re.compile(r"\(([a-z])\)", re.I)
START = re.compile(r"^([a-z])(?:[.,:]|$)", re.I)


def _actor(root: Path) -> str:
    try:
        out = subprocess.run(
            ["git", "config", "user.name"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        name = out.stdout.strip()
        return name or "unknown"
    except OSError:
        return "unknown"


def _release(root: Path) -> str:
    version = formats.ROOT / "VERSION"
    if version.is_file():
        return version.read_text(encoding="utf-8").strip()
    return programme.load(root)["release"]


def _item_and_topic(paper, root: Path) -> tuple[str | None, str | None, Path]:
    header = paper.header
    if header.get("of"):
        target = paper.path.parent / f"{header['of']}.md"
        target = target.resolve()
        if not target.is_file():
            raise Unreadable("no-file", f"{paper.path}: the paper it is about is not there")
        other = read(target)
        return other.header.get("id"), other.header.get("topic"), target
    return header.get("id"), header.get("topic"), paper.path


def _letter(text: str) -> str | None:
    raw = text or ""
    match = BRACKET.search(raw)
    if match:
        return match.group(1).lower()
    match = START.match(raw.strip())
    if match:
        return match.group(1).lower()
    return None


def _question_count(paper) -> int:
    kind = paper.header.get("paper")
    if not kind:
        return 0
    try:
        fmt = formats.load(kind)
        title = formats.section_title(fmt, "questions")
    except Unreadable:
        return 0
    section = paper.sections.get(title.lower())
    return len(section.items) if section else 0


def _finding_counts(paper) -> tuple[int, int]:
    must_fix = 0
    notes = 0
    findings = paper.sections.get("findings")
    for item in findings.items if findings else []:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        if weight == "must fix" and status == "open":
            must_fix += 1
        if weight == "note":
            notes += 1
    return must_fix, notes


def _answered_from_context(paper) -> int:
    text = paper.path.read_text(encoding="utf-8")
    return len(set(CITE.findall(text)))


def _behaviour_items(paper):
    kind = paper.header.get("paper")
    if not kind:
        return []
    try:
        fmt = formats.load(kind)
        title = formats.section_title(fmt, "behaviour")
    except Unreadable:
        return []
    section = paper.sections.get(title.lower())
    return list(section.items) if section else []


def _behaviour_rows(paper) -> list[dict]:
    rows = []
    for item in _behaviour_items(paper):
        rows.append({
            "id": item.id,
            "words": item.fields.get("Says", ""),
            "source": item.fields.get("Source", ""),
        })
    return rows


def lost_behaviour(prev: list[dict] | None, paper) -> list[dict]:
    if not prev:
        return []
    current = {item.id: item for item in _behaviour_items(paper)}
    questions = {item.id: item for item in _question_items(paper)}
    lost = []
    for row in prev:
        item = current.get(row.get("id"))
        words = (item.fields.get("Says") if item else "") or ""
        source = (item.fields.get("Source") if item else "") or ""
        if item and words == (row.get("words") or ""):
            continue
        question = questions.get(source)
        status = ((question.fields.get("Status") if question else "") or "").strip().lower()
        if item and status == "confirmed" and words:
            continue
        lost.append({"question": row.get("id"), "words": row.get("words") or ""})
    return lost


def watched_behaviour(prev: list[dict] | None, paper) -> list[dict]:
    now = {row["id"]: row for row in _behaviour_rows(paper)}
    watched = []
    seen = set()
    lost_ids = {row.get("question") for row in lost_behaviour(prev, paper)}
    for row in prev or []:
        ident = row.get("id")
        seen.add(ident)
        if ident in lost_ids:
            watched.append(row)
        elif ident in now:
            watched.append(now[ident])
        else:
            watched.append(row)
    for ident, row in now.items():
        if ident not in seen:
            watched.append(row)
    return watched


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


def _confirmed_answers(paper) -> list[dict]:
    rows = []
    for item in _question_items(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        if status != "confirmed":
            continue
        rows.append({
            "question": item.id,
            "words": item.fields.get("Answer", ""),
            "decider": item.fields.get("Decided by", ""),
        })
    return rows


def _prev_run(root: Path, item: str | None, paper: str) -> dict | None:
    runs = root / "runs"
    if not runs.is_dir() or not item:
        return None
    found = []
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if data.get("item") == item and data.get("paper") == paper and ("confirmed" in data or "behaviour" in data):
            found.append((str(data.get("at") or ""), path.name, data))
    if not found:
        return None
    found.sort(key=lambda row: (row[0], row[1]))
    return found[-1][2]


def _answer_tokens(text: str) -> list[str]:
    found = []
    for raw in (text or "").split():
        token = raw.strip(".,;:()[]\"'").lower()
        if token:
            found.append(token)
    return found


def _words_still_confirmed(old: str, paper) -> bool:
    have = set()
    for row in _confirmed_answers(paper):
        have.update(_answer_tokens(row.get("words") or ""))
    need = _answer_tokens(old)
    return bool(need) and all(token in have for token in need)


def lost_answers(prev: list[dict] | None, paper) -> list[dict]:
    if not prev:
        return []
    current = {item.id: item for item in _question_items(paper)}
    lost = []
    for row in prev:
        item = current.get(row.get("question"))
        words = (item.fields.get("Answer") if item else "") or ""
        status = ((item.fields.get("Status") if item else "") or "").strip().lower()
        old = row.get("words") or ""
        if words == old:
            continue
        if status == "confirmed" and words:
            continue
        if item is None and _words_still_confirmed(old, paper):
            continue
        lost.append(row)
    return lost


def watched_answers(prev: list[dict] | None, paper) -> list[dict]:
    """Keep a person's confirmed words until another confirmed answer replaces them."""
    current = {item.id: item for item in _question_items(paper)}
    now = {row["question"]: row for row in _confirmed_answers(paper)}
    watched = []
    seen = set()
    for row in prev or []:
        question = row.get("question")
        seen.add(question)
        if question in now:
            watched.append(now[question])
            continue
        item = current.get(question)
        words = (item.fields.get("Answer") if item else "") or ""
        if words == (row.get("words") or ""):
            watched.append(row)
            continue
        watched.append(row)
    for question, row in now.items():
        if question not in seen:
            watched.append(row)
    return watched


def _answer_totals(paper) -> tuple[int, int]:
    assumed = 0
    confirmed = 0
    for section in paper.sections.values():
        for item in section.items:
            status = (item.fields.get("Status") or "").strip().lower()
            if status == "assumed":
                assumed += 1
            elif status == "confirmed":
                confirmed += 1
    return assumed, confirmed


def _recommendations_rejected(paper) -> int:
    count = 0
    for section in paper.sections.values():
        for item in section.items:
            answer = item.fields.get("Answer", "")
            rec = item.fields.get("Recommendation", "")
            if not answer or not rec:
                continue
            left, right = _letter(answer), _letter(rec)
            status = (item.fields.get("Status") or "").strip().lower()
            if left is None and status == "confirmed":
                count += 1
            elif left and right and left != right:
                count += 1
    return count


INT_FIELDS = ("must_fix", "notes", "questions")
CITE = re.compile(r"\b(?:FCT|CHC)-\d{2,}\b")
NULLABLE_NUMBERS = ("seconds", "cost")


def _round_for(paper, about: Path, kind: str) -> int:
    if paper.header.get("of"):
        value = paper.header.get("round")
        return int(value) if isinstance(value, int) else 1
    about_fmt = steps.about_format(steps.load_all())
    if about_fmt is None:
        return 1
    written = steps.review_path(about if about != paper.path else paper.path, about_fmt)
    if not written.is_file():
        return 1
    header = read(written).header
    used = header.get("round")
    used = int(used) if isinstance(used, int) else 1
    if header.get("verdict") == "pass":
        return used
    return used + 1


def _check_types(given: dict) -> None:
    for key in INT_FIELDS:
        if not isinstance(given.get(key), int) or isinstance(given.get(key), bool):
            raise Unreadable("bad-header", f"{key} must be a whole number")
    if "answered_from_context" in given:
        value = given.get("answered_from_context")
        if not isinstance(value, int) or isinstance(value, bool):
            raise Unreadable("bad-header", "answered_from_context must be a whole number")
    for key in NULLABLE_NUMBERS:
        value = given.get(key)
        if value is None:
            continue
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise Unreadable("bad-header", f"{key} must be a number or null")


def _format_defines_status(fmt: dict) -> bool:
    for attr in fmt["attribute"]:
        if "status" in (attr.get("fields") or []):
            return True
        if attr.get("field") == "status" or attr.get("when") == "status":
            return True
    return False


def write(root: Path, paper_path: Path, given: dict | None, override: str | None) -> Path:
    paper = read(paper_path)
    kind = paper.header.get("paper")
    if not kind:
        raise Unreadable("unknown-paper", f"{paper_path}: the header does not say what kind of paper this is")
    fmt = formats.load(kind)
    item, topic, about = _item_and_topic(paper, root)
    about_kind = read(about).header.get("paper") if about.resolve() != paper.path.resolve() else kind
    about_paper = read(about) if paper.header.get("of") else paper
    prev = _prev_run(root, item, about_kind or kind)
    kept = list((prev or {}).get("confirmed") or [])
    kept_behaviour = list((prev or {}).get("behaviour") or [])
    lost = lost_answers(kept, about_paper) + lost_behaviour(kept_behaviour, about_paper)
    now = datetime.now(timezone.utc)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    month = now.strftime("%Y-%m")
    who = item or topic or "standing"
    skill = (given or {}).get("skill") or fmt.get("skill") or "none"
    run = {
        "at": stamp,
        "skill": skill,
        "release": _release(root),
        "model": (given or {}).get("model"),
        "actor": _actor(root),
        "environment": None,
        "item": item,
        "topic": topic,
        "repo": root.name,
        "paper": about_kind or kind,
        "round": _round_for(paper, about, kind),
        "inputs": steps.inputs_for(fmt, root, item, about if fmt.get("per") == "paper" else None, steps.load_all()),
        "outcome": (given or {}).get("outcome"),
        "must_fix": None,
        "notes": None,
        "questions": None,

        "answered_from_context": _answered_from_context(read(about) if paper.header.get("of") else paper),
        "answers_assumed": _answer_totals(about_paper)[0],
        "answers_confirmed": _answer_totals(about_paper)[1],
        "confirmed": watched_answers(kept, about_paper),
        "behaviour": watched_behaviour(kept_behaviour, about_paper),
        "recommendations_rejected": _recommendations_rejected(paper),
        "seconds": (given or {}).get("seconds"),
        "cost": (given or {}).get("cost"),
        "caused_by": (given or {}).get("caused_by"),
        "role": fmt.get("role"),
        "override": override,
    }
    if paper.header.get("of"):
        run["must_fix"], run["notes"] = _finding_counts(paper)
        run["questions"] = None
    else:
        run["must_fix"] = None
        run["notes"] = None
        run["questions"] = _question_count(paper)
    folder = root / "runs" / month
    folder.mkdir(parents=True, exist_ok=True)
    name = f"{who}.{now.strftime('%H%M%S%f')}.{skill}.json"
    path = folder / name
    path.write_text(json.dumps(run, indent=2) + "\n", encoding="utf-8")
    write.lost = lost
    if _format_defines_status(fmt) and item:
        rec = root / "items" / item / "record"
        rec.mkdir(parents=True, exist_ok=True)
        item_file = rec / "item.json"
        if not item_file.is_file():
            item_file.write_text(json.dumps({
                "id": item,
                "size": "full",
                "release": _release(root),
            }, indent=2) + "\n", encoding="utf-8")
        held = rec / f"{root.name}.{paper_path.name}.json"
        held.write_text(json.dumps({
            "paper": kind,
            "format": paper.header.get("format"),
            "repo": root.name,
            "path": str(paper_path.relative_to(root)),
            "status": paper.header.get("status"),
        }, indent=2) + "\n", encoding="utf-8")
    return path


def run(paper: str, override: str | None, as_json: bool = False) -> int:
    try:
        root = programme.find_root().resolve()
        path = Path(paper)
        if not path.is_file():
            path = root / paper
        path = path.resolve()
        try:
            path.relative_to(root)
        except ValueError as err:
            raise Unreadable("no-file", f"{paper} is outside this repo") from err
        if not path.is_file():
            raise Unreadable("no-file", f"{paper} is not there")
        if override is not None:
            if not str(override).strip():
                raise Unreadable("bad-header", "an override needs a reason")
            written = write(root, path, None, override)
        else:
            raw = sys.stdin.read()
            try:
                given = json.loads(raw)
            except json.JSONDecodeError as err:
                raise Unreadable("bad-header", f"standard input is not JSON ({err})") from err
            if not isinstance(given, dict):
                raise Unreadable("bad-header", "standard input is not a JSON object")
            for key in NEEDED:
                if key not in given:
                    raise Unreadable("bad-header", f"standard input has no {key!r}")
            if given.get("outcome") not in OUTCOMES:
                raise Unreadable("bad-header", "outcome must be pass, findings, needs-input or failed")
            _check_types(given)
            written = write(root, path, given, None)
        rel = str(written.relative_to(root))
        lost = getattr(write, "lost", []) or []
        if as_json:
            payload = {"path": rel}
            if lost:
                payload["answer_lost"] = [
                    {"question": row.get("question"), "words": row.get("words")}
                    for row in lost
                ]
            print(json.dumps(payload))
        elif lost:
            for row in lost:
                print(f"answer-lost {row.get('question')}: {row.get('words')}")
        return 1 if lost else 0
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
