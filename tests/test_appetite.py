"""Walk 216, L8: the PM's budget is appetite — waves (shippable increments) and by when — never repos. The outline and
the PRD refuse a budget without either or priced in repos; a large item is one whose appetite reaches the contract's
large_item.waves, and its rival is drafted within a smaller appetite. Where the work lands is the impact map's, checked
there against the appetite (tests/test_solution_lane.py)."""
from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from prayog import manifest as pm
from prayog.rules.papers import outline, prd as prd_lint, readiness

ROOT = Path(__file__).resolve().parent.parent
FX = ROOT / "tests" / "fixtures"
BY = '"by": "the end of the quarter",'


def codes(errs: list[str]) -> set[str]:
    return {e.split(":")[0] for e in errs}


class Fixture(unittest.TestCase):
    src: Path

    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(self.src, self.d / "fx")
        self.root = self.d / "fx"

    def tearDown(self):
        shutil.rmtree(self.d)

    def edit(self, rel: str, old: str, new: str):
        p = self.root / rel
        text = p.read_text()
        self.assertEqual(text.count(old), 1, old)
        p.write_text(text.replace(old, new))


class OutlineBudget(Fixture):
    src = FX / "outline" / "settled" / "brief-scope"
    paper = "docs/outline/INIT-FX-010.md"

    def lint(self):
        return outline.lint(self.root / self.paper)

    def test_the_appetite_passes(self):
        self.assertNotIn("missing-budget", codes(self.lint()))

    def test_a_budget_without_by_is_refused(self):
        self.edit(self.paper, BY, "")
        self.assertIn("missing-budget", codes(self.lint()))

    def test_a_budget_priced_in_repos_is_refused(self):
        self.edit(self.paper, BY, BY + ' "repos": 1,')
        self.assertIn("missing-budget", codes(self.lint()))


class PrdBudget(Fixture):
    src = FX / "prd" / "bad" / "budget-in-repos"
    paper = "INIT-FX-010/1.md"

    def lint(self):
        return prd_lint.lint(self.root / self.paper)

    def test_the_appetite_without_repos_passes(self):
        self.assertIn("missing-budget", codes(self.lint()))
        self.edit(self.paper, '"repos": 2,\n', "")
        self.assertNotIn("missing-budget", codes(self.lint()))

    def test_a_budget_without_by_is_refused(self):
        self.edit(self.paper, '"repos": 2,\n', "")
        self.edit(self.paper, BY, "")
        self.assertIn("missing-budget", codes(self.lint()))

    def test_discovered_surface_costed_in_repos_is_refused(self):
        self.edit(self.paper, '"repos": 2,\n', "")
        self.edit(self.paper, '"discovered": []', '"discovered": [{"what": "a second store", '
                                                  '"cost": {"repos": 1, "waves": 1}, "open_question": "OPQ-01"}]')
        self.assertTrue(any("cost" in e for e in self.lint() if e.startswith("bad-manifest")), self.lint())


class LargeItem(Fixture):
    """bad-rival-over-budget is large only by its unobserved kill assumption; its appetite is one wave."""
    src = FX / "readiness" / "bad-rival-over-budget"
    report = "docs/readiness/INIT-FX-030/report.md"
    cand = "docs/prd/INIT-FX-030/1.md"

    def lint(self):
        return readiness.lint(self.root / self.report)

    def large_reasons(self):
        return [e for e in self.lint() if e.startswith("rival-over-budget")]

    def set_waves(self, n: int):
        self.edit(self.cand, '"waves": 1,\n    ' + BY, f'"waves": {n},\n    ' + BY)

    def test_one_wave_is_not_large_by_appetite(self):
        self.assertFalse(any("waves" in e.split("large (")[1].split(")")[0] for e in self.large_reasons()))

    def test_the_contracts_large_item_waves_makes_it_large(self):
        n = pm.contract()["large_item"]["waves"]
        self.set_waves(n)
        self.assertTrue(any(f"{n} waves" in e for e in self.large_reasons()), self.lint())

    def test_a_rival_within_a_smaller_appetite_passes(self):
        self.set_waves(pm.contract()["large_item"]["waves"])
        self.edit(self.report, '"removes_cost": "device storage: the site keeps nothing on the device"',
                  '"removes_cost": "device storage: the site keeps nothing on the device", "budget": {"waves": 1}')
        self.assertNotIn("rival-over-budget", codes(self.lint()))

    def test_a_rival_budget_in_repos_is_refused(self):
        self.set_waves(pm.contract()["large_item"]["waves"])
        self.edit(self.report, '"removes_cost": "device storage: the site keeps nothing on the device"',
                  '"removes_cost": "device storage: the site keeps nothing on the device", '
                  '"budget": {"waves": 1, "repos": 1}')
        self.assertIn("rival-over-budget", codes(self.lint()))

    def test_a_rival_as_big_as_the_candidate_is_refused(self):
        n = pm.contract()["large_item"]["waves"]
        self.set_waves(n)
        self.edit(self.report, '"removes_cost": "device storage: the site keeps nothing on the device"',
                  f'"removes_cost": "device storage: the site keeps nothing on the device", "budget": {{"waves": {n}}}')
        self.assertIn("rival-over-budget", codes(self.lint()))


if __name__ == "__main__":
    unittest.main()
