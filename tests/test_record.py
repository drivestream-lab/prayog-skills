"""record writes one run file, and for a paper with a status its item-record file."""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

PROGRAMME = '''
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
'''

STDIN = {
    "skill": "write-requirements",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "answered_from_context": 0,
    "seconds": 1,
    "cost": None,
    "caused_by": None,
    "journey": {
        "member": {
            "first": "REQ-01",
            "first alone": "nothing",
            "when something changes": "REQ-02",
            "when something changes alone": "nothing",
            "when it is late": "REQ-03",
            "when it is late alone": "nothing",
            "when it is not known": "RUL-04",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-02",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-05",
            "when a limit is broken after launch alone": "nothing",
        },
        "staff": {
            "first": "REQ-04",
            "first alone": "nothing",
            "when something changes": "REQ-04",
            "when something changes alone": "nothing",
            "when it is late": "RUL-10",
            "when it is late alone": "nothing",
            "when it is not known": "design",
            "when it is not known alone": "nothing",
            "when it ends": "REQ-04",
            "when it ends alone": "nothing",
            "when a limit is broken after launch": "REQ-06",
            "when a limit is broken after launch alone": "nothing",
        },
    },
}


class RecordWrites(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", item / "prd.md")
        (item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.prd = item / "prd.md"

    def tearDown(self):
        self.tmp.cleanup()

    def run_record(self, argv, stdin=""):
        out, err = io.StringIO(stdin), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(io.StringIO()), redirect_stderr(err):
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        return code, err.getvalue()

    def test_record_writes_a_run_and_the_item_file(self):
        code, err = self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.assertEqual(code, 0, err)
        runs = list((self.root / "runs").rglob("*.json"))
        self.assertEqual(len(runs), 1)
        data = json.loads(runs[0].read_text())
        self.assertEqual(data["paper"], "prd")
        self.assertEqual(data["item"], "INIT-LIB-001")
        records = list((self.root / "items" / "INIT-LIB-001" / "record").glob("*.json"))
        names = {p.name for p in records}
        self.assertIn("item.json", names)
        paper_files = [p for p in records if p.name != "item.json"]
        self.assertEqual(len(paper_files), 1)
        held = json.loads(paper_files[0].read_text())
        self.assertEqual(held["status"], "in-review")

    def test_two_runs_write_two_files(self):
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        runs = list((self.root / "runs").rglob("*.json"))
        self.assertEqual(len(runs), 2)

    def test_override_lets_next_offer_one_more_round(self):
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        code, err = self.run_record(["record", str(review), "--override", "sponsor asked for one more round"])
        self.assertEqual(code, 0, err)
        out = io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["next", "INIT-LIB-001", "--json"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["skill"], "write-requirements")

    def test_an_override_on_the_brief_does_not_reopen_the_prd(self):
        brief = self.prd.parent / "brief.md"
        (self.prd.parent / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Appetite\n- **Attribute:** BRF-J05\n"
            "- **Weight:** must fix\n- **Quote:** \"6 weeks\"\n- **Why:** Too small.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        text = brief.read_text().replace('status = "approved"', 'status = "in-review"')
        brief.write_text(text, encoding="utf-8")
        (self.prd.parent / "prd.md").unlink()
        code, err = self.run_record(["record", str(brief), "--override", "one more brief round"])
        self.assertEqual(code, 0, err)
        (self.prd.parent / "prd.md").write_text(
            (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(), encoding="utf-8",
        )
        (self.prd.parent / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        brief.write_text(
            brief.read_text().replace('status = "in-review"', 'status = "approved"'),
            encoding="utf-8",
        )
        (self.prd.parent / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 2\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        out = io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(io.StringIO()):
                code = main(["next", "INIT-LIB-001", "--json"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0)
        data = json.loads(out.getvalue())
        self.assertEqual(data["stopped"], "review_rounds")

    def test_the_first_run_of_a_second_item_is_round_one(self):
        other = self.root / "items" / "INIT-LIB-002"
        other.mkdir()
        shutil.copy(self.prd.parent / "brief.md", other / "brief.md")
        text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text()
        text = text.replace("INIT-LIB-001", "INIT-LIB-002")
        (other / "prd.md").write_text(text, encoding="utf-8")
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        code, err = self.run_record(["record", str(other / "prd.md")], json.dumps(STDIN))
        self.assertEqual(code, 0, err)
        rounds = []
        for path in (self.root / "runs").rglob("*.json"):
            data = json.loads(path.read_text())
            if data.get("item") == "INIT-LIB-002":
                rounds.append(data["round"])
        self.assertEqual(rounds, [1])

    def test_an_unknown_outcome_is_refused(self):
        bad = dict(STDIN)
        bad["outcome"] = "banana"
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_empty_override_is_refused(self):
        code, err = self.run_record(["record", str(self.prd), "--override", ""])
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_stdin_that_is_not_an_object_is_refused(self):
        code, err = self.run_record(["record", str(self.prd)], "3")
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_stdin_missing_a_field_is_refused(self):
        bad = dict(STDIN)
        del bad["must_fix"]
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_stdin_missing_any_needed_field_is_refused(self):
        for key in STDIN:
            bad = dict(STDIN)
            del bad[key]
            code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
            if key in ("answered_from_context", "journey"):
                # journey is needed on the first run of a paper whose format asks for it;
                # this loop has already recorded once, so a later run may omit it.
                self.assertEqual(code, 0, err)
                continue
            self.assertEqual(code, 2, key)
            self.assertIn("refused", err, key)

    def test_a_paper_outside_the_repo_is_refused(self):
        outside = Path(self.tmp.name).parent / "outside-prd.md"
        try:
            outside.write_text(self.prd.read_text(), encoding="utf-8")
            code, err = self.run_record(["record", str(outside)], json.dumps(STDIN))
            self.assertEqual(code, 2)
            self.assertIn("refused", err)
        finally:
            if outside.exists():
                outside.unlink()

    def test_record_json_prints_the_run_path(self):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                sys.stdin = io.StringIO(json.dumps(STDIN))
                try:
                    code = main(["record", str(self.prd), "--json"])
                finally:
                    sys.stdin = sys.__stdin__
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0, err.getvalue())
        data = json.loads(out.getvalue())
        self.assertIn("path", data)

    def test_a_rejected_recommendation_is_counted_by_option_letter(self):
        text = self.prd.read_text()
        if "## Open questions" not in text:
            text += (
                "\n## Open questions\n\n### OPQ-01 Limit?\n- **Owner:** Head\n"
                "- **Options:** (a) Two. (b) Three.\n- **Recommendation:** (a) Two.\n"
                "- **Answer:** (b) Three.\n"
            )
        else:
            text = text.replace("- **Answer:**", "- **Answer:** (b) other. Old:")
        self.prd.write_text(text, encoding="utf-8")
        # Use a draft-like paper that check need not pass; record only reads.
        paper = self.prd.parent / "prd.md"
        paper.write_text(
            '+++\npaper = "prd"\nformat = 1\nid = "INIT-LIB-001"\nstatus = "draft"\n'
            'brief = "brief.md"\nauthor = "Product manager"\n+++\n\n'
            "## Open questions\n\n### OPQ-01 Limit?\n- **Owner:** Head\n"
            "- **Options:** (a) Two. (b) Three.\n- **Recommendation:** (a) Two.\n"
            "- **Answer:** (b) Three.\n",
            encoding="utf-8",
        )
        sent = dict(STDIN)
        sent["journey"] = {
            "member": {
                "first": "design",
                "first alone": "nothing",
                "when something changes": "design",
                "when something changes alone": "nothing",
                "when it is late": "design",
                "when it is late alone": "nothing",
                "when it is not known": "design",
                "when it is not known alone": "nothing",
                "when it ends": "design",
                "when it ends alone": "nothing",
                "when a limit is broken after launch": "design",
                "when a limit is broken after launch alone": "nothing",
            }
        }
        code, err = self.run_record(["record", str(paper)], json.dumps(sent))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertEqual(data["recommendations_rejected"], 1)

    def test_the_run_record_holds_the_prd_shape(self):
        code, err = self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        for key in (
            "at", "skill", "release", "model", "actor", "environment", "item", "repo",
            "paper", "round", "inputs", "outcome", "must_fix", "notes", "questions",
            "answered_from_context", "recommendations_rejected", "seconds", "cost",
            "caused_by", "role", "override",
        ):
            self.assertIn(key, data)
        self.assertEqual(data["role"], "product")
        self.assertEqual(data["release"], "4.0.0-scratch.1")
        self.assertEqual(data["round"], 1)
        self.assertIsNone(data["must_fix"])
        self.assertIsNone(data["notes"])
        self.assertEqual(data["questions"], 2)
        self.assertIsNone(data["environment"])
        self.assertTrue(any("brief.md" in p for p in data["inputs"]))
        item_path = self.root / "items" / "INIT-LIB-001" / "record" / "item.json"
        item = json.loads(item_path.read_text())
        self.assertEqual(item["id"], "INIT-LIB-001")
        before = item_path.read_bytes()
        stamp = item_path.stat().st_mtime_ns
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.assertEqual(item_path.read_bytes(), before)
        self.assertEqual(item_path.stat().st_mtime_ns, stamp)

    def test_a_review_writes_no_item_record_file(self):
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        payload = dict(STDIN)
        payload["skill"] = "review-paper"
        code, err = self.run_record(["record", str(review)], json.dumps(payload))
        self.assertEqual(code, 0, err)
        rec = self.root / "items" / "INIT-LIB-001" / "record"
        if rec.exists():
            names = {p.name for p in rec.glob("*.json")}
            self.assertFalse(any("review" in n for n in names))
        data = json.loads(sorted((self.root / "runs").rglob("*.json"))[-1].read_text())
        self.assertEqual(data["role"], "reviewer")
        self.assertEqual(data["round"], 1)
        self.assertTrue(any("brief.md" in p for p in data["inputs"]))

    def test_a_review_with_a_status_still_writes_no_item_record_file(self):
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\nstatus = "complete"\n'
            'id = "INIT-LIB-001"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        payload = dict(STDIN)
        payload["skill"] = "review-paper"
        code, err = self.run_record(["record", str(review)], json.dumps(payload))
        self.assertEqual(code, 0, err)
        rec = self.root / "items" / "INIT-LIB-001" / "record"
        if rec.exists():
            names = {p.name for p in rec.glob("*.json")}
            self.assertFalse(any("review" in n for n in names))

    def test_record_on_a_context_file_writes_only_a_run_file(self):
        context = self.root / "context" / "programme.md"
        payload = dict(STDIN)
        payload["skill"] = "review-paper"
        code, err = self.run_record(["record", str(context)], json.dumps(payload))
        self.assertEqual(code, 0, err)
        runs = list((self.root / "runs").rglob("*.json"))
        self.assertEqual(len(runs), 1)
        self.assertFalse((self.root / "items" / "INIT-LIB-001" / "record").exists())

    def test_a_second_writer_run_before_any_review_is_still_round_one(self):
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        rounds = [
            json.loads(path.read_text())["round"]
            for path in (self.root / "runs").rglob("*.json")
        ]
        self.assertEqual(rounds, [1, 1])

    def test_the_fix_after_a_send_back_is_round_two(self):
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Missing party\n- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** Staff.\n- **Why:** The member is missing.\n- **Status:** open\n",
            encoding="utf-8",
        )
        code, err = self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertEqual(data["round"], 2)

    def test_an_approval_carries_the_round_that_passed(self):
        self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        text = self.prd.read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "approved"',
        )
        self.prd.write_text(text, encoding="utf-8")
        code, err = self.run_record(["record", str(self.prd)], json.dumps(STDIN))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertEqual(data["round"], 1)

    def test_record_ignores_the_counts_a_writer_sends(self):
        sent = dict(STDIN)
        sent["must_fix"] = 6
        sent["notes"] = 4
        sent["questions"] = 9
        code, err = self.run_record(["record", str(self.prd)], json.dumps(sent))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertIsNone(data["must_fix"])
        self.assertIsNone(data["notes"])
        self.assertEqual(data["questions"], 2)

    def test_record_counts_open_must_fix_and_notes_on_a_review(self):
        review = self.prd.parent / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Open must fix\n- **Attribute:** PRD-J03\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** Missing party.\n"
            "- **Status:** open\n\n"
            "### FND-02 Fixed must fix\n- **Attribute:** PRD-J05\n"
            "- **Weight:** must fix\n- **Quote:** \"15 minutes\"\n- **Why:** Was open.\n"
            "- **Status:** fixed\n\n"
            "### FND-03 A note\n- **Attribute:** PRD-J07\n"
            "- **Weight:** note\n- **Quote:** \"How many\"\n- **Why:** Context already answers.\n"
            "- **Status:** open\n",
            encoding="utf-8",
        )
        sent = dict(STDIN)
        sent["skill"] = "review-paper"
        sent["must_fix"] = 0
        sent["notes"] = 0
        sent["questions"] = 3
        code, err = self.run_record(["record", str(review)], json.dumps(sent))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertEqual(data["must_fix"], 1)
        self.assertEqual(data["notes"], 1)
        self.assertIsNone(data["questions"])

    def test_must_fix_as_text_is_refused(self):
        bad = dict(STDIN)
        bad["must_fix"] = "0"
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_questions_as_text_is_refused(self):
        bad = dict(STDIN)
        bad["questions"] = "none"
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_notes_as_a_sentence_is_refused(self):
        bad = dict(STDIN)
        bad["notes"] = "two notes"
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_answered_from_context_as_a_list_is_refused(self):
        bad = dict(STDIN)
        bad["answered_from_context"] = ["FND-01"]
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_seconds_as_text_is_refused(self):
        bad = dict(STDIN)
        bad["seconds"] = "12"
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_cost_as_text_is_refused(self):
        bad = dict(STDIN)
        bad["cost"] = "free"
        code, err = self.run_record(["record", str(self.prd)], json.dumps(bad))
        self.assertEqual(code, 2)
        self.assertIn("refused", err)

    def test_seconds_and_cost_may_be_null(self):
        payload = dict(STDIN)
        payload["seconds"] = None
        payload["cost"] = None
        code, err = self.run_record(["record", str(self.prd)], json.dumps(payload))
        self.assertEqual(code, 0, err)
        data = json.loads(next((self.root / "runs").rglob("*.json")).read_text())
        self.assertIsNone(data["seconds"])
        self.assertIsNone(data["cost"])


if __name__ == "__main__":
    unittest.main()
