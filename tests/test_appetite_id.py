"""KK-01: appetite stays the one fixed id APP-01."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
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
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "w"
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            (root / "prayog.toml").write_text(
                (ROOT / "evals/brief/base/prayog.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (root / "context").mkdir()
            (root / "context" / "programme.md").write_text(
                (ROOT / "evals/brief/base/context/programme.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            target = item / "brief.md"
            text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
            text = text.replace(
                "### APP-01 Worth\n- **Time:** 6 weeks\n- **Cost:** not given\n",
                "### APP-01 Worth\n- **Time:** 6 weeks\n- **Cost:** not given\n\n"
                "### APP-02 Also worth\n- **Time:** 12 weeks\n",
            )
            target.write_text(text, encoding="utf-8")
            self.assertIn("### APP-01 ", text)
            self.assertIn("### APP-02 ", text)
            codes = {f.code for f in checker.check(target)}
            self.assertEqual(codes, {"BRF-M08"})

    def test_the_clean_brief_still_passes(self):
        path = ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md"
        self.assertEqual([f.line() for f in checker.check(path)], [])
