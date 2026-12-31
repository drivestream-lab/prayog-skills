"""YY-01 to YY-08 and the two notes of the 1.18 review."""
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
from prayog import checker  # noqa: E402
from prayog.cli import main  # noqa: E402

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

WRITERS = ("shape-item", "write-requirements")
OLD_BEHAVIOUR = "Staff release a room by hand when a member does not turn up."
NEW_BEHAVIOUR = "When staff move a booking, the member is told."


def skill_text(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


def section_after(text: str, heading: str) -> str:
    pattern = rf"(?im)^## {re.escape(heading)}\s*$"
    match = re.search(pattern, text)
    if not match:
        return ""
    rest = text[match.end():]
    nxt = re.search(r"(?m)^## ", rest)
    return rest[: nxt.start()] if nxt else rest


class ReviewFixSkills(unittest.TestCase):
    def test_a_passed_review_with_no_assumed_answer_says_to_approve(self):
        for name in WRITERS:
            text = skill_text(name)
            block = section_after(text, "A passed review")
            with self.subTest(skill=name):
                self.assertTrue(block, name)
                low = block.lower()
                self.assertIn("approved", low)
                self.assertIn("check", low)
                self.assertIn("record", low)
                self.assertNotIn("change nothing else", low.split("approved")[0][-80:])

    def test_asking_stands_before_writing_on_a_new_paper(self):
        for name in WRITERS:
            block = section_after(skill_text(name), "New paper").lower()
            with self.subTest(skill=name):
                self.assertTrue(block, name)
                ask = block.find("ask")
                write = block.find("write")
                self.assertNotEqual(ask, -1, block)
                self.assertNotEqual(write, -1, block)
                self.assertLess(ask, write)

    def test_a_review_fix_is_reached_without_the_writing_steps(self):
        for name in WRITERS:
            text = skill_text(name)
            block = section_after(text, "Fixes after a review").lower()
            with self.subTest(skill=name):
                self.assertTrue(block, name)
                self.assertIn("must-fix", block)
                self.assertNotIn("write a brief", block)
                self.assertNotIn("write the full paper", block)
                self.assertNotIn("walk the journey", block)

    def test_each_writer_names_the_four_situations_first(self):
        for name in WRITERS:
            text = skill_text(name).lower()
            with self.subTest(skill=name):
                first = text.find("new paper")
                self.assertNotEqual(first, -1)
                for heading in (
                    "fixes after a review",
                    "a passed review",
                    "confirmations",
                ):
                    self.assertIn(heading, text)
                self.assertLess(first, text.find("## new paper"))

    def test_shape_item_says_what_a_sum_holds(self):
        text = skill_text("shape-item").lower()
        self.assertIn("today's number", text)
        self.assertIn("what has to change", text)
        self.assertIn("each limit", text)

    def test_shape_item_asks_what_must_be_true_for_a_target_to_be_reachable(self):
        text = skill_text("shape-item").lower()
        self.assertIn("reachable", text)
        self.assertIn("risk", text)

    def test_shape_item_asks_back_once_when_a_reply_has_a_loose_word(self):
        text = skill_text("shape-item").lower()
        self.assertIn("loose word", text)
        self.assertIn("ask", text)
        self.assertRegex(text, r"ask.{0,40}once|once.{0,40}ask")

    def test_writers_go_on_with_the_recommended_option_when_the_answer_is_not_known(self):
        for name in WRITERS:
            text = skill_text(name).lower()
            with self.subTest(skill=name):
                self.assertIn("not-known", text)
                self.assertIn("recommended option", text)

    def test_a_broken_limit_after_launch_is_asked_in_the_prd(self):
        # H13 of step 1.22: the moments live in the format, and no skill lists them.
        brief = skill_text("shape-item").lower()
        prd = skill_text("write-requirements").lower()
        fmt = (ROOT / "formats" / "prd.toml").read_text(encoding="utf-8").lower()
        self.assertNotIn("limit is broken after launch", brief)
        self.assertNotIn("limit is broken after launch", prd)
        self.assertIn("limit is broken after launch", fmt)
        self.assertIn("journey", prd)

    def test_write_requirements_asks_a_loose_target_and_proposes_a_loose_behaviour(self):
        text = skill_text("write-requirements").lower()
        self.assertIn("loose word", text)
        self.assertRegex(text, r"loose word in a target or a limit.{0,80}ask")
        self.assertRegex(text, r"loose word in a behaviour.{0,120}proposed")

    def test_review_paper_keeps_the_context_sentence_with_its_neighbours(self):
        text = skill_text("review-paper")
        lost = text.find("Nor is what the context already answers")
        brief = text.find("In a brief, raise nothing")
        prd = text.find("In a PRD, compare each behaviour")
        self.assertNotEqual(lost, -1)
        self.assertLess(lost, brief)
        self.assertLess(lost, prd)


class ReviewFixCases(unittest.TestCase):
    def test_the_sample_intake_holds_the_move_wish(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md").read_text(encoding="utf-8")
        self.assertIn(NEW_BEHAVIOUR, text)
        self.assertIn("releasing rooms by hand", text)

    def test_the_sample_brief_behaviour_is_the_wish_not_todays_cost(self):
        text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
        self.assertIn(NEW_BEHAVIOUR, text)
        self.assertNotIn(OLD_BEHAVIOUR, text)

    def test_the_clean_prd_carry_uses_the_move_wish(self):
        case = (ROOT / "tests/carried/prd/cases/prd-behaviour-clean.toml").read_text(encoding="utf-8")
        self.assertIn(NEW_BEHAVIOUR, case)
        self.assertNotIn(OLD_BEHAVIOUR, case)
        self.assertIn("REQ-04", case)
        self.assertIn("Carries", case)

    def test_the_opposite_target_is_a_plain_measure(self):
        text = (ROOT / "tests/carried/brief/cases/brief-target-invites-opposite.toml").read_text(encoding="utf-8")
        self.assertNotIn("lose the room", text)
        self.assertNotIn("5 minutes", text)
        self.assertIn("no-show rate", text)

    def test_the_weaker_behaviour_case_matches_its_fault(self):
        text = (ROOT / "tests/carried/brief/cases/brief-behaviour-weaker.toml").read_text(encoding="utf-8")
        self.assertIn("most members", text)
        self.assertNotIn("Staff may release", text)
        self.assertIn("the member", text.lower())

    def test_the_open_behaviour_case_leaves_two_cases_open(self):
        text = (ROOT / "tests/carried/brief/cases/brief-behaviour-open-clean.toml").read_text(encoding="utf-8")
        self.assertGreaterEqual(text.count("### BHV-"), 2)
        self.assertIn("at once", text.lower())

    def test_the_changed_judgement_cases_pass_the_command_clean(self):
        names = (
            "tests/carried/brief/cases/brief-target-invites-opposite.toml",
            "tests/carried/brief/cases/brief-behaviour-weaker.toml",
            "tests/carried/brief/cases/brief-behaviour-open-clean.toml",
            "tests/carried/prd/cases/prd-behaviour-clean.toml",
        )
        for name in names:
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertEqual([f.line() for f in checker.check(target)], [], name)


class NotKnownListedApart(unittest.TestCase):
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
        self.item = item

    def tearDown(self):
        self.tmp.cleanup()

    def run_next(self, as_json=True):
        out, err = io.StringIO(), io.StringIO()
        cwd = Path.cwd()
        argv = ["next", "INIT-LIB-001"] + (["--json"] if as_json else [])
        try:
            os.chdir(self.root)
            with redirect_stdout(out), redirect_stderr(err):
                code = main(argv)
        finally:
            os.chdir(cwd)
        return code, out.getvalue(), err.getvalue()

    def write_review_pass(self):
        (self.item / "brief-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "110000.review-paper.brief.json").write_text(
            '{"at": "2026-12-28T11:00:00Z", "skill": "review-paper",'
            ' "item": "INIT-LIB-001", "paper": "brief"}\n',
            encoding="utf-8",
        )
        (folder / "120000.shape-item.brief.json").write_text(
            '{"at": "2026-12-28T12:00:00Z", "skill": "shape-item",'
            ' "item": "INIT-LIB-001", "paper": "brief"}\n',
            encoding="utf-8",
        )

    def add_question(self, kind, finds, risk=False):
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace('status = "approved"', 'status = "in-review"')
        text += (
            "\n## Open questions\n\n"
            f"### OPQ-01 A point the owner does not know\n"
            f"- **Owner:** sponsor\n- **Kind:** {kind}\n"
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
            f"- **Finds out:** {finds}\n"
        )
        if risk:
            text = text.replace(
                "### RSK-01 Members confirm arrival\n",
                "### RSK-01 Members confirm arrival\n",
            )
            text = text.replace(
                "- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.\n",
                "- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.\n\n"
                "### RSK-02 Today's empty-room count\n"
                "- **Kind:** fact\n"
                "- **Measure:** OPQ-01 stays not known until the desk log is read.\n",
            )
        self.brief.write_text(text, encoding="utf-8")

    def test_next_lists_not_known_apart_from_assumed_and_never_under_confirm(self):
        self.add_question("target", "sponsor")
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        rows = data.get("not_known") or []
        self.assertTrue(rows, data)
        self.assertEqual(rows[0]["id"], "OPQ-01")
        self.assertEqual(rows[0]["role"], "sponsor")
        blob = json.dumps(data.get("unconfirmed") or [])
        self.assertNotIn("OPQ-01", blob)
        confirm = data.get("confirm")
        self.assertFalse(confirm)

    def test_when_only_not_known_holds_approval_next_lets_the_prd_start(self):
        # Requirement changed in 1.19 (PRD 6.1): not-known lets the next paper start.
        self.add_question("target", "sponsor")
        self.write_review_pass()
        code, out, err = self.run_next(as_json=False)
        self.assertEqual(code, 0, err)
        self.assertIn("write-requirements", out)
        self.assertIn("sponsor", out)
        code, raw, err = self.run_next()
        data = json.loads(raw)
        self.assertEqual(data.get("skill"), "write-requirements")
        rows = data.get("not_known") or []
        self.assertTrue(any(row.get("id") == "OPQ-01" for row in rows), data)

    def test_a_not_known_fact_with_a_risk_holds_nothing_back(self):
        self.add_question("fact", "sponsor", risk=True)
        self.write_review_pass()
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "approved"'
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.run_next()
        self.assertEqual(code, 0, err)
        data = json.loads(out)
        self.assertEqual(data.get("skill"), "write-requirements")
        rows = data.get("not_known") or []
        self.assertTrue(any(row.get("id") == "OPQ-01" for row in rows), data)


class SaidRoleChecks(unittest.TestCase):
    def test_a_behaviour_said_name_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "w"
            item = root / "items" / "INIT-LIB-001"
            item.mkdir(parents=True)
            (root / "prayog.toml").write_text(
                (ROOT / "evals/brief/base/prayog.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (root / "context").mkdir()
            (root / "context" / "programme.md").write_text(
                (ROOT / "evals/brief/base/context/programme.md").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            target = item / "brief.md"
            text = (ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")
            text = text.replace('status = "approved"', 'status = "in-review"')
            text = text.replace("- **Source:** intake", "- **Source:** said: Priya Nair, 2026-12-28", 1)
            target.write_text(text, encoding="utf-8")
            self.assertEqual({f.code for f in checker.check(target)}, {"BRF-M45"})

    def test_a_rule_said_name_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/prd/cases/prd-rule-said-name.toml", Path(tmp) / "w")
            self.assertEqual({f.code for f in checker.check(target)}, {"PRD-M24"})

    def test_a_standing_choice_role_is_checked_against_the_programme_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(
                ROOT / "evals/context/cases/context-choice-unknown-role.toml", Path(tmp) / "w"
            )
            self.assertEqual({f.code for f in checker.check(target)}, {"CTX-M10"})

    def test_a_standing_choice_may_use_a_role_the_programme_file_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "w"
            target = plant.plant(ROOT / "evals/context/cases/context-choice-unknown-role.toml", folder)
            programme = folder / "prayog.toml"
            programme.write_text(
                programme.read_text(encoding="utf-8").replace(
                    'approver = ["ravi"]',
                    'approver = ["ravi"]\ntech-lead = ["ravi"]',
                ),
                encoding="utf-8",
            )
            self.assertEqual([f.line() for f in checker.check(target)], [])

    def test_said_with_a_programme_role_still_passes_on_the_sample_brief(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "w"
            plant.plant(ROOT / "evals/product/check-brief-sound.toml", folder)
            path = folder / "items" / "INIT-LIB-001" / "brief.md"
            text = path.read_text(encoding="utf-8").replace(
                "- **Source:** intake",
                "- **Source:** said: sponsor, 2026-12-28",
            )
            path.write_text(text, encoding="utf-8")
            self.assertEqual([f.line() for f in checker.check(path)], [])


class PersonReplyJson(unittest.TestCase):
    def test_start_asks_for_json_and_reads_the_session_id_from_it(self):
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
            "printf '%s\\n' '{\"type\":\"result\",\"subtype\":\"success\",\"is_error\":false,"
            "\"result\":\"What clock should patients hear by?\",\"session_id\":\"sess-1\"}'\n",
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
        self.assertIn("--output-format", calls)
        self.assertIn("json", calls)
        self.assertIn("--resume", calls)
        self.assertIn("sess-1", calls)
        self.assertEqual(person_reply.session_of(
            '{"type":"result","session_id":"sess-9","result":"hello"}'
        ), "sess-9")


if __name__ == "__main__":
    unittest.main()
