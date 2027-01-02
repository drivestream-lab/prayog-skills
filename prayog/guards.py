"""The refusals of record. Each stands once and says what is wrong and what to do."""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

from prayog import checker, formats, place, programme, steps
from prayog.paper import Unreadable, read

HEAVY = ("target", "limit", "money", "personal-data")
HEAVY_SECTIONS = ("expectations", "limits", "appetite")
ROW_SECTIONS = ("expectations", "limits", "behaviour", "requirements", "rules")
ANSWERED = ("confirmed", "agreed-open", "not-known")
SETTLED = re.compile(r"^(fix: .+|stands: .+|not-known: ([a-z][a-z0-9-]*), (\S+))$")
SETTLED_BY = re.compile(r"^([a-z][a-z0-9-]*), (by a person|by an agent), \d{4}-\d{2}-\d{2}$")
NAMED = re.compile(r"\b((?:FND|OPQ|EXP|LIM|APP|REQ|RUL|BHV|OUT|RSK|PNT)-\d{2,})\b")
ITEM_ID = re.compile(r"^[A-Z]{3}-\d{2,}")
SAID = re.compile(r"^said:\s*([^,]+),\s*(\d{4}-\d{2}-\d{2})", re.I)
ENTRY_START = re.compile(r"^(?:said:|[A-Z]{3}-\d{2,})", re.I)
ASK_KIND = re.compile(r"\bKind\s+(fact|choice|target|limit|money|personal-data)\b", re.I)


def _refuse(message: str) -> None:
    raise Unreadable("bad-header", message)


def _runs(root: Path) -> list[dict]:
    return place.load_runs(root)


def _review_seen(root: Path, paper) -> bool:
    about = str((steps.about_format(steps.load_all()) or {}).get("skill") or "")
    item = paper.header.get("id")
    kind = paper.header.get("paper")
    for row in _runs(root):
        if row.get("skill") != about:
            continue
        if item and row.get("item") != item:
            continue
        if kind and row.get("paper") != kind:
            continue
        return True
    return False


def _pass_seen(root: Path, paper) -> bool:
    about = str((steps.about_format(steps.load_all()) or {}).get("skill") or "")
    item = paper.header.get("id")
    kind = paper.header.get("paper")
    last = None
    for row in _runs(root):
        if row.get("skill") != about:
            continue
        if item and row.get("item") != item:
            continue
        if kind and row.get("paper") != kind:
            continue
        last = row
    return bool(last and str(last.get("outcome") or "").lower() == "pass")


def _owner_moved_own_question(paper, ident: str) -> bool:
    for item in place.questions(paper):
        if item.id != ident:
            continue
        status = (item.fields.get("Status") or "").strip().lower()
        owner = (item.fields.get("Owner") or "").strip()
        decided = (item.fields.get("Decided by") or "")
        return status in ("confirmed", "not-known", "agreed-open") and bool(owner) and owner in decided
    return False


def _id_in_keys(fmt: dict, ident: str, keys: tuple[str, ...]) -> bool:
    for section in fmt.get("section") or []:
        if section.get("key") not in keys:
            continue
        pattern = section.get("item_id")
        if pattern and re.fullmatch(pattern, ident):
            return True
    return False


def _changed_ids(before: dict, now: dict) -> list[str]:
    found = [ident for ident, digest in now.items() if before.get(ident) != digest]
    found += [ident for ident in before if ident not in now]
    return found


def _needs_row(fmt: dict, ident: str, passed: bool) -> bool:
    if _id_in_keys(fmt, ident, ("questions",)):
        return False
    if passed:
        return True
    return _id_in_keys(fmt, ident, ROW_SECTIONS)


def _owner_answered_since(paper, prev: dict | None, qid: str) -> bool:
    held = ((prev or {}).get("question_rows") or {}).get(qid) or {}
    for item in place.questions(paper):
        if item.id != qid:
            continue
        status = (item.fields.get("Status") or "").strip().lower()
        owner = (item.fields.get("Owner") or "").strip()
        decided = (item.fields.get("Decided by") or "").strip()
        role = decided.split(",")[0].strip() if decided else ""
        if status not in ANSWERED or not owner or role != owner:
            return False
        answer = item.fields.get("Answer") or ""
        if (
            answer == (held.get("Answer") or "")
            and (item.fields.get("Status") or "") == (held.get("Status") or "")
            and decided == (held.get("Decided by") or "")
        ):
            return False
        return True
    return False


