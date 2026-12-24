"""Read a paper's format: the one file that states its sections, attributes and place in the flow."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

from prayog.paper import Unreadable

ROOT = Path(__file__).resolve().parent.parent
FORMATS = ROOT / "formats"
KINDS = ("guarantee", "mechanical", "judgement")
REQUIRED = ("paper", "version", "path", "max_words", "skill", "role", "home", "per", "keeps", "attribute")
OPTIONAL = ("after", "starts_from", "needs", "blocks", "section")
ALLOWED = set(REQUIRED) | set(OPTIONAL)
HOMES = ("meta", "solution-design", "service", "same")
PERS = ("item", "repo", "contract", "paper", "programme")
KEEPS = ("record", "working", "standing")
RULES = {
    "header-field", "header-vocab", "section-required", "item-id", "item-field",
    "field-pattern", "ref-resolves", "ref-covers", "min-items", "max-words",
    "field-count", "field-when",
}


def names() -> list[str]:
    return sorted(p.stem for p in FORMATS.glob("*.toml"))


def _need(fmt: dict, key: str, kind: type, path: Path) -> None:
    if not isinstance(fmt[key], kind):
        raise Unreadable("bad-format", f"{path.name}: {key} has the wrong type")


def load(paper: str) -> dict:
    path = FORMATS / f"{paper}.toml"
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as err:
        raise Unreadable("unknown-paper", f"no format for a paper of kind {paper!r}") from err
    except UnicodeDecodeError as err:
        raise Unreadable("bad-format", f"{path.name} is not UTF-8 text") from err
    try:
        fmt = tomllib.loads(text)
    except tomllib.TOMLDecodeError as err:
        raise Unreadable("bad-format", f"{path.name} is not valid TOML ({err})") from err
    extra = sorted(set(fmt) - ALLOWED)
    if extra:
        raise Unreadable("bad-format", f"{path.name} has unknown key {extra[0]!r}")
    for key in REQUIRED:
        if key not in fmt:
            raise Unreadable("bad-format", f"{path.name} has no {key!r}")
    if "section" not in fmt:
        raise Unreadable("bad-format", f"{path.name} has no 'section'")
    _need(fmt, "paper", str, path)
    _need(fmt, "version", int, path)
    _need(fmt, "path", str, path)
    _need(fmt, "max_words", int, path)
    _need(fmt, "skill", str, path)
    _need(fmt, "role", str, path)
    _need(fmt, "home", str, path)
    _need(fmt, "per", str, path)
    _need(fmt, "keeps", str, path)
    if fmt["home"] not in HOMES:
        raise Unreadable("bad-format", f"{path.name}: home is not one of {', '.join(HOMES)}")
    if fmt["per"] not in PERS:
        raise Unreadable("bad-format", f"{path.name}: per is not one of {', '.join(PERS)}")
    if fmt["keeps"] not in KEEPS:
        raise Unreadable("bad-format", f"{path.name}: keeps is not one of {', '.join(KEEPS)}")
    if "starts_from" in fmt and not isinstance(fmt["starts_from"], str):
        raise Unreadable("bad-format", f"{path.name}: starts_from must be a path")
    if "after" in fmt and not isinstance(fmt["after"], list):
        raise Unreadable("bad-format", f"{path.name}: after must be a list")
    fmt.setdefault("needs", [])
    fmt.setdefault("blocks", False)
    if not isinstance(fmt["needs"], list):
        raise Unreadable("bad-format", f"{path.name}: needs must be a list")
    if not isinstance(fmt["blocks"], bool):
        raise Unreadable("bad-format", f"{path.name}: blocks must be true or false")
    if not isinstance(fmt["section"], list) or not fmt["section"]:
        raise Unreadable("bad-format", f"{path.name}: section must be a non-empty list")
    for sec in fmt["section"]:
        if not isinstance(sec, dict) or "key" not in sec or "title" not in sec:
            raise Unreadable("bad-format", f"{path.name}: a section lacks key or title")
        if "fields" in sec and not isinstance(sec["fields"], list):
            raise Unreadable("bad-format", f"{path.name}: section fields must be a list")
        if "item_id" in sec and not isinstance(sec["item_id"], str):
            raise Unreadable("bad-format", f"{path.name}: item_id must be a string")
        if "item_id" in sec:
            try:
                re.compile(sec["item_id"])
            except re.error as err:
                raise Unreadable("bad-format", f"{path.name}: item_id does not compile ({err})") from err
    if not isinstance(fmt["attribute"], list):
        raise Unreadable("bad-format", f"{path.name}: attribute must be a list")
    seen: set[str] = set()
    for attr in fmt["attribute"]:
        if not isinstance(attr, dict):
            raise Unreadable("bad-format", f"{path.name}: an attribute is not a table")
        ident = attr.get("id", "")
        if not ident or ident in seen:
            raise Unreadable("bad-format", f"{path.name}: attribute id missing or repeated ({ident!r})")
        seen.add(ident)
        if attr.get("kind") not in KINDS:
            raise Unreadable("bad-format", f"{path.name}: {ident} has no kind (one of {', '.join(KINDS)})")
        if not attr.get("statement"):
            raise Unreadable("bad-format", f"{path.name}: {ident} has no statement")
        if (attr["kind"] == "judgement") == ("rule" in attr):
            raise Unreadable("bad-format", f"{path.name}: {ident}: a judgement has no rule; every other attribute has one")
        if attr["kind"] != "judgement" and attr["rule"] not in RULES:
            raise Unreadable("unknown-rule", f"{path.name}: {ident} uses a rule type that does not exist ({attr['rule']!r})")
        if "fields" in attr and not isinstance(attr["fields"], list):
            raise Unreadable("bad-format", f"{path.name}: {ident} fields must be a list")
        if "pattern" in attr:
            if not isinstance(attr["pattern"], str):
                raise Unreadable("bad-format", f"{path.name}: {ident} pattern must be a string")
            try:
                re.compile(attr["pattern"])
            except re.error as err:
                raise Unreadable("bad-format", f"{path.name}: {ident} pattern does not compile ({err})") from err
        if attr.get("rule") == "field-count":
            if not isinstance(attr.get("min"), int) or not isinstance(attr.get("max"), int):
                raise Unreadable("bad-format", f"{path.name}: {ident} field-count needs integer min and max")
        if attr.get("rule") == "min-items" and not isinstance(attr.get("min"), int):
            raise Unreadable("bad-format", f"{path.name}: {ident} min-items needs an integer min")
    return fmt


def section_title(fmt: dict, key: str) -> str:
    for sec in fmt["section"]:
        if sec["key"] == key:
            return sec["title"]
    raise Unreadable("bad-format", f"{fmt['paper']}.toml names a section {key!r} it does not define")


def section_def(fmt: dict, key: str) -> dict:
    for sec in fmt["section"]:
        if sec["key"] == key:
            return sec
    raise Unreadable("bad-format", f"{fmt['paper']}.toml names a section {key!r} it does not define")
