"""prayog check triage-item reads the triage record where it lives (walk 216, L14: T9, O28)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog import manifest as pm  # noqa: E402
from prayog.rules.papers import intake, triage  # noqa: E402
from support import codes, fake_gh, git  # noqa: E402

ID = "INIT-XXX-001"
MARKER = f"<!-- prayog-board: {ID} -->"
# the stored intake the triage comment carries below its stamp (contract intake): an initiative with one context part
STORED = (f"## intake\n\n**Title:** Fair fares\n**Labels:** `kind/initiative`\n\nthe ask\n\n{MARKER}\n\n"
          "## context\n\n### objective\nFares riders call fair (programme goal).\n\n## context-check\n\n"
          "| part | status |\n|---|---|\n| objective | given |\n| actors | missing |\n| facts | missing |\n"
          "| policies | missing |\n| glossary | missing |\n")
STAMP = {"contract-version": "3", "skill": "triage-item", "skill-version": "3.0.0-rc.9.2", "kind": "initiative",
         "repo": "acme/acme-meta", "role": "product-manager", "lane": "ops", "act": "triage", "actor": "pm-a",
         "actor-type": "human", "contributors": "none", "model": "n/a", "intake-digest": intake.digest(STORED),
         "context-check": "missing: actors, facts, policies, glossary"}


def comment(stamp: dict, stored: str = STORED) -> str:
    return "**Triage:** initiative.\n\n| Field | Value |\n|---|---|\n" + "".join(
        f"| {k} | {v} |\n" for k, v in stamp.items()) + "\n" + stored


def record(**over) -> dict:
    return {"repo": "acme/acme-meta", "number": 11, "body": f"the ask\n\n{MARKER}\n",
            "labels": ["kind/initiative"], "stamp": dict(STAMP), "comment": comment(STAMP), "stamps": 1} | over


class TriageRecord(unittest.TestCase):
    def test_a_clean_record_passes(self) -> None:
        self.assertEqual(triage.check_record(record(), ID, ROOT), [])

    def test_the_stamp_repo_is_owner_slash_name(self) -> None:
        errs = triage.check_record(record(stamp=STAMP | {"repo": "acme-meta"}), ID, ROOT)
        self.assertTrue(any(e.startswith("wrong-repo") and "owner/name" in e for e in errs), errs)

    def test_no_stamp_comment_is_refused(self) -> None:
        errs = triage.check_record(record(stamp={}, stamps=0), ID, ROOT)
        self.assertTrue(any(e.startswith("missing-stamp") for e in errs), errs)

    def test_the_kind_label_matches_the_stamp(self) -> None:
        for labels in ([], ["kind/bug"], ["kind/initiative", "kind/bug"]):
            with self.subTest(labels=labels):
                errs = triage.check_record(record(labels=labels), ID, ROOT)
                self.assertTrue(any(e.startswith("unlabelled-intake") for e in errs), errs)

    def test_an_attribute_outside_the_contract_is_refused(self) -> None:
        errs = triage.check_record(record(labels=["kind/initiative", "attr/speed"]), ID, ROOT)
        self.assertTrue(any(e.startswith("bad-label") for e in errs), errs)
        self.assertEqual(triage.check_record(record(labels=["kind/initiative", "attr/security"]), ID, ROOT), [])

    def test_a_stamp_of_another_skill_or_lane_is_refused(self) -> None:
        errs = triage.check_record(record(stamp=STAMP | {"lane": "pm"}), ID, ROOT)
        self.assertTrue(any(e.startswith("bad-stamp-lane") for e in errs), errs)

    def test_the_table_parser_reads_a_stamp_comment(self) -> None:
        self.assertEqual(pm.stamp_table(comment(STAMP)), STAMP)   # the context-check table below is not the stamp

    def test_the_stored_intake_in_the_comment_is_checked(self) -> None:
        """P1: the triage comment carries the stored intake; its digest and context check are the stamp's."""
        edited = comment(STAMP, STORED.replace("the ask", "another ask"))
        self.assertIn("intake-changed", codes(triage.check_record(record(comment=edited), ID, ROOT)))
        wrong = STAMP | {"context-check": "complete"}
        self.assertIn("bad-context-check", codes(triage.check_record(record(stamp=wrong), ID, ROOT)))
        self.assertIn("missing-section", codes(triage.check_record(record(comment=comment(STAMP, "")), ID, ROOT)))