def _row_names_owner_answer(paper, prev: dict | None, row: dict | None) -> bool:
    if not row:
        return False
    for qid in _named_in({"tried": [row]}):
        if _owner_answered_since(paper, prev, qid):
            return True
    return False


def _names_order(findings: list, given: dict | None) -> bool:
    reasons = _reasons(given)
    named = _named_in(given)
    for item in findings:
        settled = (item.fields.get("Settled") or "").strip()
        if not settled.lower().startswith(("fix:", "not-known:")):
            continue
        if item.id in named or item.id in reasons or settled.lower() in reasons.lower():
            return True
    return False


def _tried_hay(root: Path, path: Path, paper) -> str:
    parts = [path.read_text(encoding="utf-8")]
    about = steps.about_format(steps.load_all())
    if about:
        look = steps.review_path(path, about)
        if look.is_file():
            parts.append(look.read_text(encoding="utf-8"))
    fmt = formats.load(paper.header.get("paper") or "")
    item = paper.header.get("id")
    for name in fmt.get("after") or []:
        other = formats.load(name)
        earlier = root / steps.paper_path(other, item=item)
        if earlier.is_file():
            parts.append(earlier.read_text(encoding="utf-8"))
    start = fmt.get("starts_from")
    if start and item:
        started = root / steps.fill(start, id=item)
        if started.is_file():
            parts.append(started.read_text(encoding="utf-8"))
    folder = steps.standing_folder(steps.load_all())
    if folder:
        standing = root / folder.rstrip("/")
        if standing.is_dir():
            for held in sorted(standing.rglob("*.md")):
                parts.append(held.read_text(encoding="utf-8"))
    return "\n".join(parts)


def _last_run(root: Path, paper, skill: str | None = None) -> dict | None:
    item = paper.header.get("id")
    topic = paper.header.get("topic")
    kind = paper.header.get("paper")
    if paper.header.get("of"):
        target = paper.path.parent / f"{paper.header['of']}.md"
        if target.is_file():
            other = read(target)
            item = other.header.get("id")
            topic = other.header.get("topic")
            kind = other.header.get("paper")
    found = []
    for row in _runs(root):
        if row.get("paper") != kind:
            continue
        if item and row.get("item") != item:
            continue
        if topic and row.get("topic") != topic:
            continue
        if skill and row.get("skill") != skill:
            continue
        found.append(row)
    return found[-1] if found else None


def _items(paper) -> list:
    found = []
    for section in paper.sections.values():
        found.extend(section.items)
    return found


def _item_text(item) -> str:
    parts = [item.id, item.title]
    for key, value in item.fields.items():
        parts.append(f"{key}:{value}")
    return "\n".join(parts)


def item_sha(paper) -> dict[str, str]:
    held = {}
    for item in _items(paper):
        held[item.id] = hashlib.sha256(_item_text(item).encode()).hexdigest()
    return held


def heavy_words(paper) -> dict[str, str]:
    kind = paper.header.get("paper")
    held = {}
    if not kind:
        return held
    fmt = formats.load(kind)
    for key in HEAVY_SECTIONS:
        try:
            title = formats.section_title(fmt, key)
        except Unreadable:
            continue
        section = paper.sections.get(title.lower())
        for item in section.items if section else []:
            held[item.id] = _item_text(item)
    for item in place.questions(paper):
        qkind = (item.fields.get("Kind") or "").strip().lower()
        if qkind in HEAVY:
            held[item.id] = _item_text(item)
    return held


def _looked_path(path: Path) -> Path:
    paper = read(path)
    if paper.header.get("of"):
        target = path.parent / f"{paper.header['of']}.md"
        if target.is_file():
            return target
    return path


