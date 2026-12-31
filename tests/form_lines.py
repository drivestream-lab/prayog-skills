"""Break one form line of a format on a sound paper, in the way of its kind of rule."""
from __future__ import annotations

import re
import shutil
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BASE = {
    "brief": (ROOT / "evals/brief/base", "items/INIT-LIB-001/brief.md"),
    "prd": (ROOT / "evals/prd/base", "items/INIT-LIB-001/prd.md"),
    "context": (ROOT / "evals/context/base", "context/programme.md"),
    "review": (ROOT / "evals/review/base", "items/INIT-LIB-001/prd-review.md"),
}

SOUND_QUESTION = """
## Open questions

### OPQ-09 A confirmed choice with no leftover options
- **Owner:** sponsor
- **Kind:** choice
- **Answer:** The desk stays as it is.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""

OPEN_QUESTION = """
### OPQ-08 Whether the desk keeps a paper list
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Keep the list. (b) Drop the list.
- **Weighing:** (a) Gives: a fallback. Costs: two lists. Example: 1 desk. (b) Gives: one list. Costs: no fallback. Example: 1 desk.
- **Recommendation:** (a).
- **Reason:** The desk already keeps a paper list.
"""

SOUND_FINDING = """
### FND-01 Opening hours stay as the context says
- **Attribute:** PRD-J13
- **Weight:** note
- **Quote:** Monday to Saturday, 09:00 to 18:00
- **Why:** The hours are already in the context.
- **Status:** open
"""


def copy_sound(paper: str) -> tuple[Path, Path]:
    src, rel = BASE[paper]
    dest = Path(tempfile.mkdtemp()) / "w"
    shutil.copytree(src, dest)
    return dest, dest / rel


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _write(path: Path, text: str) -> None:
    path.write_text(text, encoding="utf-8")


def _header_set(text: str, key: str, value: str) -> str:
    pattern = re.compile(rf"^{re.escape(key)} = .*$", re.M)
    if pattern.search(text):
        return pattern.sub(f"{key} = {value}", text, count=1)
    return text.replace("+++\n\n", f"{key} = {value}\n+++\n\n", 1)


def _header_drop(text: str, key: str) -> str:
    return re.sub(rf"^{re.escape(key)} = .*\n", "", text, count=1, flags=re.M)


def _drop_field(text: str, field: str) -> str:
    return re.sub(rf"^- \*\*{re.escape(field)}:\*\*.*\n", "", text, count=1, flags=re.M)


def _set_field(text: str, field: str, value: str) -> str:
    pattern = re.compile(rf"^(- \*\*{re.escape(field)}:\*\* ).*$", re.M)
    if pattern.search(text):
        return pattern.sub(rf"\1{value}", text, count=1)
    return text


def _section_title(fmt: dict, key: str) -> str:
    for row in fmt.get("section") or []:
        if row["key"] == key:
            return row["title"]
    return key


def _ensure_questions(text: str) -> str:
    if "## Open questions" in text:
        return text
    return text.rstrip() + "\n" + SOUND_QUESTION


def _ensure_open_question(text: str) -> str:
    text = _ensure_questions(text)
    if "OPQ-08" in text:
        return text
    return text.rstrip() + "\n\n" + OPEN_QUESTION


def _ensure_finding(text: str) -> str:
    if "### FND-" in text:
        return text
    return text.rstrip() + "\n\n" + SOUND_FINDING


def _drop_section_body(text: str, title: str) -> str:
    pattern = re.compile(rf"(## {re.escape(title)}\n)(.*?)(?=\n## |\Z)", re.S)
    match = pattern.search(text)
    if not match:
        return text + f"\n## {title}\n\nLeft empty on purpose.\n"
    return pattern.sub(rf"\1\nLeft empty on purpose.\n", text, count=1)


def _drop_section(text: str, title: str) -> str:
    pattern = re.compile(rf"\n## {re.escape(title)}\n.*?(?=\n## |\Z)", re.S)
    return pattern.sub("\n", text, count=1)


def _item_set(text: str, ident: str, field: str, value: str) -> str:
    start = text.find(f"### {ident}")
    if start < 0:
        return text
    rest = text[start:]
    nxt = re.search(r"\n### |\n## ", rest[4:])
    end = start + 4 + nxt.start() if nxt else len(text)
    chunk = text[start:end]
    pattern = re.compile(rf"^(- \*\*{re.escape(field)}:\*\* ).*$", re.M)
    if pattern.search(chunk):
        chunk = pattern.sub(rf"\1{value}", chunk, count=1)
    else:
        chunk = chunk.rstrip() + f"\n- **{field}:** {value}\n"
    return text[:start] + chunk + text[end:]


def _item_drop(text: str, ident: str, field: str) -> str:
    start = text.find(f"### {ident}")
    if start < 0:
        return text
    rest = text[start:]
    nxt = re.search(r"\n### |\n## ", rest[4:])
    end = start + 4 + nxt.start() if nxt else len(text)
    chunk = text[start:end]
    chunk = re.sub(rf"^- \*\*{re.escape(field)}:\*\*.*\n", "", chunk, count=1, flags=re.M)
    return text[:start] + chunk + text[end:]


DRAFT_OPEN = """
## Open questions

