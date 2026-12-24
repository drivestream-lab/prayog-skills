"""prayog receipt: a gate's receipt is its merged pull request for the item, found by the head branch its route
names, with the gate's papers gone from the tree."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog.commands import receipt  # noqa: E402

ID = "INIT-SHOP-012"
FX = ROOT / "tests" / "fixtures" / "close-side" / "feature" / "shop-api"


def merged(head: str, number: int = 7, at: str = "2026-12-01T10:00:00Z") -> dict:
    return {"number": number, "headRefName": head, "baseRefName": "develop", "headRefOid": "a" * 40, "mergedAt": at}


class ReceiptTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "shop-api"
        shutil.copytree(FX, self.repo)

    def run_receipt(self, gate: str, prs: list[dict]) -> subprocess.CompletedProcess:
        f = self.tmp / "merged.json"
        f.write_text(json.dumps(prs), encoding="utf-8")
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "receipt", gate, ID, "--repo",
                               str(self.repo), "--merged-json", str(f)], capture_output=True, text=True)

    def test_the_merged_spec_pull_request_is_the_receipt(self) -> None:
        out = self.run_receipt("spec", [merged(f"initiative/{ID}", 5), merged(f"initiative/{ID}-closure", 9)])
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn(f"upstream: shop-api#5@{'a' * 40}", out.stdout)

    def test_the_latest_merge_wins(self) -> None:
        got = receipt.merged_pr("spec", ID, [merged(f"initiative/{ID}", 5, "2026-12-01T10:00:00Z"),
                                             merged(f"initiative/{ID}", 8, "2026-12-03T10:00:00Z")])
        self.assertEqual(got["number"], 8)

    def test_no_merged_pull_request_is_missing_receipt(self) -> None:
        out = self.run_receipt("spec", [merged(f"initiative/{ID}-closure")])  # another gate's route
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("REFUSE  missing-receipt", out.stdout)

    def test_papers_the_gate_drops_still_on_the_tree_are_refused(self) -> None:
        (self.repo / "docs" / "spec" / ID / "review.md").write_text("# leftover\n", encoding="utf-8")
        out = self.run_receipt("spec", [merged(f"initiative/{ID}")])
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn(f"REFUSE  undropped-papers: docs/spec/{ID}/review.md", out.stdout)
        self.assertNotIn("upstream:", out.stdout)

    def test_an_optional_gate_the_repo_does_not_have_is_not_applicable(self) -> None:
        out = self.run_receipt("wave", [])
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertTrue(out.stdout.startswith("N/A"), out.stdout)

    def test_an_open_pull_request_is_no_receipt(self) -> None:
        out = self.run_receipt("spec", [merged(f"initiative/{ID}") | {"state": "OPEN", "mergedAt": None}])
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("REFUSE  missing-receipt", out.stdout)

    def test_an_instance_matches_only_its_own_branch(self) -> None:
        prs = [merged(f"initiative/{ID}-TSK-W1-02", 4)]
        self.assertIsNone(receipt.merged_pr("task", ID, prs, {"task": "TSK-W1-01"}))
        self.assertEqual(receipt.merged_pr("task", ID, prs, {"task": "TSK-W1-02"})["number"], 4)

    def test_a_list_gh_cannot_read_is_unchecked_never_missing(self) -> None:
        from unittest import mock
        from prayog.facts import pr as pr_facts
        import contextlib
        import io
        buf = io.StringIO()
        with mock.patch.object(receipt.forge, "unread", return_value=""), \
                mock.patch.object(pr_facts, "merged", return_value=None), \
                mock.patch.object(receipt.pm, "retry", side_effect=lambda f, ok: f()), \
                contextlib.redirect_stdout(buf):
            code = receipt.main(["receipt", "spec", ID, "--repo", str(self.repo)])
        self.assertEqual(code, receipt.pm.UNCHECKED_EXIT, buf.getvalue())
        self.assertIn("UNCHECKED  spec receipt", buf.getvalue())
        self.assertNotIn("missing-receipt", buf.getvalue())


if __name__ == "__main__":
    unittest.main()
