"""An item id is matched exactly, never as the start of a longer id: INIT-TST-010 and its revision INIT-TST-010-001
live side by side (#248), and neither reads the other's branches, papers or pull requests."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm  # noqa: E402
from prayog.commands import check  # noqa: E402
from prayog.facts import pr as pr_facts  # noqa: E402
from support import git  # noqa: E402

OLD, NEW = "INIT-TST-010", "INIT-TST-010-001"


class ArtifactIdFormats(unittest.TestCase):
    def test_a_test_case_id_has_three_digits(self) -> None:
        """TCS ids are 'TCS-{nnn}' (a spec's test cases pass 99); other spec ids keep two or more digits."""
        self.assertEqual(pm.bad_ids("TCS", ["TCS-001", "TCS-120", "TCS-1000"]), [])
        bad = pm.bad_ids("TCS", ["TCS-01", "TCS-1"])
        self.assertEqual(len(bad), 2)
        self.assertIn("TCS-{nnn}", bad[0])
        self.assertEqual(pm.bad_ids("BEH", ["BEH-01", "BEH-100"]), [])
        self.assertTrue(pm.bad_ids("BEH", ["BEH-1"]))
        self.assertTrue(pm.CONTEXT_ID.search("as TCS-120 shows"))


class NamesItem(unittest.TestCase):
    def test_an_id_is_a_whole_token(self) -> None:
        for text in (f"docs/prd/{OLD}.md", f"docs/solution/{OLD}-review.md", f"contracts/{OLD}-CTR-01/v2/contract.md",
                     f"solution: {OLD}", f"initiative/{OLD}-solution", f"?? docs/prd/{OLD}/1.md"):
            self.assertTrue(pm.names_item(text, OLD), text)
        for text in (f"docs/prd/{NEW}.md", f"initiative/{NEW}", f"solution: {NEW}", "INIT-TST-0101", "XINIT-TST-010"):
            self.assertFalse(pm.names_item(text, OLD), text)
        self.assertTrue(pm.names_item(f"docs/prd/{NEW}.md", NEW))


class Branches(unittest.TestCase):
    def test_the_revisions_branch_is_not_the_old_items(self) -> None:
        self.assertEqual(pm.kind_from_branch(f"initiative/{OLD}", OLD), "initiative")
        self.assertIsNone(pm.kind_from_branch(f"initiative/{NEW}", OLD))   # not the old item's lane or task 001
        self.assertIsNone(pm.kind_from_branch(f"initiative/{NEW}-solution", OLD))

    def test_a_task_is_never_read_from_the_revisions_branch(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            git(repo, "init", "-q", "-b", f"initiative/{NEW}")
            self.assertIsNone(check._from_branch(repo, OLD, "task"))
            git(repo, "checkout", "-q", "-b", f"initiative/{OLD}-TSK-W1-01")
            self.assertEqual(check._from_branch(repo, OLD, "task"), "TSK-W1-01")


class PullRequests(unittest.TestCase):
    def test_merged_lists_only_the_items_own_pull_requests(self) -> None:
        nodes = [{"title": f"solution: {NEW}", "headRefName": f"initiative/{NEW}-solution", "mergedAt": "2",
                  "state": "MERGED"},
                 {"title": f"prd: {OLD}", "headRefName": f"initiative/{OLD}", "mergedAt": "1", "state": "MERGED"},
                 {"title": f"prd: {OLD} again", "headRefName": f"initiative/{OLD}", "mergedAt": None, "state": "OPEN"}]
        with mock.patch.object(pr_facts, "_graphql", return_value={"pullRequests": {"nodes": nodes}}):
            self.assertEqual([p["title"] for p in pr_facts.merged(Path("."), OLD)], [f"prd: {OLD}"])


class UncommittedPapers(unittest.TestCase):
    def test_the_frontier_keeps_only_the_items_own_papers(self) -> None:
        from prayog.commands import frontier
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            git(repo, "init", "-q", "-b", "develop")
            for iid in (OLD, NEW):
                (repo / "docs" / "prd").mkdir(parents=True, exist_ok=True)
                (repo / "docs" / "prd" / f"{iid}.md").write_text("x")
            f = frontier.Frontier.__new__(frontier.Frontier)
            f.iid = OLD
            paths, _ = f.uncommitted_papers(repo)
            self.assertEqual(paths, [f"docs/prd/{OLD}.md"])


if __name__ == "__main__":
    unittest.main()
