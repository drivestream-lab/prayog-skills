#!/usr/bin/env python3
"""rc.3 slices 2–3: fold {id} tests/spec; drop PRD at meta closure; other ids untouched."""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from fold_acceptance import area_from_manifest, drop_prd, drop_superseded, fold_item  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "close-fold"


def fail(msg: str, errors: list[str]) -> None:
    errors.append(msg)


def main() -> int:
    errors: list[str] = []
    if not (FIXTURE / "repo").is_dir() or not (FIXTURE / "meta").is_dir():
        print("FAIL  missing close-fold fixtures")
        return 1
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        shutil.copytree(FIXTURE / "repo", work / "repo")
        shutil.copytree(FIXTURE / "meta", work / "meta")
        repo = work / "repo"
        meta = work / "meta"
        (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.email=p@p", "-c", "user.name=p", "commit", "-qm", "f"]):
            subprocess.run(["git", "-C", str(repo), *cmd], check=True, capture_output=True)
        cache = repo / "tests" / "acceptance" / "INIT-FOLD-001" / "__pycache__" / "test_retry.pyc"
        cache.parent.mkdir()
        cache.write_bytes(b"ignored")  # ignored build output: never folded, removed with the drop
        item = "INIT-FOLD-001"
        other = "INIT-OTHER"
        manifest = repo / "docs" / "spec" / item / "manifest.yaml"
        area = area_from_manifest(manifest)
        if area != "payments":
            fail(f"area_from_manifest got {area!r}, want payments", errors)
        fold_item(repo, item, area)
        drop_prd(meta, item)

        if (repo / "docs" / "spec" / item).exists():
            fail("folded item spec dir still on the integration branch", errors)
        if (repo / "tests" / "acceptance" / item).exists():
            fail("folded item acceptance dir still on the integration branch", errors)
        if (repo / "tests" / "acceptance" / "payments" / "__pycache__").exists():
            fail("the fold moved an untracked __pycache__ file", errors)
        folded = repo / "tests" / "acceptance" / "payments" / "test_retry.py"
        if not folded.is_file():
            fail(f"missing folded domain test {folded}", errors)
        if not (repo / "docs" / "spec" / other / "spec.md").is_file():
            fail("in-flight other spec was deleted", errors)
        if not (repo / "tests" / "acceptance" / other / "test_other.py").is_file():
            fail("in-flight other tests were deleted", errors)
        if (meta / "docs" / "prd" / f"{item}.md").exists():
            fail("PRD still on meta after closure", errors)

        fold_item(repo, "NO-SUCH", "core")
        drop_prd(meta, "NO-SUCH")

        # supersede: new PRD's prd gate drops the PRD it replaces, nothing else
        prd_dir = meta / "docs" / "prd"
        prd_dir.mkdir(parents=True, exist_ok=True)
        (prd_dir / "INIT-OLD.md").write_text("---\nskill: write-prd\n---\n# old\n", encoding="utf-8")
        (prd_dir / "INIT-KEEP.md").write_text("---\nskill: write-prd\n---\n# keep\n", encoding="utf-8")
        (prd_dir / "INIT-NEW.md").write_text(
            "---\nskill: write-prd\nsupersedes: INIT-OLD\n---\n# new\n", encoding="utf-8"
        )
        dropped = drop_superseded(meta, "INIT-NEW")
        if dropped != "INIT-OLD" or (prd_dir / "INIT-OLD.md").exists():
            fail("prd gate did not drop the superseded PRD", errors)
        if not (prd_dir / "INIT-NEW.md").is_file() or not (prd_dir / "INIT-KEEP.md").is_file():
            fail("supersede drop removed the wrong PRD", errors)
        if drop_superseded(meta, "INIT-KEEP") is not None:
            fail("a PRD without supersedes dropped something", errors)

    if errors:
        print("FAIL  close/fold")
        for item in errors:
            print(f"  {item}")
        return 1
    print("PASS  last-wave fold moves tests to tests/acceptance/{area}/")
    print("PASS  {id} spec and acceptance dirs leave the integration branch")
    print("PASS  other in-flight ids are untouched")
    print("PASS  meta closure drops the PRD")
    print("PASS  prd gate drops only the superseded PRD")
    return 0


if __name__ == "__main__":
    sys.exit(main())