### OPQ-08 Whether the desk keeps a paper list
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) Keep the list. (b) Drop the list.
- **Weighing:** (a) Gives: a fallback. Costs: two lists. Example: 1 desk. (b) Gives: one list. Costs: no fallback. Example: 1 desk.
- **Recommendation:** (a).
- **Reason:** The desk already keeps a paper list.
"""


def _replace_item(text: str, ident: str, body: str) -> str:
    start = text.find(f"### {ident}")
    if start < 0:
        return text.rstrip() + "\n\n" + body
    rest = text[start:]
    nxt = re.search(r"\n### |\n## ", rest[4:])
    end = start + 4 + nxt.start() if nxt else len(text)
    return text[:start] + body.rstrip() + "\n" + text[end:]


CONFIRMED_OPQ01 = """### OPQ-01 Should a member who misses 3 bookings in a month lose self-booking for a while?
- **Owner:** sponsor
- **Kind:** choice
- **Answer:** No limit in the first release.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""


def _draft_open(text: str) -> str:
    text = _header_set(text, "status", '"draft"')
    if "## Open questions" in text:
        return text
    return text.rstrip() + "\n" + DRAFT_OPEN


def custom_break(text: str, paper_path: Path, fmt: dict, attr: dict) -> str | None:
    ident = attr["id"]
    paper = fmt["paper"]
    if ident in ("BRF-M15", "PRD-M17"):
        return _item_drop(text, "RSK-01", "Measure")
    if ident in ("BRF-M19", "PRD-M10"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_drop(text, q, "Recommendation")
    if ident in ("BRF-M20", "PRD-M12"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_set(text, q, "Options", "(a) Keep the list.")
    if ident in ("BRF-M23", "PRD-M25"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_set(text, q, "Owner", "nobody")
    if ident in ("BRF-M24", "PRD-M26"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_drop(text, q, "Owner")
    if ident in ("BRF-M25", "PRD-M27"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_set(text, q, "Kind", "guess")
    if ident in ("BRF-M26", "PRD-M28"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_drop(text, q, "Weighing")
    if ident in ("BRF-M40", "PRD-M41"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_drop(text, q, "Reason")
    if ident in ("BRF-M27", "PRD-M29"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        if paper == "prd":
            return _replace_item(text, "OPQ-01", CONFIRMED_OPQ01.replace("- **Source:** owner\n", ""))
        return _replace_item(
            text, "OPQ-08",
            "### OPQ-08 Whether the desk keeps a paper list\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Answer:** Keep the list.\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
        )
    if ident in ("BRF-M28", "PRD-M30"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        if paper == "prd":
            return _replace_item(text, "OPQ-01", CONFIRMED_OPQ01.replace("- **Decided by:** sponsor, by a person, 2026-12-28\n", ""))
        return _replace_item(
            text, "OPQ-08",
            "### OPQ-08 Whether the desk keeps a paper list\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Answer:** Keep the list.\n- **Source:** owner\n"
            "- **Status:** confirmed\n",
        )
    if ident in ("BRF-M29", "PRD-M31"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        text = _item_set(text, q, "Answer", "(a).")
        text = _item_set(text, q, "Source", "owner")
        text = _item_set(text, q, "Decided by", "sponsor, by a person, 2026-12-28")
        return _item_drop(text, q, "Status")
    if ident in ("BRF-M31", "PRD-M33"):
        if paper == "brief":
            text = _ensure_questions(text)
            text = _item_set(text, "OPQ-09", "Kind", "target")
            return _item_set(text, "OPQ-09", "Source", "recommendation")
        return _item_set(text, "OPQ-02", "Source", "recommendation")
    if ident in ("BRF-M33", "PRD-M35"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        return _item_set(text, q, "Record", "nope")
    if ident in ("BRF-M34", "PRD-M36"):
        text = _draft_open(text) if paper == "brief" else text
        q = "OPQ-08" if paper == "brief" else "OPQ-01"
        text = _item_set(text, q, "Answer", "(a).")
        text = _item_set(text, q, "Decided by", "product, by an agent, 2026-12-27")
        text = _item_set(text, q, "Status", "assumed")
        return _item_set(text, q, "Source", "rumour")
    if ident in ("BRF-M36",):
        text = _draft_open(text)
        text = _item_set(text, "OPQ-08", "Answer", "(a).")
        text = _item_set(text, "OPQ-08", "Source", "owner")
        text = _item_set(text, "OPQ-08", "Decided by", "product, by an agent, 2026-12-27")
        return _item_set(text, "OPQ-08", "Status", "assumed")
    if ident in ("BRF-M37", "PRD-M39"):
        return _item_set(text, "EXP-01" if paper == "brief" else "REQ-01", "Record", "conflict: elsewhere")
    if ident == "BRF-M42":
        return text.replace("- **Guardrail:**", "- **Rests on:** OPQ-99\n- **Guardrail:**", 1)
    if ident in ("BRF-M46", "PRD-M45"):
        extra = (
            "\n### OPQ-07 How visits are booked today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Answer:** not known\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
        )
        if paper == "brief":
            text = _header_set(text, "status", '"draft"')
            if "## Open questions" not in text:
                text = text.rstrip() + "\n\n## Open questions\n"
        return text.rstrip() + extra
    if ident in ("BRF-M47", "PRD-M46"):
        text = _header_set(text, "status", '"approved"')
        extra = (
            "\n### OPQ-07 Whether a pause is needed\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Options:** (a) Yes. (b) No.\n"
            "- **Weighing:** (a) Gives: fewer misses. Costs: a pause. Example: 1. (b) Gives: no pause. Costs: misses. Example: 1.\n"
            "- **Recommendation:** (a).\n- **Reason:** A pause is the smaller change.\n"
            "- **Answer:** (a).\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n- **Finds out:** sponsor\n"
        )
        if paper == "brief" and "## Open questions" not in text:
            text = text.rstrip() + "\n\n## Open questions\n"
        if paper == "prd":
            text = _replace_item(text, "OPQ-01", CONFIRMED_OPQ01)
        return text.rstrip() + extra
    if ident in ("BRF-M53", "PRD-M49"):
        if paper == "brief":
            text = _ensure_questions(text)
            text = _item_set(text, "OPQ-09", "Options", "(a) Keep. (b) Drop.")
            text = _item_set(text, "OPQ-09", "Weighing", "(a) Gives: one. Costs: two. Example: 1. (b) Gives: two. Costs: one. Example: 1.")
            text = _item_set(text, "OPQ-09", "Recommendation", "(a).")
            return _item_set(text, "OPQ-09", "Reason", "Keep is enough.")
        text = _item_set(text, "OPQ-02", "Options", "(a) Members only. (b) Everyone.")
        text = _item_set(text, "OPQ-02", "Weighing", "(a) Gives: one. Costs: two. Example: 1. (b) Gives: two. Costs: one. Example: 1.")
        text = _item_set(text, "OPQ-02", "Recommendation", "(a).")
        return _item_set(text, "OPQ-02", "Reason", "Members only is enough.")
    if ident in ("BRF-M54", "PRD-M50"):
        extra = (
            "\n### OPQ-06 Whether to pause booking\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Options:** (a) Yes. (b) No.\n"
            "- **Weighing:** (a) Gives: fewer misses. Costs: a pause. Example: 1. (b) Gives: no pause. Costs: misses. Example: 1.\n"
            "- **Recommendation:** (a).\n- **Reason:** A pause is the smaller change.\n"
            "- **Status:** agreed-open\n"
        )
        if paper == "brief":
            text = _header_set(text, "status", '"draft"')
            if "## Open questions" not in text:
                text = text.rstrip() + "\n\n## Open questions\n"
        return text.rstrip() + extra
    if ident == "CTX-M08":
        return _item_set(text, "CHC-01", "Date", "yesterday")
    if ident == "PRD-M06":
        text = text.replace("- **Expectation:** EXP-01\n", "- **Expectation:** EXP-02\n")
        text = text.replace("- **Expectation:** EXP-01, EXP-02\n", "- **Expectation:** EXP-02\n")
        return text
    if ident == "PRD-M13":
        text = _header_set(text, "status", '"approved"')
        text = _item_drop(text, "OPQ-01", "Answer")
        text = _item_drop(text, "OPQ-01", "Source")
        text = _item_drop(text, "OPQ-01", "Decided by")
        return _item_drop(text, "OPQ-01", "Status")
    if ident == "PRD-M19":
        text = text.replace(
            "## Out of scope\n",
            "## Out of scope\n\nEXP-01 EXP-02 EXP-03 are named here for this break.\n",
            1,
        )
        return _drop_section_body(text, "Requirements")
    if ident in ("PRD-M34", "BRF-M32"):
        text = _header_set(text, "status", '"approved"')
        if paper == "prd":
            return text
        extra = (
            "\n### OPQ-03 An assumed answer on an approved paper\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Options:** (a) Yes. (b) No.\n"
            "- **Weighing:** (a) Gives: one. Costs: two. Example: 1. (b) Gives: two. Costs: one. Example: 1.\n"
            "- **Recommendation:** (a).\n- **Reason:** One is enough.\n"
            "- **Answer:** (a).\n- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-27\n"
            "- **Status:** assumed\n"
        )
        if "## Open questions" not in text:
            text = text.rstrip() + "\n\n## Open questions\n"
        return text.rstrip() + extra
    if ident in ("PRD-M37", "BRF-M35"):
        if paper == "brief":
            text = _ensure_questions(text)
            return _item_set(text, "OPQ-09", "Source", "recommendation")
        return _replace_item(
            text, "OPQ-01",
            CONFIRMED_OPQ01.replace("- **Source:** owner", "- **Source:** recommendation"),
        )
    if ident == "PRD-M42":
        brief = paper_path.parent / "brief.md"
        brief_text = _read(brief)
        if "BHV-02" not in brief_text:
            if "## Behaviour for the PRD" in brief_text:
                brief_text = brief_text.rstrip() + (
                    "\n\n### BHV-02 Staff can find a booking\n"
                    "- **Says:** Staff can find a booking.\n"
                    "- **Source:** intake\n- **About:** EXP-03\n"
                )
            else:
                brief_text = brief_text.rstrip() + (
                    "\n\n## Behaviour for the PRD\n\n### BHV-02 Staff can find a booking\n"
                    "- **Says:** Staff can find a booking.\n"
                    "- **Source:** intake\n- **About:** EXP-03\n"
                )
            _write(brief, brief_text)
        return text
    if ident == "PRD-M44":
        return _item_set(text, "RUL-01", "Carries", "BHV-99")
    if ident in ("PRD-M47", "BRF-M48"):
        text = _header_set(text, "status", '"approved"')
        extra = (
            "\n### OPQ-07 How visits are booked today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Answer:** not known\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n- **Finds out:** sponsor\n"
        )
        if paper == "brief" and "## Open questions" not in text:
            text = text.rstrip() + "\n\n## Open questions\n"
        # drop assumed questions that would fail approved checks
        if paper == "prd":
            text = _replace_item(text, "OPQ-01", CONFIRMED_OPQ01)
        return text.rstrip() + extra
    return None


def break_line(paper_path: Path, fmt: dict, attr: dict) -> None:
    text = _read(paper_path)
    custom = custom_break(text, paper_path, fmt, attr)
    if custom is not None:
        _write(paper_path, custom)
        return
    rule = attr["rule"]
    section = attr.get("section")
    if section == "questions":
        text = _ensure_questions(text)
    if fmt["paper"] == "review":
        text = _ensure_finding(text)

    if rule == "header-field":
        text = _header_drop(text, attr["fields"][-1])
    elif rule == "header-vocab":
        text = _header_set(text, attr["field"], '"not-a-listed-value"')
    elif rule == "section-required":
        text = _drop_section(text, _section_title(fmt, attr["sections"][0]))
    elif rule == "item-id":
        title = _section_title(fmt, attr["section"])
        text = re.sub(rf"(## {re.escape(title)}\n+### )[A-Z]+-\d+", r"\1BAD", text, count=1)
        if attr["section"] == "questions" and "### BAD" not in text:
            text = _ensure_open_question(text)
            text = text.replace("### OPQ-08", "### BAD", 1)
        if fmt["paper"] == "review":
            text = text.replace("### FND-01", "### BAD", 1)
    elif rule == "item-field":
        field = attr["fields"][0]
        if attr["section"] == "questions":
            text = _ensure_open_question(text)
            text = text.replace(
                f"- **{field}:** sponsor\n" if field == "Owner" else f"- **{field}:** choice\n",
                "",
                1,
            ) if field in ("Owner", "Kind") else _drop_field(text, field)
            if field == "Owner":
                text = text.replace("- **Owner:** sponsor\n- **Kind:** choice\n- **Options:** (a) Keep the list.",
                                    "- **Kind:** choice\n- **Options:** (a) Keep the list.", 1)
            if field == "Kind":
                text = text.replace("- **Kind:** choice\n- **Options:** (a) Keep the list.",
                                    "- **Options:** (a) Keep the list.", 1)
        else:
            text = _drop_field(text, field)
    elif rule == "field-pattern":
        if attr.get("outside"):
            text = text.rstrip() + "\n\n- **Record:** conflict: elsewhere\n"
        elif attr.get("roles"):
            if attr["section"] == "questions":
                text = _ensure_open_question(text)
                text = text.replace("- **Owner:** sponsor\n- **Kind:** choice\n- **Options:** (a) Keep the list.",
                                    "- **Owner:** nobody\n- **Kind:** choice\n- **Options:** (a) Keep the list.", 1)
            else:
                text = _set_field(text, attr["field"], "nobody")
        elif attr["field"] == "Decided by":
            text = _ensure_questions(text)
            text = _set_field(text, "Decided by", "not a role")
        else:
            if attr["section"] == "questions" and attr["field"] in ("Kind", "Status", "Source", "Record"):
                text = _ensure_questions(text)
            text = _set_field(text, attr["field"], "not-the-form")
            if attr["field"] == "Hold":
                text = text.replace("- **Hold:** must", "- **Hold:** maybe", 1)
            if attr["field"] == "Kind" and attr["section"] == "risks":
                text = text.replace("- **Kind:** bet", "- **Kind:** guess", 1)
            if attr["field"] == "Date":
                text = _set_field(text, "Date", "yesterday")
            if attr["field"] == "Example":
                text = re.sub(r"(- \*\*Example:\*\* ).*", r"\1no number here", text, count=1)
            if attr["field"] == "About":
                text = _set_field(text, "About", "EXP-99")
            if attr["field"] == "Rests on":
                text = _set_field(text, "Rests on", "rumour")
            if attr["field"] == "Source" and attr["section"] in ("behaviour", "rules"):
                text = _set_field(text, "Source", "rumour")
            if attr["field"] == "Weight":
                text = _set_field(text, "Weight", "blocker")
            if attr["field"] == "Status" and fmt["paper"] == "review":
                text = _set_field(text, "Status", "closed")
    elif rule == "ref-resolves":
        field = attr["field"]
        if field == "Closed by":
            text = _ensure_finding(text)
            if "- **Closed by:**" not in text:
                text = text.replace("- **Status:** open\n", "- **Status:** open\n- **Closed by:** OPQ-99\n", 1)
            else:
                text = _set_field(text, "Closed by", "OPQ-99")
        elif field == "Carries":
            if "- **Carries:**" in text:
                text = _set_field(text, "Carries", "BHV-99")
            else:
                text = text.replace("- **Who:**", "- **Carries:** BHV-99\n- **Who:**", 1)
        else:
            text = _set_field(text, field, "OPQ-99" if "OPQ" in (attr.get("only") or "OPQ") else "EXP-99")
            if field == "Expectation":
                text = _set_field(text, "Expectation", "EXP-99")
            if field == "Rests on":
                text = text.replace("- **Rests on:** intake", "- **Rests on:** OPQ-99", 1)
    elif rule == "ref-covers":
        field = attr["field"]
        text = re.sub(rf"^- \*\*{re.escape(field)}:\*\* .*\n", f"- **{field}:** none\n", text, flags=re.M)
        if field == "Expectation":
            text = text.replace("EXP-01", "EXP-99")
            text = text.replace("EXP-02", "EXP-99")
            text = text.replace("EXP-03", "EXP-99")
    elif rule == "min-items":
        title = _section_title(fmt, attr["section"])
        if f"## {title}" not in text:
            text = text.rstrip() + f"\n\n## {title}\n\nLeft empty on purpose.\n"
        else:
            text = _drop_section_body(text, title)
    elif rule == "field-count":
        text = _ensure_open_question(text)
        text = text.replace("- **Options:** (a) Keep the list. (b) Drop the list.",
                            "- **Options:** (a) Keep the list.", 1)
        if "(a) No limit" in text:
            text = text.replace(
                "- **Options:** (a) No limit in the first release. (b) A 2-week pause after 3 missed bookings.",
                "- **Options:** (a) No limit in the first release.",
                1,
            )
    elif rule == "choice-fields":
        text = _ensure_open_question(text)
        field = attr["fields"][0]
        text = re.sub(rf"^- \*\*{re.escape(field)}:\*\*.*\n", "", text, count=1, flags=re.M)
    elif rule == "field-when":
        text = _apply_when(text, fmt, attr)
    elif rule == "risk-names":
        text = _header_set(text, "status", '"approved"')
        text = _ensure_questions(text)
        text += (
            "\n### OPQ-07 How visits are booked today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Answer:** not known\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n- **Finds out:** sponsor\n"
        )
    elif rule == "cited-found":
        text = text.replace("FCT-02", "FCT-99") if "FCT-02" in text else text.replace(
            "desk log, November 2026", "desk log, November 2026 FCT-99", 1
        )
        if "FCT-99" not in text:
            text = text.rstrip() + "\nFCT-99\n"
    elif rule == "confirmed-plain":
        text = _ensure_questions(text)
        text = text.replace(
            "- **Answer:** The desk stays as it is.\n",
            "- **Options:** (a) Keep. (b) Drop.\n- **Answer:** The desk stays as it is.\n",
            1,
        )
        if "OPQ-02" in text:
            text = text.replace(
                "- **Kind:** personal-data\n",
                "- **Kind:** personal-data\n- **Options:** (a) Members only. (b) Everyone.\n",
                1,
            )
    elif rule == "agreed-open-fields":
        text = _ensure_questions(text)
        text += (
            "\n### OPQ-06 Whether to pause booking\n"
            "- **Owner:** sponsor\n- **Kind:** choice\n"
            "- **Status:** agreed-open\n"
        )
    elif rule == "writer-owned":
        text = text.replace("- **Source:** intake", "- **Source:** said: product, 2026-12-28", 1)
    elif rule == "later-shape":
        text = _ensure_questions(text)
        text += (
            "\n### OPQ-05 A later target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n- **Status:** later\n"
        )
    elif rule == "later-carried":
        brief = paper_path.parent / "brief.md"
        brief_text = _read(brief)
        if "Status:** later" not in brief_text:
            brief_text = brief_text.rstrip() + (
                "\n\n## Open questions\n\n### OPQ-04 A later choice\n"
                "- **Owner:** product\n- **Kind:** choice\n- **Status:** later\n"
            )
            _write(brief, brief_text)
    elif rule == "out-scope":
        text = _drop_field(text, "Why")
    elif rule == "settled-question":
        text = _ensure_finding(text)
        text = text.replace("- **Status:** open\n", "- **Status:** fixed\n- **Settled:** not-known: sponsor, OPQ-99\n", 1)
    elif rule == "repair-pair":
        text = _ensure_finding(text)
        text = text.replace("- **Status:** open\n", "- **Replace:** only this half\n- **Status:** open\n", 1)
    elif rule == "ask-rule":
        text = _ensure_finding(text)
        text = text.replace("- **Weight:** note\n", "- **Weight:** ask\n", 1)
    else:
        raise AssertionError(f"no break for {attr['id']} rule {rule}")
    _write(paper_path, text)


def _apply_when(text: str, fmt: dict, attr: dict) -> str:
    field = attr["field"]
    when = attr.get("when")
    if attr.get("header_when"):
        text = _header_set(text, attr["header_when"], f'"{attr["header_equals"]}"')
    if when == "status" and attr.get("equals") == "approved":
        text = _header_set(text, "status", '"approved"')
        text = _ensure_open_question(text)
        return text
    if attr["section"] == "risks":
        text = _drop_field(text, "Measure")
        return text
    if attr["section"] == "findings":
        text = text.replace("- **Attribute:** PRD-J13", "- **Attribute:** PRD-J14", 1)
        return text
    text = _ensure_questions(text)
    if when == "Answer" or attr.get("and_present") == "Answer":
        text = _ensure_open_question(text)
        if "- **Answer:**" not in text.split("OPQ-08", 1)[-1][:400]:
            text = text.replace(
                "- **Reason:** The desk already keeps a paper list.\n",
                "- **Reason:** The desk already keeps a paper list.\n- **Answer:** (a).\n",
                1,
            )
        if field in ("Source", "Decided by", "Status"):
            # drop the required field after Answer is present
            chunk_start = text.find("### OPQ-08")
            head, tail = text[:chunk_start], text[chunk_start:]
            tail = re.sub(rf"^- \*\*{re.escape(field)}:\*\*.*\n", "", tail, count=1, flags=re.M)
            text = head + tail
        return text
    if attr.get("equals") == "not-known" or (attr.get("when") == "Status" and attr.get("equals") == "not-known"):
        text += (
            "\n### OPQ-07 How visits are booked today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Status:** not-known\n"
        )
        return text
    if attr.get("field_equals"):
        text = _ensure_questions(text)
        if attr.get("and_equals") == "confirmed" or attr.get("equals") == "confirmed":
            text = text.replace("- **Source:** owner", "- **Source:** recommendation", 1)
            text = text.replace("- **Source:** recommendation", "- **Source:** recommendation", 1)
            if "OPQ-02" in text:
                text = text.replace(
                    "- **Source:** owner\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed",
                    "- **Source:** recommendation\n- **Decided by:** sponsor, by a person, 2026-12-25\n- **Status:** confirmed",
                    1,
                )
        if attr.get("equals") == "assumed" or attr.get("and_equals") == "owner":
            text = text.replace("- **Status:** assumed", "- **Status:** assumed", 1)
            if "- **Status:** assumed" in text:
                text = text.replace("- **Source:** recommendation", "- **Source:** owner", 1)
        if attr.get("header_equals") == "approved":
            text = _header_set(text, "status", '"approved"')
            if "- **Status:** assumed" in text:
                pass
            else:
                text += (
                    "\n### OPQ-03 An assumed answer on an approved paper\n"
                    "- **Owner:** sponsor\n- **Kind:** choice\n"
                    "- **Options:** (a) Yes. (b) No.\n"
                    "- **Weighing:** (a) Gives: one. Costs: two. Example: 1. (b) Gives: two. Costs: one. Example: 1.\n"
                    "- **Recommendation:** (a).\n- **Reason:** One is enough.\n"
                    "- **Answer:** (a).\n- **Source:** recommendation\n"
                    "- **Decided by:** product, by an agent, 2026-12-27\n"
                    "- **Status:** assumed\n"
                )
        return text
    if field == "Finds out":
        text += (
            "\n### OPQ-07 How visits are booked today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Status:** not-known\n"
        )
        return text
    text = _drop_field(text, field)
    return text


def broken(attr_id: str) -> Path:
    for paper, fmt, attr in form_attributes():
        if attr["id"] == attr_id:
            _folder, path = copy_sound(paper)
            break_line(path, fmt, attr)
            return path
    raise KeyError(attr_id)


def form_attributes() -> list[tuple[str, dict, dict]]:
    import sys
    sys.path.insert(0, str(ROOT))
    from prayog import formats
    rows = []
    for name in formats.names():
        fmt = formats.load(name)
        for attr in fmt["attribute"]:
            if attr["kind"] == "judgement":
                continue
            rows.append((name, fmt, attr))
    return rows
