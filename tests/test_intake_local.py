"""A local programme (no forge remote): /triage-item records the intake as docs/intake/{id}.md, and the walk reads
the item's kind from its stamp as it would from the stamp comment on an issue."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog.commands import check
from prayog.commands import frontier
from prayog.rules.papers import intake as intake_lint
sys.path.insert(0, str(ROOT / "tests"))
from intake_grounding import _manifest, ground_on_intake  # noqa: E402

ID = "INIT-TST-001"
INTAKE = f"""---
contract-version: 3
skill: triage-item
skill-version: 3.0.0-rc.9
kind: initiative
repo: tst-meta
role: product-manager
lane: ops
act: triage
actor: tester
actor-type: human
---
# Intake — {ID} (local: no forge remote)

## issue

**Title:** Allocate a driver to every ride request
**Labels:** `kind/initiative`

Riders wait too long for a driver at peak.

<!-- prayog-board: {ID} -->

## triage

Kind initiative, no attributes; id {ID} from the initiative format.
"""


from support import git  # noqa: E402
class LocalIntakeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "tst-meta"
        (self.repo / "docs" / "intake").mkdir(parents=True)
        (self.repo / ".github" / "prayog").mkdir(parents=True)
        (self.repo / ".github" / "prayog" / "policy.json").write_text(json.dumps({"programme_code": "TST"}))
        git(self.repo, "init", "-q", "-b", "develop")
        self.path = self.repo / "docs" / "intake" / f"{ID}.md"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def lint(self, text: str) -> list[str]:
        self.path.write_text(text)
        return intake_lint.lint(self.path)

    def test_a_clean_local_intake_passes(self) -> None:
        self.assertEqual(self.lint(INTAKE), [])

    def test_an_intake_without_the_board_marker_fails(self) -> None:
        errs = self.lint(INTAKE.replace(f"<!-- prayog-board: {ID} -->", ""))
        self.assertTrue(any(e.startswith("unmarked-intake") for e in errs), errs)

    def test_an_intake_without_its_kind_label_fails(self) -> None:
        errs = self.lint(INTAKE.replace("`kind/initiative`", "`attr/security`"))
        self.assertTrue(any(e.startswith("unlabelled-intake") for e in errs), errs)

    def test_an_intake_stamped_by_another_skill_fails(self) -> None:
        errs = self.lint(INTAKE.replace("skill: triage-item", "skill: write-outline"))
        self.assertTrue(any(e.startswith("bad-stamp-lane") for e in errs), errs)

    def test_a_repo_with_a_remote_writes_no_local_intake(self) -> None:
        git(self.repo, "remote", "add", "origin", "https://example.invalid/tst-meta.git")
        errs = self.lint(INTAKE)
        self.assertTrue(any(e.startswith("has-remote") for e in errs), errs)

    def test_the_walk_reads_the_kind_from_the_local_intake_and_names_the_outline(self) -> None:
        self.path.write_text(INTAKE)
        fr = frontier.Frontier(self.repo, ID).run()
        self.assertEqual(fr.get("kind"), "initiative", fr)
        text = frontier.render(fr)
        # /triage-item produces the local intake (steps.triage-item.produces): uncommitted, it is committed first
        self.assertIn("- Commit first: /triage-item changed docs/intake/", text)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "triage")
        text = frontier.render(frontier.Frontier(self.repo, ID).run())
        self.assertIn(f"- Run /write-outline {ID}", text)
        self.assertIn("- Done in the ops lane: /triage-item.", text)  # the lane before, closed in one line



class LocalGroundingTest(unittest.TestCase):
    """A bug on a local programme grounds its spec on the local intake, not on an issue."""
    def setUp(self) -> None:
        import shutil
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        shutil.copytree(ROOT / "tests" / "fixtures" / "spec-lane" / "base", root, dirs_exist_ok=True)
        self.iid = "BUG-FX-31"
        self.repo = ground_on_intake(root, self.iid, "bug")
        self.local = f"docs/intake/{self.iid}.md"
        g = self.repo / "docs" / "grounding" / self.iid
        _manifest(g / "report.md", lambda m: m.update(intake_source={"local": self.local}))
        _manifest(g / "intake.md", lambda m: m.update(intake={"local": self.local}))

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_grounding_on_the_local_intake_passes(self) -> None:
        (self.repo / self.local).parent.mkdir(parents=True, exist_ok=True)
        (self.repo / self.local).write_text("# local intake\n")
        r = check.check("ground-prd", self.iid, self.repo)
        self.assertNotIn("ungrounded-intake", " ".join(f["message"] for f in r["findings"]), r["findings"])

    def test_grounding_on_a_local_intake_that_is_not_there_fails(self) -> None:
        r = check.check("ground-prd", self.iid, self.repo)
        self.assertIn("ungrounded-intake: intake_source local", " ".join(f["message"] for f in r["findings"]), r["findings"])


if __name__ == "__main__":
    unittest.main()
