"""One checker for every paper. It reads the paper's format and applies a fixed list of rule types.

Adding an attribute means editing the format, not this file. A rule that none of these types can
express is a judgement for the reviewer. The checker reports every finding, never only the first.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from prayog import formats
from prayog.paper import Paper, Section, Unreadable, read


@dataclass(frozen=True)
class Finding:
    code: str
    kind: str
    where: str
    detail: str
    statement: str

    def line(self) -> str:
        return f"{self.code} [{self.kind}] {self.where}: {self.detail}. Rule: {self.statement}"


def _section(paper: Paper, fmt: dict, key: str) -> Section | None:
    return paper.sections.get(formats.section_title(fmt, key).lower())


def _ids(text: str) -> list[str]:
    return [t for t in re.split(r"[,\s]+", text.strip()) if t]


def _other(paper: Paper, target: str) -> tuple[dict, Section | None]:
    """target is '<header field>:<section key>': the paper the header field points at."""
    link, _, key = target.partition(":")
    rel = paper.header.get(link)
    if not rel or not isinstance(rel, str):
        raise Unreadable("MISSING-LINK", f"{paper.path}: the header has no {link!r}, so its references cannot be checked")
    other = read(paper.path.parent / rel)
    ofmt = formats.load(str(other.header.get("paper", "")))
    return ofmt, _section(other, ofmt, key)


def header_field(paper, fmt, a):
    return [("header", f"{f!r} is missing or empty") for f in a["fields"] if not paper.header.get(f)]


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


def field_pattern(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    pattern = re.compile(a["pattern"])
    return [(it.id, f"{a['field']!r} does not have the required form")
            for it in sec.items if it.fields.get(a["field"]) and not pattern.search(it.fields[a["field"]])]


def ref_resolves(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    _, target = _other(paper, a["target"])
    known = {it.id for it in target.items} if target else set()
    out = []
    for it in sec.items:
        refs = _ids(it.fields.get(a["field"], ""))
        if not refs:
            out.append((it.id, f"{a['field']!r} names nothing"))
        out += [(it.id, f"{r} is not in the {a['target'].partition(':')[0]}") for r in refs if r not in known]
    return out


def ref_covers(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    _, target = _other(paper, a["target"])
    if target is None:
        return []
    used = {r for it in (sec.items if sec else []) for r in _ids(it.fields.get(a["field"], ""))}
    named = ""
    if a.get("or_named_in"):
        other = _section(paper, fmt, a["or_named_in"])
        named = " ".join(other.bullets + other.prose) if other else ""
    return [(it.id, "nothing in this paper answers it")
            for it in target.items if it.id not in used and it.id not in named]


def min_items(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    count = len(sec.items) + len(sec.bullets) if sec else 0
    if count >= a["min"]:
        return []
    return [(formats.section_title(fmt, a["section"]), f"{count} entries, at least {a['min']} needed")]


def max_words(paper, fmt, a):
    limit = fmt["max_words"]
    return [] if paper.words <= limit else [("paper", f"{paper.words} words, the limit is {limit}")]


_LETTERED = re.compile(r"\([a-z]\)")


def field_count(paper, fmt, a):
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    out = []
    for it in sec.items:
        value = it.fields.get(a["field"], "")
        count = len(_LETTERED.findall(value))
        if count < a["least"] or count > a["most"]:
            out.append((it.id, f"{a['field']!r} has {count} lettered entries, needed {a['least']} to {a['most']}"))
    return out


def field_when(paper, fmt, a):
    if paper.header.get(a["header"]) != a["value"]:
        return []
    sec = _section(paper, fmt, a["section"])
    if sec is None:
        return []
    return [(it.id, f"{a['field']!r} is missing or empty")
            for it in sec.items if not it.fields.get(a["field"])]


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
    "max-words": max_words,
    "field-count": field_count,
    "field-when": field_when,
}


def check(path: Path) -> list[Finding]:
    """Every finding of the command-checked attributes. Raises Unreadable when it cannot judge."""
    paper = read(Path(path))
    kind = paper.header.get("paper")
    if not kind or not isinstance(kind, str):
        raise Unreadable("UNKNOWN-PAPER", f"{path}: the header does not say what kind of paper this is")
    fmt = formats.load(kind)
    if paper.header.get("format") != fmt["version"]:
        raise Unreadable("BAD-FORMAT-VERSION",
                         f"{path}: written for format {paper.header.get('format')!r}; "
                         f"this release has rules only for format {fmt['version']}")
    findings: list[Finding] = []
    for attr in fmt["attribute"]:
        if attr["kind"] == "judgement":
            continue
        rule = RULES.get(attr["rule"])
        if rule is None:
            raise Unreadable("UNKNOWN-RULE",
                             f"{kind}.toml: {attr['id']} uses a rule type that does not exist ({attr['rule']!r})")
        try:
            hits = rule(paper, fmt, attr)
        except KeyError as err:
            raise Unreadable("BAD-FORMAT", f"{kind}.toml: {attr['id']} lacks the setting {err} its rule needs") from err
        findings += [Finding(attr["id"], attr["kind"], where, detail, attr["statement"]) for where, detail in hits]
    return findings


def report(path: Path, as_json: bool) -> int:
    """Print every finding of one paper. Exit 0 pass, 1 findings. Unreadable is left to the caller."""
    findings = check(path)
    if as_json:
        print(json.dumps([f.__dict__ for f in findings], indent=1))
    else:
        for finding in findings:
            print(finding.line())
        print(f"{len(findings)} finding(s)" if findings else "pass: no findings from the command's checks")
    return 1 if findings else 0
