"""Appetite, estimates and actuals (references/manifest-core.md § Shared fields, estimate): the PM's calendar range
and every lane's estimate are best effort — missing reads "not estimated", only a malformed one is refused — and
the gate summary shows them beside the actual weeks, read from merge dates; nothing compares them."""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from prayog import manifest as pm  # noqa: E402
from prayog.rules.papers import outline as outline_lint  # noqa: E402
from prayog.rules.papers import prd as prd_lint  # noqa: E402
from prayog.rules.papers import spec as spec_lint  # noqa: E402
from support import fake_gh, git, programme  # noqa: E402

ID = "INIT-TST-001"
OUTLINE = ROOT / "tests" / "fixtures" / "outline" / "outline" / "INIT-FX-010.md"
RIVAL = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2"
SPEC = ROOT / "tests" / "fixtures" / "spec-lane" / "base"


def edit(path: Path, change) -> None:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")


def paper(path: Path, manifest: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("# paper\n\n## manifest\n\n```json\n" + json.dumps(manifest) + "\n```\n", encoding="utf-8")


class Calendar(unittest.TestCase):
    """The PM may give the appetite a calendar range; a malformed one is refused, a missing one never."""

    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def test_the_outline_budget_takes_a_calendar_range(self) -> None:
        p = self.d / "INIT-FX-010.md"
        shutil.copy(OUTLINE, p)
        edit(p, lambda m: m["budget"].update(calendar="2027-W05–2027-W12"))
        self.assertEqual(outline_lint.lint(p), [])
        edit(p, lambda m: m["budget"].update(calendar="2027-W12–2027-W05"))
        self.assertTrue(any(e.startswith("malformed-weeks: budget.calendar") for e in outline_lint.lint(p)))

    def test_the_prd_budget_takes_a_calendar_range(self) -> None:
        shutil.copytree(RIVAL, self.d / "repo")
        one = self.d / "repo" / "docs" / "prd" / "INIT-FX-030" / "1.md"
        edit(one, lambda m: m["budget"].update(calendar="2027-W05–2027-W12"))
        self.assertFalse([e for e in prd_lint.lint(one) if e.startswith(("malformed-weeks", "missing-budget"))])
        edit(one, lambda m: m["budget"].update(calendar="2027-W54–2027-W60"))
        self.assertTrue(any(e.startswith("malformed-weeks: budget.calendar") for e in prd_lint.lint(one)))

    def test_a_work_manifest_estimate_is_well_formed(self) -> None:
        shutil.copytree(SPEC, self.d, dirs_exist_ok=True)
        spec = self.d / "fx-api" / "docs" / "spec" / "INIT-FX-030" / "spec.md"
        man = spec.parent / "manifest.yaml"
        wm = json.loads(man.read_text(encoding="utf-8"))
        codes = lambda: [e.split(":")[0] for e in spec_lint.lint(spec)]
        before = codes()
        man.write_text(json.dumps(dict(wm, estimate={"weeks": 3, "calendar": "2027-W05–2027-W07"})))
        self.assertEqual(codes(), before)
        man.write_text(json.dumps(dict(wm, estimate={"weeks": 3, "days": 2})))
        self.assertIn("malformed-weeks", codes())


class Comparison(unittest.TestCase):
    """A programme: the meta repo (the PRD), the design repo (impact, solution, plan) and one service repo (its
    work-manifest), each a checkout with a forge remote."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.meta, self.design, self.api = (self.tmp / n for n in ("tst-meta", "tst-design", "tst-api"))
        for r in (self.meta, self.design, self.api):
            r.mkdir()
            git(r, "init", "-q")
            git(r, "remote", "add", "origin", f"https://github.com/acme/{r.name}.git")
        programme(self.meta, {"tst-design": "solution-design", "tst-api": "service"})
        paper(self.meta / "docs" / "prd" / f"{ID}.md", {"budget": {"weeks": 8, "decision": "PDC-01"}})
        self.today = datetime.date(2027, 2, 10)   # 2027-W06

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def line(self, gh: str | None = None, env: dict | None = None) -> str:
        env = {**(fake_gh(self.tmp, gh) if gh else {}), **(env or {})}
        with mock.patch.dict(os.environ, env):
            return pm.comparison_line(ID, "initiative", self.meta, self.today)

    MERGES = ("merged = {'initiative/INIT-TST-001': '2027-01-12T10:00:00Z', "
              "'initiative/INIT-TST-001-W1': '2027-02-02T09:00:00Z'}\n"
              "head = args[args.index('--head') + 1] if '--head' in args else ''\n"
              "print(json.dumps([{'mergedAt': merged[head]}] if head in merged else []))")

    def test_a_lane_with_no_estimate_reads_not_estimated(self) -> None:
        line = self.line(self.MERGES)
        self.assertTrue(line.startswith("appetite 8 wk · impact not estimated · solution not estimated · "
                                        "spec not estimated · plan not estimated · actual "), line)

    def test_every_lane_is_shown_and_a_mismatch_is_never_refused(self) -> None:
        paper(self.design / "docs" / "impact" / f"{ID}.md", {"estimate": {"weeks": 10}})
        paper(self.design / "docs" / "solution" / f"{ID}.md", {"estimate": {"weeks": 12, "calendar": "2027-W05–2027-W16"}})
        paper(self.design / "docs" / "plan" / f"{ID}.md", {"estimate": {"calendar": "2027-W05–2027-W14"}})
        man = self.api / "docs" / "spec" / ID / "manifest.yaml"
        man.parent.mkdir(parents=True)
        man.write_text(json.dumps({"estimate": {"weeks": 4}, "work": [{"wave": 1, "tasks": []}, {"wave": 2, "tasks": []}]}))
        self.assertEqual(self.line(self.MERGES),
                         "appetite 8 wk · impact 10 wk · solution 12 wk (2027-W05–2027-W16) · spec tst-api 4 wk · "
                         "plan 2027-W05–2027-W14 · actual 5 wk (2027-W02–2027-W06; tst-api W1 closed 2027-W05)")

    def test_the_closure_merge_ends_the_count(self) -> None:
        gh = self.MERGES.replace("'initiative/INIT-TST-001-W1'", "'initiative/INIT-TST-001-closure': "
                                 "'2027-01-28T09:00:00Z', 'initiative/INIT-TST-001-W1'")
        self.assertTrue(self.line(gh).endswith("actual 3 wk (2027-W02–2027-W04)"), self.line(gh))

    def test_before_the_prd_gate_merges_nothing_has_started(self) -> None:
        self.assertTrue(self.line("print('[]')").endswith("actual not started (the PRD gate has not merged)"))

    def test_with_no_forge_the_actual_is_not_checked_here(self) -> None:
        line = self.line(env={"PRAYOG_GOVERNOR": "ci", "PRAYOG_FORGE": ""})
        self.assertIn("actual NOT CHECKED HERE", line)
        git(self.meta, "remote", "remove", "origin")
        self.assertIn("actual NOT CHECKED HERE", self.line(self.MERGES))


if __name__ == "__main__":
    unittest.main()
