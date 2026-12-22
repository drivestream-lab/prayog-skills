"""Ids grow past their width (I1): every id pattern is built from the contract's format (`{nn}` at least two digits,
`{nnn}` at least three), so REQ-100, ASM-100, TSK-W1-100, ACT-100, BEH-100 and TCS-1000 are accepted, cross-
referenced and keyed on the board, and ids sort by their numbers. Each package below is a passing one, renumbered
to cross 99 (and 999 for test cases): it must pass the same way."""
from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from prayog import manifest as pm  # noqa: E402
from prayog.commands import board_plan, check  # noqa: E402
from prayog.rules.gates import spec as spec_gate  # noqa: E402
from prayog.rules.papers import prd as prd_lint  # noqa: E402
from prayog.rules.papers import spec as spec_lint  # noqa: E402
from prayog.rules.papers import spec_review as review_lint  # noqa: E402
from prayog.rules.papers import tests as tests_lint  # noqa: E402
from support import repin_contracts  # noqa: E402

TWO = re.compile(r"\b(CAP|REQ|JRN|CTR|OPQ|ASM|PDC|STA|MSG|SCP|GRI|BEH|SDC|SLD|ACT)-(\d{2})\b")
TASK = re.compile(r"\b(TSK-W\d+)-(\d{2})\b")
CASE = re.compile(r"\b(TCS)([-_])(\d{3})\b")


def grown(text: str) -> str:
    """01 → 99, 02 → 100, …; TCS-001 → TCS-999, TCS-002 → TCS-1000, …"""
    text = TWO.sub(lambda m: f"{m.group(1)}-{int(m.group(2)) + 98}", text)
    text = TASK.sub(lambda m: f"{m.group(1)}-{int(m.group(2)) + 98}", text)
    return CASE.sub(lambda m: f"{m.group(1)}{m.group(2)}{int(m.group(3)) + 998}", text)


def grow_tree(src: Path, dst: Path) -> Path:
    shutil.copytree(src, dst)
    for f in sorted(dst.rglob("*"), reverse=True):
        if f.is_file():
            f.write_text(grown(f.read_text(encoding="utf-8")), encoding="utf-8")
        if grown(f.name) != f.name:
            f.rename(f.with_name(grown(f.name)))
    return dst


class Patterns(unittest.TestCase):
    def test_every_pattern_takes_a_grown_id(self) -> None:
        for prefix, token in (("REQ", "REQ-100"), ("ASM", "ASM-100"), ("ACT", "ACT-100"), ("BEH", "BEH-100"),
                              ("TCS", "TCS-1000"), ("TSK", "TSK-W1-100")):
            with self.subTest(token=token):
                self.assertTrue(pm.id_ok(prefix, token))
                self.assertEqual(pm.CONTEXT_ID.search(f"see {token} here").group(0), token)
        self.assertEqual(pm.TASK_ID.match("TSK-W12-100").group(1), "12")
        self.assertEqual([m.group(0) for m in pm.ID.finditer("REQ-100 and ASM-100, not REQ-1")], ["REQ-100", "ASM-100"])
        self.assertEqual(pm.DEF_ROW.findall("| REQ-100 | a row |\n| REQ-99 | another |"), ["REQ-100", "REQ-99"])
        self.assertTrue(pm.bad_ids("TCS", ["TCS-99"]) and pm.bad_ids("REQ", ["REQ-1"]))

    def test_ids_sort_by_their_numbers(self) -> None:
        self.assertEqual(sorted(["REQ-100", "REQ-99", "REQ-101", "TSK-W10-01", "TSK-W2-100", "TCS-1000", "TCS-999"],
                                key=pm.id_key),
                         ["REQ-99", "REQ-100", "REQ-101", "TCS-999", "TCS-1000", "TSK-W2-100", "TSK-W10-01"])

    def test_an_item_number_is_minted_past_999(self) -> None:
        from test_item_ids import IDS
        self.assertEqual(pm.render_item_id("initiative", IDS, existing=["INIT-SHOP-998", "INIT-SHOP-999"]),
                         "INIT-SHOP-1000")
        self.assertEqual(pm.render_item_id("initiative", IDS, existing=["INIT-SHOP-1000", "INIT-SHOP-999"]),
                         "INIT-SHOP-1001")


