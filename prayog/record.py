"""The module of record: one run file, and an item-record file when the format defines a status and the paper belongs to an item."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

from prayog import formats, guards, place, programme, steps
from prayog.paper import Unreadable, read

QUESTION = "What just happened?"
READS = "The paper, and one JSON object on standard input"
WRITES = "One run file, and the item-record file when the paper's format defines a status and the paper belongs to an item"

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


def _finding_counts(paper) -> tuple[int, int, int]:
    must_fix = 0
    notes = 0
    asks = 0
    findings = paper.sections.get("findings")
    for item in findings.items if findings else []:
        weight = (item.fields.get("Weight") or "").strip().lower()
        status = (item.fields.get("Status") or "").strip().lower()
        if weight == "must fix" and status == "open":
            must_fix += 1
        if weight == "note":
            notes += 1
        if weight == "ask" and status == "open":
            asks += 1
    return must_fix, notes, asks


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
        replaced = ((item.fields.get("Replaced") if item else "") or "")
        old = row.get("words") or ""
        if item and old and _whole(replaced, old) and words:
            continue
        if item and words.strip().lower() == "withdrawn":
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


def _paper_sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def pass_text(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("+++\n"):
        return text
    end = text.find("\n+++\n", 3)
    if end < 0:
        return text
    header = text[4:end + 1]
    rest = text[end + 1:]
    header = re.sub(r'(?m)^status = "[^"]*"\n?', "", header)
    return "+++\n" + header + rest


def pass_sha(path: Path) -> str:
    return hashlib.sha256(pass_text(path).encode()).hexdigest()


def earlier_pass_shas(paper_path: Path, kind: str) -> dict[str, str]:
    writers = steps.writer_formats(steps.load_all())
    names = [fmt.get("paper") for fmt in writers]
    if kind not in names:
        return {}
    here = names.index(kind)
    held = {}
    folder = paper_path.parent
    for fmt in writers[:here]:
        path = folder / Path(steps.paper_path(fmt, item=folder.name)).name
        if path.is_file():
            held[str(fmt["paper"])] = pass_sha(path)
    return held


TRIED_SECTIONS = ("expectations", "limits", "behaviour", "requirements", "rules")
TRIED_SHAPE = "each row is id, case, result, against; against holds each id and the words it was held against; a semicolon parts two entries"


def item_checksums(paper, every: bool = False) -> dict[str, str]:
    kind = paper.header.get("paper")
    if not kind:
        return {}
    try:
        fmt = formats.load(kind)
    except Unreadable:
        return {}
    held = {}
    titles = []
    if every:
        for section in fmt.get("section") or []:
            if section.get("item_id"):
                titles.append(section.get("title") or "")
    else:
        for key in TRIED_SECTIONS:
            try:
                titles.append(formats.section_title(fmt, key))
            except Unreadable:
                continue
    for title in titles:
        section = paper.sections.get(title.lower())
        if not section:
            continue
        for item in section.items:
            lines = [f"{item.id} {item.title}".rstrip()]
            for name, value in item.fields.items():
                lines.append(f"{name}: {value}")
            held[item.id] = hashlib.sha256("\n".join(lines).encode()).hexdigest()
    return held


def all_item_checksums(paper) -> dict[str, str]:
    return item_checksums(paper, every=True)




def question_checksums(paper) -> dict[str, str]:
    held = {}
    for item in _question_items(paper):
        blob = "\n".join([
            item.fields.get("Answer") or "",
            item.fields.get("Status") or "",
            item.fields.get("Decided by") or "",
            item.fields.get("Owner") or "",
        ])
        held[item.id] = hashlib.sha256(blob.encode()).hexdigest()
    return held


def _last_writer_run(root: Path, item: str | None, paper: str) -> dict:
    runs = root / "runs"
    if not runs.is_dir() or not item:
        return {}
    skill = _about_skill()
    found = []
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if (
            data.get("item") == item
            and data.get("paper") == paper
            and data.get("skill") != skill
            and data.get("item_sha")
        ):
            found.append((str(data.get("at") or ""), path.name, data))
    if not found:
        return {}
    found.sort(key=lambda row: (row[0], row[1]))
    return found[-1][2]








def _about_skill() -> str:
    return str((_about_fmt() or {}).get("skill") or "")


def _about_runs(root: Path, item: str | None, paper: str) -> list[dict]:
    runs = root / "runs"
    if not runs.is_dir() or not item:
        return []
    skill = _about_skill()
    found = []
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if data.get("item") == item and data.get("paper") == paper and data.get("skill") == skill:
            found.append((str(data.get("at") or ""), path.name, data))
    found.sort(key=lambda row: (row[0], row[1]))
    return [row[2] for row in found]




def _about_path_for(paper_path: Path) -> Path:
    about = _about_fmt() or {}
    return paper_path.with_name(steps.review_path(paper_path, about).name)


def repair_rows(looked, paper_text: str) -> list[dict]:
    findings = looked.sections.get("findings")
    rows = []
    for row in findings.items if findings else []:
        weight = (row.fields.get("Weight") or "").strip().lower()
        status = (row.fields.get("Status") or "").strip().lower()
        if weight != "must fix" or status != "open":
            continue
        replace = (row.fields.get("Replace") or "").strip()
        with_ = (row.fields.get("With") or "").strip()
        if not replace or not with_:
            return []
        at = paper_text.find(replace)
        if at < 0 or paper_text.count(replace) != 1:
            return []
        rows.append({"id": row.id, "replace": replace, "with": with_, "at": at})
    return rows


def restore_repairs(current: str, repairs: list[dict]) -> str | None:
    if not repairs:
        return None
    text = current
    subs = [row for row in repairs if row.get("with") != "-"]
    dels = [row for row in repairs if row.get("with") == "-"]
    for row in subs:
        with_ = row.get("with") or ""
        replace = row.get("replace") or ""
        if not with_ or text.count(with_) != 1:
            return None
        text = text.replace(with_, replace, 1)
    for row in sorted(dels, key=lambda item: int(item.get("at") or 0)):
        replace = row.get("replace") or ""
        at = int(row.get("at") or 0)
        shift = sum(len(other.get("replace") or "") for other in dels if int(other.get("at") or 0) < at)
        pos = at - shift
        if pos < 0 or pos > len(text):
            return None
        text = text[:pos] + replace + text[pos:]
    return text


def repair_matches(paper_path: Path, last_about: dict | None) -> bool:
    if not last_about or not last_about.get("read_sha"):
        return False
    repairs = list(last_about.get("repairs") or [])
    if not repairs:
        return False
    restored = restore_repairs(paper_path.read_text(encoding="utf-8"), repairs)
    if restored is None:
        return False
    return hashlib.sha256(restored.encode()).hexdigest() == last_about.get("read_sha")




SAID = re.compile(r"said:\s*([^,\n]+),\s*(\d{4}-\d{2}-\d{2})", re.I)
HEAVY_SECTIONS = ("expectations", "limits", "appetite")


def question_rows(paper) -> dict[str, dict]:
    held = {}
    for item in _question_items(paper):
        held[item.id] = {
            "Answer": item.fields.get("Answer") or "",
            "Status": item.fields.get("Status") or "",
            "Decided by": item.fields.get("Decided by") or "",
            "Source": item.fields.get("Source") or "",
            "Owner": item.fields.get("Owner") or "",
            "Kind": item.fields.get("Kind") or "",
        }
    return held














def last_review_passed(root: Path, paper_path: Path, item: str | None, kind: str) -> bool:
    abouts = _about_runs(root, item, kind)
    if not abouts:
        return False
    last = abouts[-1]
    outcome = str(last.get("outcome") or "").strip().lower()
    if outcome == "pass":
        return True
    if not outcome:
        looked = _about_path_for(paper_path)
        if looked.is_file():
            try:
                if str(read(looked).header.get("verdict") or "").strip().lower() == "pass":
                    return True
            except Unreadable:
                pass
    if last.get("repairs"):
        for _, data in _writer_runs_after(root, item, kind, str(last.get("at") or "")):
            if data.get("repair_proven") == last.get("at"):
                return True
        if repair_matches(paper_path, last):
            return True
    return False


def _writer_runs_after(root: Path, item: str | None, paper: str, stamp: str) -> list[tuple[str, dict]]:
    runs = root / "runs"
    if not runs.is_dir() or not item:
        return []
    skill = _about_skill()
    found = []
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if (
            data.get("item") == item
            and data.get("paper") == paper
            and data.get("skill") != skill
            and str(data.get("at") or "") > stamp
        ):
            found.append((str(data.get("at") or ""), data))
    found.sort(key=lambda row: row[0])
    return found


def held_pass_sha(root: Path, item: str | None, kind: str) -> str | None:
    abouts = _about_runs(root, item, kind)
    if not abouts:
        return None
    last = abouts[-1]
    held = last.get("pass_sha")
    stamp = str(last.get("at") or "")
    for _, data in _writer_runs_after(root, item, kind, stamp):
        if data.get("pass_moved"):
            held = data.get("pass_moved")
    return held


def checksums_hold(root: Path, item: str | None, kind: str, paper_path: Path) -> bool:
    abouts = _about_runs(root, item, kind)
    if not abouts:
        return True
    if not last_review_passed(root, paper_path, item, kind):
        return False
    held = held_pass_sha(root, item, kind)
    if not held:
        return True
    if pass_sha(paper_path) != held:
        return False
    earlier = dict(abouts[-1].get("earlier_sha") or {})
    writers = steps.writer_formats(steps.load_all())
    folder = paper_path.parent
    for fmt in writers:
        name = fmt.get("paper")
        if name == kind:
            break
        if name not in earlier:
            continue
        path = folder / Path(steps.paper_path(fmt, item=folder.name)).name
        if path.is_file() and pass_sha(path) != earlier[name]:
            return False
    return True


def _item_block(text: str, ident: str) -> str | None:
    match = re.search(rf"(?ms)^### {re.escape(ident)}\b.*?(?=^### |^## |\Z)", text)
    return match.group(0) if match else None


def _paper_items(paper) -> list:
    found = []
    for section in paper.sections.values():
        found.extend(section.items or [])
    return found


def _ask_kind(row) -> str:
    rule = (row.fields.get("Rule") or "") if row else ""
    match = re.search(r"\bKind\s+(fact|choice|target|limit|money|personal-data)\b", rule)
    return (match.group(1) if match else "").strip().lower()


def _ask_is_heavy(row, paper_path: Path) -> bool:
    return _ask_kind(row) in ("target", "limit", "money", "personal-data")


def finding_rows(looked) -> list[dict]:
    rows = []
    findings = looked.sections.get("findings") if looked else None
    for row in findings.items if findings else []:
        rows.append({
            "id": row.id,
            "weight": (row.fields.get("Weight") or "").strip().lower(),
            "status": (row.fields.get("Status") or "").strip().lower(),
            "why": (row.fields.get("Why") or "").strip(),
            "rule": (row.fields.get("Rule") or "").strip(),
            "settled": (row.fields.get("Settled") or "").strip(),
        })
    return rows


def _listable(row: dict, paper_path: Path) -> bool:
    weight = (row.get("weight") or "").strip().lower()
    if weight == "note":
        return True
    if weight != "ask":
        return False
    fake = type("Row", (), {"fields": {"Rule": row.get("rule") or "", "Quote": ""}})()
    return not _ask_is_heavy(fake, paper_path)


def _stays_listed(row: dict, paper_path: Path, listed_sha: str) -> bool:
    status = (row.get("status") or "").strip().lower()
    settled = (row.get("settled") or "").strip().lower()
    rule = (row.get("rule") or "").strip()
    if status == "fixed":
        return False
    if settled.startswith("fix:") and status != "open":
        return False
    if status == "open":
        return True
    if status != "accepted":
        return False
    return rule.lower() == "no change"


def listed_rows(looked, paper_path: Path) -> list[dict]:
    rows = []
    listed_sha = pass_sha(paper_path) if paper_path.is_file() else ""
    for row in finding_rows(looked):
        if _listable(row, paper_path) and _stays_listed(row, paper_path, listed_sha):
            rows.append({
                "id": row["id"],
                "weight": row["weight"],
                "why": row["why"],
                "rule": row["rule"],
            })
    return rows








def _undo_note_rule(text: str, paper, rule: str, last: dict) -> str:
    old = set((last.get("item_sha_all") or last.get("item_sha") or {}).keys())
    heavy = _heavy_ids(paper)
    for item in _paper_items(paper):
        block = _item_block(text, item.id) or ""
        if not block or rule not in block:
            continue
        if item.id in heavy:
            continue
        if item.id not in old:
            fields = set(item.fields)
            holds = rule in (item.title or "") or rule in (item.fields.get("Says") or "")
            allowed = {"Says", "Source", "About"} if item.fields.get("Says") else {"Source"}
            if fields <= allowed and (item.fields.get("Source") or "").strip() and holds:
                text = text.replace(block, "", 1)
                text = re.sub(r"\n{3,}", "\n\n", text)
                if text.endswith("\n\n"):
                    text = text[:-1]
                return text
            continue
        heading = block.splitlines()[0] if block else ""
        in_field = any(rule in (value or "") for value in item.fields.values())
        if rule not in heading and not in_field:
            continue
        stripped = block.replace(" " + rule, "", 1)
        if stripped == block:
            stripped = block.replace(rule, "", 1)
        if stripped != block:
            return text.replace(block, stripped, 1)
    return text


def _question_block(text: str, ident: str) -> str | None:
    match = re.search(rf"(?ms)^### {re.escape(ident)}\b.*?(?=^### |^## |\Z)", text)
    return match.group(0) if match else None


def _undo_proven(paper_path: Path, paper, root: Path, item: str | None, kind: str) -> str:
    text = pass_text(paper_path)
    looked_path = _about_path_for(paper_path)
    looked = None
    if looked_path.is_file():
        try:
            looked = read(looked_path)
        except Unreadable:
            looked = None
    findings = looked.sections.get("findings") if looked else None
    abouts = _about_runs(root, item, kind)
    last = abouts[-1] if abouts else {}
    old_questions = dict(last.get("question_rows") or {})
    for row in findings.items if findings else []:
        weight = (row.fields.get("Weight") or "").strip().lower()
        rule = (row.fields.get("Rule") or "").strip()
        if weight == "note" and rule and rule != "no change":
            text = _undo_note_rule(text, paper, rule, last)
        if weight == "ask" and rule:
            owner = ""
            kind_asked = ""
            asked = re.search(r"Owner\s+([a-z][a-z0-9-]*)", rule, re.I)
            if asked:
                owner = asked.group(1).strip().lower()
            asked = re.search(r"Kind\s+([a-z][a-z0-9-]*)", rule, re.I)
            if asked:
                kind_asked = asked.group(1).strip().lower()
            words = re.sub(r"Owner\s+[a-z][a-z0-9-]*\.?", "", rule, flags=re.I)
            words = re.sub(r"Kind\s+[a-z][a-z0-9-]*\.?", "", words, flags=re.I).strip()
            allowed = {
                "Owner", "Kind", "Options", "Weighing", "Recommendation", "Reason", "Status",
            }
            fresh = [question for question in _question_items(paper) if question.id not in old_questions]
            if len(fresh) != 1:
                continue
            question = fresh[0]
            status = (question.fields.get("Status") or "").strip().lower()
            qowner = (question.fields.get("Owner") or "").strip().lower()
            qkind = (question.fields.get("Kind") or "").strip().lower()
            block = _question_block(text, question.id) or ""
            if status not in ("open", "not-known"):
                continue
            if owner and qowner != owner:
                continue
            if kind_asked and qkind != kind_asked:
                continue
            if any(key not in allowed for key in question.fields):
                continue
            blob = block + " " + (question.title or "")
            if words and words not in blob and rule not in blob:
                continue
            if block:
                text = text.replace(block, "", 1)
                text = re.sub(r"\n{3,}", "\n\n", text)
    try:
        qtitle = formats.section_title(formats.load(kind), "questions")
        text = re.sub(rf"\n## {re.escape(qtitle)}\n+(?=## |\Z)", "\n", text)
    except Unreadable:
        pass
    now_rows = question_rows(paper)
    for ident, now in now_rows.items():
        old = old_questions.get(ident) or {}
        if (old.get("Status") or "").strip().lower() != "assumed":
            continue
        if (now.get("Status") or "").strip().lower() != "confirmed":
            continue
        if (now.get("Answer") or "") != (old.get("Answer") or ""):
            continue
        decided = "- **" + "Decided by:** "
        status = "- **" + "Status:** "
        text = text.replace(
            f"{decided}{now.get('Decided by')}\n{status}confirmed\n",
            f"{decided}{old.get('Decided by')}\n{status}assumed\n",
            1,
        )
    return text


def proven_after_pass(paper_path: Path, paper, root: Path, item: str | None, kind: str) -> bool:
    if not last_review_passed(root, paper_path, item, kind):
        return False
    held = held_pass_sha(root, item, kind)
    if not held:
        return False
    if pass_sha(paper_path) == held:
        return True
    abouts = _about_runs(root, item, kind)
    if abouts and repair_matches(paper_path, abouts[-1]):
        return True
    undone = _undo_proven(paper_path, paper, root, item, kind)
    if hashlib.sha256(undone.encode()).hexdigest() == held:
        return True
    collapsed = re.sub(r"\n+$", "\n", undone)
    return hashlib.sha256(collapsed.encode()).hexdigest() == held


def _heavy_ids(paper) -> set[str]:
    kind = paper.header.get("paper")
    if not kind:
        return set()
    try:
        fmt = formats.load(kind)
    except Unreadable:
        return set()
    found = set()
    for key in HEAVY_SECTIONS:
        try:
            title = formats.section_title(fmt, key)
        except Unreadable:
            continue
        section = paper.sections.get(title.lower())
        for item in section.items if section else []:
            found.add(item.id)
    for item in _question_items(paper):
        qkind = (item.fields.get("Kind") or "").strip().lower()
        if qkind in ("target", "limit", "money", "personal-data"):
            found.add(item.id)
    return found








def _not_known_options(paper, prev: dict | None = None) -> list[dict]:
    held = {
        row.get("id"): row
        for row in (prev or {}).get("not_known_options") or []
        if row.get("id")
    }
    rows = []
    for item in _question_items(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        if status != "not-known":
            continue
        decided = item.fields.get("Decided by", "")
        old = held.get(item.id)
        options = item.fields.get("Options", "")
        if old and (old.get("status") or "not-known") == status and (old.get("decided_by") or "") == decided:
            options = old.get("options") or options
        rows.append({
            "id": item.id,
            "options": options,
            "owner": item.fields.get("Owner", ""),
            "status": status,
            "decided_by": decided,
        })
    return rows


def _confirmed_choice(paper, prev: dict | None = None) -> list[dict]:
    held = {
        row.get("id"): row
        for row in (prev or {}).get("confirmed_choice") or []
        if row.get("id")
    }
    rows = []
    for item in _question_items(paper):
        status = (item.fields.get("Status") or "").strip().lower()
        old = held.get(item.id) or {}
        row = {"id": item.id}
        holds = False
        for key, field in (
            ("options", "Options"),
            ("weighing", "Weighing"),
            ("recommendation", "Recommendation"),
            ("reason", "Reason"),
        ):
            now = item.fields.get(field) or ""
            if now:
                holds = True
            row[key] = now or (old.get(key) or "" if status == "confirmed" else "")
        if holds or status == "confirmed":
            rows.append(row)
    return rows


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
            "replaced": item.fields.get("Replaced", ""),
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


def _prev_table_run(root: Path, item: str | None, paper: str) -> tuple[Path, dict] | None:
    runs = root / "runs"
    if not runs.is_dir() or not item:
        return None
    found = []
    for path in runs.rglob("*.json"):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if (
            data.get("item") == item
            and data.get("paper") == paper
            and data.get("journey")
            and data.get("skill") != _about_skill()
        ):
            found.append((str(data.get("at") or ""), path.name, path, data))
    if not found:
        return None
    found.sort(key=lambda row: (row[0], row[1]))
    return found[-1][2], found[-1][3]


def _whole(hay: str, needle: str) -> bool:
    if not needle:
        return False
    start = 0
    while True:
        found = hay.find(needle, start)
        if found < 0:
            return False
        before = hay[found - 1] if found else ""
        after = hay[found + len(needle)] if found + len(needle) < len(hay) else ""
        if (not before.isalnum()) and (not after.isalnum()):
            return True
        start = found + 1


def _kept_words(old: str, answer: str, replaced: str, status: str) -> bool:
    if not old:
        return answer == old
    if _whole(answer, old):
        return True
    return status in ("confirmed", "not-known") and _whole(replaced, old)


def lost_answers(prev: list[dict] | None, paper) -> list[dict]:
    if not prev:
        return []
    current = {item.id: item for item in _question_items(paper)}
    lost = []
    for row in prev:
        item = current.get(row.get("question"))
        old = row.get("words") or ""
        old_replaced = row.get("replaced") or ""
        answer = ((item.fields.get("Answer") if item else "") or "")
        replaced = ((item.fields.get("Replaced") if item else "") or "")
        status = ((item.fields.get("Status") if item else "") or "").strip().lower()
        if not _kept_words(old, answer, replaced, status):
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
            item = current.get(question)
            old = row.get("words") or ""
            answer = ((item.fields.get("Answer") if item else "") or "")
            replaced = ((item.fields.get("Replaced") if item else "") or "")
            status = ((item.fields.get("Status") if item else "") or "").strip().lower()
            old_replaced = row.get("replaced") or ""
            if old and not _kept_words(old, answer, replaced, status):
                watched.append(row)
                continue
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




def _format_defines_status(fmt: dict) -> bool:
    for attr in fmt["attribute"]:
        if "status" in (attr.get("fields") or []):
            return True
        if attr.get("field") == "status" or attr.get("when") == "status":
            return True
    return False


def _about_fmt():
    return steps.about_format(steps.load_all())


def _writer_fmt(kind: str | None):
    if not kind:
        return None
    try:
        return formats.load(kind)
    except Unreadable:
        return None


def _review_paper(root: Path, paper, path: Path):
    about = _about_fmt()
    if paper.header.get("of"):
        return paper, path
    if about is None:
        return None, None
    written = steps.review_path(path, about)
    if not written.is_file():
        return None, written
    return read(written), written


def _senior_role(writer_fmt: dict | None, about: dict | None, prog: dict) -> str | None:
    if not writer_fmt or not about:
        return None
    prefix = about.get("settle_prefix") or ""
    role = prefix + (writer_fmt.get("role") or "")
    holders = (prog.get("roles") or {}).get(role)
    if not prefix or not role or not holders:
        return None
    return role




def _settled_rows(paper) -> list[dict]:
    rows = []
    findings = paper.sections.get("findings") if paper else None
    for item in findings.items if findings else []:
        settled = (item.fields.get("Settled") or "").strip()
        if not settled:
            continue
        rows.append({
            "id": item.id,
            "Settled": settled,
            "Settled by": item.fields.get("Settled by", ""),
            "Weight": item.fields.get("Weight", ""),
        })
    return rows








def _requirement_ids(paper, fmt: dict) -> list[str]:
    try:
        title = formats.section_title(fmt, "requirements")
    except Unreadable:
        return []
    section = paper.sections.get(title.lower())
    return [item.id for item in section.items] if section else []




def write(root: Path, paper_path: Path, given: dict | None, override: str | None, now) -> Path:
    paper = read(paper_path)
    kind = paper.header.get("paper")
    if not kind:
        raise Unreadable("unknown-paper", f"{paper_path}: the header does not say what kind of paper this is")
    item_now, topic_now, _ = _item_and_topic(paper, root)
    place.work(root, item_now or str(paper_path.relative_to(root)))
    fmt = formats.load(kind)
    item, topic, about = _item_and_topic(paper, root)
    about_kind = read(about).header.get("paper") if about.resolve() != paper.path.resolve() else kind
    about_paper = read(about) if paper.header.get("of") else paper
    prev = _prev_run(root, item, about_kind or kind)
    table_prev = None
    held = _prev_table_run(root, item, about_kind or kind)
    if held:
        table_prev = held[1]
    looked_path = about if paper.header.get("of") else paper_path
    looked_header = about_paper.header if paper.header.get("of") else paper.header
    looked_kind = about_kind or kind
    held = held_pass_sha(root, item, looked_kind)
    if (
        looked_header.get("status") == "approved"
        and held
        and pass_sha(looked_path) != held
    ):
        raise Unreadable(
            "bad-header",
            "the paper changed; the status goes back to in-review first",
        )
    if given is None:
        journey = (table_prev or {}).get("journey")
        tried = None
    else:
        journey = given.get("journey")
        tried = None if paper.header.get("of") else given.get("tried")
    kept = list((prev or {}).get("confirmed") or [])
    kept_behaviour = list((prev or {}).get("behaviour") or [])
    lost = lost_answers(kept, about_paper) + lost_behaviour(kept_behaviour, about_paper)
    stamp = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    month = now.strftime("%Y-%m")
    who = item or topic or "standing"
    skill = (given or {}).get("skill") or fmt.get("skill") or "none"
    role = fmt.get("role")
    if override is not None:
        writer = _writer_fmt(about_kind)
        senior = _senior_role(writer, _about_fmt(), programme.load(root))
        if senior:
            skill = (_about_fmt() or {}).get("settle_skill") or skill
            role = senior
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
        "asks": None,
        "questions": None,

        "answered_from_context": _answered_from_context(read(about) if paper.header.get("of") else paper),
        "answers_assumed": _answer_totals(about_paper)[0],
        "answers_confirmed": _answer_totals(about_paper)[1],
        "confirmed": watched_answers(kept, about_paper),
        "behaviour": watched_behaviour(kept_behaviour, about_paper),
        "paper_sha": _paper_sha(paper_path),
        "text_sha": place.text_sha(about if paper.header.get("of") else paper_path),
        "answer_lines": place.answer_lines(about if paper.header.get("of") else paper_path),
        "pass_sha": pass_sha(about if paper.header.get("of") else paper_path),
        "item_sha": guards.item_sha(about_paper if paper.header.get("of") else paper),
        "item_sha_all": all_item_checksums(about_paper if paper.header.get("of") else paper),
        "question_sha": question_checksums(about_paper if paper.header.get("of") else paper),
        "question_rows": question_rows(about_paper if paper.header.get("of") else paper),
        "heavy": guards.heavy_words(about_paper if paper.header.get("of") else paper),
        "not_known_options": _not_known_options(about_paper, prev),
        "confirmed_choice": _confirmed_choice(about_paper, prev),
        "recommendations_rejected": _recommendations_rejected(paper),
        "seconds": (given or {}).get("seconds"),
        "cost": (given or {}).get("cost"),
        "caused_by": (given or {}).get("caused_by"),
        "role": role,
        "override": override,
        "status": paper.header.get("status"),
    }
    if journey is not None:
        run["journey"] = journey
        held_paper = about_paper if paper.header.get("of") else paper
        held_fmt = formats.load(held_paper.header.get("paper") or kind)
        run["requirement_ids"] = _requirement_ids(held_paper, held_fmt)
    if tried is not None:
        run["tried"] = tried
    if paper.header.get("of"):
        held_writer = _last_writer_run(root, item, about_kind or kind)
        held_pass = held_writer.get("pass_sha") or ""
        if held_pass and pass_sha(about) == held_pass:
            run["read_sha"] = _paper_sha(about)
        else:
            run["read_sha"] = held_writer.get("paper_sha") or _paper_sha(about)
        run["pass_sha"] = held_pass or run["pass_sha"]
        if held_writer.get("item_sha"):
            run["item_sha"] = held_writer.get("item_sha")
        if held_writer.get("item_sha_all"):
            run["item_sha_all"] = held_writer.get("item_sha_all")
        if held_writer.get("question_sha"):
            run["question_sha"] = held_writer.get("question_sha")
        if held_writer.get("question_rows"):
            run["question_rows"] = held_writer.get("question_rows")
        if held_writer.get("heavy"):
            run["heavy"] = held_writer.get("heavy")
        run["earlier_sha"] = earlier_pass_shas(about, about_kind or kind)
        run["repairs"] = repair_rows(paper, about.read_text(encoding="utf-8"))
        prior = _about_runs(root, item, about_kind or kind)
        if prior and last_review_passed(root, about, item, about_kind or kind):
            if not checksums_hold(root, item, about_kind or kind, about):
                run["closing"] = True
    elif abouts := _about_runs(root, item, kind):
        if repair_matches(paper_path, abouts[-1]):
            run["repair_proven"] = abouts[-1].get("at")
        if proven_after_pass(paper_path, paper, root, item, kind):
            run["pass_moved"] = pass_sha(paper_path)
    if override is not None:
        looked, _ = _review_paper(root, paper, paper_path)
        if looked is not None:
            run["settled"] = _settled_rows(looked)
    if paper.header.get("of"):
        run["must_fix"], run["notes"], run["asks"] = _finding_counts(paper)
        run["listed"] = listed_rows(paper, about)
        run["findings"] = finding_rows(paper)
        run["questions"] = None
    else:
        run["must_fix"] = None
        run["notes"] = None
        run["asks"] = None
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
        guards.inside_repo(root, path)
        guards.paper_readable(path)
        if override is not None:
            if not str(override).strip():
                raise Unreadable("bad-header", "an override needs a reason; give the reason")
            paper_now = read(path)
            item_now, _, _ = _item_and_topic(paper_now, root)
            arg = item_now or str(path.relative_to(root))
            kind = paper_now.header.get("of") or paper_now.header.get("paper") or ""
            seen = place.event(root, arg, str(kind), "orders")
            if seen.get("refused"):
                raise Unreadable(
                    "bad-header",
                    str(seen["refused"]) + "; do the step that next names",
                )
            guards.hold(root, path, None, override)
            written = write(root, path, None, override, datetime.now(timezone.utc))
        else:
            given = guards.input_object(sys.stdin.read())
            guards.hold(root, path, given, None)
            written = write(root, path, given, None, datetime.now(timezone.utc))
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
