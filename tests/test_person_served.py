"""Q6: the person the work is for is served, or it is must fix."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402

LINE = "Met while the goal fails when"


class PersonServed(unittest.TestCase):
    def test_the_format_names_the_line_on_each_expectation(self):
        fields = []
        for section in formats.load("brief").get("section") or []:
            if section.get("key") == "expectations":
                fields = list(section.get("fields") or [])
        self.assertIn(LINE, fields)

    def test_the_sample_brief_carries_the_line_on_each_expectation(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        self.assertEqual(text.count(f"- **{LINE}:**"), 3)

    def test_the_writer_and_the_reviewer_use_the_line(self):
        writer = (ROOT / "skills/shape-item/SKILL.md").read_text(encoding="utf-8")
        review = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8")
        self.assertIn(LINE, writer)
        self.assertIn(LINE, review)
        lower = review.lower()
        self.assertIn("must fix", lower)
        self.assertIn("no guard", lower)
        self.assertIn("ask", lower)
        self.assertIn("requirements", lower)

    def test_an_expectation_without_the_line_is_brf_m39(self):
        brief = ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md"
        text = brief.read_text(encoding="utf-8").replace(
            "- **Met while the goal fails when:** Staff enter the booking in the member's name, so the count of bookings made without staff rises while members still cannot book a room themselves. Guard: a booking counts only when the member made it.\n",
            "",
            1,
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.md"
            path.write_text(text, encoding="utf-8")
            found = checker.check(path)
            self.assertIn("BRF-M39", {f.code for f in found})
            blob = " ".join(f.line() for f in found)
            self.assertIn("Met while the goal fails when", blob)

    def test_an_expectation_without_sum_is_still_brf_m39(self):
        brief = ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md"
        text = brief.read_text(encoding="utf-8").replace(
            "- **Sum:** Today 0 in 100 bookings are made without staff, because every booking goes through staff. The target is 70 in 100, read 8 weeks after launch, so about 168 of 240 bookings a month move to members. LIM-01 allows at most 19 cancellations a month. How many there are today is not known, and it is counted from the first day.\n",
            "",
            1,
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "brief.md"
            path.write_text(text, encoding="utf-8")
            self.assertIn("BRF-M39", {f.code for f in checker.check(path)})

    def test_the_judgement_case_passes_the_command_clean(self):
        path = ROOT / "evals/product/check-brief-person-not-served.toml"
        self.assertTrue(path.is_file())
        case = plant.load(path)
        self.assertEqual(case["id"], "check-brief-person-not-served")
        self.assertFalse((ROOT / "evals/brief/cases/brief-no-sum.toml").exists())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(path, Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])
            planted = target.read_text(encoding="utf-8")
        self.assertIn("70%", planted)
        self.assertIn("under 10%", planted)
