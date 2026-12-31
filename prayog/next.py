"""The module of next: the one next step for an item or a standing paper."""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

from prayog import checker, formats, programme, record, steps
from prayog.paper import Unreadable, read

QUESTION = "What is the one next step for this item or standing paper?"
READS = "Paper headers, records, formats, the programme file"
WRITES = "Nothing"


def _fmts():
    return steps.load_all()


def _about(all_fmts):
    return steps.about_format(all_fmts)


def _about_path(paper: Path, about: dict) -> Path:
    return steps.review_path(paper, about)


def _recorded_settled(root: Path, item: str | None, topic: str | None, paper: str | None) -> dict[str, str]:
    held = {}
    for data in _override_runs(root, item, topic, paper):
        for row in data.get("settled") or []:
            ident = row.get("id")
            if ident:
                held[str(ident)] = str(row.get("Settled") or "")
    return held


def _closed_by_record(item, recorded: dict[str, str]) -> bool:
    settled = (item.fields.get("Settled") or "").strip()
    lower = settled.lower()
    if not (lower.startswith("stands:") or lower.startswith("not-known:")):
        return False
    return recorded.get(item.id) == settled


def _named_question_id(row) -> str:
    closed = (row.fields.get("Closed by") or "").strip()
    if closed:
        return closed.split()[0]
    settled = (row.fields.get("Settled") or "").strip()
    match = re.search(r"OPQ-[0-9]{2,}", settled)
    return match.group(0) if match else ""


def _question_closes_for(path: Path, qid: str, role: str) -> bool:
    of = read(path).header.get("of")
    if not of or not isinstance(of, str) or not qid:
        return False
    paper_path = path.parent / (of if of.endswith(".md") else of + ".md")
    if not paper_path.is_file():
        return False
    for question in _question_items(read(paper_path)):
        if question.id != qid:
            continue
        status = (question.fields.get("Status") or "").strip().lower()
        finds = (question.fields.get("Finds out") or "").strip().lower()
        decided = (question.fields.get("Decided by") or "").split(",")[0].strip().lower()
        if status == "not-known" and finds == role:
            return True
        if status in ("agreed-open", "confirmed") and decided == role:
            return True
        return False
    return False


def _ask_is_heavy(path: Path, row) -> bool:
    rule = row.fields.get("Rule") or ""
    match = re.search(r"Kind\s+(target|limit|money|personal-data)", rule, re.I)
    if match:
        return True
    quote = (row.fields.get("Quote") or "").strip().strip('"')
    of = read(path).header.get("of")
    if not of or not isinstance(of, str) or not quote:
        return False
    paper_path = path.parent / (of if of.endswith(".md") else of + ".md")
    if not paper_path.is_file():
        return False
    looked = read(paper_path)
    ofmt = formats.load(looked.header.get("paper") or of)
    return checker.quote_on_heavy(looked, ofmt, paper_path.read_text(encoding="utf-8"), quote)


def _ask_still_holds(path: Path, row) -> bool:
    weight = (row.fields.get("Weight") or "").strip().lower()
    if weight != "ask":
        return False
    if not _ask_is_heavy(path, row):
        return False
    status = (row.fields.get("Status") or "").strip().lower()
    settled = (row.fields.get("Settled") or "").strip()
    if status == "open" and settled.lower().startswith("stands:"):
        return False
    if status == "open":
        return True
    if status not in ("fixed", "accepted"):
        return False
    qid = _named_question_id(row)
    if not qid:
        return False
    role = ""
    match = re.search(r"not-known:\s*([a-z][a-z0-9-]*)", settled, re.I)
    if match:
        role = match.group(1).strip().lower()
    if not role:
        of = read(path).header.get("of")
        paper_path = path.parent / (
            of if isinstance(of, str) and of.endswith(".md") else (str(of) + ".md" if of else "")
        )
        if paper_path.is_file():
            for question in _question_items(read(paper_path)):
                if question.id == qid:
                    role = (question.fields.get("Owner") or "").strip().lower()
                    break
    if not role:
        return status == "open"
    return not _question_closes_for(path, qid, role)


def _open_finding_rows(
    path: Path, root: Path | None = None, item: str | None = None, paper: str | None = None,
) -> list[dict]:
    if not path.is_file():
        return []
    paper_obj = read(path)
    findings = paper_obj.sections.get("findings")
    recorded = _recorded_settled(root, item, None, paper) if root is not None else {}
    rows = []
    for row in findings.items if findings else []:
        status = (row.fields.get("Status") or "").strip().lower()
        weight = (row.fields.get("Weight") or "").strip().lower()
        if status != "open" and not (weight == "ask" and _ask_still_holds(path, row)):
            continue
        if root is not None and _closed_by_record(row, recorded):
            continue
        why = (row.fields.get("Why") or "").strip()
        rows.append({
            "id": row.id,
            "weight": (row.fields.get("Weight") or "").strip(),
            "why": " ".join(why.split()[:8]),
        })
    return rows