class SameIntakeTest(unittest.TestCase):
    """/triage-item takes an issue link or intake text; both converge on the same intake: one issue carrying the
    kind label, the board marker and the stamp comment. The check reads that record, never how it arrived."""

    def records(self, iid: str) -> dict[str, dict]:
        marker = pm.contract()["board"]["marker"].format(key=iid)
        stored = f"## intake\n\n**Title:** Coupon dropped\n**Labels:** `kind/bug`\n\nCheckout drops the coupon.\n\n{marker}\n"
        stamp = STAMP | {"kind": "bug", "repo": "acme/shop-api", "role": "product-manager",
                         "intake-digest": intake.digest(stored), "context-check": "n/a"}
        return {
            # an issue link: the reporter's issue, the marker appended to its body as written
            "link": {"repo": "acme/shop-api", "number": 31, "labels": ["kind/bug"], "stamp": dict(stamp), "stamps": 1,
                     "comment": comment(stamp, stored), "body": f"Checkout drops the coupon on retry.\n\n{marker}\n"},
            # intake text: triage filed the issue from the person's text on the repo the triage question named
            "text": {"repo": "acme/shop-api", "number": 32, "labels": ["kind/bug"], "stamp": dict(stamp), "stamps": 1,
                     "comment": comment(stamp, stored),
                     "body": f"### What happened\nCheckout drops the coupon on retry.\n\n{marker}\n"},
        }

    def test_triage_from_an_issue_link_and_from_text_produce_the_same_intake(self) -> None:
        iid = "BUG-API-31"
        recs = self.records(iid)
        self.assertEqual(set(recs["link"]), set(recs["text"]))  # one record shape: nothing names the entry
        for entry, rec in recs.items():
            with self.subTest(entry=entry):
                self.assertEqual(triage.check_record(rec, iid, ROOT), [])
        # and each is refused the same way
        for change in ({"stamp": {}, "stamps": 0}, {"labels": []}, {"labels": ["kind/bug", "attr/speed"]},
                       {"stamp": STAMP | {"kind": "bug", "repo": "acme/shop-web"}}):
            with self.subTest(change=sorted(change)):
                link, text = (codes(triage.check_record(recs[e] | change, iid, ROOT)) for e in ("link", "text"))
                self.assertTrue(link)
                self.assertEqual(link, text)


QUESTION = """## Q1 — Which kind is this ask · round 1, 1 of 1

Which kind, attributes and id does this ask take?

**When:** the ask spans several services and needs a decision on what fair means before anything is built.

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | initiative INIT-XXX-001, no attributes | the outline and PRD path settle the open questions | slower to start |
| **B** | enhancement ENH-XXX-001, no attributes | starts at the spec | nobody decides what fair means |

**Example to paste:** An initiative: the ask needs a product decision before a spec.

**Recommendation:** A
**Why:** the open product question needs the outline and PRD path before any spec is written
**Rests on:** the ask spans several services [observed: the intake issue body]
**Decision:** triage — the product manager's

Reply **A**, **B**, or your own words. I'll wait.

<!-- meta
raiser: product-manager
blocks: true
round: 1
applies-to: 1
answer: A — initiative INIT-XXX-001, no attributes
answered-by: owner
-->
"""


def record_question(repo: Path, env: dict, make_folder: bool = True) -> subprocess.CompletedProcess:
    """The triage question recorded as the skill records it (prayog ask record into triage-questions)."""
    (repo / ".github" / "prayog").mkdir(parents=True, exist_ok=True)
    (repo / ".github" / "prayog" / "policy.json").write_text(json.dumps(
        {"item_ids": {"initiative": "INIT-{prog}-{nnn}"}, "programme_code": "XXX"}), encoding="utf-8")
    log = repo / "docs" / "intake" / ID / "questions.md"
    if make_folder:
        log.parent.mkdir(parents=True, exist_ok=True)
    person = {k: v for k, v in os.environ.items() if k not in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT")}
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ask", "record", str(log)], cwd=repo,
                          input=QUESTION, capture_output=True, text=True, env={**person, **env})


