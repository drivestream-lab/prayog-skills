"""The shipped PR check: papers by format path, approved only, fail closed."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

sys.path.insert(0, str(ROOT / "workflows"))
from pr_check import run  # noqa: E402


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)


class WorkflowName(unittest.TestCase):
    def test_the_job_is_named_prayog_check(self):
        text = (ROOT / "workflows" / "prayog-check.yml").read_text(encoding="utf-8")
        self.assertIn("prayog-check:", text)
        self.assertNotIn("\n  check:\n", text)


class PullRequestCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "lib-meta"
        self.repo.mkdir()
        git(self.repo, "init")
        git(self.repo, "config", "user.email", "t@example.com")
        git(self.repo, "config", "user.name", "Tester")
        self.assertEqual(main(["mount", str(self.repo), "--role", "meta"]), 0)
        (self.repo / "README.md").write_text("hello\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-m", "mount")
        git(self.repo, "branch", "-M", "main")
        self.prayog = str(self.repo / ".prayog" / "bin" / "prayog")

    def tearDown(self):
        self.tmp.cleanup()

    def branch(self, name: str) -> None:
        git(self.repo, "checkout", "-b", name)

    def commit(self, message: str) -> None:
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-m", message)

    def test_the_mount_pr_passes(self):
        self.branch("mount")
        (self.repo / "README.md").write_text("hello again\n", encoding="utf-8")
        self.commit("readme")
        self.assertEqual(run(self.repo, "main", self.prayog), 0)

    def test_intake_and_readme_are_not_papers(self):
        self.branch("intake")
        item = self.repo / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        (item / "intake.md").write_text("Need rooms.\n", encoding="utf-8")
        (self.repo / "README.md").write_text("changed\n", encoding="utf-8")
        self.commit("intake")
        self.assertEqual(run(self.repo, "main", self.prayog), 0)

    def test_an_in_review_prd_fails(self):
        self.branch("prd")
        item = self.repo / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        brief = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text()
        (item / "brief.md").write_text(brief, encoding="utf-8")
        prd = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text()
        (item / "prd.md").write_text(prd, encoding="utf-8")
        self.commit("prd")
        self.assertEqual(run(self.repo, "main", self.prayog), 1)

    def test_an_unrelated_review_named_file_is_not_a_paper(self):
        self.branch("docs")
        docs = self.repo / "docs"
        docs.mkdir()
        (docs / "security-review.md").write_text("Notes.\n", encoding="utf-8")
        self.commit("docs")
        self.assertEqual(run(self.repo, "main", self.prayog), 0)

    def test_an_unrelated_review_named_file_at_the_root_is_not_a_paper(self):
        self.branch("root-review")
        (self.repo / "security-review.md").write_text("Notes.\n", encoding="utf-8")
        self.commit("root review")
        self.assertEqual(run(self.repo, "main", self.prayog), 0)

    def test_a_draft_prd_fails(self):
        self.branch("draft")
        item = self.repo / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        brief = (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text()
        (item / "brief.md").write_text(brief, encoding="utf-8")
        prd = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text()
        (item / "prd.md").write_text(prd.replace('status = "in-review"', 'status = "draft"'), encoding="utf-8")
        self.commit("draft")
        self.assertEqual(run(self.repo, "main", self.prayog), 1)

    def test_a_missing_base_fails(self):
        self.branch("lost")
        (self.repo / "README.md").write_text("x\n", encoding="utf-8")
        self.commit("x")
        self.assertEqual(run(self.repo, "origin/does-not-exist", self.prayog), 1)


if __name__ == "__main__":
    unittest.main()
