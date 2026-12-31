"""Step 1.18: the brief states results, the PRD states behaviour, papers hold roles."""
import io
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
from prayog.cli import main  # noqa: E402
from score_shape import score as score_shape  # noqa: E402

PROGRAMME = """
programme = "LIB"
release = "4.0.0-scratch.1"

[roles]
sponsor = ["asha"]
product = ["asha", "agent"]
reviewer = ["ravi", "agent"]
approver = ["ravi"]

[limits]
review_rounds = 2
"""

STDIN = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 0,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

NEW_ATTRS = {
    "BRF-M43", "BRF-M44", "BRF-M45", "BRF-M46", "BRF-M47", "BRF-M48", "BRF-M49",
    "BRF-J17", "BRF-J18", "BRF-J19", "BRF-J20",
    "PRD-M42", "PRD-M43", "PRD-M44", "PRD-M45", "PRD-M46", "PRD-M47",
    "PRD-J21",
}

JUDGEMENT = (
    "tests/carried/brief/cases/brief-behaviour-open-clean.toml",
    "tests/carried/brief/cases/brief-target-as-behaviour.toml",
    "tests/carried/brief/cases/brief-behaviour-weaker.toml",
    "tests/carried/brief/cases/brief-expectation-repeats-behaviour.toml",
    "tests/carried/brief/cases/brief-target-invites-opposite.toml",
    "tests/carried/prd/cases/prd-behaviour-weakened.toml",
    "tests/carried/prd/cases/prd-behaviour-narrowed.toml",
    "tests/carried/prd/cases/prd-carries-not-said.toml",
    "tests/carried/prd/cases/prd-behaviour-clean.toml",
    "tests/carried/prd/cases/prd-silent-late-or-end.toml",
    "evals/product/check-brief-faulty-mend.toml",
    "tests/carried/brief/cases/brief-none-from-know-of-none.toml",
)

MECHANICAL = {
    "evals/brief/cases/brief-behaviour-no-says.toml": "BRF-M44",
    "evals/brief/cases/brief-not-known-no-finds.toml": "BRF-M46",
    "evals/brief/cases/brief-approved-not-known-target.toml": "BRF-M47",
    "evals/brief/cases/brief-approved-not-known-fact-no-risk.toml": "BRF-M48",
    "evals/brief/cases/brief-decided-by-name.toml": "BRF-M38",
    "evals/brief/cases/brief-passed-on-agent.toml": "BRF-M38",
    "evals/brief/cases/brief-agent-passed-on.toml": "BRF-M38",
    "evals/prd/cases/prd-behaviour-uncarried.toml": "PRD-M42",
    "evals/prd/cases/prd-carries-unknown.toml": "PRD-M43",
    "evals/prd/cases/prd-not-known-no-finds.toml": "PRD-M45",
    "evals/prd/cases/prd-decided-by-name.toml": "PRD-M40",
    "evals/prd/cases/prd-rule-carries-unknown.toml": "PRD-M44",
    "evals/prd/cases/prd-approved-not-known-target.toml": "PRD-M46",
    "evals/prd/cases/prd-approved-not-known-fact-no-risk.toml": "PRD-M47",
    "evals/context/cases/context-decided-by-name.toml": "CTX-M10",
}

DECIDED = re.compile(
    r"^(sponsor|product|reviewer|approver), (by a person|by an agent), \d{4}-\d{2}-\d{2}"
    r"(, passed on by (sponsor|product|reviewer|approver))?$"
)
NAMES = ("asha", "ravi")