def senior_role(root: Path, path: Path) -> str | None:
    looked = read(_looked_path(path))
    fmt = formats.load(looked.header.get("paper") or "")
    about = steps.about_format(steps.load_all()) or {}
    role = str(about.get("settle_prefix") or "senior-") + str(fmt.get("role") or "")
    holders = (programme.load(root).get("roles") or {}).get(role)
    if not holders:
        return None
    return role


def lost_owner_word(root: Path, path: Path) -> None:
    path = _looked_path(path)
    paper = read(path)
    prev = _last_run(root, paper)
    if not prev:
        return
    kept = {(row.get("question"), row.get("words")) for row in prev.get("confirmed") or []}
    now = {}
    for item in place.questions(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        if status == "confirmed":
            now[item.id] = (item.fields.get("Answer") or "").strip()
    questions = {item.id: item for item in place.questions(paper)}
    for question, words in kept:
        item = questions.get(question)
        replaced = (item.fields.get("Replaced") or "") if item else ""
        if item and words and words in replaced:
            continue
        if question not in now or (words and words not in now[question] and now[question] not in (words or "")):
            _refuse(
                f"{question} was confirmed as {words!r} and is gone; put that answer back, or ask the owner"
            )
    for row in prev.get("behaviour") or []:
        ident = row.get("id")
        says = row.get("says") or row.get("words") or ""
        found = next((item for item in _items(paper) if item.id == ident), None)
        now_says = (found.fields.get("Says") or "") if found else ""
        replaced = (found.fields.get("Replaced") or "") if found else ""
        if found and now_says.strip().lower() == "withdrawn":
            continue
        if found and says and says in replaced:
            continue
        if found is None or (says and says not in now_says):
            _refuse(f"{ident} was given as {says!r} and is gone; put that behaviour back")


def confirmed_by_owner(root: Path, path: Path) -> None:
    path = _looked_path(path)
    paper = read(path)
    prev = _last_run(root, paper)
    kept = {row.get("question") for row in (prev or {}).get("confirmed") or []}
    for item in place.questions(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        owner = (item.fields.get("Owner") or "").strip()
        decided = (item.fields.get("Decided by") or "").strip()
        if status == "confirmed":
            role = decided.split(",", 1)[0].strip()
            if owner and role and role != owner:
                _refuse(
                    f"{item.id} is confirmed by {role}, not by its owner {owner}; "
                    f"set it back and ask {owner}"
                )
        if item.id in kept and status != "confirmed":
            _refuse(f"{item.id} was confirmed and is now {status or 'unset'}; put confirmed back, or ask the owner")


def settlement_stands_heavy(root: Path, path: Path) -> None:
    paper = read(path)
    about_path = path
    looked_paper = paper
    if paper.header.get("of"):
        about_path = path.parent / f"{paper.header['of']}.md"
        looked_paper = read(about_path)
    ofmt = formats.load(looked_paper.header.get("paper") or "")
    text = about_path.read_text(encoding="utf-8")
    findings = paper.sections.get("findings")
    bad = []
    for item in findings.items if findings else []:
        weight = (item.fields.get("Weight") or "").strip().lower()
        settled = (item.fields.get("Settled") or "").strip().lower()
        quote = (item.fields.get("Quote") or "").strip().strip('"')
        rule = item.fields.get("Rule") or ""
        kind = ASK_KIND.search(rule)
        heavy = bool(kind and kind.group(1).lower() in HEAVY) or (
            quote and checker.quote_on_heavy(looked_paper, ofmt, text, quote)
        )
        if weight == "ask" and settled.startswith("stands:") and heavy:
            bad.append(item.id)
        if weight == "ask" and settled.startswith("stands:"):
            for question in place.questions(looked_paper):
                status = (question.fields.get("Status") or "").strip().lower()
                answer = (question.fields.get("Answer") or "").strip()
                if status == "confirmed" and answer and answer in quote:
                    bad.append(item.id)
    if bad:
        _refuse(
            "an ask on a target, a limit, money, personal data or a confirmed answer may not stand: "
            + ", ".join(sorted(set(bad)))
            + "; order a fix or write not-known with the owner"
        )


def _reasons(given: dict | None) -> str:
    rows = (given or {}).get("tried") or []
    blob = []
    if isinstance(rows, list):
        for row in rows:
            if isinstance(row, dict):
                blob.append(str(row.get("against") or ""))
    return " ".join(blob)


def _against_entries(against: str) -> list[str]:
    entries = []
    for piece in against.split(";"):
        piece = piece.strip()
        if not piece:
            continue
        if ENTRY_START.match(piece) or not entries:
            entries.append(piece)
        else:
            entries[-1] = entries[-1] + "; " + piece
    return entries


def _parse_entry(entry: str) -> tuple[list[str], str, str]:
    text = entry.strip()
    said = SAID.match(text)
    ids = []
    held = ""
    if said:
        held = f"said: {said.group(1).strip()}, {said.group(2)}"
        text = text[said.end():].lstrip()
    else:
        while True:
            match = ITEM_ID.match(text)
            if not match:
                break
            ids.append(match.group(0))
            text = text[match.end():].lstrip(" ,")
    if text.startswith(":"):
        text = text[1:].lstrip()
    return ids, held, text


def _named_in(given: dict | None) -> set[str]:
    found = set()
    rows = (given or {}).get("tried") or []
    if not isinstance(rows, list):
        return found
    for row in rows:
        if not isinstance(row, dict):
            continue
        for entry in _against_entries(str(row.get("against") or "")):
            ids, _, _ = _parse_entry(entry)
            found.update(ids)
        found.update(NAMED.findall(str(row.get("against") or "")))
    return found


def change_has_reason(root: Path, path: Path, given: dict | None) -> None:
    path = _looked_path(path)
    paper = read(path)
    if not _review_seen(root, paper):
        return
    prev = _last_run(root, paper)
    if not prev:
        return
    before = dict(prev.get("item_sha") or {})
    if not before:
        return
    now = item_sha(paper)
    changed = _changed_ids(before, now)
    if not changed:
        return
    fmt = formats.load(paper.header.get("paper") or "")
    settled = settlement_on_record(root, paper.header.get("id") or "", paper.header.get("paper") or "")
    about = steps.about_format(steps.load_all())
    look = steps.review_path(path, about) if about else None
    findings = []
    if look and look.is_file():
        section = read(look).sections.get("findings")
        findings = list(section.items) if section else []
    finding_ids = {item.id for item in findings}
    question_ids = {item.id for item in place.questions(paper)}
    passed = _pass_seen(root, paper)
    named = _named_in(given)
    needed = [
        ident for ident in changed
        if _needs_row(fmt, ident, passed) and not _owner_moved_own_question(paper, ident)
    ]
    rows = {
        row.get("id"): row
        for row in ((given or {}).get("tried") or [])
        if isinstance(row, dict)
    }
    faults = []
    if passed:
        for ident in needed:
            if not (_id_in_keys(fmt, ident, HEAVY_SECTIONS) or ident in heavy_words(paper)):
                continue
            if not _row_names_owner_answer(paper, prev, rows.get(ident)):
                faults.append(
                    f"{ident} changed after a pass and names no question its owner has answered; "
                    f"name that question in the tried row"
                )
    elif needed:
        if settled:
            if not _names_order(findings, given):
                for ident in needed:
                    faults.append(
                        f"{ident} changed after a settlement and names no order; "
                        f"name the order it answers, or put the item back"
                    )
        elif not (named & finding_ids) and not (named & question_ids):
            for ident in needed:
                faults.append(
                    f"{ident} changed and names nothing it answers to; "
                    f"name a finding of the last look or a question of this paper"
                )
    if faults:
        _refuse("; ".join(faults))


def list_point_not_only_reason(root: Path, path: Path, given: dict | None) -> None:
    path = _looked_path(path)
    paper = read(path)
    prev = _last_run(root, paper)
    if not prev:
        return
    passed = str(prev.get("outcome") or "") == "pass" or bool(prev.get("pass_sha"))
    about = steps.about_format(steps.load_all())
    look = steps.review_path(path, about) if about else None
    notes = set()
    if look and look.is_file():
        section = read(look).sections.get("findings")
        for item in section.items if section else []:
            weight = (item.fields.get("Weight") or "").strip().lower()
            settled = (item.fields.get("Settled") or "").strip().lower()
            if weight == "note" or settled.startswith("stands:"):
                notes.add(item.id)
    if not passed and not _settlement_seen(root, paper.header.get("id") or "", paper.header.get("paper") or ""):
        return
    reasons = _reasons(given)
    named = set(NAMED.findall(reasons))
    if named and named <= notes:
        _refuse(
            "after a pass or a settlement a change whose only reason is a point on the approver's list is refused; "
            "name the owner's answer, or leave the text as it passed"
        )


def changed_not_approved(root: Path, path: Path) -> None:
    path = _looked_path(path)
    paper = read(path)
    if paper.header.get("status") != "approved":
        return
    prev = _last_run(root, paper)
    if not prev:
        return
    held = prev.get("text_sha")
    if held and held != place.text_sha(path):
        _refuse("the paper changed and still says approved; set the status to in-review first")


def _about_paper(path: Path):
    paper = read(path)
    if paper.header.get("of"):
        target = path.parent / f"{paper.header['of']}.md"
        return paper, read(target), target
    about = steps.about_format(steps.load_all())
    look = steps.review_path(path, about) if about else path
    if look.is_file() and look != path:
        return read(look), paper, path
    return paper, paper, path


def settlement_role(root: Path, path: Path) -> None:
    role = senior_role(root, path)
    if not role:
        return
    looked, looked_paper, _ = _about_paper(path)
    holders = list((programme.load(root).get("roles") or {}).get(role) or [])
    allowed = [name for name in holders if name != "agent"]
    who = programme.actor(root)
    findings = looked.sections.get("findings")
    held = place.last_review_settled(
        root, looked_paper.header.get("id") or "", looked_paper.header.get("paper") or ""
    )
    agent_now = False
    for item in findings.items if findings else []:
        settled = (item.fields.get("Settled") or "").strip()
        if settled == held.get(item.id, ""):
            continue
        by = (item.fields.get("Settled by") or "").strip()
        if not by:
            continue
        match = SETTLED_BY.match(by)
        if not match or match.group(1) != role:
            _refuse(f"{item.id}: Settled by must name {role}; write that role, by a person or by an agent, and the date")
        if match.group(2) == "by an agent":
            agent_now = True
            if "agent" not in holders:
                _refuse(f"{item.id}: Settled by says by an agent, and {role} does not hold agent; a person of that role settles")
        elif who not in allowed:
            _refuse(f"{item.id}: git name {who!r} is not in {role}; allowed: {', '.join(allowed) or 'none'}")
    item = looked_paper.header.get("id") or ""
    paper = looked_paper.header.get("paper") or ""
    if agent_now:
        rows = []
        for row in _runs(root):
            if item and row.get("item") != item:
                continue
            if paper and row.get("paper") != paper:
                continue
            rows.append(row)
        if place.agent_settled(rows):
            _refuse("an agent settled this paper before; only a person can settle it now")


def settlement_must_fix(root: Path, path: Path) -> None:
    looked, _, _ = _about_paper(path)
    findings = looked.sections.get("findings")
    bad = []
    for item in findings.items if findings else []:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        settled = (item.fields.get("Settled") or "").strip()
        if weight == "must fix" and status == "open" and not SETTLED.match(settled):
            bad.append(item.id)
    if bad:
        _refuse(
            "open must-fix findings with no Settled in the required form: "
            + ", ".join(bad)
            + "; write fix, stands or not-known on each"
        )


def settlement_hands(root: Path, path: Path) -> None:
    looked, looked_paper, _ = _about_paper(path)
    roles = (programme.load(root).get("roles") or {})
    questions = {item.id for item in place.questions(looked_paper)}
    findings = looked.sections.get("findings")
    for item in findings.items if findings else []:
        settled = (item.fields.get("Settled") or "").strip()
        match = SETTLED.match(settled)
        if not match or not match.group(2):
            continue
        role, qid = match.group(2), match.group(3)
        if role not in roles:
            _refuse(f"{item.id}: not-known names {role}, which the programme file does not have; name a role that is held")
        if not qid:
            _refuse(f"{item.id}: not-known names no question; name the question")


def _paper_runs(root: Path, item: str, paper: str) -> list[dict]:
    found = []
    for row in _runs(root):
        if item and row.get("item") != item:
            continue
        if paper and row.get("paper") != paper:
            continue
        found.append(row)
    return found


def _settlement_seen(root: Path, item: str, paper: str) -> bool:
    about = steps.about_format(steps.load_all()) or {}
    settle = str(about.get("settle_skill") or "")
    for row in _paper_runs(root, item, paper):
        if row.get("override") or row.get("skill") == settle:
            return True
    return False


def settlement_on_record(root: Path, item: str, paper: str) -> bool:
    about = steps.about_format(steps.load_all()) or {}
    settle = str(about.get("settle_skill") or "")
    look = str(about.get("skill") or "")
    last = None
    for row in _paper_runs(root, item, paper):
        if row.get("override") or row.get("skill") == settle:
            last = row
    if not last:
        return False
    stamp = str(last.get("at") or "")
    for row in _paper_runs(root, item, paper):
        if row.get("skill") == look and str(row.get("at") or "") > stamp:
            return False
    return True


def tables(root: Path, path: Path, given: dict | None) -> None:
    paper = read(path)
    looked = paper
    looked_path = path
    if paper.header.get("of"):
        looked_path = path.parent / f"{paper.header['of']}.md"
        if looked_path.is_file():
            looked = read(looked_path)
    fmt = formats.load(looked.header.get("paper") or paper.header.get("paper") or "")
    journey = fmt.get("journey")
    if journey:
        offered = (given or {}).get("journey")
        if not isinstance(offered, dict) or not offered:
            _refuse("this run needs a journey table; give one row for each person the format names")
        known = {item.id for item in _items(looked)}
        moments = list(journey.get("moments") or [])
        wants_alone = bool(journey.get("alone"))
        faults = []
        for person, row in offered.items():
            if not isinstance(row, dict):
                faults.append(f"journey row {person!r} is not a table")
                continue
            for moment in moments:
                cell = str(row.get(moment) or "").strip()
                if not cell:
                    faults.append(f"journey cell {person!r} / {moment!r} is empty")
                    continue
                if cell.lower() != "design":
                    for ident in re.split(r"[,\s]+", cell):
                        if ident and ident not in known:
                            faults.append(f"journey names {ident}, which this paper does not hold")
                if wants_alone and not str(row.get(f"{moment} alone") or "").strip():
                    faults.append(f"journey cell {person!r} / {moment!r} alone is empty")
        if faults:
            _refuse("; ".join(faults) + "; name only ids that stand in the paper, and fill each alone cell or write nothing")
    if paper.header.get("of"):
        return
    if not _review_seen(root, paper):
        return
    prev = _last_run(root, paper)
    abouts = [row for row in _runs(root) if row.get("paper") == paper.header.get("paper") and row.get("item") == paper.header.get("id")]
    looked_at = any(row.get("skill") == str((steps.about_format(steps.load_all()) or {}).get("skill") or "") for row in abouts)
    before = dict((prev or {}).get("item_sha") or {})
    now = item_sha(paper)
    fmt_now = formats.load(paper.header.get("paper") or "")
    passed = _pass_seen(root, paper)
    changed = [
        ident for ident in _changed_ids(before, now)
        if _needs_row(fmt_now, ident, passed) and not _owner_moved_own_question(paper, ident)
    ]
    offered = (given or {}).get("tried")
    if looked_at and changed and not offered:
        _refuse(
            "tried has no row for " + ", ".join(changed)
            + "; give id, case, result and against"
        )
    if offered is None:
        return
    if not isinstance(offered, list) or (changed and not offered):
        _refuse("tried must be a list of rows; give one row for each changed item")
    hay = _tried_hay(root, path, paper)
    known = {item.id for item in _items(paper)}
    faults = []
    by_id = {row.get("id"): row for row in offered if isinstance(row, dict)}
    for ident in changed:
        if _owner_moved_own_question(paper, ident):
            continue
        row = by_id.get(ident)
        if not row:
            faults.append(f"tried has no row for {ident}")
            continue
        for cell in ("case", "result", "against"):
            if not str(row.get(cell) or "").strip():
                faults.append(f"tried {ident} has an empty {cell}")
        against = str(row.get("against") or "")
        for entry in _against_entries(against):
            ids, held, words = _parse_entry(entry)
            if not ids and not held:
                faults.append(f"tried {ident} names words that do not stand in the paper: {entry}")
                continue
            for named in ids:
                if named not in known and named not in hay:
                    faults.append(f"tried {ident} names {named}, which this paper does not hold")
            if held and held not in hay and held.lower() not in hay.lower():
                faults.append(f"tried {ident} names words that do not stand in the paper: {held}")
            if words and words not in hay:
                faults.append(f"tried {ident} names words that do not stand in the paper: {words}")
    if faults:
        _refuse("; ".join(faults) + "; quote words that stand in the paper")


def check_clean(root: Path, path: Path, given: dict | None) -> None:
    outcome = str((given or {}).get("outcome") or "")
    if outcome in ("needs-input", "failed"):
        return
    paper = read(path)
    status = paper.header.get("status")
    if paper.header.get("of") or status in ("in-review", "approved"):
        try:
            findings = checker.check(path)
        except Unreadable as err:
            _refuse(f"check cannot read this paper ({err.message}); mend it, or record needs-input or failed")
        if findings:
            _refuse(
                f"check faults this paper ({findings[0].code}); mend it, or record needs-input or failed"
            )


def paper_readable(path: Path) -> None:
    if not path.is_file():
        raise Unreadable("no-file", f"{path} is not there; put the paper back")
    try:
        read(path)
    except Unreadable as err:
        raise Unreadable(err.code, f"{err.message}; mend the header and record again") from err


def input_object(raw: str) -> dict:
    try:
        given = json.loads(raw)
    except json.JSONDecodeError as err:
        raise Unreadable("bad-header", f"standard input is not JSON ({err}); give one JSON object") from err
    if not isinstance(given, dict):
        _refuse("standard input is not a JSON object; give skill, model, outcome and seconds")
    for key in ("skill", "model", "outcome"):
        if key not in given:
            _refuse(f"standard input has no {key!r}; give {key}")
    if "seconds" not in given:
        _refuse("standard input lacks a number for seconds; give seconds as a number or null")
    seconds = given.get("seconds")
    if seconds is not None and (isinstance(seconds, bool) or not isinstance(seconds, (int, float))):
        _refuse("standard input lacks a number for seconds; give seconds as a number or null")
    if "cost" in given:
        cost = given.get("cost")
        if cost is not None and (isinstance(cost, bool) or not isinstance(cost, (int, float))):
            _refuse("cost must be a number or null; give a number or null")
    if given.get("outcome") not in ("pass", "findings", "needs-input", "failed"):
        _refuse("outcome must be pass, findings, needs-input or failed; give one of those")
    return given


def inside_repo(root: Path, path: Path) -> None:
    try:
        path.resolve().relative_to(root.resolve())
    except ValueError as err:
        raise Unreadable("no-file", f"{path} is outside this repo; record a file of this repository") from err


def hold(root: Path, path: Path, given: dict | None, override: str | None) -> None:
    inside_repo(root, path)
    paper_readable(path)
    paper = read(path)
    if given is not None:
        check_clean(root, path, given)
        lost_owner_word(root, path)
        confirmed_by_owner(root, path)
        change_has_reason(root, path, given)
        list_point_not_only_reason(root, path, given)
        changed_not_approved(root, path)
        tables(root, path, given)
    if override is not None or paper.header.get("of"):
        target = path
        if not paper.header.get("of"):
            about = steps.about_format(steps.load_all())
            if about:
                look = steps.review_path(path, about)
                if look.is_file():
                    target = look
        if override is not None and senior_role(root, target):
            settlement_role(root, target)
            settlement_must_fix(root, target)
            settlement_hands(root, target)
            settlement_stands_heavy(root, target)
