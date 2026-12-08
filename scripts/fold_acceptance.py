#!/usr/bin/env python3
"""Fold an item's acceptance tests into its area and drop its walk-time papers (the integrate drop).

Usage: fold_acceptance.py ID [--repo DIR] [--area AREA]

Run by the integrate pull request's opener (or its agent), never the signer, on
the integrate branch `{kind}/{id}-integrate` after `check.py integrate ID`
passes (sign-gate § Walk-time papers): tests/acceptance/{id}/ moves into
tests/acceptance/{area}/, and docs/spec/{id}/ (spec, work-manifest, test cases,
task records, closeouts) leaves the tree. The area is the work-manifest's
`area` (docs/spec/{id}/manifest.yaml, a JSON document), or --area. Nothing is
committed: commit the result as the next commit of the integrate pull request.
Exit 0 when folded, 1 when the area is unknown, 2 on a usage error. Stdlib only.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


def fold_item(repo: Path, item_id: str, area: str) -> None:
    """Move tests/acceptance/{id}/ into tests/acceptance/{area}/; drop spec dir."""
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


def area_from_manifest(manifest: Path) -> str | None:
    """The work-manifest's `area` (read as the JSON document spec_lint validates), or None."""
    area = (pm.json_doc(manifest)[0] or {}).get("area") if manifest.is_file() else None
    return str(area).strip() if isinstance(area, str) and area.strip() else None


def main(argv: list[str]) -> int:
    args, opts = [], {}
    it = iter(argv[1:])
    for a in it:
        if a in ("--repo", "--area"):
            opts[a] = next(it, "")
        elif a.startswith("-"):
            print(__doc__)
            return 2
        else:
            args.append(a)
    if len(args) != 1:
        print(__doc__)
        return 2
    item, repo = args[0], Path(opts.get("--repo", ".")).resolve()
    manifest = repo / "docs" / "spec" / item / "manifest.yaml"
    area = opts.get("--area") or area_from_manifest(manifest)
    if not area:
        print(f"FAIL  {item}: no area — {manifest.relative_to(repo)} names none (or is gone); pass --area <area>")
        return 1
    tests = repo / "tests" / "acceptance" / item
    moved = sorted(p.relative_to(tests).as_posix() for p in tests.rglob("*") if p.is_file()) if tests.is_dir() else []
    fold_item(repo, item, area)
    print(f"PASS  {item}: folded {len(moved)} file(s) into tests/acceptance/{area}/; dropped docs/spec/{item}/ "
          f"and tests/acceptance/{item}/")
    print("")
    print(f"Next: run the tests → commit the drop on the integrate branch (the opener or its agent, never the "
          f"signer) → push → check.py integrate {item} --ref <the head before the drop>")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
