"""Where a piece of work is, from the run records and the text. Stored nowhere."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from prayog import formats, programme, steps
from prayog.paper import Unreadable, read

PLACES = ("make", "check", "settle", "approve", "done")
HEAVY = ("target", "limit", "money", "personal-data")
ASK_KIND = re.compile(r"\bKind\s+(fact|choice|target|limit|money|personal-data)\b", re.I)
NAMED = re.compile(r"\b((?:EXP|LIM|APP|REQ|RUL|OPQ)-\d{2,})\b")
TEXT_SKIP = {"Status", "Source", "Decided by"}


def load_runs(root: Path) -> list[dict]:
    folder = root / "runs"
    if not folder.is_dir():
        return []
    found = []
    for path in folder.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(data, dict):
            found.append(data)
    found.sort(key=lambda row: (str(row.get("at") or ""), str(row.get("skill") or "")))
    return found


def paper_text(path: Path) -> str:
    raw = path.read_text(encoding="utf-8")
    if raw.startswith("+++\n"):
        end = raw.find("\n+++\n", 3)
        if end >= 0:
            header = re.sub(r'(?m)^status = "[^"]*"\n?', "", raw[4:end + 1])
            raw = "+++\n" + header + raw[end + 1:]
    lines = []
    for line in raw.splitlines():
        field = re.match(r"^- \*\*(.+?):\*\*", line)
        if field and field.group(1) in TEXT_SKIP:
            continue
        lines.append(line)
    return "\n".join(lines) + "\n"


def text_sha(path: Path) -> str:
    return hashlib.sha256(paper_text(path).encode()).hexdigest()


def _about():
    return steps.about_format(steps.load_all())


def _writers():
    return steps.writer_formats(steps.load_all())


def _questions(paper) -> list:
    kind = paper.header.get("paper")
    if not kind:
        return []
    try:
        title = formats.section_title(formats.load(kind), "questions")
    except Unreadable:
        return []
    section = paper.sections.get(title.lower())
    return list(section.items) if section else []


def _findings(path: Path) -> list:
    if not path.is_file():
        return []
    try:
        paper = read(path)
    except Unreadable:
        return []
    section = paper.sections.get("findings")
    return list(section.items) if section else []


def _runs_for(runs: list[dict], item: str | None, topic: str | None, paper: str) -> list[dict]:
    found = []
    for row in runs:
        if row.get("paper") != paper:
            continue
        if item and row.get("item") != item:
            continue
        if topic and row.get("topic") != topic:
            continue
        found.append(row)
    return found


def _skill_of(fmt: dict) -> str:
    return str(fmt.get("skill") or "")


def _about_skill() -> str:
    about = _about()
    return str((about or {}).get("skill") or "")


def _settle_skill() -> str:
    about = _about()
    return str((about or {}).get("settle_skill") or "")


def _last(rows: list[dict], skill: str | None = None, not_skill: str | None = None) -> dict | None:
    held = rows
    if skill is not None:
        held = [row for row in held if row.get("skill") == skill]
    if not_skill is not None:
        held = [row for row in held if row.get("skill") != not_skill]
    return held[-1] if held else None


def _handed(path: Path, rows: list[dict], writer_skill: str) -> bool:
    if not path.is_file():
        return False
    header = read(path).header
    if header.get("status") not in ("in-review", "approved"):
        return False
    return _last(rows, skill=writer_skill) is not None or header.get("status") == "in-review"


def _must_fix_open(findings: list) -> list:
    open_rows = []
    for item in findings:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        if weight == "must fix" and status == "open":
            open_rows.append(item)
    return open_rows


def _review_passed(path: Path, rows: list[dict]) -> bool:
    last = _last(rows, skill=_about_skill())
    if last and str(last.get("outcome") or "").lower() == "pass":
        return True
    if path.is_file():
        try:
            return str(read(path).header.get("verdict") or "").lower() == "pass"
        except Unreadable:
            return False
    return False


def _rounds_since_pass(rows: list[dict]) -> int:
    count = 0
    seen_pass = False
    for row in rows:
        if row.get("skill") != _about_skill():
            continue
        if str(row.get("outcome") or "").lower() == "pass":
            count = 0
            seen_pass = True
            continue
        count += 1
    if not seen_pass:
        return count
    return count


def _agent_settled(rows: list[dict]) -> bool:
    settle = _settle_skill()
    for row in rows:
        if row.get("skill") != settle and not row.get("override"):
            continue
        if row.get("skill") == settle or row.get("override"):
            for item in row.get("settled") or []:
                by = str(item.get("Settled by") or item.get("by") or "")
                if "by an agent" in by:
                    return True
            if row.get("skill") == settle:
                return True
    return False


def _settled_rows(findings: list) -> list[tuple[str, str]]:
    held = []
    for item in findings:
        settled = (item.fields.get("Settled") or "").strip()
        if settled:
            held.append((item.id, settled))
    return held


def _orders(findings: list) -> bool:
    for _, settled in _settled_rows(findings):
        word = settled.split(":", 1)[0].strip().lower()
        if word in ("fix", "not-known"):
            return True
    return False


def _all_stand(findings: list) -> bool:
    must = _must_fix_open(findings)
    if not must and not _settled_rows(findings):
        return False
    for item in findings:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        settled = (item.fields.get("Settled") or "").strip().lower()
        if weight == "must fix" and status == "open":
            if not settled.startswith("stands:"):
                return False
    return bool(_settled_rows(findings)) and not _orders(findings)


def _settlement_on_record(rows: list[dict]) -> dict | None:
    settle = _settle_skill()
    found = [row for row in rows if row.get("override") or row.get("skill") == settle]
    return found[-1] if found else None


def _writer_after(rows: list[dict], stamp: str, writer_skill: str) -> bool:
    for row in rows:
        if row.get("skill") == writer_skill and str(row.get("at") or "") > stamp:
            return True
    return False


def _ask_holds(item, paper) -> bool:
    rule = item.fields.get("Rule") or ""
    match = ASK_KIND.search(rule)
    if not match:
        return True
    if match.group(1).lower() in HEAVY:
        return True
    quote = (item.fields.get("Quote") or "") + " " + (item.fields.get("Why") or "")
    for question in _questions(paper):
        status = (question.fields.get("Status") or "").strip().lower()
        answer = (question.fields.get("Answer") or "").strip()
        if status == "confirmed" and answer and answer in quote:
            return True
    return False


def _touches(item) -> str:
    blob = (item.fields.get("Quote") or "") + " " + (item.fields.get("Why") or "")
    found = NAMED.findall(blob)
    return found[0] if found else ""


def _holds_approval_questions(paper, writer_role: str) -> list[dict]:
    rows = []
    for item in _questions(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        kind = (item.fields.get("Kind") or "").strip().lower()
        owner = (item.fields.get("Owner") or "").strip()
        answer = (item.fields.get("Answer") or "").strip()
        if not answer and status not in ("confirmed", "assumed", "not-known", "agreed-open"):
            rows.append({
                "role": owner, "id": item.id, "why": "no-answer",
                "answer": "", "holds_approval": True, "title": item.title,
            })
            continue
        if status == "agreed-open":
            rows.append({
                "role": owner, "id": item.id, "why": "agreed-open",
                "answer": answer, "holds_approval": False, "title": item.title,
            })
            continue
        if status == "not-known":
            rows.append({
                "role": owner, "id": item.id, "why": "not-known",
                "answer": answer, "holds_approval": True, "title": item.title,
            })
            continue
        if status == "assumed" and owner and owner != writer_role:
            rows.append({
                "role": owner, "id": item.id, "why": "assumed",
                "answer": answer, "holds_approval": True, "title": item.title,
            })
            continue
        if status == "assumed":
            rows.append({
                "role": owner, "id": item.id, "why": "assumed",
                "answer": answer, "holds_approval": kind in HEAVY, "title": item.title,
            })
    return rows


def _open_asks(findings: list, paper) -> list[dict]:
    rows = []
    for item in findings:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        if weight != "ask" or status != "open":
            continue
        rule = item.fields.get("Rule") or ""
        owner = ""
        match = re.search(r"Owner\s+([a-z][a-z0-9-]*)", rule)
        if match:
            owner = match.group(1)
        holds = _ask_holds(item, paper)
        row = {
            "role": owner, "id": item.id, "why": "ask",
            "answer": "", "holds_approval": holds, "title": item.title,
        }
        touch = _touches(item)
        if touch:
            row["touches"] = touch
        rows.append(row)
    return rows


def _small_turn_done(rows: list[dict], writer_skill: str) -> bool:
    first = _first_pass_at(rows)
    if not first:
        return False
    return _writer_after(rows, first, writer_skill)


def _later_points(root: Path, item: str, fmt: dict) -> list:
    found = []
    writers = _writers()
    names = [row["paper"] for row in writers]
    if fmt["paper"] not in names:
        return found
    here = names.index(fmt["paper"])
    if here == 0:
        return found
    prev = writers[here - 1]
    path = root / steps.paper_path(prev, item=item)
    if not path.is_file():
        return found
    paper = read(path)
    for item_row in _questions(paper):
        status = (item_row.fields.get("Status") or "").strip().lower()
        if status == "later":
            found.append({"id": item_row.id, "words": item_row.title})
    return found


def _run_sha(row: dict | None) -> str:
    if not row:
        return ""
    return str(row.get("text_sha") or "")


def answer_lines(path: Path) -> str:
    if not path.is_file():
        return ""
    lines = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("- **Answer:**"):
            lines.append(line)
    return "\n".join(lines)


def _answers_moved(path: Path, last_about: dict | None) -> bool:
    if not last_about:
        return False
    held = last_about.get("answer_lines")
    if held is None:
        return False
    return str(held) != answer_lines(path)


def _first_pass_at(rows: list[dict]) -> str:
    for row in rows:
        if row.get("skill") == _about_skill() and str(row.get("outcome") or "").lower() == "pass":
            return str(row.get("at") or "")
    return ""


def _must_fix_after(rows: list[dict], stamp: str) -> int:
    count = 0
    for row in rows:
        if str(row.get("at") or "") <= stamp:
            continue
        if row.get("skill") != _about_skill():
            continue
        if str(row.get("outcome") or "").lower() == "pass":
            continue
        count += 1
    return count


def _approver(prog: dict) -> str:
    roles = prog.get("roles") or {}
    for name in roles:
        if name == "approver" or name.endswith("approver"):
            return name
    return "approver"


def _senior(fmt: dict, prog: dict) -> str:
    about = _about() or {}
    prefix = str(about.get("settle_prefix") or "senior-")
    return prefix + str(fmt.get("role") or "")


def _by_for_settle(rows: list[dict], prog: dict, role: str) -> str:
    holders = list((prog.get("roles") or {}).get(role) or [])
    if _agent_settled(rows):
        return "person"
    if holders == ["agent"]:
        return "person"
    return "any"


def _list_rows(findings: list, paper) -> list[dict]:
    rows = []
    for item in findings:
        weight = (item.fields.get("Weight") or "").strip().lower()
        settled = (item.fields.get("Settled") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        if settled.startswith("fix:") or status == "fixed":
            continue
        if weight == "note":
            rows.append({
                "id": item.id, "from": "note",
                "words": item.fields.get("Why") or item.title,
                "rule": item.fields.get("Rule") or "",
            })
        elif settled.startswith("stands:"):
            rows.append({
                "id": item.id, "from": "stands",
                "words": item.fields.get("Settled") or "",
                "rule": "",
            })
    try:
        title = formats.section_title(formats.load(paper.header.get("paper") or ""), "out-of-scope")
        section = paper.sections.get(title.lower())
        for item in section.items if section else []:
            before = (item.fields.get("Before go-live") or "").strip().lower()
            if before in ("yes", "true"):
                rows.append({
                    "id": item.id, "from": "go-live",
                    "words": item.title, "rule": "",
                })
    except Unreadable:
        pass
    return rows


def _step(skill, role, paper, inputs, output, by="any", later=None) -> dict:
    return {
        "skill": skill, "role": role, "by": by, "paper": paper,
        "inputs": inputs, "output": output, "capabilities": [],
        "later": later or [],
    }


def _paper_state(root: Path, fmt: dict, item: str | None, topic: str | None, path: Path, runs: list[dict], prog: dict) -> dict:
    about = _about()
    writer_skill = _skill_of(fmt)
    writer_role = str(fmt.get("role") or "")
    paper_name = str(fmt.get("paper") or "")
    rows = _runs_for(runs, item, topic, paper_name)
    review_path = steps.review_path(path, about) if about and path else None
    findings = _findings(review_path) if review_path else []
    paper = read(path) if path.is_file() else None
    waits = []
    listed = []
    if paper:
        waits.extend(_holds_approval_questions(paper, writer_role))
        waits.extend(_open_asks(findings, paper))
        listed = _list_rows(findings, paper)
    allowed = int((prog.get("limits") or {}).get("review_rounds") or 2)
    inputs = steps.inputs_for(fmt, root, item, path if path.is_file() else None, steps.load_all())
    output = str(path.relative_to(root)) if path else ""
    later = _later_points(root, item, fmt) if item else []

    unanswered = [row for row in waits if row.get("why") == "no-answer"]
    if unanswered and (not paper or paper.header.get("status") != "approved"):
        return {
            "place": "make",
            "step": _step(writer_skill, writer_role, paper_name, inputs, output, later=later),
            "waits": waits, "list": listed, "paper": paper_name,
        }

    if not path.is_file() or (paper and paper.header.get("status") == "draft"):
        if fmt.get("skill") in (None, "", "none"):
            return {"place": "check", "step": None, "waits": waits, "list": listed, "paper": paper_name}
        return {
            "place": "make",
            "step": _step(writer_skill, writer_role, paper_name, inputs, output, later=later),
            "waits": waits, "list": listed, "paper": paper_name,
        }

    status = paper.header.get("status")
    last_writer = _last(rows, skill=writer_skill)
    last_about = _last(rows, skill=_about_skill())
    settled = _settlement_on_record(rows)
    text_now = text_sha(path)
    last_checked = _run_sha(last_about)
    last_written = _run_sha(last_writer)
    about_fmt = about or {}
    check_step = _step(
        str(about_fmt.get("skill") or ""), str(about_fmt.get("role") or ""),
        paper_name, steps.inputs_for(about_fmt, root, item, path, steps.load_all()),
        str(review_path.relative_to(root)) if review_path else "",
    )
    make_step = _step(writer_skill, writer_role, paper_name, inputs, output, later=later)

    def settle_step():
        role = _senior(fmt, prog)
        return _step(
            _settle_skill(), role, paper_name,
            steps.inputs_for(about_fmt, root, item, path, steps.load_all()),
            str(review_path.relative_to(root)) if review_path else "",
            by=_by_for_settle(rows, prog, role),
        )

    if settled:
        stamp = str(settled.get("at") or "")
        if _orders(findings) and not _writer_after(rows, stamp, writer_skill):
            return {
                "place": "make", "step": make_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }
        writer_after = _last(
            [row for row in rows if str(row.get("at") or "") > stamp],
            skill=writer_skill,
        )
        about_after_writer = bool(
            writer_after and last_about
            and str(last_about.get("at") or "") > str(writer_after.get("at") or "")
        )
        writer_changed_text = bool(
            writer_after and last_checked and _run_sha(writer_after) and _run_sha(writer_after) != last_checked
        )
        if writer_after and not about_after_writer and (writer_changed_text or not last_about or str(last_about.get("at") or "") < stamp):
            return {
                "place": "check", "step": check_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }
        if about_after_writer and _must_fix_open(findings):
            seen = _must_fix_after(rows, stamp)
            if seen >= 2:
                return {
                    "place": "settle", "step": settle_step(),
                    "waits": waits, "list": listed, "paper": paper_name,
                }
            return {
                "place": "make", "step": make_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }

    passed = _review_passed(review_path, rows) if review_path else False
    if (
        last_about and last_writer
        and str(last_writer.get("at") or "") > str(last_about.get("at") or "")
        and status in ("in-review", "approved")
        and not (passed and last_checked == text_now)
    ):
        return {
            "place": "check", "step": check_step,
            "waits": waits, "list": listed, "paper": paper_name,
        }
    text_changed = bool(last_checked and last_checked != text_now)
    writer_holds_new_text = bool(last_written and last_written == text_now)
    answers_moved = _answers_moved(path, last_about)
    if passed and text_changed:
        if writer_holds_new_text and (
            not last_about or str((last_writer or {}).get("at") or "") > str(last_about.get("at") or "")
        ):
            return {
                "place": "check", "step": check_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }
        if answers_moved and status != "approved":
            return {
                "place": "make", "step": make_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }
        return {
            "place": "check", "step": check_step,
            "waits": waits, "list": listed, "paper": paper_name,
        }

    looked = bool(review_path and review_path.is_file())
    if status in ("in-review", "approved") and (not passed or (last_about and last_checked and last_checked != text_now)):
        if (last_about or looked) and _must_fix_open(findings) and not text_changed:
            used = _rounds_since_pass(
                [row for row in rows if not last_about or str(row.get("at") or "") <= str(last_about.get("at") or "")]
            )
            if used == 0 and looked:
                used = int(read(review_path).header.get("round") or 1)
            if used >= allowed:
                return {
                    "place": "settle", "step": settle_step(),
                    "waits": waits, "list": listed, "paper": paper_name,
                }
            return {
                "place": "make", "step": make_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }
        if not passed or text_changed or not last_about:
            return {
                "place": "check", "step": check_step,
                "waits": waits, "list": listed, "paper": paper_name,
            }

    if passed:
        holding = [row for row in waits if row.get("holds_approval") and row.get("why") != "no-answer"]
        small = [row for row in waits if row.get("why") == "ask" and not row.get("holds_approval")]
        if holding:
            return {
                "place": "approve", "step": None,
                "waits": waits, "list": listed, "paper": paper_name,
            }
        if small and not _small_turn_done(rows, writer_skill):
            turn_at = _first_pass_at(rows)
            if last_writer and str(last_writer.get("at") or "") > turn_at and last_written == text_now:
                pass
            elif last_writer and str(last_writer.get("at") or "") > turn_at and last_written and last_written != text_now:
                return {
                    "place": "check", "step": check_step,
                    "waits": waits, "list": listed, "paper": paper_name,
                }
            else:
                return {
                    "place": "approve", "step": make_step,
                    "waits": waits, "list": listed, "paper": paper_name,
                }
        if small and _small_turn_done(rows, writer_skill):
            turn_writer = None
            first = _first_pass_at(rows)
            for row in rows:
                if row.get("skill") == writer_skill and str(row.get("at") or "") > first:
                    turn_writer = row
                    break
            if turn_writer and _run_sha(turn_writer) and _run_sha(turn_writer) != last_checked:
                if not last_about or str(last_about.get("at") or "") < str(turn_writer.get("at") or ""):
                    return {
                        "place": "check", "step": check_step,
                        "waits": waits, "list": listed, "paper": paper_name,
                    }
        if status == "approved":
            return {"place": "done", "step": None, "waits": waits, "list": listed, "paper": paper_name}
        return {
            "place": "approve", "step": make_step,
            "waits": waits, "list": listed, "paper": paper_name,
        }

    return {
        "place": "make", "step": make_step,
        "waits": waits, "list": listed, "paper": paper_name,
    }


def _standing(root: Path, arg: str, runs: list[dict], prog: dict) -> dict:
    path = (root / arg).resolve()
    if not path.is_file():
        raise Unreadable("no-file", f"{arg} is not there")
    paper = read(path)
    kind = paper.header.get("paper")
    fmt = formats.load(kind)
    topic = paper.header.get("topic")
    return _paper_state(root, fmt, None, topic, path, runs, prog)


def of_paper(root: Path, item: str, paper: str) -> dict:
    root = root.resolve()
    prog = programme.load(root)
    runs = load_runs(root)
    for fmt in _writers():
        if fmt.get("paper") != paper:
            continue
        path = root / steps.paper_path(fmt, item=item)
        return _paper_state(root, fmt, item, None, path, runs, prog)
    raise Unreadable("unknown-paper", f"{paper} is not a paper of this item")


def work(root: Path, arg: str) -> dict:
    root = root.resolve()
    prog = programme.load(root)
    runs = load_runs(root)
    if "/" in arg:
        state = _standing(root, arg, runs, prog)
        state["place"] = state.get("place")
        return state

    item = arg
    writers = _writers()
    known = False
    missing_start = None
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        start = fmt.get("starts_from")
        start_path = root / steps.fill(start, id=item) if start else None
        if path.is_file() or (start_path and start_path.is_file()) or (root / "items" / item).is_dir():
            known = True
            if start_path and not start_path.is_file() and not path.is_file():
                missing_start = steps.fill(start, id=item)
            break
    if not known:
        raise Unreadable("no-file", f"{item} is not there")
    if missing_start:
        raise Unreadable("no-file", f"{missing_start} is not there")

    chosen = None
    waits = []
    listed = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        start = fmt.get("starts_from")
        started = bool(start and (root / steps.fill(start, id=item)).is_file())
        if not path.is_file() and not started:
            prev_ok = True
            names = [row["paper"] for row in writers]
            here = names.index(fmt["paper"])
            if here:
                prev = writers[here - 1]
                prev_path = root / steps.paper_path(prev, item=item)
                if not prev_path.is_file():
                    prev_ok = False
                else:
                    prev_state = _paper_state(root, prev, item, None, prev_path, runs, prog)
                    if prev_state.get("place") not in ("approve", "done") or prev_state.get("step"):
                        prev_ok = False
                        if chosen is None:
                            chosen = prev_state
                            break
            if prev_ok:
                chosen = {
                    "place": "make",
                    "step": _step(
                        _skill_of(fmt), str(fmt.get("role") or ""), fmt["paper"],
                        steps.inputs_for(fmt, root, item, None, steps.load_all()),
                        steps.paper_path(fmt, item=item),
                        later=_later_points(root, item, fmt),
                    ),
                    "waits": waits, "list": listed, "paper": fmt["paper"],
                }
                break
            continue
        state = _paper_state(root, fmt, item, None, path, runs, prog)
        waits.extend(state.get("waits") or [])
        listed.extend(state.get("list") or [])
        if state.get("place") in ("approve", "done") and not state.get("step"):
            chosen = state
            continue
        if state.get("place") != "done":
            chosen = state
            break
        chosen = state
    if chosen is None:
        chosen = {"place": "done", "step": None, "waits": waits, "list": listed}
    chosen["waits"] = waits
    chosen["list"] = listed
    for role_name, holders in (prog.get("roles") or {}).items():
        if not holders:
            chosen["waits"].append({
                "role": role_name, "id": "", "why": "role-not-held",
                "answer": "", "holds_approval": False,
            })
    chosen["approving_role"] = _approver(prog)
    return chosen


def event(root: Path, arg: str, paper: str, name: str) -> dict:
    here = work(root, arg)
    place = here.get("place")
    allowed = {
        "make": {"handover", "no-answer"},
        "check": {"no-must-fix", "must-fix-review-left", "must-fix-last-review"},
        "settle": {"orders", "all-stand", "must-fix-again", "must-fix-second"},
        "approve": {"signed", "owner-confirms", "owner-answers-differently", "small-asks"},
        "done": {"text-changed", "earlier-changed"},
    }
    if name not in allowed.get(place, set()):
        return {"refused": f"{place}: expected one of {sorted(allowed.get(place, set()))}, not {name}"}
    return here
