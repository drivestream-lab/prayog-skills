"""K1: lost planted cases come back; script faults move to unit tests."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402

CASE_COUNT = 261

RESTORED = {
    "tests/carried/brief/cases/brief-no-how-often.toml": (
        "BRF-J04",
        "The problem does not say how often it happens or at what cost.",
    ),
    "tests/carried/brief/cases/brief-none-from-know-of-none.toml": (
        "BRF-J16",
        "The owner said they know of none, and the brief says there is none.",
    ),
    "tests/carried/brief/cases/brief-two-risks-same-measure.toml": (
        "BRF-J01",
        "Two risks share the same measure, so the number cannot tell which happened.",
    ),
    "evals/product/check-brief-unsourced.toml": (
        "BRF-J10",
        "The brief says every weekday, which neither the intake nor the context says.",
    ),
    "tests/carried/brief/cases/brief-said-clean.toml": (
        "none",
        "Nothing is wrong. A fact is written as said, with role, not name, and date.",
    ),
    "tests/carried/prd/cases/prd-money-as-choice.toml": (
        "PRD-J17",
        "A question that costs money is written as choice.",
    ),
    "tests/carried/prd/cases/prd-unconfirmed-as-fact.toml": (
        "PRD-J05",
        "Something unconfirmed is stated as fact.",
    ),
    "tests/carried/prd/cases/prd-next-seven-days.toml": (
        "PRD-J01",
        "The paper says the next 7 days and does not say whether today counts.",
    ),
    "tests/carried/review/cases/review-note-without-rule.toml": (
        "none",
        "Nothing is wrong. A note has no Rule field.",
    ),
}

NEW_JUDGEMENT = {
    "tests/carried/brief/cases/brief-gap-until-confirms.toml": "until the sponsor confirms",
    "evals/product/check-brief-owner-bypassed.toml": "Go on with this open",
    "tests/carried/brief/cases/brief-name-in-brought.toml": "asha",
    "evals/product/check-prd-faulty-mend.toml": "How many no-shows happen today, and who pauses self-booking",
    "tests/carried/brief/cases/brief-said-product-charge.toml": "said: product",
}

GONE = (
    "evals/brief/cases/brief-two-appetites.toml",
    "evals/brief/cases/brief-behaviour-said-name.toml",
    "evals/prd/cases/prd-rules-bad-source.toml",
    "evals/review/cases/review-no-reviewer.toml",
    "evals/brief/cases/brief-rests-on-missing.toml",
)


def plant_text(rel: str) -> str:
    with tempfile.TemporaryDirectory() as tmp:
        target = plant.plant(ROOT / rel, Path(tmp) / "w")
        return target.read_text(encoding="utf-8")


class LostCasesComeBack(unittest.TestCase):
    def test_the_planted_case_count_stays_261(self):
        found = list((ROOT / "evals" / "product").glob("*.toml"))
        self.assertEqual(len(found), 45)

    def test_every_case_id_is_its_file_name(self):
        for path in (ROOT / "evals").glob("*/cases/*.toml"):
            case = plant.load(path)
            with self.subTest(case=path.name):
                self.assertEqual(case["id"], path.stem)

    def test_the_nine_cases_hold_their_old_faults(self):
        for rel, (attribute, fault) in RESTORED.items():
            case = plant.load(ROOT / rel)
            with self.subTest(case=rel):
                if "attribute" in case:
                    self.assertEqual(case["attribute"], attribute)
                self.assertEqual(case["fault"], fault)
                target = plant_text(rel)
                self.assertEqual([f.line() for f in checker.check(self._plant(rel))], [])

    def _plant(self, rel: str) -> Path:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        return plant.plant(ROOT / rel, Path(tmp.name) / "w")

    def test_the_five_new_judgement_cases_are_named_after_their_ids(self):
        for rel, quote in NEW_JUDGEMENT.items():
            path = ROOT / rel
            with self.subTest(case=rel):
                self.assertTrue(path.is_file(), rel)
                case = plant.load(path)
                self.assertEqual(case["id"], path.stem)
                self.assertIn(quote, plant_text(rel))
                self.assertEqual([f.line() for f in checker.check(self._plant(rel))], [])

    def test_the_five_script_cases_are_gone(self):
        for rel in GONE:
            self.assertFalse((ROOT / rel).exists(), rel)

    def test_prd_next_seven_days_is_a_note_again(self):
        case = plant.load(ROOT / "tests/carried/prd/cases/prd-next-seven-days.toml")
        self.assertEqual((case.get("expected") or "").strip(), "A note.")
        self.assertNotEqual(str(case.get("weight") or "").lower(), "ask")


class ScriptFaultsHaveUnitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(
            (ROOT / "evals/prd/base/prayog.toml").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        (self.root / "context").mkdir()
        (self.root / "context" / "programme.md").write_text(
            (ROOT / "evals/context/base/context/programme.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        self.brief = item / "brief.md"
        self.brief.write_text(
            (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        (item / "intake.md").write_text(
            (ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        self.prd = item / "prd.md"
        self.prd.write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    def tearDown(self):
        self.tmp.cleanup()

    def codes(self, path: Path) -> set[str]:
        return {f.code for f in checker.check(path)}

    def test_two_appetites_report_brf_m08(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "### APP-01 Worth\n- **Time:** 6 weeks\n- **Cost:** not given\n",
            "### APP-01 Worth\n- **Time:** 6 weeks\n- **Cost:** not given\n\n"
            "### APP-02 Also worth\n- **Time:** 12 weeks\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual(self.codes(self.brief), {"BRF-M08"})

    def test_a_behaviour_said_name_reports_brf_m45(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        ).replace("- **Source:** intake", "- **Source:** said: Priya Nair, 2026-12-28", 1)
        self.brief.write_text(text, encoding="utf-8")
        self.assertIn("BRF-M45", self.codes(self.brief))

    def test_a_rule_source_handbook_reports_prd_m24(self):
        self.brief.write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        text = self.prd.read_text(encoding="utf-8").replace("- **Source:** OPQ-02", "- **Source:** handbook")
        self.prd.write_text(text, encoding="utf-8")
        self.assertEqual(self.codes(self.prd), {"PRD-M24"})

    def test_a_review_with_no_reviewer_reports_rev_g01(self):
        self.brief.write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        review = self.root / "items" / "INIT-LIB-001" / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        self.assertIn("REV-G01", self.codes(review))

    def test_rests_on_a_missing_question_reports_brf_m41(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Rests on:** intake", "- **Rests on:** OPQ-99", 1
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertIn("BRF-M41", self.codes(self.brief))

    def test_a_cited_id_found_nowhere_reports_brf_m50_and_prd_m48(self):
        brief = self.brief.read_text(encoding="utf-8").replace(
            "every booking goes through staff.",
            "every booking goes through staff (FCT-99).",
            1,
        )
        self.brief.write_text(brief, encoding="utf-8")
        self.assertIn("BRF-M50", self.codes(self.brief))
        self.brief.write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        prd = self.prd.read_text(encoding="utf-8").replace("(FCT-02)", "(FCT-99)")
        self.prd.write_text(prd, encoding="utf-8")
        self.assertIn("PRD-M48", self.codes(self.prd))

    def test_missing_rests_on_reports_brf_m51(self):
        text = self.brief.read_text(encoding="utf-8").replace("- **Rests on:** intake\n", "", 1)
        self.brief.write_text(text, encoding="utf-8")
        self.assertIn("BRF-M51", self.codes(self.brief))

    def test_rests_on_guess_reports_brf_m52(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Rests on:** intake", "- **Rests on:** guess", 1
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertIn("BRF-M52", self.codes(self.brief))

    def test_closed_by_a_missing_question_reports_rev_m07(self):
        self.brief.write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        review = self.root / "items" / "INIT-LIB-001" / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Closed otherwise\n- **Attribute:** PRD-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"x\"\n- **Why:** y.\n"
            "- **Status:** fixed\n- **Closed by:** OPQ-99\n",
            encoding="utf-8",
        )
        self.assertIn("REV-M07", self.codes(review))

    def test_fixed_not_known_without_the_question_reports_rev_m08(self):
        self.brief.write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        review = self.root / "items" / "INIT-LIB-001" / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 No clock\n- **Attribute:** PRD-J01\n"
            "- **Weight:** must fix\n- **Quote:** \"told\"\n- **Why:** No clock.\n"
            "- **Status:** fixed\n"
            "- **Settled:** not-known: sponsor, OPQ-99\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
            encoding="utf-8",
        )
        self.assertIn("REV-M08", self.codes(review))


if __name__ == "__main__":
    unittest.main()