class TriageCheck(unittest.TestCase):
    def run_check(self, d: Path, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "check", "triage-item", ID,
                               "--repo", str(d)], capture_output=True, text=True,
                              env={**os.environ, **(env or {})})

    def test_a_repo_with_no_remote_and_no_local_intake_is_missing_its_triage(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            git(Path(d), "init", "-q")
            r = self.run_check(Path(d))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("missing-triage", r.stdout)

    def test_the_forge_record_is_read_and_a_plain_repo_name_fails(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "acme-meta"
            repo.mkdir()
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "pm-a")
            git(repo, "remote", "add", "origin", "https://github.com/acme/acme-meta.git")
            for stamp, code, want in ((STAMP | {"repo": "acme-meta"}, 1, "wrong-repo"),
                                      (STAMP, 1, "missing-log"), (STAMP, 0, "PASS")):
                if want == "PASS":
                    rec = record_question(repo, fake_gh(Path(d), "sys.exit(1)"))
                    self.assertEqual(rec.returncode, 0, rec.stdout + rec.stderr)
                issue = {"number": 11, "body": f"the ask {MARKER}", "labels": [{"name": "kind/initiative"}],
                         "repository": {"nameWithOwner": "acme/acme-meta"}}
                script = (f"if args[:2] == ['search', 'issues']:\n    print(json.dumps([{json.dumps(issue)}]))\n"
                          f"elif args[:2] == ['issue', 'view']:\n"
                          f"    print(json.dumps({{'comments': [{{'body': {comment(stamp)!r}}}]}}))\n"
                          f"else:\n    sys.exit(1)\n")
                with self.subTest(want=want):
                    r = self.run_check(repo, fake_gh(Path(d), script))
                    self.assertEqual(r.returncode, code, r.stdout)
                    self.assertIn(want, r.stdout)

    def test_triage_ends_with_its_commit_and_the_kind_graphs_next_step(self) -> None:
        """walk 2 (F12, F13): triage ended `Next: nothing for … — /triage-item pass` (its contract outcome is stop)
        and asked no commit of its uncommitted question log."""
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "acme-meta"
            repo.mkdir()
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "pm-a")
            git(repo, "remote", "add", "origin", "https://github.com/acme/acme-meta.git")
            rec = record_question(repo, fake_gh(Path(d), "sys.exit(1)"))
            self.assertEqual(rec.returncode, 0, rec.stdout + rec.stderr)
            issue = {"number": 11, "body": f"the ask {MARKER}", "labels": [{"name": "kind/initiative"}],
                     "repository": {"nameWithOwner": "acme/acme-meta"}}
            script = (f"if args[:2] == ['search', 'issues']:\n    print(json.dumps([{json.dumps(issue)}]))\n"
                      f"elif args[:2] == ['issue', 'view']:\n"
                      f"    print(json.dumps({{'comments': [{{'body': {comment(STAMP)!r}}}]}}))\n"
                      f"else:\n    sys.exit(1)\n")
            r = self.run_check(repo, fake_gh(Path(d), script))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn(f"Commit first: docs/intake/{ID}/questions.md (/commit-workspace)", r.stdout)
            self.assertIn(f"Next: /sync-board in acme-meta → /write-outline {ID} — /triage-item pass", r.stdout)

    def test_the_first_record_makes_the_logs_folder(self) -> None:
        """walk 1 (F6, F60): a first record into a folder not yet made failed "nothing in ? names the item's kind"
        (the stamp ran git inside the missing folder); a refused first record leaves no folder behind."""
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "acme-meta"
            repo.mkdir()
            git(repo, "init", "-q")
            git(repo, "config", "user.name", "pm-a")
            git(repo, "remote", "add", "origin", "https://github.com/acme/acme-meta.git")
            rec = record_question(repo, fake_gh(Path(d), "sys.exit(1)"), make_folder=False)
            self.assertEqual(rec.returncode, 0, rec.stdout + rec.stderr)
            self.assertTrue((repo / "docs" / "intake" / ID / "questions.md").is_file())

    def test_a_session_that_reads_no_forge_says_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            git(repo, "init", "-q")
            git(repo, "remote", "add", "origin", "https://github.com/acme/acme-meta.git")
            r = self.run_check(repo, {"PRAYOG_GOVERNOR": "test", "PRAYOG_FORGE": ""})
            self.assertEqual(r.returncode, pm.UNCHECKED_EXIT, r.stdout + r.stderr)
            self.assertIn("NOT CHECKED HERE", r.stdout)

    @unittest.skipIf(os.geteuid() == 0, "root enters any directory")
    def test_a_directory_beside_the_repo_it_may_not_enter_is_never_the_meta(self) -> None:
        """CI run 51032409856: the runner's /tmp holds other users' folders (systemd-private-*) beside the test's
        repo; looking for the meta's programme.json inside one raised PermissionError (Python 3.12's Path.is_file)
        and the check died with exit 1 and no output."""
        with tempfile.TemporaryDirectory() as d:
            locked, repo = Path(d) / "a-locked", Path(d) / "repo"
            (locked / ".prayog").mkdir(parents=True)
            (locked / pm.PROGRAMME_JSON).write_text("{}")
            repo.mkdir()
            git(repo, "init", "-q")
            git(repo, "remote", "add", "origin", "https://github.com/acme/acme-meta.git")
            locked.chmod(0)
            try:
                self.assertNotIn(locked, pm.beside(repo))
                self.assertIsNone(pm.programme_meta(repo))
                r = self.run_check(repo, {"PRAYOG_GOVERNOR": "test", "PRAYOG_FORGE": ""})
            finally:
                locked.chmod(0o700)   # so the temporary directory can be removed
            self.assertEqual(r.returncode, pm.UNCHECKED_EXIT, r.stdout + r.stderr)
            self.assertIn("NOT CHECKED HERE", r.stdout)


if __name__ == "__main__":
    unittest.main()
