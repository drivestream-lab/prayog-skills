"""Read a paper's format: the one file that states its sections, attributes and place in the flow."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

from prayog.paper import Unreadable

ROOT = Path(__file__).resolve().parent.parent
FORMATS = ROOT / "formats"
KINDS = ("guarantee", "mechanical", "judgement")
REQUIRED = ("paper", "version", "path", "skill", "role", "home", "per", "keeps", "attribute")
OPTIONAL = ("after", "starts_from", "needs", "blocks", "section", "settle_skill", "settle_prefix", "journey")
ALLOWED = set(REQUIRED) | set(OPTIONAL)
HOMES = ("meta", "solution-design", "service", "same")
PERS = ("item", "repo", "contract", "paper", "programme")
KEEPS = ("record", "working", "standing")
RULES = {
    "header-field", "header-vocab", "section-required", "item-id", "item-field",
    "field-pattern", "ref-resolves", "ref-covers", "min-items",
    "field-count",     "field-when", "risk-names", "settled-question", "choice-fields",
    "cited-found", "repair-pair", "confirmed-plain", "agreed-open-fields",
    "writer-owned", "later-shape", "later-carried", "out-scope", "ask-rule",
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
    for key in ("settle_skill", "settle_prefix"):
        if key in fmt and not isinstance(fmt[key], str):
            raise Unreadable("bad-format", f"{path.name}: {key} must be text")
    fmt.setdefault("needs", [])
    fmt.setdefault("blocks", False)
    if not isinstance(fmt["needs"], list):
        raise Unreadable("bad-format", f"{path.name}: needs must be a list")
    if not isinstance(fmt["blocks"], bool):
        raise Unreadable("bad-format", f"{path.name}: blocks must be true or false")
    if "journey" in fmt:
        table = fmt["journey"]
        if not isinstance(table, dict):
            raise Unreadable("bad-format", f"{path.name}: journey must be a table")
        moments = table.get("moments")
        ids = table.get("ids")
        if not isinstance(moments, list) or not moments or not all(isinstance(x, str) and x for x in moments):
            raise Unreadable("bad-format", f"{path.name}: journey moments must be a list of names")
        if not isinstance(ids, list) or not ids or not all(isinstance(x, str) and x for x in ids):
            raise Unreadable("bad-format", f"{path.name}: journey ids must be a list of section names")
        if "alone" in table and not isinstance(table.get("alone"), bool):
            raise Unreadable("bad-format", f"{path.name}: journey alone must be true or false")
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
        if attr["kind"] != "judgement":
            _rule_settings(attr, ident, path)
    return fmt


def _rule_settings(attr: dict, ident: str, path: Path) -> None:
    rule = attr["rule"]
    needed = {
        "header-field": ("fields",),
        "header-vocab": ("field", "values"),
        "section-required": ("sections",),
        "item-id": ("section",),
        "item-field": ("section", "fields"),
        "field-pattern": ("section", "field", "pattern"),
        "ref-resolves": ("section", "field", "target"),
        "ref-covers": ("section", "field", "target"),
        "min-items": ("section", "min"),
        "field-count": ("section", "field", "min", "max"),
        "field-when": ("section", "field", "when"),
        "risk-names": ("section",),
        "settled-question": ("section",),
        "choice-fields": ("section", "fields"),
        "cited-found": (),
        "repair-pair": ("section",),
        "confirmed-plain": ("section",),
        "agreed-open-fields": ("section",),
        "writer-owned": (),
        "later-shape": ("section",),
        "later-carried": (),
        "out-scope": ("section",),
        "ask-rule": ("section", "kinds"),
    }[rule]
    for key in needed:
        if key not in attr:
            raise Unreadable("bad-format", f"{path.name}: {ident} lacks {key!r}")
    if "fields" in attr and (not isinstance(attr["fields"], list) or not all(isinstance(x, str) for x in attr["fields"])):
        raise Unreadable("bad-format", f"{path.name}: {ident} fields must be a list of names")
    if "sections" in attr and (not isinstance(attr["sections"], list) or not all(isinstance(x, str) for x in attr["sections"])):
        raise Unreadable("bad-format", f"{path.name}: {ident} sections must be a list of names")
    if "values" in attr and (not isinstance(attr["values"], list) or not all(isinstance(x, str) for x in attr["values"])):
        raise Unreadable("bad-format", f"{path.name}: {ident} values must be a list of words")
    if "section" in attr and not isinstance(attr["section"], str):
        raise Unreadable("bad-format", f"{path.name}: {ident} section must be a name")
    if "field" in attr and not isinstance(attr["field"], str):
        raise Unreadable("bad-format", f"{path.name}: {ident} field must be a name")
    if rule == "field-count":
        if not isinstance(attr.get("min"), int) or not isinstance(attr.get("max"), int):
            raise Unreadable("bad-format", f"{path.name}: {ident} field-count needs integer min and max")
    if rule == "min-items" and not isinstance(attr.get("min"), int):
        raise Unreadable("bad-format", f"{path.name}: {ident} min-items needs an integer min")
    if rule == "field-when" and "equals" in attr and not isinstance(attr.get("equals"), str):
        raise Unreadable("bad-format", f"{path.name}: {ident} equals must be a word")
    if rule == "field-when" and "when_in" in attr and (
        not isinstance(attr["when_in"], list) or not all(isinstance(x, str) for x in attr["when_in"])
    ):
        raise Unreadable("bad-format", f"{path.name}: {ident} when_in must be a list of words")
    if rule == "field-when" and "and_in" in attr and (
        not isinstance(attr["and_in"], list) or not all(isinstance(x, str) for x in attr["and_in"])
    ):
        raise Unreadable("bad-format", f"{path.name}: {ident} and_in must be a list of words")
    if rule == "header-vocab" and not isinstance(attr.get("field"), str):
        raise Unreadable("bad-format", f"{path.name}: {ident} field must be a name")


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
