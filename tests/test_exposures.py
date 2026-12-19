"""An exposure carries a typed audience and basis, so policy can route it without reading prose."""
from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.rules.papers import prd as prd_lint

GOOD = ROOT / "tests" / "fixtures" / "gate" / "good-supersede"
IID = "INIT-FX-010"


def lint_with(old: str, new: str) -> list[str]:
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(GOOD, Path(d) / "repo")
        prd = Path(d) / "repo" / "docs" / "prd" / f"{IID}.md"
        text = prd.read_text(encoding="utf-8")
        assert old in text, old
        prd.write_text(text.replace(old, new, 1), encoding="utf-8")
        return [e for e in prd_lint.lint(prd, "prd") if "exposures" in e]


class ExposureTypedTest(unittest.TestCase):
    def test_typed_exposure_is_clean(self) -> None:
        self.assertEqual(lint_with('"audience": "internal"', '"audience": "internal"'), [])

    def test_missing_or_unknown_audience_is_refused(self) -> None:
        self.assertTrue(lint_with('"audience": "internal",', ""))
        self.assertTrue(lint_with('"audience": "internal"', '"audience": "everyone"'))

    def test_a_basis_is_stated_in_the_programmes_own_words(self) -> None:
        """The basis is the programme's to name (a legal obligation, a public task, a HIPAA basis): stated, never
        picked from a list prayog owns."""
        self.assertTrue(lint_with('"basis": "not-personal",\n      "decision"', '"decision"'))
        self.assertTrue(lint_with('"basis": "not-personal",\n      "decision"', '"basis": " ",\n      "decision"'))
        self.assertFalse(lint_with('"basis": "not-personal",\n      "decision"',
                                   '"basis": "legal obligation (records retention)",\n      "decision"'))


if __name__ == "__main__":
    unittest.main()
