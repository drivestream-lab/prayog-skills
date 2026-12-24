"""The objective (references/objective.md): the outline states it, every PRD candidate carries it word for word and a
rival meets it; the PM lane never names repos. The checks refuse structure only."""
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
from prayog.rules.papers import outline as outline_lint  # noqa: E402
from prayog.rules.papers import prd as prd_lint  # noqa: E402

OUTLINE = ROOT / "tests" / "fixtures" / "outline" / "outline" / "INIT-FX-010.md"
WITH_OUTLINE = ROOT / "tests" / "fixtures" / "prd" / "bad" / "scope-grew"   # docs/outline + candidate 1
RIVAL = ROOT / "tests" / "fixtures" / "readiness" / "good-candidate-2"      # candidates 1 and 2


def edit(path: Path, change, front: str = "") -> None:
    text = path.read_text(encoding="utf-8")
    if front:
        text = text.replace("---\n", "---\n" + front, 1)
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc, indent=2) + text[m.end(1):], encoding="utf-8")


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())

    def tearDown(self) -> None:
        shutil.rmtree(self.d)


class Outline(Base):
    def lint(self, change=lambda m: None, front: str = "") -> list[str]:
        p = self.d / "INIT-FX-010.md"
        shutil.copy(OUTLINE, p)
        edit(p, change, front)
        return outline_lint.lint(p)

    def refused(self, code: str, change, front: str = "") -> list[str]:
        errs = self.lint(change, front)
        self.assertTrue(any(e.startswith(code) for e in errs), errs)
        return errs

    def test_the_fixture_states_its_objective(self) -> None:
        self.assertEqual(self.lint(), [])

    def test_an_outline_without_an_objective_is_refused(self) -> None:
        self.refused("missing-objective", lambda m: m.pop("objective"))

    def test_another_kind_states_only_its_outcome_and_must_hold(self) -> None:
        def slim(m):
            m["objective"] = {k: m["objective"][k] for k in ("outcome", "must_hold")}
        self.assertEqual(self.lint(slim, front="kind: enhancement\n"), [])
        self.refused("missing-objective: objective has no measure", slim, front="kind: initiative\n")

    def test_a_programme_objective_not_stated_is_never_refused(self) -> None:
        self.assertEqual(self.lint(lambda m: m["objective"]["serves"].update(programme="not stated")), [])

    def test_a_must_hold_line_without_its_id_is_refused(self) -> None:
        self.refused("missing-objective: objective.must_hold",
                     lambda m: m["objective"].update(must_hold=[{"line": "keeps working"}]))

    def test_a_job_the_objective_does_not_serve_is_refused(self) -> None:
        self.refused("unserved-job", lambda m: m["objective"]["serves"].update(jobs=[]))

    def test_first_release_items_are_in_scope(self) -> None:
        self.refused("objective-outside-scope: objective.first_release_must",
                     lambda m: m["objective"].update(first_release_must=["SCP-09"]))

    def test_what_may_flex_is_in_scope_or_later(self) -> None:
        self.refused("objective-outside-scope: objective.may_flex",
                     lambda m: m["objective"].update(may_flex=["a thing nobody scoped"]))
        def later(m):
            m["scope"]["later"] = [{"what": "cross-device recall", "why": "waits", "settled_by": "brief"}]
            m["objective"]["may_flex"] = ["cross-device recall", "SCP-01"]
        self.assertEqual(self.lint(later), [])

    def test_the_chosen_shape_covers_the_first_release(self) -> None:
        def wider(m):
            m["scope"]["in"].append({"id": "SCP-02", "what": "clear the saved name", "settled_by": "brief"})
            m["objective"]["first_release_must"] = ["SCP-01", "SCP-02"]
        self.refused("shape-short-of-objective", wider)

    def test_a_question_targets_check_rows_and_objective_lines(self) -> None:
        self.assertEqual(self.lint(lambda m: m["questions"][0].update(targets=["C3", "OBJ-01"])), [])
        for bad in (["C3", "OBJ-07"], ["X9"], []):
            with self.subTest(targets=bad):
                self.refused("bad-target", lambda m: m["questions"][0].update(targets=bad))

    def test_the_old_checks_field_is_gone(self) -> None:
        def old(m):
            m["questions"][0]["checks"] = m["questions"][0].pop("targets")
        self.refused("bad-target: Q1 names no targets", old)

    def test_an_outline_assumption_has_no_id(self) -> None:
        self.refused("bad-manifest: assumption 'visitors return within 30 days' has an id",
                     lambda m: m["assumptions"][0].update(id="ASM-01"))

    def test_a_shape_that_names_repos_is_refused(self) -> None:
        self.refused("repos-in-pm-lane: shape 'browser-suggestions'",
                     lambda m: m["shapes"][1].update(repos=["fx-web"]))

    def test_a_budget_that_names_repos_is_refused(self) -> None:
        self.refused("repos-in-pm-lane: the budget", lambda m: m["budget"].update(repos=2))


class Prd(Base):
    def copy(self, src: Path) -> Path:
        shutil.copytree(src, self.d / "repo")
        return self.d / "repo"

    @staticmethod
    def changed(path: Path) -> list[str]:
        return [e for e in prd_lint.lint(path) if e.startswith("objective-changed")]

    def test_a_candidate_carries_the_outlines_objective(self) -> None:
        one = self.copy(WITH_OUTLINE) / "docs" / "prd" / "INIT-FX-010" / "1.md"
        self.assertEqual(self.changed(one), [])
        edit(one, lambda m: m["objective"].update(outcome="a narrower outcome"))
        self.assertTrue(any("not the outline's word for word" in e for e in self.changed(one)))

    def test_a_rival_meets_candidate_1s_objective(self) -> None:
        two = self.copy(RIVAL) / "docs" / "prd" / "INIT-FX-030" / "2.md"
        self.assertEqual(prd_lint.lint(two), [])
        edit(two, lambda m: m["objective"]["must_hold"].append({"id": "OBJ-02", "line": "a line of its own"}))
        self.assertTrue(any("candidate 2's objective is not candidate 1's" in e for e in self.changed(two)))

    def test_a_prd_without_an_objective_is_refused(self) -> None:
        two = self.copy(RIVAL) / "docs" / "prd" / "INIT-FX-030" / "2.md"
        edit(two, lambda m: m.pop("objective"))
        self.assertTrue(any(e.startswith("missing-objective") for e in prd_lint.lint(two)))

    def test_a_first_release_outside_the_prds_scope_is_refused(self) -> None:
        one = self.copy(RIVAL) / "docs" / "prd" / "INIT-FX-030" / "1.md"
        edit(one, lambda m: m["objective"].update(first_release_must=["SCP-77"]))
        self.assertTrue(any(e.startswith("objective-outside-scope") for e in prd_lint.lint(one)))


if __name__ == "__main__":
    unittest.main()
