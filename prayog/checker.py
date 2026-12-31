"""One checker for every paper. It reads the paper's format and applies a fixed list of rule types.

Adding an attribute means editing the format, not this file. A rule that none of these types can
express is a judgement for the reviewer. The checker reports every finding, never only the first.
"""
from __future__ import annotations

import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from prayog import formats, programme, steps
from prayog.paper import Paper, Section, Unreadable, read

QUESTION = "Is this paper well formed under its format?"
READS = "One paper and the papers its header names"
WRITES = "Nothing"

_OPTION = re.compile(r"(?:^|\s)\(([a-z])\)(?=\s|$)")


@dataclass(frozen=True)
class Finding:
    code: str
    kind: str
    where: str
    detail: str
    statement: str

    def line(self) -> str:
        return f"{self.code} [{self.kind}] {self.where}: {self.detail}. Rule: {self.statement}"

    def as_dict(self) -> dict:
        return {
            "code": self.code,
            "kind": self.kind,
            "where": self.where,
            "detail": self.detail,
            "statement": self.statement,
        }


def _section(paper: Paper, fmt: dict, key: str) -> Section | None:
    return paper.sections.get(formats.section_title(fmt, key).lower())


def _ids(text: str) -> list[str]:
    return [t for t in re.split(r"[,\s]+", text.strip()) if t]


def _tokens(text: str) -> set[str]:
    return {t for t in re.split(r"[^A-Za-z0-9-]+", text) if t}


def open_paper(path: Path) -> tuple[Paper, dict]:
    """Read a paper, load its format, and refuse what this release cannot check."""
    paper = read(Path(path))
    kind = paper.header.get("paper")
    if not kind or not isinstance(kind, str):
        raise Unreadable("unknown-paper", f"{path}: the header does not say what kind of paper this is")
    fmt = formats.load(kind)
    if paper.header.get("format") != fmt["version"]:
        raise Unreadable("wrong-format", f"{path}: written for format {paper.header.get('format')!r}; "
                         f"this release has rules only for format {fmt['version']}")
    known = {sec["title"].lower() for sec in fmt["section"]}
    unknown = [sec.title for key, sec in paper.sections.items() if key not in known]
    other_orphans = [line for line in paper.orphan_fields if not re.search(r"\*\*Record:\*\*", line)]
    if unknown or other_orphans:
        parts = []
        if unknown:
            parts.append("unknown section " + ", ".join(unknown))
        if other_orphans:
            parts.append("a field that belongs to no item")
        raise Unreadable("unknown-section", f"{path}: " + "; ".join(parts))
    return paper, fmt


def _open_named(paper: Paper, rel: str) -> tuple[Paper, dict]:
    if not rel or not isinstance(rel, str):
        raise Unreadable("no-file", f"{paper.path}: a named paper has no path")
    other = paper.path.parent / rel
    if not other.is_file():
        raise Unreadable("no-file", f"{paper.path}: named paper {rel!r} is not there")
    return open_paper(other)


def _other(paper: Paper, target: str, fmt: dict | None = None) -> tuple[dict, Section | None]:
    """target is '<header field>:<section key>', or a section key of this paper."""
    if ":" not in target:
        if fmt is None:
            _, fmt = open_paper(paper.path)
        return fmt, _section(paper, fmt, target)
    link, _, key = target.partition(":")
    rel = paper.header.get(link)
    if not rel or not isinstance(rel, str):
        raise Unreadable("no-file", f"{paper.path}: the header has no {link!r}, so its references cannot be checked")
    if "/" not in rel and not rel.endswith(".md"):
        rel = f"{rel}.md"
    other, ofmt = _open_named(paper, rel)
    return ofmt, _section(other, ofmt, key)


def _defined_header_keys(fmt: dict) -> set[str]:
    keys: set[str] = set()
    for attr in fmt["attribute"]:
        if attr.get("rule") == "header-field":
            keys.update(attr.get("fields") or [])
    return keys


def header_field(paper, fmt, a):
    missing = [("header", f"{f!r} is missing or empty") for f in a["fields"] if not paper.header.get(f)]
    extra = [
        ("header", f"{key!r} is not a header key this format defines")
        for key in paper.header
        if key not in _defined_header_keys(fmt)
    ]
    return missing + extra