class HandWrittenPatterns(unittest.TestCase):
    def test_the_prover_refuses_a_hand_written_id_pattern(self) -> None:
        sys.path.insert(0, str(ROOT / "tools"))
        import prove_contract
        c = pm.contract()
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        for line, bad in ((r'X = re.compile(r"\bREQ-\d{2}\b")', True), (r'X = re.compile(r"^TSK-W\d+-\d+$")', True),
                          (r'X = re.compile(r"[A-Z]+-\d{3,}")', True), (r'D = re.compile(r"^\d{4}-\d{2}-\d{2}$")', False),
                          ('X = re.compile("^" + pm.id_fragment("REQ") + "$")', False)):
            with self.subTest(line=line):
                f = tmp / "mod.py"
                f.write_text(line + "\n")
                errors: list[str] = []
                prove_contract.prove_id_patterns(c, errors, [f])
                self.assertEqual(bool(errors), bad, errors)
        errors = []
        prove_contract.prove_id_patterns(c, errors)
        self.assertEqual(errors, [], "the repo's own code builds every id pattern from the contract")


class GrownPackages(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def test_a_prd_crossing_99_lints_as_the_original(self) -> None:
        src = ROOT / "tests" / "fixtures" / "prd"
        root = grow_tree(src, self.tmp / "prd")
        self.assertIn("REQ-100", (root / "INIT-FX-010.md").read_text())
        self.assertEqual(sorted(prd_lint.lint(root / "INIT-FX-010.md")),
                         sorted(grown(e) for e in prd_lint.lint(src / "INIT-FX-010.md")))

    def test_a_spec_package_crossing_99_and_999_passes(self) -> None:
        root = grow_tree(ROOT / "tests" / "fixtures" / "spec-lane" / "base", self.tmp / "pkg")
        repin_contracts(root / "fx-api", "INIT-FX-030")   # the grown contract is another file: grounded on it
        spec = root / "fx-api" / "docs" / "spec" / "INIT-FX-030"
        text = (spec / "test-cases.md").read_text() + (spec / "manifest.yaml").read_text()
        for token in ("TCS-1000", "TSK-W1-100", "ACT-100", "BEH-100", "REQ-100"):
            self.assertIn(token, text + (spec / "spec.md").read_text())
        self.assertEqual(spec_lint.lint(spec / "spec.md"), [])
        self.assertEqual(tests_lint.lint(spec / "test-cases.md"), [])
        self.assertEqual(review_lint.lint(spec / "review.md"), [])
        self.assertEqual(spec_gate.gate("INIT-FX-030", "initiative", root / "fx-api", "spec"), [])
        self.assertEqual(check.check("spec", "INIT-FX-030", root / "fx-api")["verdict"], "PASS")

    def test_a_grown_task_is_keyed_on_the_board(self) -> None:
        import test_board_plan as tb
        tasks = lambda text: TASK.sub(lambda m: f"{m.group(1)}-{int(m.group(2)) + 98}", text)  # noqa: E731
        manifests = []
        for n, (src, repo) in enumerate(tb.SHOP):
            (self.tmp / f"{n}.yaml").write_text(tasks(src.read_text()))
            manifests.append((self.tmp / f"{n}.yaml", repo))
        f = json.loads(tasks(json.dumps(tb.facts("INIT-SHOP-012"))))
        out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", f, tb.PRD, manifests, **tb.PAPERS)
        self.assertEqual(errs, [])
        keys = [t["key"] for t in out["tickets"]]
        self.assertIn("INIT-SHOP-012/shop-api/TSK-W1-100", keys)
        self.assertIn("INIT-SHOP-012/shop-api/TSK-W1-99", keys)


if __name__ == "__main__":
    unittest.main()
