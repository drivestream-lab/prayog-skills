"""Read a paper: a TOML header between +++ lines, then Markdown with fixed shapes.

    ## Section title
    ### REQ-01 Item title
    - **Field:** value
    - a plain bullet

Only these shapes are read. Wording inside them is never interpreted here.
"""
from __future__ import annotations

import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path


class Unreadable(Exception):
    """The input cannot be read or understood. A guard that sees this refuses."""

    def __init__(self, code: str, message: str):
        self.code = code
        self.message = message
        super().__init__(f"{code}: {message}")


@dataclass
class Item:
    id: str
    title: str
    fields: dict[str, str] = field(default_factory=dict)


@dataclass
class Section:
    title: str
    items: list[Item] = field(default_factory=list)
    bullets: list[str] = field(default_factory=list)
    prose: list[str] = field(default_factory=list)


@dataclass
class Paper:
    path: Path
    header: dict
    sections: dict[str, Section]
    words: int
    orphan_fields: list[str] = field(default_factory=list)


_FIELD = re.compile(r"^- \*\*(.+?):\*\*\s*(.*)$")
_RECORD = re.compile(r"^(?:- )?\*\*Record:\*\*\s*(.*)$")
_BULLET = re.compile(r"^- (.+)$")


def read(path: Path) -> Paper:
    path = Path(path)
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as err:
        raise Unreadable("no-file", f"cannot read {path}: {err.strerror}") from err
    except UnicodeDecodeError as err:
        raise Unreadable("no-file", f"cannot read {path}: not UTF-8 text") from err
    if not text.startswith("+++\n"):
        raise Unreadable("no-header", f"{path}: no header (the file must start with a +++ line)")
    end = text.find("\n+++\n", 3)
    if end < 0:
        raise Unreadable("no-header", f"{path}: the header is not closed by a +++ line")
    try:
        header = tomllib.loads(text[4:end + 1])
    except tomllib.TOMLDecodeError as err:
        raise Unreadable("bad-header", f"{path}: the header is not valid TOML ({err})") from err
    body = text[end + 5:]
    sections: dict[str, Section] = {}
    section: Section | None = None
    item: Item | None = None
    last: str | None = None
    orphan_fields: list[str] = []
    for line in body.splitlines():
        if line.startswith("## "):
            title = line[3:].strip()
            key = title.lower()
            if key in sections:
                section = sections[key]
            else:
                section = Section(title)
                sections[key] = section
            item, last = None, None
        elif line.startswith("### ") and section is not None:
            head = line[4:].strip()
            ident, _, title = head.partition(" ")
            item = Item(ident, title.strip())
            section.items.append(item)
            last = None
        elif section is None:
            if _FIELD.match(line):
                orphan_fields.append(line.strip())
            continue
        elif (m := _FIELD.match(line)) or (m := _RECORD.match(line)):
            last = m.group(1).strip() if m.re is _FIELD else "Record"
            value = (m.group(2) if m.re is _FIELD else m.group(1)).strip()
            if item is None:
                orphan_fields.append(line.strip())
            elif last in item.fields:
                item.fields[last] = (item.fields[last] + " " + value).strip()
            else:
                item.fields[last] = value
        elif (m := _BULLET.match(line)) and item is None:
            section.bullets.append(m.group(1).strip())
        elif line.startswith("  ") and line.strip() and item is not None and last:
            item.fields[last] = (item.fields[last] + " " + line.strip()).strip()
        elif line.strip():
            section.prose.append(line.strip())
            last = None
    return Paper(path, header, sections, len(body.split()), orphan_fields)
