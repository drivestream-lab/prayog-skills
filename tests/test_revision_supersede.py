"""A revision restarts its item (#248): its PRD supersedes the item before it, every paper of the items it
supersedes drops at its PRD gate (meta repo) and its spec gate (each service repo), and their ledger claims are
released at its solution gate."""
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


class LedgerClaims(unittest.TestCase):
    def setUp(self) -> None:
        lane = sl.Lane("test_a_good_package_passes_the_gate")   # its fixture: a solution package and a ledger
        lane.setUp()
        self.addCleanup(lane.tearDown)
        self.design = lane.design

    def test_the_revision_releases_the_old_items_claims(self) -> None:
        from prayog.rules.gates import solution as solution_gate
        SOL_ID = sl.ID
        new = SOL_ID + "-001"
        for p in (self.design / "docs").rglob(f"{SOL_ID}*"):
            p.rename(p.with_name(p.name.replace(SOL_ID, new)))
        for p in (self.design / "docs").rglob(f"{new}*.md"):
            p.write_text(p.read_text().replace(f'"item": "{SOL_ID}"', f'"item": "{new}"'))
        led = self.design / "docs" / "contracts" / "ledger.yaml"
        old_claim = {"contract": "CTR-01", "api": "tst-items-api", "version": 2, "item": SOL_ID, "breaking": False}
        led.write_text("claims:\n" + "".join(f"  - {json.dumps(c)}\n" for c in (old_claim, {**old_claim, "item": new})))
        refuse = solution_gate.gate(new, "initiative", self.design, "solution")
        self.assertTrue(any(r.startswith("superseded-claim") and SOL_ID in r for r in refuse), refuse)
        self.assertFalse(any(r.startswith("ledger-conflict") for r in refuse), refuse)
        led.write_text("claims:\n" + f"  - {json.dumps({**old_claim, 'item': new})}\n")
        refuse = solution_gate.gate(new, "initiative", self.design, "solution")
        self.assertFalse(any(r.startswith(("superseded-claim", "ledger-conflict")) for r in refuse), refuse)


if __name__ == "__main__":
    unittest.main()
