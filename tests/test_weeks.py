"""Weeks (prayog/manifest/_weeks.py): the appetite and every lane's best-effort estimate. A missing estimate is
never refused; a present, malformed one is (malformed-weeks)."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm  # noqa: E402


class WeeksTest(unittest.TestCase):
    def test_whole_weeks_pass(self) -> None:
        for v in (1, 6, 52):
            self.assertEqual(pm.weeks_problem(v, "budget.weeks"), "")

    def test_malformed_weeks_refused(self) -> None:
        for v in (0, -2, 1.5, "6", True, None, [6]):
            with self.subTest(v=v):
                self.assertTrue(pm.weeks_problem(v, "budget.weeks").startswith("malformed-weeks: budget.weeks"))

    def test_iso_week(self) -> None:
        self.assertEqual(pm.iso_week("2027-W05"), (2027, 5))
        self.assertEqual(pm.iso_week("2026-W53"), (2026, 53))  # 2026 has 53 ISO weeks
        for bad in ("2027-W53", "2027-W00", "2027-W5", "2027W05", "W05", "2027-05", 202705, None):
            with self.subTest(bad=bad):
                self.assertIsNone(pm.iso_week(bad))

    def test_week_range(self) -> None:
        self.assertEqual(pm.week_range("2027-W05–2027-W12"), ((2027, 5), (2027, 12)))
        self.assertEqual(pm.week_range("2027-W05 - 2027-W12"), ((2027, 5), (2027, 12)))
        self.assertEqual(pm.week_range("2026-W50–2027-W02"), ((2026, 50), (2027, 2)))
        self.assertEqual(pm.week_range("2027-W05–2027-W05"), ((2027, 5), (2027, 5)))
        for bad in ("2027-W12–2027-W05", "2027-W05", "2027-W05–2027-W60", "W05–W12", "2027-W05 to 2027-W12", None):
            with self.subTest(bad=bad):
                self.assertIsNone(pm.week_range(bad))

    def test_missing_estimate_never_refused(self) -> None:
        for est in (None, {}, {"weeks": 4}, {"calendar": "2027-W05–2027-W08"}, {"weeks": None, "calendar": None}):
            with self.subTest(est=est):
                self.assertEqual(pm.estimate_problems(est, "estimate"), [])

    def test_malformed_estimate_refused(self) -> None:
        cases = {
            "weeks": {"weeks": 0},
            "calendar": {"calendar": "2027-W12–2027-W05"},
            "both": {"weeks": "four", "calendar": "next month"},
            "shape": "8 weeks",
            "unknown part": {"weeks": 4, "waves": 2},
        }
        for name, est in cases.items():
            with self.subTest(name=name):
                errs = pm.estimate_problems(est, "estimate")
                self.assertTrue(errs and all(e.startswith("malformed-weeks: estimate") for e in errs), errs)
        self.assertEqual(len(pm.estimate_problems(cases["both"], "estimate")), 2)

    def test_estimate_text(self) -> None:
        self.assertEqual(pm.estimate_text({"weeks": 8, "calendar": "2027-W05-2027-W12"}), "8 wk (2027-W05–2027-W12)")
        self.assertEqual(pm.estimate_text({"weeks": 8}), "8 wk")
        self.assertEqual(pm.estimate_text({"calendar": "2027-W05–2027-W12"}), "2027-W05–2027-W12")
        self.assertEqual(pm.estimate_text(None), pm.NOT_ESTIMATED)
        self.assertEqual(pm.estimate_text({"weeks": 0}), pm.NOT_ESTIMATED)


if __name__ == "__main__":
    unittest.main()
