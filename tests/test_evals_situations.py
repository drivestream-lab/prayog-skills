"""C1: the list of situations is one file, and a test works out which cases must exist."""
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITUATIONS = ROOT / "evals" / "situations.toml"
STEPS = ("make", "check", "settle", "approve", "done")
CASE_STEPS = ("make", "check", "settle")
FINDINGS = ("must fix", "ask", "note")


def load_situations() -> dict:
    return tomllib.loads(SITUATIONS.read_text(encoding="utf-8"))


def format_papers() -> set[str]:
    papers = set()
    for path in (ROOT / "formats").glob("*.toml"):
        data = tomllib.loads(path.read_text(encoding="utf-8"))
        papers.add(data["paper"])
    return papers


def required_cases(data: dict) -> set[str]:
    situations = {row["name"]: row for row in data["situation"]}
    skips = {
        (row["paper"], row["situation"])
        for row in data.get("skip") or []
    }
    needed = set()
    for lane in data["lane"]:
        papers = list(lane["papers"])
        for sit in data["situation"]:
            name = sit["name"]
            allowed = sit.get("papers") or papers
            for step in sit["steps"]:
                if step not in CASE_STEPS:
                    continue
                if step == "settle":
                    paper = (sit.get("papers") or papers)[0]
                    needed.add(f"{step}-{paper}-{name}")
                    continue
                for paper in papers:
                    if paper not in allowed:
                        continue
                    if (paper, name) in skips:
                        continue
                    if step == "make" and paper == "context":
                        continue
                    needed.add(f"{step}-{paper}-{name}")
    return needed


def found_cases(evals: Path | None = None, lanes: list[str] | None = None) -> dict[str, Path]:
    found = {}
    base = evals or (ROOT / "evals")
    names = lanes
    if names is None:
        data = load_situations()
        names = [row["name"] for row in data["lane"]]
    for lane in names:
        folder = base / lane
        if not folder.is_dir():
            continue
        for path in folder.glob("*.toml"):
            found[path.stem] = path
    return found


class SituationsFile(unittest.TestCase):
    def test_the_file_lists_sixteen_situations_and_the_product_lane(self):
        data = load_situations()
        names = [row["name"] for row in data["situation"]]
        self.assertEqual(len(names), 16)
        self.assertEqual(len(set(names)), 16)
        lanes = {row["name"]: row["papers"] for row in data["lane"]}
        self.assertEqual(lanes["product"], ["brief", "prd", "context"])

    def test_each_situation_has_the_sentence_guarantee_and_steps(self):
        data = load_situations()
        papers = format_papers()
        for row in data["situation"]:
            with self.subTest(name=row["name"]):
                self.assertTrue(row.get("sentence"))
                self.assertIn(row.get("guarantee"), (1, 2, 3, 4, 5, 6, 7))
                self.assertTrue(row.get("steps"))
                for step in row["steps"]:
                    self.assertIn(step, STEPS)
                for paper in row.get("papers") or []:
                    self.assertIn(paper, papers)

    def test_context_skips_name_a_reason(self):
        data = load_situations()
        skips = [row for row in data.get("skip") or [] if row["paper"] == "context"]
        kept = {
            row["name"]
            for row in data["situation"]
            if "check" in row["steps"]
            and (not row.get("papers") or "context" in row["papers"])
        } - {row["situation"] for row in skips}
        self.assertEqual(kept, {"unsourced", "contradiction", "sound"})
        for row in skips:
            self.assertTrue(row.get("reason"))

    def test_the_product_lane_needs_forty_five_cases(self):
        self.assertEqual(len(required_cases(load_situations())), 45)


class CaseList(unittest.TestCase):
    def test_every_required_case_exists_and_no_other(self):
        needed = required_cases(load_situations())
        found = found_cases()
        self.assertEqual(sorted(needed - set(found)), [], "missing case")
        self.assertEqual(sorted(set(found) - needed), [], "case nobody asked for")

    def test_the_file_name_is_the_id(self):
        for stem, path in found_cases().items():
            case = tomllib.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(case.get("id"), stem)

    def test_case_words_are_on_the_lists(self):
        data = load_situations()
        situations = {row["name"] for row in data["situation"]}
        papers = format_papers()
        for stem, path in found_cases().items():
            step, paper, situation = stem.split("-", 2)
            with self.subTest(case=stem):
                self.assertIn(step, CASE_STEPS)
                self.assertIn(paper, papers)
                self.assertIn(situation, situations)
                case = tomllib.loads(path.read_text(encoding="utf-8"))
                if step in ("check", "settle") and case.get("weight"):
                    self.assertIn(case["weight"], FINDINGS)
                if case.get("find"):
                    self.assertIn(case["find"], ("any", "all"))
