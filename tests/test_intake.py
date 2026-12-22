"""The intake (contract artifact intake): the PM's text as /triage-item stores it — one format whether it is the
triage comment on a forge issue or the file docs/intake/{id}.md — with its digest and its context check. With no
forge remote the file is the record; on a forge /write-outline commits the comment's verbatim copy, and
prayog check write-outline recomputes its digest."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm  # noqa: E402
from prayog.commands import frontier  # noqa: E402
from prayog.rules.papers import intake as intake_lint  # noqa: E402
sys.path.insert(0, str(ROOT / "tests"))
from support import git  # noqa: E402

ID = "INIT-TST-001"
STORED = f"""## intake

**Title:** Allocate a driver to every ride request
**Labels:** `kind/initiative`

Riders wait too long for a driver at peak.

<!-- prayog-board: {ID} -->

## context

### objective
Every rider is matched within two minutes (programme goal 2027).

### actors
Riders; drivers; the dispatch desk.

### facts
Peak waits average nine minutes (dispatch log, March).

### policies
A driver is never assigned two rides at once.

### glossary
Match — a driver accepted the ride.

## context-check

| part | status |
|---|---|
| objective | given |
| actors | given |
| facts | given |
| policies | given |
| glossary | given |
"""


def stamped(stored: str, kind: str = "initiative", **over) -> str:
    fm = {"contract-version": "3", "skill": "triage-item", "skill-version": "3.0.0-rc.9.2", "kind": kind,
          "repo": "tst-meta", "role": "product-manager", "lane": "ops", "act": "triage", "actor": "tester",
          "actor-type": "human", "intake-digest": intake_lint.digest(stored),
          "context-check": intake_lint.check_line(intake_lint.context_check(stored, kind))} | over
    return "---\n" + "".join(f"{k}: {v}\n" for k, v in fm.items()) + f"---\n# {ID}\n\nKind {kind}, no attributes.\n\n" + stored


class IntakeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name) / "tst-meta"
        (self.repo / "docs" / "intake").mkdir(parents=True)
        (self.repo / ".github" / "prayog").mkdir(parents=True)
        (self.repo / ".github" / "prayog" / "policy.json").write_text(json.dumps({"programme_code": "TST"}))
        git(self.repo, "init", "-q", "-b", "develop")
        self.path = self.repo / "docs" / "intake" / f"{ID}.md"
        pm.warnings()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def lint(self, text: str) -> list[str]:
        self.path.write_text(text)
        return intake_lint.lint(self.path)

    def codes(self, text: str) -> set[str]:
        return {e.split(":")[0] for e in self.lint(text)}

    def test_a_clean_intake_passes(self) -> None:
        self.assertEqual(self.lint(stamped(STORED)), [])
        self.assertEqual(pm.warnings(), [])

    def test_a_repo_with_a_remote_keeps_the_intake_as_a_file(self) -> None:
        git(self.repo, "remote", "add", "origin", "https://example.invalid/tst-meta.git")
        self.assertEqual(self.lint(stamped(STORED)), [])

    def test_the_marker_and_the_kind_label_are_refused_missing(self) -> None:
        self.assertIn("unmarked-intake", self.codes(stamped(STORED.replace(f"<!-- prayog-board: {ID} -->", ""))))
        self.assertIn("unlabelled-intake", self.codes(stamped(STORED.replace("`kind/initiative`", "`attr/security`"))))

    def test_an_intake_stamped_by_another_skill_fails(self) -> None:
        self.assertIn("bad-stamp-lane", self.codes(stamped(STORED, skill="write-outline")))

    def test_a_changed_intake_is_refused(self) -> None:
        text = stamped(STORED).replace("nine minutes", "twelve minutes")
        self.assertIn("intake-changed", self.codes(text))
        self.assertIn("intake-changed", self.codes(stamped(STORED, **{"intake-digest": "sha256:0"})))

    def test_a_missing_context_part_is_warned_never_refused(self) -> None:
        thin = STORED.replace("### glossary\nMatch — a driver accepted the ride.\n\n", "").replace(
            "| glossary | given |", "| glossary | missing |")
        self.assertEqual(self.lint(stamped(thin)), [])
        self.assertTrue(any(w.startswith("context-missing") and "glossary" in w for w in pm.warnings()))
        self.assertIn("missing: glossary", stamped(thin))

    def test_a_context_check_that_is_not_the_contexts_is_refused(self) -> None:
        self.assertIn("bad-context-check", self.codes(stamped(STORED, **{"context-check": "complete-ish"})))
        self.assertIn("bad-context-check", self.codes(stamped(STORED.replace("| actors | given |", "| actors | missing |"))))
        self.assertIn("bad-context-check", self.codes(stamped(STORED.replace("### glossary", "### roadmap"))))

    def test_an_initiative_without_its_context_sections_is_refused(self) -> None:
        bare = STORED.split("## context", 1)[0]
        self.assertIn("missing-section", self.codes(stamped(bare)))

    def test_a_kind_without_context_needs_none(self) -> None:
        bug = STORED.split("## context", 1)[0].replace("`kind/initiative`", "`kind/bug`").replace(ID, "BUG-TST-7")
        path = self.repo / "docs" / "intake" / "BUG-TST-7.md"
        path.write_text(stamped(bug, kind="bug"))
        self.assertEqual([e for e in intake_lint.lint(path) if not e.startswith("bad-id")], [])
        self.assertIn("context-check: n/a", path.read_text())
        self.assertEqual(pm.warnings(), [])

    def test_the_check_refuses_a_missing_or_recommitted_intake(self) -> None:
        self.assertEqual([e.split(":")[0] for e in intake_lint.copy_problems(self.repo, ID)], ["missing-intake"])
        self.path.write_text(stamped(STORED))
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "intake")
        self.assertEqual(intake_lint.copy_problems(self.repo, ID), [])
        self.path.write_text(stamped(STORED.replace("nine", "ten")).replace(
            intake_lint.digest(STORED), intake_lint.digest(STORED.replace("nine", "ten"))))
        git(self.repo, "commit", "-qam", "edit the intake")
        self.assertIn("intake-changed", [e.split(":")[0] for e in intake_lint.copy_problems(self.repo, ID)])

    def test_prayog_stamp_computes_the_digest_and_the_context_check(self) -> None:
        import os
        import subprocess
        self.path.write_text(stamped(STORED))
        env = {k: v for k, v in os.environ.items() if k not in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT",
                                                                 "PRAYOG_GOVERNOR")}
        r = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "stamp", "--repo", str(self.repo),
                            "--intake", str(self.path), "--kind", "initiative"], capture_output=True, text=True, env=env)
        self.assertIn(f"intake-digest: {intake_lint.digest(STORED)}", r.stdout, r.stdout + r.stderr)
        self.assertIn("context-check: complete", r.stdout)

    def test_the_walk_reads_the_kind_from_the_intake_and_names_the_outline(self) -> None:
        self.path.write_text(stamped(STORED))
        fr = frontier.Frontier(self.repo, ID).run()
        self.assertEqual(fr.get("kind"), "initiative", fr)
        text = frontier.render(fr)
        # /triage-item produces the intake (steps.triage-item.produces): uncommitted, it is committed first
        self.assertIn("- Commit first: /triage-item changed docs/intake/", text)
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "triage")
        text = frontier.render(frontier.Frontier(self.repo, ID).run())
        self.assertIn(f"- Run /write-outline {ID}", text)
        self.assertIn("- Done in the ops lane: /triage-item.", text)  # the lane before, closed in one line


if __name__ == "__main__":
    unittest.main()