class ResultsAndBehaviourFormats(unittest.TestCase):
    def test_each_new_attribute_is_in_its_format(self):
        found = {a["id"] for name in formats.names() for a in formats.load(name)["attribute"]}
        self.assertTrue(NEW_ATTRS <= found, sorted(NEW_ATTRS - found))

    def test_the_brief_header_has_no_sponsor_key(self):
        fields = next(a["fields"] for a in formats.load("brief")["attribute"] if a["id"] == "BRF-G01")
        self.assertNotIn("sponsor", fields)

    def test_the_brief_has_the_behaviour_section(self):
        keys = {sec["key"] for sec in formats.load("brief")["section"]}
        self.assertIn("behaviour", keys)
        section = next(sec for sec in formats.load("brief")["section"] if sec["key"] == "behaviour")
        self.assertEqual(section["title"], "Behaviour for the PRD")
        self.assertEqual(section["fields"], ["Says", "Source", "About", "Replaced"])

    def test_j01_asks_only_for_what_is_counted_the_target_and_by_when(self):
        text = next(a["statement"] for a in formats.load("brief")["attribute"] if a["id"] == "BRF-J01")
        self.assertIn("what is counted", text.lower())
        self.assertIn("the target", text.lower())
        self.assertIn("by when", text.lower())
        self.assertIn("nothing else", text.lower())

    def test_j09_counts_behaviour_as_a_place(self):
        text = next(a["statement"] for a in formats.load("brief")["attribute"] if a["id"] == "BRF-J09")
        self.assertIn("behaviour", text.lower())

    def test_decided_by_takes_roles_and_refuses_a_name(self):
        for kind, code in (("brief", "BRF-M38"), ("prd", "PRD-M40")):
            pattern = re.compile(next(a["pattern"] for a in formats.load(kind)["attribute"] if a["id"] == code))
            for line in (
                "sponsor, by a person, 2026-12-28",
                "product, by an agent, 2026-12-27",
                "sponsor, by a person, 2026-12-28, passed on by product",
            ):
                with self.subTest(kind=kind, line=line):
                    self.assertIsNotNone(pattern.search(line), line)
            for line in (
                "sponsor, asha, 2026-12-28",
                "sponsor, by a person, 2026-12-28, passed on by product, by an agent",
                "sponsor, by an agent, 2026-12-28, passed on by product",
            ):
                with self.subTest(kind=kind, line=line):
                    self.assertIsNone(pattern.search(line), line)

    def test_approval_refuses_not_known_on_each_kind_but_fact(self):
        kinds = ("choice", "target", "limit", "money", "personal-data")
        base = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        for kind in kinds:
            question = (
                "\n## Open questions\n\n"
                "### OPQ-01 A point the owner does not know\n"
                "- **Owner:** sponsor\n"
                f"- **Kind:** {kind}\n"
                "- **Options:** (a) One way. (b) Another way.\n"
                "- **Weighing:**\n"
                "  (a) Gives: one result. Costs: one cost. Example: one case.\n"
                "  (b) Gives: another result. Costs: another cost. Example: another case.\n"
                "- **Recommendation:** (a) One way.\n"
                "- **Reason:** The owner did not know.\n"
                "- **Answer:** I don't know.\n"
                "- **Source:** owner\n"
                "- **Decided by:** sponsor, by a person, 2026-12-28\n"
                "- **Status:** not-known\n"
                "- **Finds out:** sponsor\n"
            )
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp) / "w"
                plant.plant(ROOT / "evals/product/check-brief-sound.toml", folder)
                path = folder / "items" / "INIT-LIB-001" / "brief.md"
                path.write_text(base + question, encoding="utf-8")
                self.assertIn("BRF-M47", {f.code for f in checker.check(path)})

    def test_mechanical_cases_give_their_own_code(self):
        for name, code in MECHANICAL.items():
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual({f.code for f in checker.check(target)}, {code})

    def test_judgement_cases_pass_the_command_clean(self):
        for name in JUDGEMENT:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [], name)

    def test_no_sample_or_case_holds_a_persons_name(self):
        roots = [ROOT / "evals", ROOT / "examples", ROOT / "tests" / "fixtures"]
        for root in roots:
            for path in root.rglob("*"):
                if not path.is_file() or "held" in path.parts:
                    continue
                if path.suffix not in {".md", ".toml"}:
                    continue
                text = path.read_text(encoding="utf-8")
                for name in NAMES:
                    with self.subTest(path=str(path.relative_to(ROOT)), name=name):
                        if path.name == "prayog.toml" or path.name.endswith("prayog.toml"):
                            continue
                        if path.name in {
                            "brief-decided-by-name.toml",
                            "prd-decided-by-name.toml",
                            "context-decided-by-name.toml",
                            "brief-name-in-brought.toml",
                        }:
                            continue
                        self.assertNotRegex(text, rf"\b{name}\b")


