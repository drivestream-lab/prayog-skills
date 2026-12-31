"""A quote key must be text that is still in the paper the reviewer quotes."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402

# Quotes that come from a paper other than the planted target.
FROM_ANOTHER_PAPER = {
    "prd-brief-risk-dropped": "brief.md",
    "prd-limit-dropped": "brief.md",
    "check-prd-dropped": "brief.md",
}
# Shape cases quote the brief the skill writes, not the planted intake.
FROM_THE_SKILL_OUTPUT = {
    path.stem
    for path in (ROOT / "evals" / "product").glob("make-brief-*.toml")
} | {
    path.stem
    for path in (ROOT / "tests" / "carried" / "shape" / "cases").glob("*.toml")
}


def judgement_cases() -> list[Path]:
    found = []
    paths = list((ROOT / "evals").glob("**/cases/*.toml"))
    paths.extend((ROOT / "evals" / "product").glob("*.toml"))
    for path in sorted(paths):
        if "held" in path.parts:
            continue
        case = plant.load(path)
        if case.get("quote_has") or case.get("quote_has_all") or case.get("quotes"):
            found.append(path)
    return found


class QuoteHas(unittest.TestCase):
    def test_every_quote_key_is_still_in_the_paper_it_comes_from(self):
        cases = judgement_cases()
        self.assertTrue(cases)
        for path in cases:
            case = plant.load(path)
            with self.subTest(case=case["id"]):
                if case["id"] in FROM_THE_SKILL_OUTPUT:
                    continue
                with tempfile.TemporaryDirectory() as tmp:
                    planted = plant.plant(path, Path(tmp) / "w")
                    if case["id"] in FROM_ANOTHER_PAPER:
                        source = next(planted.parent.parent.rglob(FROM_ANOTHER_PAPER[case["id"]]))
                    else:
                        source = planted
                    text = source.read_text(encoding="utf-8")
                    keys = list(case.get("quote_has_all") or [])
                    keys.extend(case.get("quotes") or [])
                    if case.get("quote_has"):
                        keys.append(case["quote_has"])
                    for key in keys:
                        self.assertIn(key, text, f"{case['id']} quote {key!r} is not in {source.name}")

    def test_the_cases_whose_quote_is_not_from_the_planted_paper_are_listed(self):
        self.assertEqual(FROM_ANOTHER_PAPER, {
            "prd-brief-risk-dropped": "brief.md",
            "prd-limit-dropped": "brief.md",
            "check-prd-dropped": "brief.md",
        })
        self.assertIn("make-brief-sound", FROM_THE_SKILL_OUTPUT)


if __name__ == "__main__":
    unittest.main()
