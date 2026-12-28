"""The inputs of a step, computed from the format keys. next and record both use this."""
from __future__ import annotations

from pathlib import Path

from prayog import formats
from prayog.paper import read


def fill(pattern: str, **parts: str) -> str:
    out = pattern
    for key, value in parts.items():
        out = out.replace("{" + key + "}", value)
    return out


def load_all() -> list[dict]:
    return [formats.load(name) for name in formats.names()]


def about_format(all_fmts: list[dict]) -> dict | None:
    for fmt in all_fmts:
        if fmt.get("per") == "paper" and fmt.get("blocks"):
            return fmt
    return None


def writer_formats(all_fmts: list[dict]) -> list[dict]:
    rows = [fmt for fmt in all_fmts if fmt.get("skill") not in (None, "", "none") and fmt.get("per") != "paper"]
    return sorted(rows, key=lambda fmt: (len(fmt.get("after") or []), fmt["paper"]))


def paper_path(fmt: dict, item: str | None = None, of: str | None = None, name: str | None = None) -> str:
    return fill(fmt["path"], id=item or "", of=of or "", name=name or "")


def header_of(path: Path) -> dict | None:
    if not path.is_file():
        return None
    return read(path).header


def standing_folder(all_fmts: list[dict]) -> str:
    for fmt in all_fmts:
        if fmt.get("per") == "programme":
            return fmt["path"].split("/")[0] + "/"
    return ""


def review_path(paper: Path, about: dict) -> Path:
    return paper.parent / fill(about["path"], of=paper.stem)


def inputs_for(fmt: dict, root: Path, item: str | None, paper: Path | None, all_fmts: list[dict]) -> list[str]:
    found: list[str] = []
    by_name = {f["paper"]: f for f in all_fmts}
    root = root.resolve()
    if fmt.get("per") == "paper" and paper is not None:
        found.append(str(paper.resolve().relative_to(root)))
        header = header_of(paper) or {}
        for value in header.values():
            if isinstance(value, str) and value.endswith(".md"):
                linked = (paper.parent / value).resolve()
                if linked.is_file():
                    found.append(str(linked.relative_to(root)))
        of = header.get("of")
        about_header = header
        if of:
            about_header = header_of(paper.parent / (of + ".md")) or header
        reviewed = formats.load(about_header.get("paper") or header.get("paper") or "")
        item_id = about_header.get("id") or header.get("id")
        for name in reviewed.get("after") or []:
            other = by_name.get(name)
            if other and item_id:
                linked = root / paper_path(other, item=item_id)
                rel = paper_path(other, item=item_id)
                if linked.is_file() and rel not in found:
                    found.append(rel)
        start = reviewed.get("starts_from")
        if start and item_id:
            rel = fill(start, id=item_id)
            if rel not in found:
                found.append(rel)
        folder = standing_folder(all_fmts)
        if folder:
            found.append(folder)
        return found
    for name in fmt.get("after") or []:
        other = by_name.get(name)
        if other and item:
            found.append(paper_path(other, item=item))
    if fmt.get("starts_from") and item:
        found.append(fill(fmt["starts_from"], id=item))
    if item:
        own = root / paper_path(fmt, item=item)
        if own.is_file():
            found.append(paper_path(fmt, item=item))
            about = about_format(all_fmts)
            if about:
                written = review_path(own, about)
                if written.is_file():
                    found.append(str(written.resolve().relative_to(root)))
    folder = standing_folder(all_fmts)
    if folder:
        found.append(folder)
    return found
