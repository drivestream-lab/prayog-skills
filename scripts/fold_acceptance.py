#!/usr/bin/env python3
"""Fold an item's acceptance tests into its area and drop its walk-time papers (the integrate drop).

Usage: fold_acceptance.py ID [--repo DIR] [--area AREA]

Run by the integrate pull request's opener (or its agent), never the signer, on
the integrate branch `{kind}/{id}-integrate` after `check.py integrate ID`
passes (sign-gate § Walk-time papers): tests/acceptance/{id}/ moves into
tests/acceptance/{area}/, and docs/spec/{id}/ (spec, work-manifest, test cases,
task records, closeouts) leaves the tree. A test file named with a case id
(`test_tcs_01_menu.py`) takes the item id too (`test_init_shop_012_tcs_01_menu.py`),
so two items' TCS-01 never sit side by side under one name. Any other file
(a conftest, a helper) keeps its name: one the area already has with the same
content is not moved again, and one whose content differs refuses the whole
fold (`fold-conflict`; nothing moves) — merge the two by hand on the
integrate branch first. Only tracked files move (git ls-files):
untracked and ignored files (__pycache__, .gitignore) never do; ignored ones are
removed with the dropped folders, other untracked ones are left and named. The area is the work-manifest's
`area` (docs/spec/{id}/manifest.yaml, a JSON document), or --area. Nothing is
committed: commit the result as the next commit of the integrate pull request.
Exit 0 when folded, 1 when the area is unknown, a fold-conflict, or the repo is not a git work tree, 2 on a
usage error. Stdlib only.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prayog_manifest as pm  # noqa: E402


def _git_files(repo: Path, rel: str, *flags: str) -> list[str]:
    """Repo-relative files under rel from `git ls-files` (tracked by default; --others --exclude-standard
    for untracked, not ignored). Raises CalledProcessError outside a git work tree."""
    out = subprocess.run(["git", "-C", str(repo), "ls-files", "-z", *flags, "--", rel],
                         capture_output=True, text=True, check=True).stdout
    return sorted(f for f in out.split("\0") if f)


def _drop_dir(repo: Path, rel: str) -> list[str]:
    """Remove rel's tracked files, and the ignored ones with them (__pycache__ and the like, .gitignore);
    leave untracked files that are not ignored (someone's work) and return them."""
    d = repo / rel
    if not d.is_dir():
        return []
    left = _git_files(repo, rel, "--others", "--exclude-standard")
    for f in _git_files(repo, rel):
        (repo / f).unlink(missing_ok=True)
    if not left:
        shutil.rmtree(d)
        return []
    keep = {repo / f for f in left}
    for p in sorted(d.rglob("*"), key=lambda p: len(p.parts), reverse=True):
        if p.is_dir() and not any(k.is_relative_to(p) for k in keep):
            shutil.rmtree(p)
        elif p.is_file() and p not in keep:
            p.unlink()
    return left


CASE_FILE = re.compile(r"(?<![a-z])tcs[-_]?\d+", re.I)  # a test file named with its case id (build-task)


class FoldConflict(Exception):
    """A file the area already has with other content: the fold would overwrite it."""


def folded_name(rel: Path, item_id: str) -> Path:
    """Where a file of tests/acceptance/{id}/ lands under the area: a case-id file takes the item id
    (after a leading `test_`, which test discovery needs), any other file keeps its name."""
    if not CASE_FILE.search(rel.name):
        return rel
    slug = re.sub(r"[^a-z0-9]+", "_", item_id.lower()).strip("_")
    name = f"test_{slug}_{rel.name[5:]}" if rel.name.startswith("test_") else f"{slug}_{rel.name}"
    return rel.with_name(name)


def fold_item(repo: Path, item_id: str, area: str) -> tuple[list[str], list[str]]:
    """Move the tracked files of tests/acceptance/{id}/ into tests/acceptance/{area}/ (folded_name) and drop
    docs/spec/{id}/ and docs/migration/{id}.md. Untracked and ignored files are never moved
    (git ls-files: .gitignore holds). A file the area already has: the same content is not moved again;
    other content raises FoldConflict before anything moves. (moved files as they land under the area,
    untracked files left)."""
    src = f"tests/acceptance/{item_id}"
    dest = repo / "tests" / "acceptance" / area
    plan = [(rel, dest / folded_name(Path(rel).relative_to(src), item_id)) for rel in _git_files(repo, src)]
    clash = [t.relative_to(repo).as_posix() for rel, t in plan
             if t.exists() and t.read_bytes() != (repo / rel).read_bytes()]
    if clash:
        raise FoldConflict(", ".join(clash))
    moved = []
    for rel, target in plan:
        if target.exists():  # the same file the area already has (e.g. a shared conftest)
            (repo / rel).unlink()
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(repo / rel), str(target))
        moved.append(target.relative_to(dest).as_posix())
    left = _drop_dir(repo, src) + _drop_dir(repo, f"docs/spec/{item_id}")
    migration = f"docs/migration/{item_id}.md"
    if _git_files(repo, migration):
        (repo / migration).unlink()
    return moved, left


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
    try:
        moved, left = fold_item(repo, item, area)
    except subprocess.CalledProcessError:
        print(f"FAIL  {item}: {repo} is not a git work tree — run it in the clone, on the integrate branch")
        return 1
    except FoldConflict as e:
        print(f"FAIL  {item}\n      fold-conflict: tests/acceptance/{area}/ already has {e} with other content; "
              f"nothing moved — merge the item's copy into the area's by hand on the integrate branch (one "
              f"commit), remove the item's copy, then re-run fold_acceptance.py {item}")
        return 1
    print(f"PASS  {item}: folded {len(moved)} tracked file(s) into tests/acceptance/{area}/; dropped "
          f"docs/spec/{item}/ and tests/acceptance/{item}/ (untracked and ignored files are not moved)")
    if left:
        more = f" (+{len(left) - 5} more)" if len(left) > 5 else ""
        print(f"WARN  {len(left)} untracked file(s) left behind: {', '.join(left[:5])}{more} — commit them before "
              f"the fold, add them to .gitignore, or remove them (attest.py refuses while they are there)")
    print("")
    print(f"Next: run the tests → commit the drop on the integrate branch (the opener or its agent, never the "
          f"signer) → push → check.py integrate {item} --ref <the head before the drop>")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
