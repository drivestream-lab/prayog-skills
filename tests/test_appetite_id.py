"""KK-01: appetite stays the one fixed id APP-01."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import plant  # noqa: E402
from prayog import checker, formats  # noqa: E402


class AppetiteId(unittest.TestCase):
    def test_appetite_keeps_the_fixed_id_app_01(self):
        brief = formats.load("brief")
        appetite = next(s for s in brief["section"] if s["key"] == "appetite")
        self.assertEqual(appetite["item_id"], "APP-01")

    def test_the_bad_appetite_id_case_plants_app_02(self):
        case = plant.load(ROOT / "evals/brief/cases/brief-bad-appetite-id.toml")
        self.assertEqual(case["attribute"], "BRF-M08")
        self.assertIn("### APP-02 ", case["edit"][0]["new"])
        self.assertNotIn("### APP-1 ", case["edit"][0]["new"])

    def test_app_02_is_a_finding(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/brief/cases/brief-bad-appetite-id.toml", Path(tmp) / "w")
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, {"BRF-M08"})

    def test_two_appetites_are_a_finding(self):
        # H18 of step 1.22: this case now plants a Rests on of the wrong form.
        case = ROOT / "evals/brief/cases/brief-two-appetites.toml"
        loaded = plant.load(case)
        self.assertEqual(loaded["attribute"], "BRF-M52")
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(case, Path(tmp) / "w")
            text = target.read_text(encoding="utf-8")
            self.assertIn("- **Rests on:** guess", text)
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, {"BRF-M52"})

    def test_the_clean_brief_still_passes(self):
        path = ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md"
        self.assertEqual([f.line() for f in checker.check(path)], [])