def header_vocab(paper, fmt, a):
    value = paper.header.get(a["field"])
    if value is None or value in a["values"]:
        return []
    return [("header", f"{a['field']} is {value!r}, not one of {', '.join(a['values'])}")]


def section_required(paper, fmt, a):
    out = []
    for key in a["sections"]:
        sec = _section(paper, fmt, key)
        if sec is None or not (sec.items or sec.bullets or sec.prose):
            out.append((formats.section_title(fmt, key), "the section is missing or empty"))
    return out


def item_id(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    pattern = re.compile(formats.section_def(fmt, a["section"])["item_id"])
    out, seen = [], set()
    for it in sec.items:
        if not pattern.fullmatch(it.id):
            out.append((sec.title, f"{it.id!r} is not a valid id"))
        elif it.id in seen:
            out.append((sec.title, f"{it.id} is used twice"))
        seen.add(it.id)
    return out


def item_field(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    return [(it.id, f"{f!r} is missing or empty")
            for it in sec.items for f in a["fields"] if not it.fields.get(f)]


def _record_outside_questions(paper, fmt, a):
    questions = None
    try:
        questions = formats.section_title(fmt, "questions").lower()
    except Unreadable:
        questions = None
    out = []
    for line in paper.orphan_fields:
        if re.search(r"\*\*Record:\*\*", line):
            out.append(("paper", "Record is not a field of a question"))
    for key, sec in paper.sections.items():
        if questions and key == questions:
            continue
        for it in sec.items:
            if it.fields.get("Record"):
                out.append((it.id, "Record is not a field of a question"))
        for line in sec.bullets + sec.prose:
            if re.search(r"\bRecord:", line):
                out.append((sec.title, "Record is not a field of a question"))
    return out


_SAID_ROLE = re.compile(r"^said:\s*([^,]+),\s*\d{4}-\d{2}-\d{2}$")


def field_pattern(paper, fmt, a):
    if a.get("outside"):
        return _record_outside_questions(paper, fmt, a)
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    pattern = re.compile(a["pattern"])
    roles = None
    if a.get("roles"):
        root = programme.find_root(paper.path.parent)
        roles = programme.load(root)["roles"]
    out = []
    for it in sec.items:
        value = it.fields.get(a["field"])
        if not value:
            continue
        if not pattern.search(value):
            out.append((it.id, f"{a['field']!r} does not have the required form"))
            continue
        if roles is not None and value.strip() not in roles:
            out.append((it.id, f"{a['field']!r} is not a role of the programme"))
            continue
        said = _SAID_ROLE.match(value.strip())
        if said:
            root = programme.find_root(paper.path.parent)
            known = programme.load(root)["roles"]
            if said.group(1).strip() not in known:
                out.append((it.id, f"{a['field']!r} is not a role of the programme"))
            continue
        if a["field"] == "Decided by":
            root = programme.find_root(paper.path.parent)
            known = programme.load(root)["roles"]
            parts = [p.strip() for p in value.split(",")]
            named = [parts[0]] if parts else []
            if "passed on by" in value:
                named.append(value.rsplit("passed on by", 1)[1].strip())
            if any(role not in known for role in named):
                out.append((it.id, f"{a['field']!r} is not a role of the programme"))
            continue
        if a["field"] == "About":
            exp = _section(paper, fmt, "expectations")
            lim = _section(paper, fmt, "limits")
            exp_ids = {row.id for row in exp.items} if exp else set()
            lim_ids = {row.id for row in lim.items} if lim else set()
            missing = []
            for ref in _ids(value):
                if ref.startswith("EXP") and exp_ids and ref not in exp_ids:
                    missing.append(ref)
                elif ref.startswith("LIM") and lim_ids and ref not in lim_ids:
                    missing.append(ref)
            if missing:
                out.append((it.id, f"{a['field']!r} names {', '.join(missing)}, which this paper does not hold"))
    return out


def ref_resolves(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    pending = []
    out = []
    where = a["target"].partition(":")[0] or a["target"]
    for it in sec.items:
        raw = it.fields.get(a["field"], "")
        if a.get("optional") and not raw:
            continue
        refs = _ids(raw)
        if a.get("only"):
            only = re.compile(a["only"])
            refs = [r for r in refs if only.fullmatch(r)]
            if not refs:
                continue
        elif not refs:
            out.append((it.id, f"{a['field']!r} names nothing"))
            continue
        pending.append((it.id, refs))
    if not pending:
        return out
    _, target = _other(paper, a["target"], fmt)
    known = {row.id for row in target.items} if target else set()
    if a.get("also_target"):
        _, extra = _other(paper, a["also_target"], fmt)
        if extra:
            known |= {row.id for row in extra.items}
    for ident, refs in pending:
        out += [(ident, f"{r} is not in the {where}") for r in refs if r not in known]
    return out


def ref_covers(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    _, target = _other(paper, a["target"])
    if target is None:
        return []
    used = {r for it in (sec.items if sec else []) for r in _ids(it.fields.get(a["field"], ""))}
    if a.get("also_section"):
        extra = _section(paper, fmt, a["also_section"])
        used |= {r for it in (extra.items if extra else []) for r in _ids(it.fields.get(a["field"], ""))}
    named: set[str] = set()
    if a.get("or_named_in"):
        other = _section(paper, fmt, a["or_named_in"])
        if other:
            named = _tokens(" ".join(other.bullets + other.prose + [it.id + " " + it.title for it in other.items]))
    return [(it.id, "nothing in this paper answers it")
            for it in target.items
            if it.id not in used and it.id not in named
            and (it.fields.get("Says") or "").strip().lower() != "withdrawn"]


def min_items(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    section = formats.section_def(fmt, a["section"])
    count = len(sec.items) if section.get("item_id") else len(sec.bullets)
    if count >= a["min"]:
        return []
    return [(formats.section_title(fmt, a["section"]), f"{count} entries, at least {a['min']} needed")]


def counted_words(paper, fmt) -> int:
    return len(paper.path.read_text(encoding="utf-8").split())


def counted_questions(paper, fmt) -> tuple[int, int]:
    try:
        title = formats.section_title(fmt, "questions")
    except Unreadable:
        return 0, 0
    section = paper.sections.get(title.lower())
    count = len(section.items) if section else 0
    text = paper.path.read_text(encoding="utf-8")
    heading = f"## {title}"
    start = text.find(heading)
    if start < 0:
        return count, 0
    rest = text[start:]
    nxt = rest.find("\n## ", 1)
    block = rest if nxt < 0 else rest[:nxt]
    return count, len(block.split())


_LETTER_ONLY = re.compile(r"^\([a-z]\)\.?$")


def _needs_choice(item) -> bool:
    if item.fields.get("Options"):
        return True
    answer = (item.fields.get("Answer") or "").strip()
    status = (item.fields.get("Status") or "").strip().lower()
    kind = (item.fields.get("Kind") or "").strip().lower()
    if status == "later":
        return False
    if not answer:
        return True
    if status == "assumed":
        return True
    if status == "not-known" and kind != "fact":
        return True
    if _LETTER_ONLY.fullmatch(answer):
        return True
    return False


def choice_fields(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    return [(it.id, f"{f!r} is missing or empty")
            for it in sec.items if _needs_choice(it)
            for f in a["fields"] if not it.fields.get(f)]


def field_count(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    out = []
    for it in sec.items:
        value = it.fields.get(a["field"], "")
        if not value and not _needs_choice(it):
            continue
        letters = {m.group(1) for m in _OPTION.finditer(value)}
        count = len(letters)
        if count < a["min"] or count > a["max"]:
            out.append((it.id, f"{a['field']!r} has {count} lettered entries, not {a['min']} to {a['max']}"))
    return out


def field_when(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    when = a["when"]
    expected = a.get("equals")
    when_in = a.get("when_in")
    and_present = a.get("and_present")
    and_when = a.get("and_when")
    and_equals = a.get("and_equals")
    and_in = a.get("and_in")
    field_equals = a.get("field_equals")
    header_when = a.get("header_when")
    header_equals = a.get("header_equals")
    if header_when and paper.header.get(header_when) != header_equals:
        return []
    out = []
    for it in sec.items:
        if when in paper.header:
            value = paper.header.get(when)
        else:
            value = it.fields.get(when)
        if when_in:
            watch = value in when_in
        elif expected is None:
            watch = bool(value)
        else:
            watch = value == expected
        if and_present and not it.fields.get(and_present):
            watch = False
        if and_when and and_in and it.fields.get(and_when) not in and_in:
            watch = False
        elif and_when and and_equals is not None and it.fields.get(and_when) != and_equals:
            watch = False
        if not watch:
            continue
        skip_when = a.get("skip_when")
        skip_in = a.get("skip_in")
        if skip_when and skip_in and (it.fields.get(skip_when) or "").strip().lower() in skip_in:
            continue
        got = it.fields.get(a["field"])
        if not got:
            if field_equals:
                continue
            out.append((it.id, f"{a['field']!r} is missing"))
        elif field_equals and got.strip() != field_equals:
            out.append((it.id, f"{a['field']!r} is not {field_equals}"))
    return out


def _not_known_form(ofmt: dict):
    try:
        qid = formats.section_def(ofmt, "questions").get("item_id") or r"\S+"
    except Unreadable:
        qid = r"\S+"
    return re.compile(rf"^not-known:\s*([a-z][a-z0-9-]*),\s*({qid})$", re.I)


def settled_question(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    of = paper.header.get("of")
    if not of or not isinstance(of, str):
        return []
    rel = of if of.endswith(".md") else of + ".md"
    other, ofmt = _open_named(paper, rel)
    questions = _section(other, ofmt, "questions")
    by_id = {it.id: it for it in questions.items} if questions else {}
    form = _not_known_form(ofmt)
    out = []
    for it in sec.items:
        status = (it.fields.get("Status") or "").strip().lower()
        settled = (it.fields.get("Settled") or "").strip()
        match = form.match(settled)
        if status != "fixed" or not match:
            continue
        role, qid = match.group(1), match.group(2)
        question = by_id.get(qid)
        if question is None:
            out.append((it.id, f"{qid} is not in the named paper"))
            continue
        qstatus = (question.fields.get("Status") or "").strip().lower()
        finds = (question.fields.get("Finds out") or "").strip()
        decided = (question.fields.get("Decided by") or "").strip()
        if qstatus == "not-known" and finds == role:
            continue
        if qstatus == "confirmed" and decided.split(",")[0].strip() == role:
            continue
        if qstatus == "agreed-open" and decided.split(",")[0].strip() == role:
            continue
        out.append((
            it.id,
            f"{qid} is not not-known for {role}, not agreed-open by {role} and not confirmed by {role}",
        ))
    return out


def risk_names(paper, fmt, a):
    if paper.header.get("status") != "approved":
        return []
    questions = _section(paper, fmt, a["section"])
    risks = _section(paper, fmt, "risks")
    blob = ""
    if risks:
        blob = " ".join(
            it.id + " " + it.title + " " + " ".join(it.fields.values())
            for it in risks.items
        )
    out = []
    for it in (questions.items if questions else []):
        status = (it.fields.get("Status") or "").strip().lower()
        kind = (it.fields.get("Kind") or "").strip().lower()
        if status == "not-known" and kind == "fact" and it.id not in blob:
            out.append((it.id, "no risk names this not-known fact"))
    return out


_BROUGHT_TAIL = re.compile(r'",\s*([^,\s]+),\s*\d{4}-\d{2}-\d{2}')


def _brought_ids(text: str) -> set[str]:
    found = set()
    start = 0
    while True:
        mark = text.find("brought:", start)
        if mark < 0:
            return found
        quote = text.find('"', mark)
        if quote < 0:
            return found
        tail = _BROUGHT_TAIL.search(text, quote + 1)
        if not tail:
            start = mark + 8
            continue
        found.add(tail.group(1))
        start = tail.end()


def _standing_ids_and_folder():
    folder = None
    patterns = []
    for name in formats.names():
        other = formats.load(name)
        if other.get("per") != "programme":
            continue
        folder = str(other.get("path") or "").split("/", 1)[0]
        for sec in other.get("section") or []:
            if sec.get("item_id"):
                patterns.append(re.compile(sec["item_id"]))
    return folder, patterns


def _ids_in(text: str, patterns: list) -> set[str]:
    found = set()
    for pattern in patterns:
        found.update(re.findall(pattern.pattern, text))
    return found


def cited_found(paper, fmt, a):
    folder, patterns = _standing_ids_and_folder()
    if not folder or not patterns:
        return []
    text = paper.path.read_text(encoding="utf-8")
    cited = _ids_in(text, patterns)
    if not cited:
        return []
    try:
        root = programme.find_root(paper.path.parent)
    except Unreadable:
        raise
    standing = root / folder
    if not standing.is_dir():
        raise Unreadable("no-file", f"{paper.path}: the folder of standing entries is not there")
    known = set()
    for path in standing.glob("*.md"):
        try:
            held = read(path)
        except (OSError, Unreadable):
            continue
        for section in held.sections.values():
            for item in section.items:
                known.add(item.id)
    quoted = _brought_ids(text)
    for other in _papers_before(paper, fmt, root):
        try:
            quoted.update(_brought_ids(other.read_text(encoding="utf-8")))
        except OSError:
            continue
    missing = sorted(ident for ident in cited if ident not in known and ident not in quoted)
    return [(ident, f"{ident} is neither in the standing folder nor quoted as brought:") for ident in missing]


def _papers_before(paper, fmt, root: Path) -> list[Path]:
    found = []
    kind = paper.header.get("paper")
    of = paper.header.get("of")
    reviewed = formats.load(of) if of else fmt
    item_id = paper.header.get("id")
    if of:
        item_guess = item_id or paper.path.parent.name
        about = root / steps.paper_path(reviewed, item=item_guess)
        if about.is_file():
            found.append(about)
            try:
                item_id = read(about).header.get("id") or item_id
            except Unreadable:
                pass
    for name in reviewed.get("after") or []:
        other = formats.load(name)
        if item_id:
            path = root / steps.paper_path(other, item=item_id)
            if path.is_file():
                found.append(path)
        for earlier in other.get("after") or []:
            prev = formats.load(earlier)
            if item_id:
                path = root / steps.paper_path(prev, item=item_id)
                if path.is_file() and path not in found:
                    found.append(path)
        start = other.get("starts_from")
        if start and item_id:
            path = root / steps.fill(start, id=item_id)
            if path.is_file() and path not in found:
                found.append(path)
    start = reviewed.get("starts_from")
    if start and item_id:
        path = root / steps.fill(start, id=item_id)
        if path.is_file() and path not in found:
            found.append(path)
    return found


_NUMBER = re.compile(r"\d+")
_HEAVY = {"target", "limit", "money", "personal-data"}


def _item_chunk(text: str, ident: str) -> str:
    mark = f"### {ident} "
    start = text.find(mark)
    if start < 0:
        mark = f"### {ident}\n"
        start = text.find(mark)
    if start < 0:
        return ""
    rest = text[start + 4:]
    nxt = re.search(r"\n### |\n## ", rest)
    return text[start:start + 4 + (nxt.start() if nxt else len(rest))]


def _ranges_of(paper_text: str, chunk: str) -> list[tuple[int, int]]:
    found = []
    if not chunk:
        return found
    start = 0
    while True:
        at = paper_text.find(chunk, start)
        if at < 0:
            return found
        found.append((at, at + len(chunk)))
        start = at + 1


def _field_range(paper_text: str, ident: str, value: str) -> tuple[int, int] | None:
    if not value:
        return None
    chunk = _item_chunk(paper_text, ident)
    if not chunk:
        return None
    base = paper_text.find(chunk)
    rel = chunk.find(value)
    if base < 0 or rel < 0:
        return None
    return (base + rel, base + rel + len(value))


def _protected_ranges(paper_text: str, looked, ofmt: dict) -> list[tuple[int, int]]:
    ranges = []
    for key in ("expectations", "limits", "appetite"):
        try:
            title = formats.section_title(ofmt, key)
        except Unreadable:
            continue
        section = looked.sections.get(title.lower())
        if not section:
            continue
        for item in section.items:
            ranges.extend(_ranges_of(paper_text, _item_chunk(paper_text, item.id)))
        for chunk in list(section.bullets) + list(section.prose):
            ranges.extend(_ranges_of(paper_text, chunk))
    try:
        qtitle = formats.section_title(ofmt, "questions")
        questions = looked.sections.get(qtitle.lower())
    except Unreadable:
        questions = None
    if questions:
        for item in questions.items:
            status = (item.fields.get("Status") or "").strip().lower()
            kind = (item.fields.get("Kind") or "").strip().lower()
            if status in ("confirmed", "agreed-open") or kind in _HEAVY:
                ranges.extend(_ranges_of(paper_text, _item_chunk(paper_text, item.id)))
            held = _field_range(paper_text, item.id, item.fields.get("Replaced") or "")
            if held:
                ranges.append(held)
    try:
        btitle = formats.section_title(ofmt, "behaviour")
        behaviour = looked.sections.get(btitle.lower())
    except Unreadable:
        behaviour = None
    if behaviour:
        for item in behaviour.items:
            for name in ("Says", "Source", "Replaced"):
                held = _field_range(paper_text, item.id, item.fields.get(name) or "")
                if held:
                    ranges.append(held)
    return ranges


def _shares_protected(paper_text: str, replace: str, ranges: list[tuple[int, int]]) -> bool:
    if not replace:
        return False
    at = paper_text.find(replace)
    if at < 0:
        return False
    end = at + len(replace)
    return any(at < stop and start < end for start, stop in ranges)


_CHOICE_FOUR = ("Options", "Weighing", "Recommendation", "Reason")


def writer_owned(paper, fmt, a):
    role = (fmt.get("role") or "").strip().lower()
    out = []
    questions = _section(paper, fmt, "questions")
    by_id = {it.id: it for it in (questions.items if questions else [])}
    behaviour = _section(paper, fmt, "behaviour")
    if behaviour:
        for it in behaviour.items:
            source = (it.fields.get("Source") or "").strip()
            said = _SAID_ROLE.match(source)
            if said and said.group(1).strip().lower() == role:
                out.append((it.id, "the source is the role that writes this paper"))
            asked = by_id.get(source)
            if asked is None:
                continue
            owner = (asked.fields.get("Owner") or "").strip().lower()
            decided = (asked.fields.get("Decided by") or "").split(",")[0].strip().lower()
            if owner == role or decided == role:
                out.append((it.id, "the source is a question of the role that writes this paper"))
    if questions:
        for it in questions.items:
            owner = (it.fields.get("Owner") or "").strip().lower()
            status = (it.fields.get("Status") or "").strip().lower()
            if owner == role and status != "later":
                out.append((it.id, "a question this role owns is not later"))
    return out


def later_shape(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    out = []
    for it in sec.items:
        status = (it.fields.get("Status") or "").strip().lower()
        if status != "later":
            continue
        kind = (it.fields.get("Kind") or "").strip().lower()
        if kind not in ("choice", "fact"):
            out.append((it.id, "later is only for a choice or a fact"))
        if not it.fields.get("Owner"):
            out.append((it.id, "'Owner' is missing"))
        if not it.fields.get("Kind"):
            out.append((it.id, "'Kind' is missing"))
    return out


def later_carried(paper, fmt, a):
    earlier = (fmt.get("after") or [None])[0]
    if not earlier:
        return []
    _, held = _other(paper, f"{earlier}:questions", fmt)
    if held is None:
        return []
    used = set()
    for key in ("requirements", "rules", "questions"):
        sec = _section(paper, fmt, key)
        if not sec:
            continue
        for it in sec.items:
            used |= set(_ids(it.fields.get("Carries", "")))
            if it.id:
                used.add(it.id)
    return [(it.id, "nothing in this paper carries it")
            for it in held.items
            if (it.fields.get("Status") or "").strip().lower() == "later" and it.id not in used]


def agreed_open_fields(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    out = []
    for it in sec.items:
        status = (it.fields.get("Status") or "").strip().lower()
        if status != "agreed-open":
            continue
        for name in ("Meanwhile", "Look again", "Decided by"):
            if not it.fields.get(name):
                out.append((it.id, f"{name!r} is missing"))
        kind = (it.fields.get("Kind") or "").strip().lower()
        if kind not in _HEAVY:
            continue
        owner = (it.fields.get("Owner") or "").strip().lower()
        decided = (it.fields.get("Decided by") or "").strip()
        parts = [p.strip() for p in decided.split(",")]
        if (
            len(parts) < 3
            or parts[0].lower() != owner
            or parts[1].lower() != "by a person"
        ):
            out.append((it.id, "an agreed-open question on this kind is decided by its owner in person"))
    return out


def confirmed_plain(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    out = []
    for it in sec.items:
        status = (it.fields.get("Status") or "").strip().lower()
        if status != "confirmed":
            continue
        held = [name for name in _CHOICE_FOUR if it.fields.get(name)]
        if held:
            out.append((it.id, "a confirmed question still holds " + ", ".join(held)))
    return out


def repair_pair(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    of = paper.header.get("of")
    if not of or not isinstance(of, str):
        return []
    rel = of if of.endswith(".md") else of + ".md"
    looked, ofmt = _open_named(paper, rel)
    paper_text = looked.path.read_text(encoding="utf-8")
    protected = _protected_ranges(paper_text, looked, ofmt)
    out = []
    for it in sec.items:
        replace = (it.fields.get("Replace") or "").strip()
        with_ = (it.fields.get("With") or "").strip()
        if not replace and not with_:
            continue
        if not replace or not with_:
            out.append((it.id, "Replace and With must both be present"))
            continue
        status = (it.fields.get("Status") or "").strip().lower()
        if status != "open":
            continue
        if paper_text.count(replace) != 1:
            out.append((it.id, "Replace is not found exactly once in the paper"))
        if _shares_protected(paper_text, replace, protected):
            out.append((it.id, "Replace lies inside words the reviewer may not change"))
        if with_ != "-":
            held = set(_NUMBER.findall(paper_text))
            for number in _NUMBER.findall(with_):
                if number not in held:
                    out.append((it.id, f"With names {number}, which the paper does not hold"))
    settled_ids = {
        row.id
        for row in sec.items
        if (row.fields.get("Settled") or "").strip()
    }
    if settled_ids:
        for it in sec.items:
            weight = (it.fields.get("Weight") or "").strip().lower()
            status = (it.fields.get("Status") or "").strip().lower()
            settled = (it.fields.get("Settled") or "").strip().lower()
            if weight == "must fix" and status == "open":
                if not (it.fields.get("Replace") and it.fields.get("With")):
                    if it.id not in settled_ids or not settled.startswith("fix:"):
                        out.append((it.id, "a closing check after a settlement holds a must-fix finding without the pair"))
                settled_here = (it.fields.get("Settled") or "").strip().lower()
                if it.id in settled_ids and not settled_here.startswith("fix:"):
                    out.append((it.id, "a reopened finding that no order covers"))
            if weight == "ask" and settled.startswith("stands:"):
                quote = (it.fields.get("Quote") or "").strip().strip('"')
                if quote and quote_on_heavy(looked, ofmt, paper_text, quote):
                    out.append((it.id, "an ask on a target, a limit, money, personal data or a confirmed answer may not stand"))
    return out


def ask_rule(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    kinds = a.get("kinds") or []
    kind_pat = re.compile(
        r"\bKind\s+(" + "|".join(re.escape(k) for k in kinds) + r")\b"
    )
    owner_pat = re.compile(r"\bOwner\s+[a-z][a-z0-9-]*\b")
    out = []
    for it in sec.items:
        weight = (it.fields.get("Weight") or "").strip().lower()
        if weight != "ask":
            continue
        rule = it.fields.get("Rule") or ""
        if not owner_pat.search(rule) or not kind_pat.search(rule) or re.search(r"\bKind\s*:", rule):
            out.append((it.id, "an ask names an owner and one of the kinds the formats know"))
    return out


def quote_on_heavy(looked, ofmt, paper_text: str, quote: str) -> bool:
    if not quote:
        return False
    for key in ("expectations", "limits", "appetite"):
        try:
            title = formats.section_title(ofmt, key)
        except Unreadable:
            continue
        section = looked.sections.get(title.lower())
        if not section:
            continue
        blob = " ".join(
            [_item_chunk(paper_text, item.id) for item in section.items]
            + list(section.bullets)
            + list(section.prose)
        )
        if quote in blob:
            return True
    try:
        qtitle = formats.section_title(ofmt, "questions")
        questions = looked.sections.get(qtitle.lower())
    except Unreadable:
        questions = None
    if questions:
        for item in questions.items:
            kind = (item.fields.get("Kind") or "").strip().lower()
            status = (item.fields.get("Status") or "").strip().lower()
            chunk = _item_chunk(paper_text, item.id)
            if quote in chunk and (kind in _HEAVY or status == "confirmed"):
                return True
    return False


_GO_LIVE = {"yes", "no", "not said"}
_OUT_FIELDS = ("Why", "Leaves", "Before go-live")


def out_scope(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    out = []
    if sec.bullets:
        out.append((sec.title, "an entry is not an item"))
    earlier = set()
    prev = (fmt.get("after") or [None])[0]
    if prev:
        try:
            _, other = _other(paper, f"{prev}:out-of-scope", fmt)
        except Unreadable:
            other = None
        if other:
            earlier = {row.id for row in other.items}
            named = {row.id for row in sec.items}
            if named:
                for ident in sorted(earlier - named):
                    out.append((ident, "the earlier entry is not named by id"))
    pattern = None
    try:
        pattern = re.compile(formats.section_def(fmt, a["section"]).get("item_id") or "")
    except (Unreadable, re.error):
        pattern = None
    for row in sec.items:
        if pattern and not pattern.fullmatch(row.id):
            out.append((sec.title, f"{row.id!r} is not a valid id"))
        if row.id in earlier:
            for field in _OUT_FIELDS:
                if (row.fields.get(field) or "").strip():
                    out.append((row.id, f"{field} repeats the earlier entry"))
            continue
        for field in _OUT_FIELDS:
            if not (row.fields.get(field) or "").strip():
                out.append((row.id, f"{field!r} is missing or empty"))
        live = (row.fields.get("Before go-live") or "").strip().lower()
        if live and live not in _GO_LIVE:
            out.append((row.id, "Before go-live is yes, no or not said"))
    return out


RULES = {
    "header-field": header_field,
    "header-vocab": header_vocab,
    "section-required": section_required,
    "item-id": item_id,
    "item-field": item_field,
    "field-pattern": field_pattern,
    "ref-resolves": ref_resolves,
    "ref-covers": ref_covers,
    "min-items": min_items,
    "field-count": field_count,
    "field-when": field_when,
    "risk-names": risk_names,
    "settled-question": settled_question,
    "choice-fields": choice_fields,
    "cited-found": cited_found,
    "repair-pair": repair_pair,
    "confirmed-plain": confirmed_plain,
    "agreed-open-fields": agreed_open_fields,
    "writer-owned": writer_owned,
    "later-shape": later_shape,
    "later-carried": later_carried,
    "out-scope": out_scope,
    "ask-rule": ask_rule,
}


def _follow_header_links(paper: Paper, fmt: dict) -> None:
    links = set()
    if paper.header.get("of"):
        links.add(f"{paper.header['of']}.md")
    for attr in fmt["attribute"]:
        target = attr.get("target")
        if not target or ":" not in target:
            continue
        field = target.partition(":")[0]
        rel = paper.header.get(field)
        if isinstance(rel, str) and rel:
            if "/" not in rel and not rel.endswith(".md"):
                rel = rel + ".md"
            links.add(rel)
    for rel in links:
        _open_named(paper, rel)


def check(path: Path) -> list[Finding]:
    """Every finding of the command-checked attributes. Raises Unreadable when it cannot judge."""
    paper, fmt = open_paper(Path(path))
    _follow_header_links(paper, fmt)
    findings: list[Finding] = []
    for attr in fmt["attribute"]:
        if attr["kind"] == "judgement":
            continue
        rule = RULES[attr["rule"]]
        try:
            hits = rule(paper, fmt, attr)
        except KeyError as err:
            raise Unreadable("bad-format", f"{fmt['paper']}.toml: {attr['id']} lacks the setting {err} its rule needs") from err
        except re.error as err:
            raise Unreadable("bad-format", f"{fmt['paper']}.toml: {attr['id']} pattern does not compile ({err})") from err
        findings += [Finding(attr["id"], attr["kind"], where, detail, attr["statement"]) for where, detail in hits]
    return findings


def run(paper: str, as_json: bool) -> int:
    try:
        findings = check(Path(paper))
    except Unreadable as err:
        if as_json:
            print(json.dumps({"refused": {"code": err.code, "message": err.message}}))
        else:
            print(f"refused: {err.code}: {err.message}", file=sys.stderr)
        return 2
    except Exception as err:
        if as_json:
            print(json.dumps({"refused": {"code": "bad-format", "message": str(err)}}))
        else:
            print(f"refused: bad-format: {err}", file=sys.stderr)
        return 2
    paper, fmt = open_paper(Path(paper))
    words = counted_words(paper, fmt)
    questions, question_words = counted_questions(paper, fmt)
    if as_json:
        print(json.dumps({
            "findings": [f.as_dict() for f in findings],
            "words": words,
            "questions": questions,
            "question_words": question_words,
        }))
    else:
        for finding in findings:
            print(finding.line())
        print(f"{words} words; {questions} questions, {question_words} words")
        print(f"{len(findings)} finding(s)" if findings else "pass: no findings from the command's checks")
    return 1 if findings else 0