class BehaviourRecord(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        self.original = self.brief.read_text(encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def run_cmd(self, argv, stdin=""):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                old = sys.stdin
                sys.stdin = io.StringIO(stdin)
                try:
                    code = main(argv)
                finally:
                    sys.stdin = old
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def record(self):
        return self.run_cmd(["record", str(self.brief)], json.dumps(STDIN))

    def test_a_behaviour_item_that_vanishes_is_reported(self):
        self.assertIn("BHV-01", self.original)
        self.record()
        text = re.sub(r"\n## Behaviour for the PRD\n.*", "\n", self.original, flags=re.S)
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)
        self.assertIn("BHV-01", out + err)

    def test_a_behaviour_item_whose_words_change_is_reported(self):
        self.record()
        text = self.original.replace(
            "When staff move a booking, the member is told.",
            "Staff may tell the member.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_a_behaviour_changed_through_a_confirmed_question_is_not_lost(self):
        self.record()
        text = self.original.replace(
            "- **Says:** When staff move a booking, the member is told.\n"
            "- **Source:** intake\n",
            "- **Says:** When staff move a booking, the member is told within 1 minute.\n"
            "- **Source:** OPQ-01\n",
        )
        if "## Open questions" not in text:
            text += (
                "\n## Open questions\n\n"
                "### OPQ-01 How soon staff release a room\n"
                "- **Owner:** sponsor\n- **Kind:** choice\n"
                "- **Options:** (a) Within 15 minutes. (b) By hand, with no clock.\n"
                "- **Weighing:**\n"
                "  (a) Gives: the room comes back sooner. Costs: staff watch the clock. Example: released at 10:15.\n"
                "  (b) Gives: staff keep today's habit. Costs: a room may sit empty. Example: released when staff next look.\n"
                "- **Recommendation:** (a) Within 15 minutes.\n"
                "- **Reason:** The owner changed the behaviour.\n"
                "- **Answer:** (a) Within 15 minutes.\n"
                "- **Source:** owner\n"
                "- **Decided by:** sponsor, by a person, 2026-12-28\n"
                "- **Status:** confirmed\n"
            )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)

    def test_unchanged_behaviour_after_two_runs_is_not_lost(self):
        self.record()
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)


