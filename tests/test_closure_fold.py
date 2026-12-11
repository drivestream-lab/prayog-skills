"""Closure: the integrate gate folds an item's acceptance tests into its area and drops its spec; closure drops the
PRD; the prd gate drops only the PRD a new one supersedes. Other items are never touched."""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from fold_acceptance import area_from_manifest, drop_prd, drop_superseded, fold_item  # noqa: E402

FIXTURE = ROOT / "tests" / "fixtures" / "close-fold"
ITEM, OTHER = "INIT-FOLD-001", "INIT-OTHER"
sys.path.insert(0, str(Path(__file__).resolve().parent))
import fold_acceptance  # noqa: E402
from support import git  # noqa: E402
SHOP = "INIT-SHOP-012"


class ClosureFold(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        work = Path(self.tmp.name)
        shutil.copytree(FIXTURE / "repo", work / "repo")
        shutil.copytree(FIXTURE / "meta", work / "meta")
        self.repo, self.meta = work / "repo", work / "meta"
        (self.repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
        for cmd in (["init", "-q"], ["add", "-A"], ["-c", "user.email=p@p", "-c", "user.name=p", "commit", "-qm", "f"]):
            subprocess.run(["git", "-C", str(self.repo), *cmd], check=True, capture_output=True)

    def tearDown(self):
        self.tmp.cleanup()

    def test_the_fold_moves_the_item_and_leaves_other_items(self):
        cache = self.repo / "tests" / "acceptance" / ITEM / "__pycache__" / "test_retry.pyc"
        cache.parent.mkdir()
        cache.write_bytes(b"ignored")  # ignored build output: never folded, removed with the drop
        area = area_from_manifest(self.repo / "docs" / "spec" / ITEM / "manifest.yaml")
        self.assertEqual(area, "payments")
        fold_item(self.repo, ITEM, area)
        drop_prd(self.meta, ITEM)
        self.assertFalse((self.repo / "docs" / "spec" / ITEM).exists())
        self.assertFalse((self.repo / "tests" / "acceptance" / ITEM).exists())
        self.assertFalse((self.repo / "tests" / "acceptance" / "payments" / "__pycache__").exists())
        self.assertTrue((self.repo / "tests" / "acceptance" / "payments" / "test_retry.py").is_file())
        self.assertTrue((self.repo / "docs" / "spec" / OTHER / "spec.md").is_file())
        self.assertTrue((self.repo / "tests" / "acceptance" / OTHER / "test_other.py").is_file())
        self.assertFalse((self.meta / "docs" / "prd" / f"{ITEM}.md").exists())
        fold_item(self.repo, "NO-SUCH", "core")  # an unknown item folds and drops nothing
        drop_prd(self.meta, "NO-SUCH")

    def test_the_prd_gate_drops_only_the_superseded_prd(self):
        prd = self.meta / "docs" / "prd"
        prd.mkdir(parents=True, exist_ok=True)
        (prd / "INIT-OLD.md").write_text("---\nskill: write-prd\n---\n# old\n", encoding="utf-8")
        (prd / "INIT-KEEP.md").write_text("---\nskill: write-prd\n---\n# keep\n", encoding="utf-8")
        (prd / "INIT-NEW.md").write_text("---\nskill: write-prd\nsupersedes: INIT-OLD\n---\n# new\n", encoding="utf-8")
        self.assertEqual(drop_superseded(self.meta, "INIT-NEW"), "INIT-OLD")
        self.assertFalse((prd / "INIT-OLD.md").exists())
        self.assertTrue((prd / "INIT-NEW.md").is_file() and (prd / "INIT-KEEP.md").is_file())
        self.assertIsNone(drop_superseded(self.meta, "INIT-KEEP"))


class FoldTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "shop-api"
        area = self.repo / "tests" / "acceptance" / "search"
        acc = self.repo / "tests" / "acceptance" / SHOP
        area.mkdir(parents=True)
        acc.mkdir(parents=True)
        (area / "test_bug_api_31_tcs_01_menu.py").write_text("def test_tcs_01(): pass\n", encoding="utf-8")
        (area / "conftest.py").write_text("SHARED = 1\n", encoding="utf-8")
        (acc / "test_tcs_01_suggest.py").write_text("def test_tcs_01(): pass\n", encoding="utf-8")
        (acc / "conftest.py").write_text("SHARED = 1\n", encoding="utf-8")
        (acc / "helpers.py").write_text("X = 1\n", encoding="utf-8")
        git(self.repo, "init", "-q"); git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "tests")

    def test_a_case_file_takes_the_item_id(self) -> None:
        moved, left = fold_acceptance.fold_item(self.repo, SHOP, "search")
        self.assertEqual((sorted(moved), left), (["helpers.py", "test_init_shop_012_tcs_01_suggest.py"], []))
        names = sorted(p.name for p in (self.repo / "tests" / "acceptance" / "search").iterdir())
        self.assertEqual(names, ["conftest.py", "helpers.py", "test_bug_api_31_tcs_01_menu.py",
                                 "test_init_shop_012_tcs_01_suggest.py"])

    def test_a_different_shared_file_refuses_the_fold(self) -> None:
        (self.repo / "tests" / "acceptance" / SHOP / "conftest.py").write_text("SHARED = 2\n", encoding="utf-8")
        git(self.repo, "commit", "-qam", "other conftest")
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "fold_acceptance.py"), SHOP, "--repo",
                              str(self.repo), "--area", "search"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("fold-conflict: tests/acceptance/search/ already has tests/acceptance/search/conftest.py", out.stdout)
        self.assertTrue((self.repo / "tests" / "acceptance" / SHOP / "test_tcs_01_suggest.py").is_file())  # nothing moved


if __name__ == "__main__":
    unittest.main()
