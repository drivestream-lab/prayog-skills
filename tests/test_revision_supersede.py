"""A revision restarts its item (#248): its PRD supersedes the item before it, and every paper of the items it
supersedes drops at its PRD gate (meta repo), its solution gate (solution-design repo) and its spec gate (each
service repo); the superseded item's solution holds no contract version against it."""
from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm  # noqa: E402
from prayog.rules.papers import prd as prd_lint  # noqa: E402
import test_solution_lane as sl  # noqa: E402

OLD, NEW = "INIT-FX-010", "INIT-FX-010-001"
GOOD = ROOT / "tests" / "fixtures" / "gate" / "good-supersede"


def touch(repo: Path, rel: str, text: str = "x") -> None:
    (repo / rel).parent.mkdir(parents=True, exist_ok=True)
    (repo / rel).write_text(text)


class Drops(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_the_prd_gate_drops_the_old_items_meta_papers(self) -> None:
        meta = self.root / "fx-meta"
        for rel in (f"docs/prd/{OLD}.md", f"docs/impact/{OLD}.md", f"docs/solution/{OLD}.md",
                    f"docs/prd/{NEW}.md", "docs/prd/INIT-FX-011.md"):
            touch(meta, rel)
        drops, refuse = pm.gate_drops("prd", NEW, "initiative", meta)
        self.assertEqual(refuse, [])
        for rel in (f"docs/prd/{OLD}.md", f"docs/impact/{OLD}.md", f"docs/solution/{OLD}.md"):
            self.assertIn(rel, drops)
        self.assertNotIn(f"docs/prd/{NEW}.md", drops)
        self.assertNotIn("docs/prd/INIT-FX-011.md", drops)
        self.assertNotIn(f"docs/impact/{OLD}.md", pm.gate_drops("prd", OLD, "initiative", meta)[0])

    def test_the_spec_gate_drops_the_old_items_service_papers_and_contracts(self) -> None:
        api = self.root / "fx-api"
        touch(api, f"docs/grounding/{OLD}/report.md")
        touch(api, f"contracts/{OLD}-CTR-01/v2/contract.md", "---\nitem: x\n---\n## manifest\n\n```json\n"
              + json.dumps({"item": OLD, "contract": "CTR-01", "version": 2}) + "\n```\n")
        drops, _ = pm.gate_drops("spec", NEW, "initiative", api)
        self.assertIn(f"docs/grounding/{OLD}/report.md", drops)
        self.assertIn(f"contracts/{OLD}-CTR-01/v2/contract.md", drops)
        self.assertEqual([d for d in pm.gate_drops("contract", NEW, "initiative", api, {"contract": "CTR-01"})[0]
                          if OLD in d and NEW not in d], [])   # only the first gate of the repo's role drops them


class PrdNamesItsPredecessor(unittest.TestCase):
    def test_a_revisions_prd_supersedes_the_item_before_it(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(GOOD, repo)
            text = (repo / "docs" / "prd" / f"{OLD}.md").read_text(encoding="utf-8").replace(OLD, NEW)
            new = repo / "docs" / "prd" / f"{NEW}.md"
            new.write_text(text, encoding="utf-8")   # still supersedes INIT-FX-000
            self.assertTrue(any(e.startswith("unsuperseded-revision") for e in prd_lint.lint(new)))
            new.write_text(text.replace("INIT-FX-000", OLD), encoding="utf-8")
            self.assertFalse(any(e.startswith("unsuperseded-revision") for e in prd_lint.lint(new)))
            self.assertFalse(any(e.startswith("unsuperseded-revision")
                                 for e in prd_lint.lint(repo / "docs" / "prd" / f"{OLD}.md")))


class AnotherPrdTouchingThePredecessor(unittest.TestCase):
    """Another live PRD that touches the item a revision supersedes touches the same initiative: the gate lets the
    touch carry over (a cross-initiative supersede still refuses: tests/test_cli_cases.py bad-cites-superseded)."""

    def test_a_revision_is_not_refused_for_a_touch_on_its_predecessor(self) -> None:
        from prayog.rules.gates import prd as prd_gate
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(ROOT / "tests" / "fixtures" / "gate" / "bad-cites-superseded", repo)
            prd = repo / "docs" / "prd"
            cross = prd_gate.gate("INIT-FX-010", "initiative", repo, "prd")
            self.assertTrue(any(r.startswith("cites-superseded-prd") for r in cross), cross)
            rev = "INIT-FX-000-001"   # the same PRD, as INIT-FX-000's revision (it supersedes INIT-FX-000)
            (prd / f"{rev}.md").write_text((prd / "INIT-FX-010.md").read_text(encoding="utf-8")
                                           .replace("INIT-FX-010", rev), encoding="utf-8")
            (prd / "INIT-FX-010.md").unlink()
            refuse = prd_gate.gate(rev, "initiative", repo, "prd")
            self.assertFalse(any(r.startswith("cites-superseded-prd") for r in refuse), refuse)


class DesignPapers(unittest.TestCase):
    """The solution-design repo: the revision's solution gate drops the superseded item's design papers."""

    def setUp(self) -> None:
        lane = sl.Lane("test_a_good_package_passes_the_gate")   # its fixture: a solution package
        lane.setUp()
        self.addCleanup(lane.tearDown)
        self.design, self.old, self.new = lane.design, sl.ID, sl.ID + "-001"
        for p in sorted((self.design / "docs").rglob(f"{self.old}*")):   # papers, and the candidates' folder
            (shutil.copytree if p.is_dir() else shutil.copy)(p, p.with_name(p.name.replace(self.old, self.new)))
        for p in (self.design / "docs").rglob("*.md"):
            if self.new in p.relative_to(self.design).as_posix():
                p.write_text(p.read_text().replace(f'"item": "{self.old}"', f'"item": "{self.new}"'))
        touch(self.design, f"docs/plan/{self.old}.md")

    def test_the_solution_gate_drops_the_old_items_design_papers(self) -> None:
        drops, refuse = pm.gate_drops("solution", self.new, "initiative", self.design)
        self.assertEqual(refuse, [])
        for rel in (f"docs/impact/{self.old}.md", f"docs/solution/{self.old}.md", f"docs/plan/{self.old}.md"):
            self.assertIn(rel, drops)
        for rel in (f"docs/impact/{self.new}.md", f"docs/solution/{self.new}.md"):
            self.assertNotIn(rel, drops)                   # the revision's own papers stay
        self.assertNotIn(f"docs/solution/{self.old}.md",   # an item without a revision supersedes nothing
                         pm.gate_drops("solution", self.old, "initiative", self.design)[0])

    def test_the_superseded_solution_holds_no_version_against_its_revision(self) -> None:
        from prayog.rules.gates import solution as solution_gate
        from prayog.rules.papers import solution as solution_lint
        refuse = solution_gate.gate(self.new, "initiative", self.design, "solution")
        self.assertFalse([r for r in refuse if r.startswith(("contract-conflict", "solution-lint: stale-version"))],
                         refuse)
        self.assertNotIn(self.old, solution_lint.standing_solutions(self.design, self.new, "initiative"))
        self.assertIn(self.new, solution_lint.standing_solutions(self.design, sl.ID[:-1] + "9", "initiative"))


if __name__ == "__main__":
    unittest.main()
