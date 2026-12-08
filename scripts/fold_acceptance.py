#!/usr/bin/env python3
"""Fold walk-time {id} tests/spec off the integration branch at last sign (rc.3 #53)."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


def fold_item(repo: Path, item_id: str, area: str = "core") -> None:
    """Move tests/acceptance/{id}/ into tests/acceptance/{area}/; drop spec dir."""
    area = (area or "core").strip() or "core"
    src_tests = repo / "tests" / "acceptance" / item_id
    dest = repo / "tests" / "acceptance" / area
    if src_tests.is_dir():
        dest.mkdir(parents=True, exist_ok=True)
        for path in src_tests.rglob("*"):
            if not path.is_file():
                continue
            target = dest / path.relative_to(src_tests)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(target))
        shutil.rmtree(src_tests)
    spec_dir = repo / "docs" / "spec" / item_id
    if spec_dir.is_dir():
        shutil.rmtree(spec_dir)
    migration = repo / "docs" / "migration" / f"{item_id}.md"
    if migration.is_file():
        migration.unlink()


def drop_prd(meta: Path, item_id: str) -> None:
    """Initiative closure on meta: PRD leaves the integration branch."""
    prd = meta / "docs" / "prd" / f"{item_id}.md"
    if prd.is_file():
        prd.unlink()
    leftover = (
        meta / "docs" / "outline" / f"{item_id}.md",
        meta / "docs" / "readiness" / item_id,
        meta / "docs" / "records" / item_id,
    )
    for path in leftover:
        if path.is_file():
            path.unlink()
        elif path.is_dir():
            shutil.rmtree(path)


def superseded_by(meta: Path, item_id: str) -> str | None:
    """The id docs/prd/{item_id}.md supersedes: the manifest value when the key is present, else the
    frontmatter value; null, ~, empty and none are absent."""
    prd = meta / "docs" / "prd" / f"{item_id}.md"
    if not prd.is_file():
        return None
    doc = pm.artifact_doc(prd)
    return pm.scalar(doc["supersedes"] if "supersedes" in doc
                     else pm.frontmatter(prd.read_text(encoding="utf-8")).get("supersedes"))


def drop_superseded(meta: Path, item_id: str) -> str | None:
    """prd gate of item_id: the PRD it supersedes leaves docs/prd/."""
    old = superseded_by(meta, item_id)
    if not old or old == item_id:
        return None
    path = meta / "docs" / "prd" / f"{old}.md"
    if path.is_file():
        path.unlink()
    return old


def area_from_manifest(manifest: Path) -> str:
    text = manifest.read_text(encoding="utf-8") if manifest.is_file() else ""
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("area:"):
            return stripped.split(":", 1)[1].strip() or "core"
    return "core"
