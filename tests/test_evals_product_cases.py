"""C2: the product lane has 45 cases, and each paper an agent is given passes check."""
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402

LANE = ROOT / "evals" / "product"
SAMPLES = LANE / "samples"
NEW = (
    "make-prd-dropped",
    "make-prd-unsourced",
    "make-prd-owner-bypassed",
    "make-prd-does-not-add-up",
    "make-prd-undecided",
    "make-prd-unnamed-edge",
    "make-prd-faulty-mend",
    "make-prd-sound",
    "check-brief-unnamed-edge",
    "check-prd-faulty-mend",
    "settle-prd-small-points",
)
PAPERS = ("brief.md", "prd.md", "programme.md", "brief-review.md", "prd-review.md")


def cases() -> list[Path]:
    if not LANE.is_dir():
        return []
    return sorted(LANE.glob("*.toml"))


def load(path: Path) -> dict:
    return tomllib.loads(path.read_text(encoding="utf-8"))


class ProductCases(unittest.TestCase):
    def test_there_are_forty_five_cases(self):
        self.assertEqual(len(cases()), 45)

    def test_each_case_has_the_keys_of_its_step(self):
        for path in cases():
            case = load(path)
            step = path.stem.split("-", 1)[0]
            with self.subTest(case=path.stem):
                for key in ("id", "sample", "target", "fault"):
                    self.assertIn(key, case)
                self.assertEqual(case["id"], path.stem)
                self.assertTrue((SAMPLES / case["sample"]).is_dir(), case["sample"])
                if step in ("check", "settle"):
                    self.assertTrue(case.get("weight") or case.get("right"))
                    if step == "check" and case.get("quotes"):
                        self.assertIn(case.get("find"), ("any", "all"))
                if step == "make":
                    self.assertTrue(case.get("right"))
                    self.assertTrue(case.get("looks_for"))

    def test_each_paper_an_agent_is_given_passes_check(self):
        for path in cases():
            with self.subTest(case=path.stem), tempfile.TemporaryDirectory() as tmp:
                plant.plant(path, Path(tmp) / "w")
                papers = [
                    found for found in Path(tmp).rglob("*.md")
                    if found.name in PAPERS
                ]
                self.assertTrue(papers, path.stem)
                for paper in papers:
                    self.assertEqual(
                        [f.line() for f in checker.check(paper)],
                        [],
                        str(paper),
                    )

    def test_check_prd_undecided_stands_in_three_places(self):
        case = load(LANE / "check-prd-undecided.toml")
        self.assertEqual(case.get("find"), "all")
        self.assertEqual(len(case.get("quotes") or []), 3)

    def test_check_prd_sound_holds_an_out_of_scope_a_journey_meets(self):
        with tempfile.TemporaryDirectory() as tmp:
            plant.plant(LANE / "check-prd-sound.toml", Path(tmp) / "w")
            text = next(Path(tmp).rglob("prd.md")).read_text(encoding="utf-8")
        self.assertIn("## Out of scope", text)
        self.assertIn("Payments", text)
        self.assertIn("pay a deposit", text)

    def test_the_eleven_new_cases_name_the_fault_and_the_right_behaviour(self):
        for name in NEW:
            case = load(LANE / f"{name}.toml")
            with self.subTest(case=name):
                self.assertTrue(case.get("fault"))
                self.assertTrue(case.get("right") or case.get("quotes") or case.get("weight"))
