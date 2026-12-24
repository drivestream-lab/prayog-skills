"""Read a paper's format: the one file that states its sections and attributes."""
from __future__ import annotations

import tomllib
from pathlib import Path

from prayog.paper import Unreadable

ROOT = Path(__file__).resolve().parent.parent
FORMATS = ROOT / "formats"
KINDS = ("guarantee", "mechanical", "judgement")


def names() -> list[str]:
    return sorted(p.stem for p in FORMATS.glob("*.toml"))


def load(paper: str) -> dict:
    path = FORMATS / f"{paper}.toml"
    try:
        fmt = tomllib.loads(path.read_text(encoding="utf-8"))
    except OSError as err:
        raise Unreadable("UNKNOWN-PAPER", f"no format for a paper of kind {paper!r}") from err
    except tomllib.TOMLDecodeError as err:
        raise Unreadable("BAD-FORMAT", f"{path.name} is not valid TOML ({err})") from err
    for key in ("paper", "version", "path", "max_words", "section", "attribute"):
        if key not in fmt:
            raise Unreadable("BAD-FORMAT", f"{path.name} has no {key!r}")
    seen: set[str] = set()
    for attr in fmt["attribute"]:
        ident = attr.get("id", "")
        if not ident or ident in seen:
            raise Unreadable("BAD-FORMAT", f"{path.name}: attribute id missing or repeated ({ident!r})")
        seen.add(ident)
        if attr.get("kind") not in KINDS:
            raise Unreadable("BAD-FORMAT", f"{path.name}: {ident} has no kind (one of {', '.join(KINDS)})")
        if not attr.get("statement"):
            raise Unreadable("BAD-FORMAT", f"{path.name}: {ident} has no statement")
        if (attr["kind"] == "judgement") == ("rule" in attr):
            raise Unreadable("BAD-FORMAT", f"{path.name}: {ident}: a judgement has no rule; every other attribute has one")
    return fmt


def section_title(fmt: dict, key: str) -> str:
    for sec in fmt["section"]:
        if sec["key"] == key:
            return sec["title"]
    raise Unreadable("BAD-FORMAT", f"{fmt['paper']}.toml names a section {key!r} it does not define")


def section_def(fmt: dict, key: str) -> dict:
    for sec in fmt["section"]:
        if sec["key"] == key:
            return sec
    raise Unreadable("BAD-FORMAT", f"{fmt['paper']}.toml names a section {key!r} it does not define")