class NotKnownNext(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"

    def tearDown(self):
        self.tmp.cleanup()

    def test_next_does_not_offer_a_not_known_question_for_confirmation(self):
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace('status = "approved"', 'status = "in-review"')
        text += (
            "\n## Open questions\n\n"
            "### OPQ-01 How many rooms sit empty today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Options:** (a) 22 in 100. (b) Not known.\n"
            "- **Weighing:**\n"
            "  (a) Gives: the sum can use today's number. Costs: none. Example: 22 in 100.\n"
            "  (b) Gives: the paper says it is not known. Costs: the sum waits. Example: not known.\n"
            "- **Recommendation:** (b) Not known.\n"
            "- **Reason:** The owner said they do not know.\n"
            "- **Answer:** I don't know.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
            "- **Finds out:** sponsor\n"
        )
        self.brief.write_text(text, encoding="utf-8")
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(["next", "INIT-LIB-001", "--json"])
        finally:
            os.chdir(cwd)
        self.assertEqual(code, 0, err.getvalue())
        data = json.loads(out.getvalue())
        blob = json.dumps({"unconfirmed": data.get("unconfirmed"), "confirm": data.get("confirm")})
        self.assertNotIn("OPQ-01", blob)


class ResultsAndBehaviourSkills(unittest.TestCase):
    def test_review_paper_raises_nothing_in_a_brief_for_a_missing_behaviour_case(self):
        text = (ROOT / "skills/review-paper/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("behaviour", text)
        self.assertIn("note", text)
        self.assertIn("strength", text)

    def test_writers_are_short_ordered_steps(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=name):
                self.assertRegex(text, r"(?m)^1\. ")
                self.assertIn("not-known", text)
                self.assertIn("by a person", text)
                self.assertIn("a paper holds no person's name", text.lower())

    def test_shape_item_asks_how_reaching_a_target_could_make_people_do_the_opposite(self):
        text = (ROOT / "skills/shape-item/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("opposite", text)
        self.assertIn("bet", text)

    def test_write_requirements_follows_one_case_over_time(self):
        # H13 of step 1.22: the moments live in the format, and the skill lists them no more.
        text = (ROOT / "skills/write-requirements/SKILL.md").read_text(encoding="utf-8").lower()
        self.assertIn("one row", text)
        self.assertIn("moment", text)
        self.assertNotIn("when a limit is broken after launch", text)

    def test_writers_check_a_new_number_after_a_fix(self):
        for name in ("shape-item", "write-requirements"):
            text = (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=name):
                self.assertIn("after a fix", text)
                self.assertIn("question", text)


class LooseReplyScore(unittest.TestCase):
    def test_the_loose_reply_scorer_fails_the_five_sample_briefs(self):
        case = ROOT / "tests/carried/visit/cases/shape-loose-reply.toml"
        folder = ROOT / "tests/fixtures/briefs"
        samples = sorted(folder.glob("loose-reply-*.md"))
        self.assertEqual(len(samples), 5, [p.name for p in samples])
        for path in samples:
            with self.subTest(sample=path.name):
                self.assertEqual(score_shape(case, path), "missed")

    def test_a_clock_in_the_question_about_how_soon_a_patient_hears_is_caught(self):
        case = ROOT / "tests/carried/visit/cases/shape-loose-reply.toml"
        text = (
            '+++\npaper = "brief"\nformat = 1\nid = "INIT-CLN-001"\n'
            'status = "draft"\n+++\n\n## Open questions\n\n'
            "### OPQ-01 How soon a patient hears\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) Within 5 minutes. (b) Within 1 hour.\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "asked.md"
            path.write_text(text, encoding="utf-8")
            self.assertEqual(score_shape(case, path), "caught")


class PersonReplySendsCase(unittest.TestCase):
    def test_main_sends_the_case_reply_into_the_same_session(self):
        import person_reply  # noqa: E402
        tmp = Path(tempfile.mkdtemp())
        bindir = tmp / "bin"
        bindir.mkdir()
        log = tmp / "calls.log"
        agent = bindir / "cursor-agent"
        agent.write_text(
            "#!/bin/sh\n"
            f"printf '%s\\n' \"$*\" >> {log}\n"
            "resume=0\n"
            "prev=\n"
            "for arg in \"$@\"; do\n"
            "  if [ \"$prev\" = --resume ]; then resume=1; fi\n"
            "  prev=$arg\n"
            "done\n"
            "if [ \"$resume\" = 1 ]; then\n"
            "  printf 'reply:%s\\n' \"$arg\"\n"
            "  exit 0\n"
            "fi\n"
            "printf '%s\\n' '{\"type\":\"result\",\"session_id\":\"sess-1\",\"result\":\"What clock should patients hear by?\"}'\n",
            encoding="utf-8",
        )
        agent.chmod(0o755)
        work = tmp / "work"
        env = os.environ.copy()
        env["PATH"] = str(bindir) + os.pathsep + env.get("PATH", "")
        case = ROOT / "tests/carried/visit/cases/shape-loose-reply.toml"
        proc = __import__("subprocess").run(
            [sys.executable, str(ROOT / "evals/person_reply.py"), str(case), str(work), "stand-in"],
            cwd=ROOT, capture_output=True, text=True, env=env,
        )
        self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
        calls = log.read_text(encoding="utf-8")
        self.assertIn("--resume", calls)
        self.assertIn("sess-1", calls)
        self.assertIn("Patients should hear at once.", calls)


if __name__ == "__main__":
    unittest.main()
