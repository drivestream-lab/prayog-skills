"""#165: the spec-lane walk findings (stamp rules by skill-version, cross-repo contract reads, task file
plans, grounding questions, ADR context paths, the questions stamp and the stale Next advice)."""
from __future__ import annotations

import io
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import board_plan  # noqa: E402
import prd_lint  # noqa: E402
import prayog_manifest as pm  # noqa: E402

PRD = ROOT / "tests" / "fixtures" / "board" / "shop-meta" / "docs" / "prd" / "INIT-SHOP-012.md"


def stamped(dst: Path, version: str, act: str) -> Path:
    """A copy of the board fixture's PRD stamped by write-prd at `version` with `act`."""
    shutil.copytree(PRD.parents[2], dst)
    prd = dst / "docs" / "prd" / PRD.name
    text = prd.read_text(encoding="utf-8").replace("skill-version: 3.0.0-rc.6",
                                                   f"skill-version: {version}\nact: {act}")
    prd.write_text(text, encoding="utf-8")
    return prd


class StampRuleSinceTest(unittest.TestCase):
    """P2: a stamp-vocabulary change never fails an artifact stamped before it (stamp.since)."""

    def test_an_rc7_write_prd_act_passes_with_a_warning(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            prd = stamped(Path(d) / "meta", "3.0.0-rc.7", "write-prd")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = prd_lint.main(["prd_lint.py", str(prd)])
            self.assertEqual(rc, 0, buf.getvalue())
            self.assertIn("WARN", buf.getvalue())
            self.assertIn("bad-stamp: act 'write-prd'", buf.getvalue())
            # board_plan reads the same PRD as its source: no bad-source
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, [])
            self.assertEqual(errs, [])
            self.assertTrue(any("bad-stamp: act 'write-prd'" in w for w in pm.warnings()))

    def test_a_new_stamp_still_fails(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            prd = stamped(Path(d) / "meta", "3.0.0-rc.8", "write-prd")
            self.assertIn("bad-stamp: act 'write-prd'; write-prd records the act 'author' (stamp.acts)",
                          prd_lint.lint(prd))
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, [])
            self.assertTrue(errs and errs[0].startswith("bad-source:"), errs)

    def test_version_order(self) -> None:
        k = pm.version_key
        self.assertLess(k("3.0.0-rc.7"), k("3.0.0-rc.8"))
        self.assertLess(k("3.0.0-rc.9"), k("3.0.0-rc.10"))
        self.assertLess(k("3.0.0-rc.10"), k("3.0.0"))
        self.assertIsNone(k("n/a"))


if __name__ == "__main__":
    unittest.main()
