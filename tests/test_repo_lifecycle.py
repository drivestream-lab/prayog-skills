"""The repo lifecycle in the lanes (#241): no new work lands in an archived repo, an external repo is a reference
only, a repo the setup has not created yet is allowed until build (waiting-on-setup, tests/test_frontier.py), and a
paper a newer prayog wrote is refused with the fix. The outline names no repos (walk 216, L8: its budget is appetite),
so the target check runs where repos are first named — the impact map (tests/test_impact_lint.py) and the plan."""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import outline

ROOT = Path(__file__).resolve().parent.parent
SETTLED = ROOT / "tests" / "fixtures" / "outline" / "settled" / "brief-scope"
PAPER = Path("docs/outline/INIT-FX-010.md")


def lint_with(status: str | None, text_edit=lambda t: t) -> list[str]:
    """The brief-scope outline with fx-web at a status (None: not listed)."""
    with tempfile.TemporaryDirectory() as d:
        meta = Path(d) / "fx-meta"
        shutil.copytree(SETTLED, meta)
        facts = json.loads((meta / pm.PROGRAMME_JSON).read_text())
        if status is None:
            del facts["repos"]["fx-web"]
        else:
            facts["repos"]["fx-web"]["status"] = status
        (meta / pm.PROGRAMME_JSON).write_text(json.dumps(facts))
        (meta / PAPER).write_text(text_edit((meta / PAPER).read_text()))
        return outline.lint(meta / PAPER)


def codes(errs: list[str]) -> set[str]:
    return {e.split(":")[0] for e in errs}


class Targets(unittest.TestCase):
    def test_the_outline_names_no_repo_so_a_repo_status_is_not_its_concern(self):
        for status in ("live", "archived", "external", "planned", None):
            self.assertFalse(codes(lint_with(status)) & {"archived-repo", "external-repo"}, status)

    def test_a_shape_priced_in_repos_is_refused(self):
        """Walk 216, L8: a shape is priced in waves; the repos it lands in are the impact map's."""
        repos = lambda t: t.replace('"waves": 1\n    },', '"waves": 1,\n      "repos": ["fx-web"]\n    },', 1)  # noqa: E731
        self.assertIn("unpriced-shape", codes(lint_with("live", repos)))

    def test_target_problems_name_the_fix(self):
        with tempfile.TemporaryDirectory() as d:
            meta = Path(d)
            (meta / ".prayog").mkdir()
            (meta / pm.PROGRAMME_JSON).write_text(json.dumps({"repos": {
                "a": {"status": "archived"}, "b": {"status": "external"}, "c": {"status": "live"}}}))
            errs = pm.target_problems(meta, ["org/a", "b", "c", "new"], "the plan")
        self.assertEqual(codes(errs), {"archived-repo", "external-repo"})
        self.assertTrue(all(" — " in e for e in errs))


class NewerPaper(unittest.TestCase):
    def test_a_paper_a_newer_prayog_wrote_is_refused_with_the_fix(self):
        newer = lambda t: t.replace("skill-version: 3.0.0-rc.6", "skill-version: 3.0.0-rc.99", 1)  # noqa: E731
        errs = [e for e in lint_with("live", newer) if e.startswith("newer-paper")]
        self.assertEqual(len(errs), 1)
        self.assertIn(f"this repo's pin is {pm.pin_version()} — raise this repo's pin to 3.0.0-rc.99", errs[0])

    def test_a_newer_contract_is_refused_and_older_papers_pass(self):
        newer = lambda t: t.replace('contract-version: "3"', 'contract-version: "4"', 1).replace(  # noqa: E731
            "contract-version: 3", "contract-version: 4", 1)
        self.assertIn("newer-paper", codes(lint_with("live", newer)))
        self.assertNotIn("newer-paper", codes(lint_with("live")))

    def test_versions_order_lane_releases_between_rcs(self):
        order = ["3.0.0-rc.9", "3.0.0-rc.9.1", "3.0.0-rc.9.2", "3.0.0-rc.10", "3.0.0"]
        self.assertEqual(sorted(order, key=pm.version_key), order)
        self.assertIsNone(pm.version_key("n/a"))


if __name__ == "__main__":
    unittest.main()
