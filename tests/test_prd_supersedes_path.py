"""#143: a `supersedes` value is an item id; no gate drops a path outside its artifact's declared folder."""

from __future__ import annotations

import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check  # noqa: E402
import prd_gate  # noqa: E402
import prd_lint  # noqa: E402
import prayog_manifest as pm  # noqa: E402

GOOD = ROOT / "tests" / "fixtures" / "gate" / "good-supersede"
BAD = ROOT / "tests" / "fixtures" / "gate" / "bad-supersedes-path"
IID = "INIT-FX-010"


def with_supersedes(dst: Path, value: str) -> Path:
    """A copy of good-supersede whose live PRD supersedes `value` (frontmatter and manifest agree)."""
    shutil.copytree(GOOD, dst)
    prd = dst / "docs" / "prd" / f"{IID}.md"
    text = prd.read_text(encoding="utf-8")
    text = text.replace("supersedes: INIT-FX-000", f"supersedes: {value}")
    text = text.replace('"supersedes": "INIT-FX-000"', f'"supersedes": "{value}"')
    text = re.sub(r"^skill-version: .*$", "skill-version: 3.0.0-rc.8", text, count=1, flags=re.M)  # stamp.since
    prd.write_text(text, encoding="utf-8")
    (dst / "README.md").write_text("# outside docs/prd\n", encoding="utf-8")
    return dst / "docs"


class SupersedesPathTest(unittest.TestCase):
    def check_refused(self, value: str) -> None:
        with tempfile.TemporaryDirectory() as d:
            docs = with_supersedes(Path(d) / "repo", value)
            lint = prd_lint.lint(docs / "prd" / f"{IID}.md", "prd")
            self.assertTrue(any(e.startswith("bad-supersedes:") and "item id" in e for e in lint), lint)
            self.assertTrue(any(r.startswith("bad-supersedes:") for r in prd_gate.gate(IID, "initiative", docs.parent, "prd")))
            r = check.check("prd", IID, docs.parent)
            self.assertIn("unconfined-drop", [f["code"] for f in r["findings"]])
            self.assertEqual(r["drop"], [])
            self.assertTrue((Path(d) / "repo" / "README.md").is_file())

    def test_traversal_is_refused(self) -> None:
        self.check_refused("../../README")

    def test_absolute_path_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.check_refused(str(Path(d) / "README"))

    def test_non_id_value_is_refused(self) -> None:
        self.check_refused("the old search PRD")

    def test_valid_id_is_dropped(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            docs = with_supersedes(Path(d) / "repo", "INIT-FX-000")
            self.assertEqual([e for e in prd_lint.lint(docs / "prd" / f"{IID}.md", "prd")
                              if e.startswith("bad-supersedes")], [])
            self.assertEqual(prd_gate.gate(IID, "initiative", docs.parent, "prd"), [])
            drop, unconfined = pm.gate_drops("prd", IID, "initiative", docs.parent)
            self.assertEqual(unconfined, [])
            self.assertIn("docs/prd/INIT-FX-000.md", drop)

    def test_null_in_manifest_and_frontmatter_is_absent(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            docs = with_supersedes(Path(d) / "repo", "INIT-FX-000")
            prd = docs / "prd" / f"{IID}.md"
            text = prd.read_text(encoding="utf-8").replace("supersedes: INIT-FX-000", "supersedes: null")
            prd.write_text(text.replace('"supersedes": "INIT-FX-000"', '"supersedes": null'), encoding="utf-8")
            self.assertEqual([e for e in prd_lint.lint(prd, "prd") if "supersedes" in e], [])
            self.assertEqual([r for r in prd_gate.gate(IID, "initiative", docs.parent, "prd") if "supersedes" in r], [])
            drop, unconfined = pm.gate_drops("prd", IID, "initiative", docs.parent)
            self.assertEqual(unconfined, [])
            self.assertNotIn("docs/prd/INIT-FX-000.md", drop)
            r = check.check("prd", IID, docs.parent)
            self.assertNotIn("unconfined-drop", [f["code"] for f in r["findings"]])

    def test_gate_confines_the_path_even_for_an_id_shaped_value(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            docs = Path(d) / "docs"
            self.assertTrue(prd_gate.superseded_path_ok(docs, "INIT-FX-000"))
            self.assertFalse(prd_gate.superseded_path_ok(docs, "../../README"))
            self.assertFalse(prd_gate.superseded_path_ok(docs, "/etc/passwd"))
            self.assertFalse(prd_gate.superseded_path_ok(docs, 7))

    def test_bad_fixture_fails_the_gate(self) -> None:
        refuse, drop, _ = check.gate_refusals("prd", IID, "initiative", BAD)
        self.assertTrue(any(r.startswith("bad-supersedes:") for r in refuse), refuse)
        self.assertTrue(any(r.startswith("unconfined-drop:") for r in refuse), refuse)
        self.assertFalse([p for p in drop if "README" in p], drop)


if __name__ == "__main__":
    unittest.main()