def _ask_first(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        seen = set()
        for question in _open_questions(path) + _unanswered_owners(path):
            if question["id"] in seen:
                continue
            seen.add(question["id"])
            rows.append({
                "id": question["id"],
                "owner": question["owner"],
                "paper": fmt["paper"],
            })
    return rows


def _holds_approval(root: Path, item: str, writers: list[dict], about: dict | None) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        for question in _assumed_items(path):
            rows.append({
                "id": question.id,
                "paper": fmt["paper"],
                "reason": "assumed",
            })
        for row in _blocking_not_known(path, fmt):
            rows.append({
                "id": row["id"],
                "paper": fmt["paper"],
                "reason": "not-known",
            })
        if about:
            written = _about_path(path, about)
            findings = read(written).sections.get("findings") if written.is_file() else None
            by_id = {row.id: row for row in (findings.items if findings else [])}
            for finding in _open_finding_rows(written, root, item, fmt["paper"]):
                weight = (finding.get("weight") or "").strip().lower()
                if weight == "must fix":
                    rows.append({
                        "id": finding["id"],
                        "paper": fmt["paper"],
                        "reason": "must fix still open",
                    })
                elif weight == "ask" and finding["id"] in by_id and _ask_is_heavy(written, by_id[finding["id"]]):
                    rows.append({
                        "id": finding["id"],
                        "paper": fmt["paper"],
                        "reason": finding.get("why") or "ask still open",
                    })
    return rows


def _approving_role(prog: dict) -> str:
    roles = prog.get("roles") or {}
    if "approver" in roles:
        return "approver"
    return ""


def _open_must_fix_ids(
    path: Path, root: Path | None = None, item: str | None = None, paper: str | None = None,
) -> list[str]:
    if not path.is_file():
        return []
    paper_obj = read(path)
    findings = paper_obj.sections.get("findings")
    recorded = _recorded_settled(root, item, None, paper) if root is not None else {}
    ids = []
    for row in findings.items if findings else []:
        weight = (row.fields.get("Weight") or "").strip().lower()
        status = (row.fields.get("Status") or "").strip().lower()
        if weight == "must fix" and status == "open":
            if root is not None and _closed_by_record(row, recorded):
                continue
            ids.append(row.id)
    return ids


def _open_findings(
    path: Path, root: Path | None = None, item: str | None = None, paper: str | None = None,
) -> bool:
    if not path.is_file():
        return False
    paper_obj = read(path)
    findings = paper_obj.sections.get("findings")
    if findings is None:
        header = paper_obj.header
        return header.get("verdict") == "send-back"
    recorded = _recorded_settled(root, item, None, paper) if root is not None else {}
    for row in findings.items:
        weight = row.fields.get("Weight", "")
        status = row.fields.get("Status", "")
        if weight == "must fix" and status == "open":
            if root is not None and _closed_by_record(row, recorded):
                continue
            if root is None:
                settled = (row.fields.get("Settled") or "").strip().lower()
                if settled.startswith("stands:") or settled.startswith("not-known:"):
                    continue
            return True
    return False


def _open_notes(path: Path) -> bool:
    if not path.is_file():
        return False
    findings = read(path).sections.get("findings")
    for row in findings.items if findings else []:
        weight = (row.fields.get("Weight") or "").strip().lower()
        status = (row.fields.get("Status") or "").strip().lower()
        if weight == "note" and status == "open":
            return True
    return False


def _open_asks(path: Path) -> bool:
    if not path.is_file():
        return False
    findings = read(path).sections.get("findings")
    for row in findings.items if findings else []:
        weight = (row.fields.get("Weight") or "").strip().lower()
        status = (row.fields.get("Status") or "").strip().lower()
        settled = (row.fields.get("Settled") or "").strip().lower()
        if _ask_still_holds(path, row):
            return True
        if weight == "ask" and status == "open" and settled.startswith("stands:"):
            quote = (row.fields.get("Quote") or "").strip().strip('"')
            of = read(path).header.get("of")
            if not of or not isinstance(of, str):
                continue
            paper_path = path.parent / (of if of.endswith(".md") else of + ".md")
            if paper_path.is_file() and quote:
                looked = read(paper_path)
                ofmt = formats.load(looked.header.get("paper") or of)
                if checker.quote_on_heavy(looked, ofmt, paper_path.read_text(encoding="utf-8"), quote):
                    return True
    return False


def _repair_passed(path: Path, root: Path | None, item: str | None, paper: str | None) -> bool:
    if root is None or not path.is_file() or _open_findings(path, root, item, paper):
        return False
    of = read(path).header.get("of")
    if not of or not isinstance(of, str):
        return False
    paper_path = path.parent / (of if of.endswith(".md") else of + ".md")
    if not paper_path.is_file():
        return False
    abouts = record._about_runs(root, item, paper or "")
    if not abouts:
        return False
    last = abouts[-1]
    about_at = last.get("at")
    writers = [fmt for fmt in steps.writer_formats(steps.load_all()) if fmt.get("paper") == paper]
    if writers and item and not _writer_after(root, item, writers[0], about_at):
        return False
    if writers and item:
        for stamp, data in _writer_runs(root, item, paper or "", writers[0]["skill"]):
            if about_at and stamp > about_at and data.get("repair_proven") == about_at:
                return True
    return record.repair_matches(paper_path, last)


def _passed(
    path: Path, root: Path | None = None, item: str | None = None, paper: str | None = None,
) -> bool:
    if (
        path.is_file()
        and read(path).header.get("verdict") == "pass"
        and not _open_findings(path, root, item, paper)
    ):
        return True
    return _repair_passed(path, root, item, paper)


def _repair_list(root: Path | None, item: str | None, paper: str | None) -> list[dict]:
    if root is None or not paper:
        return []
    abouts = record._about_runs(root, item, paper)
    if not abouts:
        return []
    rows = []
    for row in abouts[-1].get("repairs") or []:
        replace = (row.get("replace") or "").strip()
        with_ = (row.get("with") or "").strip()
        if replace and with_:
            rows.append({"id": row.get("id"), "Replace": replace, "With": with_})
    return rows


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


def _heavy_kinds(fmt: dict) -> set[str]:
    for attr in fmt.get("attribute") or []:
        if attr.get("when") == "Kind" and attr.get("when_in"):
            return set(attr["when_in"])
    return set()


def _open_questions(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    paper = read(path)
    rows = []
    for item in _question_items(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        if status == "later":
            continue
        if not item.fields.get("Answer"):
            rows.append({"id": item.id, "owner": item.fields.get("Owner", "")})
    return rows


def _unanswered_owners(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    paper = read(path)
    rows = []
    for item in _question_items(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        if status in ("later", "confirmed", "agreed-open", "not-known"):
            continue
        if status == "assumed" or not item.fields.get("Answer"):
            rows.append({"id": item.id, "owner": item.fields.get("Owner", "")})
    return rows


def _assumed_items(path: Path) -> list:
    if not path.is_file():
        return []
    return [item for item in _question_items(read(path)) if item.fields.get("Status") == "assumed"]


def _later_items(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        for question in _question_items(read(path)):
            if (question.fields.get("Status") or "").strip().lower() != "later":
                continue
            rows.append({
                "id": question.id,
                "paper": fmt["paper"],
                "owner": question.fields.get("Owner", ""),
                "title": question.title,
            })
    carried = set()
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        paper = read(path)
        for section in paper.sections.values():
            for held in section.items:
                carried.update(re.findall(r"OPQ-[0-9]{2,}", held.fields.get("Carries") or ""))
    return [row for row in rows if row["id"] not in carried]


def _agreed_open_items(path: Path) -> list:
    if not path.is_file():
        return []
    return [item for item in _question_items(read(path)) if item.fields.get("Status") == "agreed-open"]


def _agreed_open(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        for question in _agreed_open_items(path):
            rows.append({
                "id": question.id,
                "paper": fmt["paper"],
                "owner": question.fields.get("Owner", ""),
                "meanwhile": question.fields.get("Meanwhile", ""),
                "look_again": question.fields.get("Look again", ""),
            })
    return rows


def _not_known_items(path: Path) -> list:
    if not path.is_file():
        return []
    return [item for item in _question_items(read(path)) if item.fields.get("Status") == "not-known"]


def _paper_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _pass_stale(root: Path, item: str, fmt: dict, path: Path) -> bool:
    if not path.is_file():
        return False
    if not record.last_review_passed(root, path, item, fmt["paper"]):
        return False
    return not record.checksums_hold(root, item, fmt["paper"], path)


def _writer_holds_text(root: Path, item: str, fmt: dict, path: Path) -> bool:
    last = record._last_writer_run(root, item, fmt["paper"])
    held = last.get("pass_sha")
    if not held:
        return False
    return held == record.pass_sha(path)


def _must_fix_without_pair(path: Path) -> bool:
    if not path.is_file():
        return False
    findings = read(path).sections.get("findings")
    for row in findings.items if findings else []:
        weight = (row.fields.get("Weight") or "").strip().lower()
        status = (row.fields.get("Status") or "").strip().lower()
        if weight == "must fix" and status == "open":
            if not ((row.fields.get("Replace") or "").strip() and (row.fields.get("With") or "").strip()):
                return True
    return False


def _closing_follow(root: Path, item: str, fmt: dict, written: Path | None) -> str | None:
    if not written or not written.is_file():
        return None
    abouts = record._about_runs(root, item, fmt["paper"])
    closing = None
    closing_at = ""
    for run in abouts:
        if run.get("closing"):
            closing = run
            closing_at = str(run.get("at") or "")
    if not closing or not closing_at:
        return None
    if str(closing.get("outcome") or "").strip().lower() == "pass":
        return None
    later = [run for run in abouts if str(run.get("at") or "") > closing_at]
    if not _writer_after(root, item, fmt, closing_at):
        if _open_findings(written, root, item, fmt["paper"]):
            item_id, topic = _ids(root / steps.paper_path(fmt, item=item))
            overs = _override_runs(root, item_id or item, topic, fmt["paper"])
            if overs and str(overs[-1].get("at") or "") > closing_at:
                return None
            if _must_fix_without_pair(written):
                return "settle"
            return "writer"
        return None
    if not later:
        paper_path = root / steps.paper_path(fmt, item=item)
        if paper_path.is_file() and (
            _repair_passed(written, root, item, fmt["paper"])
            or (
                record.last_review_passed(root, paper_path, item, fmt["paper"])
                and record.checksums_hold(root, item, fmt["paper"], paper_path)
            )
        ):
            return None
        return "look"
    last = abouts[-1]
    outcome = str(last.get("outcome") or "").strip().lower()
    if outcome == "pass" or _passed(written, root, item, fmt["paper"]):
        return None
    if _open_findings(written, root, item, fmt["paper"]):
        item_id, topic = _ids(root / steps.paper_path(fmt, item=item))
        overs = _override_runs(root, item_id or item, topic, fmt["paper"])
        if overs and str(overs[-1].get("at") or "") > closing_at:
            return None
        return "settle"
    return None


def _pass_settled_at(root: Path, item: str, fmt: dict) -> str:
    stamp = ""
    held = ""
    abouts = record._about_runs(root, item, fmt["paper"])
    if abouts and (
        str(abouts[-1].get("outcome") or "").strip().lower() == "pass"
        or record.last_review_passed(
            root, root / steps.paper_path(fmt, item=item), item, fmt["paper"]
        )
    ):
        stamp = str(abouts[-1].get("at") or "")
        held = str(abouts[-1].get("pass_sha") or "")
    for when, data in _writer_runs(root, item, fmt["paper"], fmt.get("skill") or ""):
        moved = str(data.get("pass_moved") or "")
        if moved and when > stamp and moved != held:
            stamp = when
            held = moved
    return stamp


def _approval_holds(root: Path, item: str, fmt: dict, path: Path) -> bool:
    header = steps.header_of(path) or {}
    if header.get("status") != "approved":
        return False
    if not path.is_file() or not record.checksums_hold(root, item, fmt["paper"], path):
        return False
    settled = _pass_settled_at(root, item, fmt)
    if not settled:
        return True
    writers = _writer_runs(root, item, fmt["paper"], fmt.get("skill") or "")
    if not writers:
        return True
    if all("status" not in data for _, data in writers):
        return True
    after = [data for stamp, data in writers if stamp > settled]
    if not after:
        return False
    return (after[-1].get("status") or "") == "approved"


def _paper_changed(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        runs = _writer_runs(root, item, fmt["paper"], fmt.get("skill") or "")
        if not runs:
            continue
        held = runs[-1][1].get("paper_sha")
        if held and held != _paper_sha(path):
            rows.append({"paper": fmt["paper"], "skill": fmt.get("skill") or ""})
    return rows


def _options_changed(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        runs = _writer_runs(root, item, fmt["paper"], fmt.get("skill") or "")
        if not runs:
            continue
        held = {
            row.get("id"): row
            for row in (runs[-1][1].get("not_known_options") or [])
            if row.get("id")
        }
        if not held:
            continue
        for question in _not_known_items(path):
            old = held.get(question.id)
            if not old:
                continue
            now = question.fields.get("Options", "")
            if now != (old.get("options") or ""):
                rows.append({
                    "id": question.id,
                    "paper": fmt["paper"],
                    "owner": question.fields.get("Owner") or old.get("owner") or "",
                })
    return rows


def _notes_stood(root: Path, item: str, writers: list[dict], about: dict | None) -> list[dict]:
    if not about:
        return []
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        header = steps.header_of(path) or {}
        if header.get("status") == "approved":
            continue
        item_id, topic = _ids(path) if path.is_file() else (item, None)
        if not _override_runs(root, item_id or item, topic, fmt["paper"]):
            continue
        for data in _override_runs(root, item_id or item, topic, fmt["paper"]):
            for row in data.get("settled") or []:
                settled = str(row.get("Settled") or "")
                weight = str(row.get("Weight") or "").strip().lower()
                if weight in ("note", "ask") and settled.lower().startswith("stands:"):
                    rows.append({
                        "id": row.get("id"),
                        "paper": fmt["paper"],
                        "Quote": "",
                    })
    return rows


def _missing_roles(root: Path, item: str, writers: list[dict], prog: dict) -> list[str]:
    known = set((prog.get("roles") or {}))
    found = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        for question in _question_items(read(path)):
            for field in ("Finds out", "Owner"):
                role = (question.fields.get(field) or "").strip()
                if role and role not in known and role not in found:
                    found.append(role)
    return found


def _risk_blob(path: Path, fmt: dict) -> str:
    paper = read(path)
    try:
        title = formats.section_title(fmt, "risks")
    except Unreadable:
        return ""
    section = paper.sections.get(title.lower())
    if not section:
        return ""
    return " ".join(
        it.id + " " + it.title + " " + " ".join(it.fields.values())
        for it in section.items
    )


def _not_known(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        for question in _not_known_items(path):
            rows.append({
                "id": question.id,
                "paper": fmt["paper"],
                "role": question.fields.get("Finds out", ""),
                "kind": question.fields.get("Kind", ""),
                "title": question.title,
            })
    return rows


def _blocking_not_known(path: Path, fmt: dict) -> list[dict]:
    if not path.is_file():
        return []
    blob = _risk_blob(path, fmt)
    rows = []
    for question in _not_known_items(path):
        kind = (question.fields.get("Kind") or "").strip().lower()
        if kind == "fact" and question.id in blob:
            continue
        rows.append({
            "id": question.id,
            "paper": fmt["paper"],
            "role": question.fields.get("Finds out", ""),
            "kind": question.fields.get("Kind", ""),
            "title": question.title,
        })
    return rows


def _unconfirmed(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        heavy_kinds = _heavy_kinds(fmt)
        prev = record._prev_run(root, item, fmt["paper"])
        was = {
            row.get("question")
            for row in (prev or {}).get("confirmed") or []
            if row.get("question")
        }
        by_role: dict[str, dict] = {}
        for question in _assumed_items(path):
            role = question.fields.get("Owner", "")
            entry = by_role.setdefault(
                role,
                {
                    "paper": fmt["paper"],
                    "role": role,
                    "assumed": [],
                    "heavy": [],
                    "asked": [],
                    "was_confirmed": [],
                },
            )
            asked = {
                "id": question.id,
                "title": question.title,
                "answer": question.fields.get("Answer", ""),
            }
            entry["asked"].append(asked)
            if question.fields.get("Kind") in heavy_kinds:
                entry["heavy"].append(question.id)
            else:
                entry["assumed"].append(question.id)
            if question.id in was:
                entry["was_confirmed"].append(question.id)
        rows.extend(by_role.values())
    return rows


def _skill_runs(root: Path, item: str, paper: str, skill: str) -> list[tuple[str, dict]]:
    runs = root / "runs"
    if not runs.is_dir() or not skill:
        return []
    found = []
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if data.get("skill") == skill and data.get("item") == item and data.get("paper") == paper:
            found.append((str(data.get("at") or ""), data))
    found.sort(key=lambda row: row[0])
    return found


def _writer_runs(root: Path, item: str, paper: str, skill: str) -> list[tuple[str, dict]]:
    return _skill_runs(root, item, paper, skill)


def _about_at(root: Path, item: str, fmt: dict, about: dict | None) -> str | None:
    if not about:
        return None
    runs = _skill_runs(root, item, fmt["paper"], about["skill"])
    return runs[-1][0] if runs else None


def _unrecorded_reviews(root: Path, item: str, writers: list[dict], about: dict | None) -> list[str]:
    if not about:
        return []
    missing = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        written = _about_path(path, about)
        if not written.is_file():
            continue
        header = read(written).header
        round_n = header.get("round")
        runs = _skill_runs(root, item, fmt["paper"], about["skill"])
        last_round = runs[-1][1].get("round") if runs else None
        if not runs or last_round != round_n:
            missing.append(str(written.relative_to(root)))
    return missing


def _writer_after(root: Path, item: str, fmt: dict, about_at: str | None) -> bool:
    if not about_at:
        return False
    return any(stamp > about_at for stamp, _ in _writer_runs(root, item, fmt["paper"], fmt["skill"]))


def _writer_after_overturn(root: Path, item: str, fmt: dict, overturn_at: str | None) -> bool:
    if not overturn_at:
        return True
    return any(stamp > overturn_at for stamp, _ in _writer_runs(root, item, fmt["paper"], fmt["skill"]))


def _overturn(root: Path, item: str, fmt: dict) -> str | None:
    runs = _writer_runs(root, item, fmt["paper"], fmt["skill"])
    found = None
    for index in range(1, len(runs)):
        stamp, last = runs[index]
        _, prev = runs[index - 1]
        if int(last.get("recommendations_rejected") or 0) > int(prev.get("recommendations_rejected") or 0):
            found = stamp
    return found


def _about_counts(path: Path, overturn_at: str | None, about_at: str | None) -> bool:
    if not path.is_file():
        return False
    if overturn_at is None:
        return True
    if not about_at:
        return False
    return about_at > overturn_at


def _about_ok(
    path: Path, overturn_at: str | None, about_at: str | None,
    root: Path | None = None, item: str | None = None, paper: str | None = None,
) -> bool:
    return _about_counts(path, overturn_at, about_at) and _passed(path, root, item, paper)


def _answer(skill, role, paper, inputs, output, waiting=False, stopped=None, capabilities=None,
            questions=None, unconfirmed=None, confirm=None, not_known=None,
            waits_for=None, agreed_open=None) -> dict:
    return {
        "skill": skill,
        "role": role,
        "paper": paper,
        "inputs": inputs,
        "output": output,
        "capabilities": list(capabilities or []),
        "waiting_for_answers": waiting,
        "unconfirmed": list(unconfirmed or []),
        "not_known": list(not_known or []),
        "agreed_open": list(agreed_open or []),
        "waits_for": waits_for,
        "confirm": confirm,
        "stopped": stopped,
        "questions": list(questions or []),
        "open_findings": [],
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


def _senior(fmt: dict, about: dict | None, prog: dict) -> tuple[str | None, str | None]:
    if not about:
        return None, None
    prefix = about.get("settle_prefix") or ""
    skill = about.get("settle_skill") or ""
    role = prefix + (fmt.get("role") or "")
    holders = (prog.get("roles") or {}).get(role) or []
    if not prefix or not skill or not holders:
        return None, None
    return skill, role


def _override_runs(root: Path, item: str | None, topic: str | None, paper: str | None) -> list[dict]:
    runs = root / "runs"
    if not runs.is_dir():
        return []
    found = []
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
            found.append(data)
        elif topic and data.get("topic") == topic:
            found.append(data)
    found.sort(key=lambda row: str(row.get("at") or ""))
    return found


def _stands_listed(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        header = steps.header_of(path) or {}
        if header.get("status") == "approved":
            continue
        item_id, topic = _ids(path) if path.is_file() else (item, None)
        for data in _override_runs(root, item_id or item, topic, fmt["paper"]):
            for row in data.get("settled") or []:
                settled = str(row.get("Settled") or "")
                if settled.lower().startswith("stands:"):
                    rows.append({
                        "id": row.get("id"),
                        "paper": fmt["paper"],
                        "Settled": settled,
                        "Settled by": row.get("Settled by") or "",
                    })
    return rows


def _needs_writer_after_settle(path: Path) -> bool:
    if not path.is_file():
        return False
    paper = read(path)
    findings = paper.sections.get("findings")
    for item in findings.items if findings else []:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        settled = (item.fields.get("Settled") or "").strip().lower()
        if status == "open" and (
            settled.startswith("fix:") or settled.startswith("not-known:")
        ):
            return True
    return False


def _offer_settle(fmt, root, path, written, about, skill, role, all_fmts, unconfirmed, not_known) -> dict:
    inputs = []
    for rel in (
        str(path.relative_to(root)),
        str(written.relative_to(root)),
        *steps.inputs_for(fmt, root, (steps.header_of(path) or {}).get("id"), None, all_fmts),
    ):
        if rel not in inputs:
            inputs.append(rel)
    folder = steps.standing_folder(all_fmts)
    if folder and folder not in inputs:
        inputs.append(folder)
    return _answer(
        skill, role, about["paper"], inputs,
        str(written.relative_to(root)), capabilities=about.get("needs"),
        unconfirmed=unconfirmed, not_known=not_known,
    )


def _offer_about(
    root, paper_path: Path, about: dict, prog: dict, all_fmts, unconfirmed, not_known=None,
    hold_rounds: bool = False,
) -> dict:
    written = _about_path(paper_path, about)
    used = _rounds_used(written)
    item, topic = _ids(paper_path)
    header = steps.header_of(paper_path) or {}
    extra = _overrides(root, item, topic, header.get("paper"))
    allowed = _allowed(prog, extra)
    if (
        not hold_rounds
        and used >= allowed
        and written.is_file()
        and read(written).header.get("verdict") != "pass"
        and not _repair_passed(written, root, item, header.get("paper"))
    ):
        return _answer(
            None, None, about["paper"], [],
            str(written.relative_to(root)), stopped="review_rounds", unconfirmed=unconfirmed,
            not_known=not_known,
        )
    inputs = steps.inputs_for(about, root, None, paper_path, all_fmts)
    written = _about_path(paper_path, about)
    rel_review = str(written.relative_to(root)) if written.is_file() else ""
    if rel_review and rel_review not in inputs:
        inputs.append(rel_review)
    item, topic = _ids(paper_path)
    header = steps.header_of(paper_path) or {}
    runs = _override_runs(root, item, topic, header.get("paper"))
    if runs:
        stamp = str(runs[-1].get("at") or "")
        folder_runs = root / "runs"
        if folder_runs.is_dir() and stamp:
            for path in folder_runs.rglob("*.json"):
                try:
                    data = json.loads(path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    continue
                if data.get("override") and str(data.get("at") or "") == stamp:
                    rel = str(path.relative_to(root))
                    if rel not in inputs:
                        inputs.append(rel)
                    break
    folder = steps.standing_folder(all_fmts)
    if folder and folder not in inputs:
        inputs.append(folder)
    offered = _answer(
        about["skill"], about["role"], about["paper"], inputs,
        str(written.relative_to(root)), capabilities=about.get("needs"), unconfirmed=unconfirmed,
        not_known=not_known,
    )
    kind = header.get("paper")
    if kind:
        fmt = formats.load(kind)
        if fmt.get("journey"):
            held = record._prev_table_run(root, item, kind)
            if held:
                offered["table_run"] = str(held[0].relative_to(root))
    return offered


def _offer_writer(fmt, root, item, all_fmts, waiting=False, questions=None, unconfirmed=None,
                  not_known=None) -> dict:
    inputs = steps.inputs_for(fmt, root, item, None, all_fmts)
    return _answer(
        fmt["skill"], fmt["role"], fmt["paper"], inputs,
        steps.paper_path(fmt, item=item), capabilities=fmt.get("needs"),
        waiting=waiting, questions=questions, unconfirmed=unconfirmed, not_known=not_known,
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


def _confirm_of(writers: list[dict], unconfirmed: list[dict]) -> dict | None:
    papers = {row["paper"] for row in unconfirmed}
    for fmt in writers:
        if fmt["paper"] in papers:
            return {"skill": fmt["skill"], "paper": fmt["paper"]}
    return None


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
            if _passed(written, root, header.get("id"), header.get("paper")):
                return _answer(None, None, header.get("paper"), [], None)
            return _offer_about(root, path, about, prog, all_fmts, [])
        return _answer(None, None, header.get("paper"), [], None)

    item = arg
    writers = steps.writer_formats(all_fmts)
    if not _item_known(root, item, writers):
        raise Unreadable("no-file", f"{item} is not there")
    by_name = {fmt["paper"]: fmt for fmt in all_fmts}
    unconfirmed = _unconfirmed(root, item, writers)
    not_known = _not_known(root, item, writers)

    def paper_of(fmt: dict) -> Path:
        return root / steps.paper_path(fmt, item=item)

    for fmt in writers:
        path = paper_of(fmt)
        if not path.is_file():
            continue
        prev = record._prev_run(root, item, fmt["paper"])
        paper = read(path)
        lost = record.lost_answers((prev or {}).get("confirmed"), paper)
        lost += record.lost_behaviour((prev or {}).get("behaviour"), paper)
        if lost:
            return _offer_writer(
                fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
            ) | {"stopped": "answer-lost", "lost": lost}

    for fmt in writers:
        path = paper_of(fmt)
        header = steps.header_of(path)
        if not header:
            continue
        if header.get("status") == "approved" and (_open_questions(path) or _assumed_items(path)):
            return _answer(
                None, None, fmt["paper"], [], str(path.relative_to(root)),
                stopped="unconfirmed", unconfirmed=unconfirmed, not_known=not_known,
            )

    for fmt in writers:
        path = paper_of(fmt)
        if not path.is_file():
            continue
        questions = _open_questions(path)
        if questions and not _pass_stale(root, item, fmt, path):
            return _offer_writer(
                fmt, root, item, all_fmts, waiting=True, questions=questions,
                unconfirmed=unconfirmed, not_known=not_known,
            )

    overturns = {fmt["paper"]: _overturn(root, item, fmt) for fmt in writers}

    def earlier_overturn(fmt: dict) -> str | None:
        latest = None
        for other in writers:
            if other["paper"] == fmt["paper"]:
                break
            stamp = overturns.get(other["paper"])
            if stamp is not None and (latest is None or stamp > latest):
                latest = stamp
        return latest

    def overturn_for(fmt: dict) -> str | None:
        own = overturns.get(fmt["paper"])
        earlier = earlier_overturn(fmt)
        if own is None:
            return earlier
        if earlier is None:
            return own
        return own if own > earlier else earlier

    def ready(name: str) -> bool:
        fmt = by_name[name]
        path = paper_of(fmt)
        header = steps.header_of(path)
        if not header:
            return False
        written = _about_path(path, about) if about else None
        overturn_at = overturn_for(fmt)
        about_at = _about_at(root, item, fmt, about)
        valid = bool(written and _about_ok(written, overturn_at, about_at, root, item, fmt["paper"]))
        if (
            path.is_file()
            and record.held_pass_sha(root, item, fmt["paper"])
            and record.last_review_passed(root, path, item, fmt["paper"])
            and record.checksums_hold(root, item, fmt["paper"], path)
        ):
            valid = True
        if header.get("status") == "approved":
            if path.is_file() and not record.checksums_hold(root, item, fmt["paper"], path):
                if record._about_runs(root, item, fmt["paper"]):
                    return False
            if path.is_file() and not _approval_holds(root, item, fmt, path):
                return False
            return valid and not (written and _open_asks(written))
        if header.get("status") != "in-review" or not about:
            return False
        if not valid:
            return False
        if (
            path.is_file()
            and record.last_review_passed(root, path, item, fmt["paper"])
            and record.checksums_hold(root, item, fmt["paper"], path)
        ):
            return not (written and _open_asks(written))
        item_id, topic = _ids(path) if path.is_file() else (item, None)
        overs = _override_runs(root, item_id or item, topic, fmt["paper"])
        if overs and about_at and about_at > str(overs[-1].get("at") or "") and _passed(
            written, root, item, fmt["paper"]
        ):
            if written and (_open_notes(written) or _open_asks(written)):
                held = _writer_after(root, item, fmt, about_at)
            else:
                held = True
        else:
            held = _writer_after(root, item, fmt, about_at)
        if path.is_file() and record._about_runs(root, item, fmt["paper"]):
            if not record.checksums_hold(root, item, fmt["paper"], path):
                return False
        return held

    for fmt in writers:
        if fmt.get("home") not in ("meta", "same"):
            continue
        path = paper_of(fmt)
        header = steps.header_of(path)
        start = fmt.get("starts_from")
        if header is None:
            if start:
                started = root / steps.fill(start, id=item)
                if not started.is_file():
                    continue
            elif fmt.get("after") and not all(ready(name) for name in fmt.get("after") or []):
                continue
            offered = _offer_writer(fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known)
            for prev_name in fmt.get("after") or []:
                prev = by_name[prev_name]
                prev_path = paper_of(prev)
                prev_written = _about_path(prev_path, about) if about else None
                if prev_written and _repair_passed(prev_written, root, item, prev["paper"]):
                    offered["repairs"] = _repair_list(root, item, prev["paper"])
            return offered
        status = header.get("status")
        written = _about_path(path, about) if about else None
        overturn_at = overturn_for(fmt)
        about_at = _about_at(root, item, fmt, about)
        about_ok = bool(written and _about_counts(written, overturn_at, about_at))
        if (
            path.is_file()
            and record.held_pass_sha(root, item, fmt["paper"])
            and record.last_review_passed(root, path, item, fmt["paper"])
            and record.checksums_hold(root, item, fmt["paper"], path)
        ):
            about_ok = True
        if about and written:
            follow = _closing_follow(root, item, fmt, written)
            if follow == "writer":
                offered = _offer_writer(
                    fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                )
                offered["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                return offered
            if follow == "look":
                return _offer_about(
                    root, path, about, prog, all_fmts, unconfirmed, not_known, hold_rounds=True,
                )
            if follow == "settle":
                item_id, topic = _ids(path)
                skill_s, role_s = _senior(fmt, about, prog)
                if skill_s and not record._prior_agent_settlement(root, item_id or item, topic, fmt["paper"]):
                    return _offer_settle(
                        fmt, root, path, written, about, skill_s, role_s, all_fmts,
                        unconfirmed, not_known,
                    )
                stopped = _answer(
                    None, None, fmt["paper"], [],
                    str(written.relative_to(root)), stopped="review_rounds",
                    unconfirmed=unconfirmed, not_known=not_known,
                )
                stopped["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                stopped["person_settles"] = role_s
                return stopped
        if about and _pass_stale(root, item, fmt, path):
            if not _writer_holds_text(root, item, fmt, path):
                return _offer_writer(
                    fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                )
            return _offer_about(root, path, about, prog, all_fmts, unconfirmed, not_known)
        if (
            status == "approved"
            and path.is_file()
            and record.checksums_hold(root, item, fmt["paper"], path)
            and not _approval_holds(root, item, fmt, path)
        ):
            settled = _pass_settled_at(root, item, fmt)
            if settled and _writer_after(root, item, fmt, settled):
                return _answer(
                    None, _approving_role(prog), fmt["paper"], [],
                    str(path.relative_to(root)),
                    unconfirmed=unconfirmed, not_known=not_known,
                )
            return _offer_writer(
                fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
            )
        if status == "draft":
            if about and record._about_runs(root, item, fmt["paper"]) and not record.checksums_hold(
                root, item, fmt["paper"], path
            ):
                if record.last_review_passed(root, path, item, fmt["paper"]):
                    if not _writer_holds_text(root, item, fmt, path):
                        return _offer_writer(
                            fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                        )
                    return _offer_about(root, path, about, prog, all_fmts, unconfirmed, not_known)
            return _offer_writer(fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known)
        if status == "in-review" and about:
            used = _rounds_used(written) if written and about_ok else 0
            item_id, topic = _ids(path)
            extra = _overrides(root, item_id or item, topic, fmt["paper"])
            allowed = _allowed(prog, extra)
            skill_s, role_s = _senior(fmt, about, prog)
            if extra and skill_s and written:
                last = (_override_runs(root, item_id or item, topic, fmt["paper"]) or [{}])[-1]
                stamp = last.get("at")
                if stamp and _needs_writer_after_settle(written) and not _writer_after(root, item, fmt, stamp):
                    return _offer_writer(
                        fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                    )
                if (
                    stamp
                    and about_at
                    and about_at > stamp
                    and _writer_after(root, item, fmt, stamp)
                    and _needs_writer_after_settle(written)
                ):
                    turns = [
                        when for when, _ in _writer_runs(root, item, fmt["paper"], fmt["skill"])
                        if when > stamp
                    ]
                    if len(turns) < 2:
                        return _offer_writer(
                            fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                        )
                    stopped = _answer(
                        None, None, fmt["paper"], [],
                        str(written.relative_to(root)), stopped="review_rounds",
                        unconfirmed=unconfirmed, not_known=not_known,
                    )
                    stopped["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                    stopped["person_settles"] = role_s
                    try:
                        record.check_override(root, written)
                    except Unreadable as err:
                        stopped["override"] = None
                        stopped["missing"] = err.message + " Settled by a person is required."
                    return stopped
                if stamp and _writer_after(root, item, fmt, stamp):
                    turns = [
                        when for when, _ in _writer_runs(root, item, fmt["paper"], fmt["skill"])
                        if when > stamp
                    ]
                    if turns and (not about_at or about_at < turns[-1]):
                        return _offer_about(
                            root, path, about, prog, all_fmts, unconfirmed, not_known,
                            hold_rounds=True,
                        )
            if written and about_ok and _open_findings(written, root, item, fmt["paper"]):
                if used >= allowed:
                    skill, role = _senior(fmt, about, prog)
                    if skill and extra == 0:
                        return _offer_settle(
                            fmt, root, path, written, about, skill, role, all_fmts,
                            unconfirmed, not_known,
                        )
                    stopped = _answer(
                        None, None, fmt["paper"], [],
                        str(written.relative_to(root)), stopped="review_rounds",
                        unconfirmed=unconfirmed, not_known=not_known,
                    )
                    stopped["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                    if extra and skill and record._prior_agent_settlement(
                        root, item_id or item, topic, fmt["paper"],
                    ):
                        stopped["person_settles"] = role
                        try:
                            record.check_override(root, written)
                        except Unreadable as err:
                            stopped["override"] = None
                            stopped["missing"] = err.message
                    return stopped
                skill, role = _senior(fmt, about, prog)
                if extra and skill:
                    last = (_override_runs(root, item_id or item, topic, fmt["paper"]) or [{}])[-1]
                    stamp = last.get("at")
                    if not _writer_after(root, item, fmt, stamp):
                        offered = _offer_writer(
                            fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                        )
                        offered["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                        return offered
                    return _offer_about(root, path, about, prog, all_fmts, unconfirmed, not_known)
                offered = _offer_writer(
                    fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                )
                offered["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                return offered
            if about_at and (overturn_at is None or about_at > overturn_at) and not (written and written.is_file()):
                lost = _answer(
                    None, None, fmt["paper"], [],
                    str((written or path).relative_to(root)), stopped="review-lost",
                    unconfirmed=unconfirmed, not_known=not_known,
                )
                lost["override"] = None
                return lost
            skill, role = _senior(fmt, about, prog)
            if extra and skill and written and _needs_writer_after_settle(written):
                last = (_override_runs(root, item_id or item, topic, fmt["paper"]) or [{}])[-1]
                if not _writer_after(root, item, fmt, last.get("at")):
                    return _offer_writer(
                        fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                    )
            if extra and skill and written:
                last = (_override_runs(root, item_id or item, topic, fmt["paper"]) or [{}])[-1]
                stamp = last.get("at")
                if (
                    stamp
                    and about_at
                    and about_at > stamp
                    and _writer_after(root, item, fmt, stamp)
                    and not _passed(written, root, item, fmt["paper"])
                    and _needs_writer_after_settle(written)
                ):
                    turns = [
                        when for when, _ in _writer_runs(root, item, fmt["paper"], fmt["skill"])
                        if when > stamp
                    ]
                    if len(turns) < 2:
                        return _offer_writer(
                            fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                        )
                    stopped = _answer(
                        None, None, fmt["paper"], [],
                        str(written.relative_to(root)), stopped="review_rounds",
                        unconfirmed=unconfirmed, not_known=not_known,
                    )
                    stopped["open_findings"] = _open_must_fix_ids(written, root, item, fmt["paper"])
                    stopped["person_settles"] = role
                    return stopped
            if (
                written
                and _repair_passed(written, root, item, fmt["paper"])
                and path.is_file()
                and record.checksums_hold(root, item, fmt["paper"], path)
                and not _open_asks(written)
            ):
                continue
            if not written or not about_ok or not _passed(written, root, item, fmt["paper"]):
                if earlier_overturn(fmt) and not _writer_after_overturn(root, item, fmt, earlier_overturn(fmt)):
                    return _offer_writer(
                        fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                    )
                offered = _offer_about(root, path, about, prog, all_fmts, unconfirmed, not_known)
                if written and _writer_after(root, item, fmt, about_at) and _repair_list(root, item, fmt["paper"]):
                    offered["needs_review"] = True
                return offered
            if extra and skill and written and about_at:
                last = (_override_runs(root, item_id or item, topic, fmt["paper"]) or [{}])[-1]
                if last.get("at") and about_at > last.get("at") and _passed(written, root, item, fmt["paper"]):
                    if not (_open_notes(written) or _open_asks(written)):
                        continue
            if (
                written
                and _repair_passed(written, root, item, fmt["paper"])
                and path.is_file()
                and record.checksums_hold(root, item, fmt["paper"], path)
                and not _open_asks(written)
            ):
                continue
            if not _writer_after(root, item, fmt, about_at):
                if (
                    path.is_file()
                    and record.last_review_passed(root, path, item, fmt["paper"])
                    and record.checksums_hold(root, item, fmt["paper"], path)
                    and not (written and _open_asks(written))
                    and not (written and _open_findings(written, root, item, fmt["paper"]))
                ):
                    continue
                offered = _offer_writer(
                    fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                )
                if written and _repair_passed(written, root, item, fmt["paper"]):
                    offered["repairs"] = _repair_list(root, item, fmt["paper"])
                return offered
            if written and _repair_passed(written, root, item, fmt["paper"]) and (
                _open_notes(written) or _open_asks(written)
            ):
                abouts = record._about_runs(root, item, fmt["paper"])
                of = read(written).header.get("of")
                named = of if isinstance(of, str) and of.endswith(".md") else (str(of) + ".md" if of else path.name)
                paper_path = written.parent / named
                if abouts and paper_path.is_file() and record.repair_matches(paper_path, abouts[-1]):
                    turns = [
                        when for when, _ in _writer_runs(root, item, fmt["paper"], fmt["skill"])
                        if about_at and when > about_at
                    ]
                    if len(turns) < 2:
                        offered = _offer_writer(
                            fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                        )
                        offered["repairs"] = _repair_list(root, item, fmt["paper"])
                        return offered
            continue
        if status != "approved":
            offered = _offer_writer(fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known)
            if written and _repair_passed(written, root, item, fmt["paper"]):
                offered["repairs"] = _repair_list(root, item, fmt["paper"])
            return offered
        if written and _open_asks(written):
            return _offer_writer(fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known)
        if about and (not written or not _about_ok(written, overturn_at, about_at, root, item, fmt["paper"])):
            if about_at and (overturn_at is None or about_at > overturn_at) and not (written and written.is_file()):
                lost = _answer(
                    None, None, fmt["paper"], [],
                    str((written or path).relative_to(root)), stopped="review-lost",
                    unconfirmed=unconfirmed, not_known=not_known,
                )
                lost["override"] = None
                return lost
            if earlier_overturn(fmt) and not _writer_after_overturn(root, item, fmt, earlier_overturn(fmt)):
                return _offer_writer(
                    fmt, root, item, all_fmts, unconfirmed=unconfirmed, not_known=not_known,
                )
            return _offer_about(root, path, about, prog, all_fmts, unconfirmed, not_known)

    for fmt in writers:
        start = fmt.get("starts_from")
        if not start:
            continue
        path = paper_of(fmt)
        started = root / steps.fill(start, id=item)
        if path.parent.is_dir() and not path.is_file() and not started.is_file():
            raise Unreadable("no-file", f"{steps.fill(start, id=item)} is not there")

    if unconfirmed:
        confirm = _confirm_of(writers, unconfirmed)
        return _answer(
            None, None, None, [], None, unconfirmed=unconfirmed, confirm=confirm, not_known=not_known,
        )
    blocking = []
    for fmt in writers:
        path = paper_of(fmt)
        header = steps.header_of(path)
        if header and header.get("status") != "approved":
            blocking.extend(_blocking_not_known(path, fmt))
    stands = _stands_listed(root, item, writers)
    if blocking:
        answer = _answer(
            None, blocking[0]["role"], blocking[0]["paper"], [], None,
            unconfirmed=unconfirmed, not_known=not_known, waits_for=blocking[0]["role"],
        )
        answer["stands"] = stands
        return answer
    answer = _answer(None, None, None, [], None, unconfirmed=unconfirmed, not_known=not_known)
    answer["stands"] = stands
    return answer


def _print_unconfirmed(rows: list[dict]) -> None:
    asked = []
    for row in rows:
        for item in row.get("asked") or []:
            asked.append((item, row))
    if not asked:
        heavy = []
        light = []
        for row in rows:
            for qid in row.get("heavy") or []:
                heavy.append((qid, row))
            for qid in row.get("assumed") or []:
                light.append((qid, row))
        for qid, row in heavy + light:
            print(f"{qid} {row['paper']} owner: {row['role']}")
        _print_was_confirmed(rows)
        return
    heavy_ids = {qid for row in rows for qid in row.get("heavy") or []}
    ordered = [pair for pair in asked if pair[0]["id"] in heavy_ids]
    ordered += [pair for pair in asked if pair[0]["id"] not in heavy_ids]
    for item, row in ordered:
        title = item.get("title") or item["id"]
        answer = item.get("answer") or ""
        print(f"{item['id']} {row['paper']} owner: {row['role']}: {title}. Assumed: {answer}")
    _print_was_confirmed(rows)


def _print_was_confirmed(rows: list[dict]) -> None:
    named = [qid for row in rows for qid in row.get("was_confirmed") or []]
    if named:
        print("Was confirmed, now assumed: " + ", ".join(named))


def _print_not_known(rows: list[dict]) -> None:
    for row in rows:
        print(f"{row['id']} {row['paper']} finds out: {row['role']}")


def _print_ask_first(answer: dict) -> None:
    asked = answer.get("ask_first") or []
    if asked:
        print("ask first")
        for row in asked:
            print(f"{row['id']} owner: {row['owner']}")


def _print_after_step(answer: dict) -> None:
    held = answer.get("holds_approval") or []
    if held:
        print("holds approval")
        for row in held:
            print(f"{row['id']} {row.get('reason') or ''}".rstrip())
    if answer.get("approving_role"):
        holders = answer.get("approving_holders") or []
        extra = (" " + ", ".join(holders)) if holders else ""
        print(f"approving role: {answer['approving_role']}{extra}")
    listed = {row.get("id") for row in answer.get("listed") or []}
    for row in answer.get("open_finding_rows") or []:
        if row.get("id") in listed:
            continue
        why = row.get("why") or ""
        print(f"{row.get('id')} {row.get('weight')}: {why}".rstrip())


def _print_later(rows: list[dict]) -> None:
    if not rows:
        return
    print("later")
    for row in rows:
        print(f"{row['id']} {row['paper']} owner: {row['owner']}: {row.get('title') or ''}")


def _print_agreed_open(rows: list[dict]) -> None:
    if not rows:
        return
    print("open, the owner agreed to go on")
    for row in rows:
        print(
            f"{row['id']} {row['paper']} owner: {row['owner']}: "
            f"Meanwhile: {row.get('meanwhile') or ''}. Look again: {row.get('look_again') or ''}"
        )


def _print_stands(rows: list[dict]) -> None:
    for row in rows:
        print(f"{row.get('id')} {row.get('Settled')} ({row.get('Settled by')})")


def _print_missing_roles(roles: list[str]) -> None:
    for role in roles:
        print(f"{role} is not a role of this programme")


def _print_paper_changed(rows: list[dict]) -> None:
    for row in rows:
        print(f"the paper changed after its last recorded run; {row.get('skill')}")


def _print_options_changed(rows: list[dict]) -> None:
    for row in rows:
        print(f"{row.get('id')} options changed for {row.get('owner')}")


def _print_notes_stood(rows: list[dict]) -> None:
    for row in rows:
        print(f"{row.get('id')} note let stand")


def _print_listed(rows: list[dict]) -> None:
    if not rows:
        return
    print("on the list")
    for row in rows:
        print(f"{row.get('id')} {row.get('weight') or ''}: {row.get('why') or ''}".rstrip())


def _go_live_rows(root: Path, item: str, writers: list[dict]) -> list[dict]:
    rows = []
    for fmt in writers:
        path = root / steps.paper_path(fmt, item=item)
        if not path.is_file():
            continue
        try:
            paper = read(path)
            title = formats.section_title(fmt, "out-of-scope")
        except Unreadable:
            continue
        section = paper.sections.get(title.lower())
        for row in section.items if section else []:
            live = (row.fields.get("Before go-live") or "").strip().lower()
            if live == "yes":
                rows.append({"id": row.id, "Before go-live": "yes"})
    return rows


def _print_go_live(rows: list[dict]) -> None:
    for row in rows:
        print(f"{row.get('id')} Before go-live: yes")


def _print_record_notes(answer: dict) -> None:
    _print_stands(answer.get("stands") or [])
    _print_notes_stood(answer.get("notes_stood") or [])
    _print_listed(answer.get("listed") or [])
    _print_go_live(answer.get("go_live") or [])
    _print_missing_roles(answer.get("missing_roles") or [])
    _print_paper_changed(answer.get("paper_changed") or [])
    _print_options_changed(answer.get("options_changed") or [])


def run(arg: str, as_json: bool) -> int:
    try:
        root = programme.find_root()
        answer = decide(root, arg)
        answer["roles_report"] = programme.report(root, answer.get("role"))
        prog = programme.load(root)
        answer["approving_role"] = _approving_role(prog)
        answer["approving_holders"] = list((prog.get("roles") or {}).get("approver") or [])
        about_fmt = steps.about_format(steps.load_all())
        if about_fmt and answer.get("skill") == about_fmt.get("settle_skill"):
            answer["settle_once"] = "An agent may settle this paper once."
        if answer.get("skill") and "/" not in arg:
            writers = steps.writer_formats(steps.load_all())
            skills = [fmt.get("skill") for fmt in writers]
            if answer["skill"] in skills:
                here = skills.index(answer["skill"])
                if here > 0:
                    prev = writers[here - 1]
                    prev_path = root / steps.paper_path(prev, item=arg)
                    header = steps.header_of(prev_path) or {}
                    if header and header.get("status") != "approved":
                        answer["next_unapproved"] = (
                            "The next paper may start although the last is not approved."
                        )
        if "/" not in arg:
            all_fmts = steps.load_all()
            writers = steps.writer_formats(all_fmts)
            about = steps.about_format(all_fmts)
            answer["stands"] = _stands_listed(root, arg, writers)
            answer["unrecorded_reviews"] = _unrecorded_reviews(root, arg, writers, about)
            answer["missing_roles"] = _missing_roles(root, arg, writers, prog)
            answer["paper_changed"] = _paper_changed(root, arg, writers)
            answer["options_changed"] = _options_changed(root, arg, writers)
            answer["notes_stood"] = _notes_stood(root, arg, writers, about)
            answer["agreed_open"] = _agreed_open(root, arg, writers)
            answer["later"] = _later_items(root, arg, writers)
            answer["ask_first"] = _ask_first(root, arg, writers)
            answer["holds_approval"] = _holds_approval(root, arg, writers, about)
            listed = []
            for fmt in writers:
                listed.extend(record.listed_from_runs(root, arg, fmt["paper"]))
            answer["listed"] = listed
            answer["go_live"] = _go_live_rows(root, arg, writers)
            rows = []
            for fmt in writers:
                path = root / steps.paper_path(fmt, item=arg)
                if about:
                    rows.extend(_open_finding_rows(_about_path(path, about), root, arg, fmt["paper"]))
            answer["open_finding_rows"] = rows
            if not answer.get("open_findings"):
                answer["open_findings"] = [row["id"] for row in rows if (row.get("weight") or "").lower() == "must fix"]
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
    if as_json:
        print(json.dumps(answer))
        return 0
    _print_ask_first(answer)
    for rel in answer.get("unrecorded_reviews") or []:
        print(f"{rel} has no run record")
    if answer["stopped"]:
        print(f"stopped: {answer['stopped']}")
        if answer.get("skill"):
            print(f"{answer['skill']} ({answer['role']})")
        if answer.get("paper"):
            print(f"paper: {answer['paper']}")
        if answer.get("override"):
            print(f"override: {answer['override']}")
        if answer.get("person_settles"):
            print(f"A person in {answer['person_settles']} must settle them.")
        if answer.get("missing"):
            print(answer["missing"])
        for row in answer.get("lost") or []:
            print(f"{row.get('question')}: {row.get('words')}")
        if answer.get("stopped") == "answer-lost":
            print("Put the lost words back, or get another confirmed answer.")
        if answer.get("stopped") == "review-lost":
            print("Put it back.")
        _print_record_notes(answer)
        _print_later(answer.get("later") or [])
        _print_agreed_open(answer.get("agreed_open") or [])
        _print_after_step(answer)
        if answer.get("roles_report"):
            print(answer["roles_report"])
        return 0
    if answer.get("confirm") and not answer["skill"]:
        print("waiting for the person")
        confirm = answer["confirm"]
        print(f"confirm: {confirm['skill']} ({confirm['paper']})")
        _print_unconfirmed(answer.get("unconfirmed") or [])
        if answer.get("not_known"):
            _print_not_known(answer["not_known"])
        _print_later(answer.get("later") or [])
        _print_agreed_open(answer.get("agreed_open") or [])
        _print_record_notes(answer)
        _print_after_step(answer)
        return 0
    if answer.get("waits_for") and not answer["skill"]:
        print(f"waiting for {answer['waits_for']}")
        if answer.get("not_known"):
            _print_not_known(answer["not_known"])
        _print_later(answer.get("later") or [])
        _print_agreed_open(answer.get("agreed_open") or [])
        _print_record_notes(answer)
        _print_after_step(answer)
        return 0
    if answer["waiting_for_answers"]:
        print("waiting for answers")
        if answer.get("skill"):
            print(f"{answer['skill']} ({answer['role']})")
        if answer.get("paper"):
            print(f"paper: {answer['paper']}")
        for row in answer.get("questions") or []:
            print(f"{row['id']} owner: {row['owner']}")
        if answer.get("not_known"):
            _print_not_known(answer["not_known"])
        _print_later(answer.get("later") or [])
        _print_agreed_open(answer.get("agreed_open") or [])
        _print_record_notes(answer)
        _print_after_step(answer)
        return 0
    if not answer["skill"]:
        print("nothing to do")
        if answer.get("not_known"):
            _print_not_known(answer["not_known"])
        _print_later(answer.get("later") or [])
        _print_agreed_open(answer.get("agreed_open") or [])
        _print_record_notes(answer)
        _print_after_step(answer)
        return 0
    print(f"{answer['skill']} ({answer['role']})")
    print("inputs: " + ", ".join(answer["inputs"]))
    print("output: " + str(answer["output"]))
    print("capabilities: " + (", ".join(answer["capabilities"]) or "none"))
    if answer.get("table_run"):
        print(answer["table_run"])
        print("This run holds the writer's journey table.")
    if answer.get("settle_once"):
        print(answer["settle_once"])
    if answer.get("next_unapproved"):
        print(answer["next_unapproved"])
    if answer.get("needs_review"):
        print("The paper needs another look.")
    for row in answer.get("repairs") or []:
        print(f"{row.get('id')} {row.get('With')}")
    about = steps.about_format(steps.load_all())
    if not about or answer["skill"] != about.get("skill"):
        print("To stop after the understanding, say so when you start this step.")
    if answer.get("unconfirmed"):
        _print_unconfirmed(answer["unconfirmed"])
    if answer.get("not_known"):
        _print_not_known(answer["not_known"])
    _print_later(answer.get("later") or [])
    _print_agreed_open(answer.get("agreed_open") or [])
    _print_record_notes(answer)
    _print_after_step(answer)
    if answer.get("roles_report"):
        print(answer["roles_report"])
    return 0
