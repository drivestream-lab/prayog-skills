"""Read a paper's format: the one file that states its sections, attributes and place in the flow."""
from __future__ import annotations

import tomllib
from pathlib import Path

from prayog.paper import Unreadable

ROOT = Path(__file__).resolve().parent.parent
FORMATS = ROOT / "formats"
KINDS = ("guarantee", "mechanical", "judgement")
REQUIRED = ("paper", "version", "path", "max_words", "skill", "role", "home", "per", "keeps", "attribute")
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


def load(paper: str) -> dict:
    path = FORMATS / f"{paper}.toml"
    try:
        fmt = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as err:
        raise Unreadable("unknown-paper", f"no format for a paper of kind {paper!r}") from err
    except tomllib.TOMLDecodeError as err:
        raise Unreadable("bad-format", f"{path.name} is not valid TOML ({err})") from err
    for key in REQUIRED:
        if key not in fmt:
            raise Unreadable("bad-format", f"{path.name} has no {key!r}")
    if "section" not in fmt:
        raise Unreadable("bad-format", f"{path.name} has no 'section'")
    if fmt["home"] not in HOMES:
        raise Unreadable("bad-format", f"{path.name}: home is not one of {', '.join(HOMES)}")
    if fmt["per"] not in PERS:
        raise Unreadable("bad-format", f"{path.name}: per is not one of {', '.join(PERS)}")
    if fmt["keeps"] not in KEEPS:
        raise Unreadable("bad-format", f"{path.name}: keeps is not one of {', '.join(KEEPS)}")
    if "starts_from" in fmt and not isinstance(fmt["starts_from"], str):
        raise Unreadable("bad-format", f"{path.name}: starts_from must be a path")
    fmt.setdefault("needs", [])
    fmt.setdefault("blocks", False)
    if not isinstance(fmt["needs"], list):
        raise Unreadable("bad-format", f"{path.name}: needs must be a list")
    if not isinstance(fmt["blocks"], bool):
        raise Unreadable("bad-format", f"{path.name}: blocks must be true or false")
    seen: set[str] = set()
    for attr in fmt["attribute"]:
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
