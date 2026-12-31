"""Step 1.22: what the walk of a new item and the trial of the requirements skill taught."""
import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats, programme  # noqa: E402
from prayog.cli import main  # noqa: E402
from prayog.paper import Unreadable  # noqa: E402

ORDER = (
    "a later answer of the point's owner; a settled order; a person's words; "
    "the limits; the open findings; the skill's own recommendation"
)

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

STDIN_BRIEF = {
    "skill": "shape-item",
    "model": "test-model",
    "outcome": "pass",
    "must_fix": 0,
    "notes": 0,
    "questions": 1,
    "seconds": None,
    "cost": None,
    "caused_by": None,
}

FINDING = (
    "### FND-01 A requirement names no other party\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
    "- **Status:** open\n"
)


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class CommandCase(unittest.TestCase):
    programme = PROGRAMME

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(self.programme, encoding="utf-8")
        (self.root / "runs").mkdir()
        (self.root / "context").mkdir()
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        shutil.copy(ROOT / "evals/context/base/context/programme.md", self.root / "context" / "programme.md")
        self.brief = item / "brief.md"
        self.item = item
        self.review = item / "brief-review.md"

    def tearDown(self):
        self.tmp.cleanup()

    def git_name(self, name: str):
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", name], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.email", "t@example.test"], cwd=self.root, check=True, capture_output=True)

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

    def record(self, path=None, stdin=None):
        return self.run_cmd(["record", str(path or self.brief)], stdin or json.dumps(STDIN_BRIEF))

    def next_text(self):
        return self.run_cmd(["next", "INIT-LIB-001"])

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def stop_brief(self, finding=FINDING, rnd=1):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + finding,
            encoding="utf-8",
        )


class InstructionOrder(unittest.TestCase):
    def test_both_writers_name_the_order_once(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertEqual(text.lower().count(ORDER), 1)
                self.assertNotIn(
                    "a person's words, then the limits, then the open findings",
                    text.lower(),
                )
                later = text.lower().index("later answer of the point's owner")
                settled = text.lower().index("a settled order", later)
                person = text.lower().index("a person's words", settled)
                limits = text.lower().index("the limits", person)
                findings = text.lower().index("the open findings", limits)
                rec = text.lower().index("the skill's own recommendation", findings)
                self.assertLess(later, settled)
                self.assertLess(settled, person)
                self.assertLess(person, limits)
                self.assertLess(limits, findings)
                self.assertLess(findings, rec)


class ClosedByAndOpenIds(CommandCase):
    def test_next_prints_the_open_must_fix_ids(self):
        self.stop_brief()
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("shape-item", out)
        self.assertIn("FND-01", out)
        data = self.next_json()
        self.assertIn("FND-01", data.get("open_findings") or [])

    def test_closed_by_naming_a_missing_question_is_a_finding(self):
        review = self.item / "prd-review.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Closed otherwise\n- **Attribute:** PRD-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"x\"\n- **Why:** y.\n"
            "- **Status:** fixed\n- **Closed by:** OPQ-99\n",
            encoding="utf-8",
        )
        codes = {f.code for f in checker.check(review)}
        self.assertIn("REV-M07", codes)

    def test_review_format_lists_closed_by(self):
        fmt = formats.load("review")
        fields = next(sec["fields"] for sec in fmt["section"] if sec["key"] == "findings")
        self.assertIn("Closed by", fields)

    def test_writers_and_review_say_closed_by(self):
        for name in ("shape-item", "write-requirements"):
            self.assertIn("Closed by", skill(name))
        text = skill("review-paper")
        self.assertIn("Closed by", text)
        self.assertIn("reopen", text.lower())

    def test_closed_by_a_missing_question_is_rev_m07(self):
        review = self.item / "prd-review.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 Closed otherwise\n- **Attribute:** PRD-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"x\"\n- **Why:** y.\n"
            "- **Status:** fixed\n- **Closed by:** OPQ-99\n",
            encoding="utf-8",
        )
        self.assertEqual({f.code for f in checker.check(review)}, {"REV-M07"})


PROGRAMME_SENIOR = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["meera", "agent"]\n',
)

SETTLED_STANDS = FINDING + (
    "- **Settled:** stands: the paper already names the member in EXP-03\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)
SETTLED_UNKNOWN = FINDING + (
    "- **Settled:** not-known: sponsor, OPQ-02\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)


class SettlementHolds(CommandCase):
    programme = PROGRAMME_SENIOR

    def setUp(self):
        super().setUp()
        self.stop_brief()

    def override(self, reason="settled"):
        return self.run_cmd(["record", str(self.review), "--override", reason])

    def test_stands_without_a_matching_override_stays_open(self):
        self.stop_brief(SETTLED_STANDS)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.assertIn("FND-01", data.get("open_findings") or [])

    def test_stands_whose_words_differ_from_the_record_stays_open(self):
        self.stop_brief(SETTLED_STANDS)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        changed = SETTLED_STANDS.replace(
            "the paper already names the member in EXP-03",
            "a different reason",
        )
        self.stop_brief(changed)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.assertIn("FND-01", data.get("open_findings") or [])

    def test_not_known_without_a_question_id_is_refused_at_override(self):
        self.stop_brief(
            FINDING
            + "- **Settled:** not-known: sponsor\n"
            + "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
        )
        before = list((self.root / "runs").rglob("*.json"))
        code, out, err = self.override()
        self.assertEqual(code, 2, err + out)
        self.assertEqual(before, list((self.root / "runs").rglob("*.json")))

    def test_fixed_not_known_needs_the_named_question(self):
        review = self.item / "prd-review.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 No clock\n- **Attribute:** PRD-J01\n"
            "- **Weight:** must fix\n- **Quote:** \"x\"\n- **Why:** y.\n"
            "- **Status:** fixed\n"
            "- **Settled:** not-known: sponsor, OPQ-99\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
            encoding="utf-8",
        )
        codes = {f.code for f in checker.check(review)}
        self.assertIn("REV-M08", codes)

    def test_override_run_names_settle_paper_and_the_senior_role(self):
        self.stop_brief(SETTLED_STANDS)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = json.loads(sorted((self.root / "runs").rglob("*.json"))[-1].read_text(encoding="utf-8"))
        self.assertEqual(data.get("skill"), "settle-paper")
        self.assertEqual(data.get("role"), "senior-product")

    def test_fixed_not_known_without_the_question_is_rev_m08(self):
        review = self.item / "prd-review.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            "### FND-01 No clock\n- **Attribute:** PRD-J01\n"
            "- **Weight:** must fix\n- **Quote:** \"x\"\n- **Why:** y.\n"
            "- **Status:** fixed\n"
            "- **Settled:** not-known: sponsor, OPQ-99\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
            encoding="utf-8",
        )
        self.assertIn("REV-M08", {f.code for f in checker.check(review)})


SETTLED_FIX = FINDING + (
    "- **Settled:** fix: put the member back in the paper\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)
PERSON_FIX = FINDING + (
    "- **Settled:** fix: put the member back in the paper\n"
    "- **Settled by:** senior-product, by a person, 2026-12-28\n"
)
PROGRAMME_SENIOR_PERSON = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["meera"]\n',
)
PROGRAMME_SENIOR_AGENT_ONLY = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["agent"]\n',
)


class PersonSettlesAfterAgent(CommandCase):
    programme = PROGRAMME_SENIOR

    def setUp(self):
        super().setUp()
        self.git_name("meera")
        self.stop_brief(SETTLED_FIX, rnd=2)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        self.record()
        time.sleep(1.1)
        sent = dict(STDIN_BRIEF, skill="review-paper", outcome="findings", must_fix=1)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 3\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            + SETTLED_FIX,
            encoding="utf-8",
        )
        self.record(self.review, json.dumps(sent))
        time.sleep(1.1)
        self.record()
        time.sleep(1.1)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 4\n'
            'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            + SETTLED_FIX,
            encoding="utf-8",
        )
        self.record(self.review, json.dumps(sent))

    def override(self, reason="settled"):
        return self.run_cmd(["record", str(self.review), "--override", reason])

    def test_failed_review_after_agent_settlement_names_findings_and_a_person(self):
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("FND-01", out)
        self.assertIn("person", out.lower())
        self.assertIn("senior-product", out)
        data = self.next_json()
        self.assertIsNone(data.get("skill"))
        self.assertIn("FND-01", data.get("open_findings") or [])

    def test_override_is_printed_only_when_record_would_accept_it(self):
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertNotIn("--override", out)
        self.assertIn("Settled", out)
        self.stop_brief(PERSON_FIX, rnd=3)
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("--override", out)
        printed = [line.split("override: ", 1)[1] for line in out.splitlines() if line.startswith("override: ")]
        self.assertTrue(printed)
        command = printed[0].replace("<reason>", "a person settles")
        argv = shlex.split(command)
        self.assertEqual(argv[0], ".prayog/bin/prayog")
        run = self.run_cmd(argv[1:])
        self.assertEqual(run[0], 0, run[1] + run[2])

    def test_a_printed_override_is_never_refused_for_a_reason_next_knew(self):
        self.stop_brief(PERSON_FIX, rnd=3)
        data = self.next_json()
        command = data.get("override")
        self.assertTrue(command)
        argv = shlex.split(command.replace("<reason>", "a person settles"))
        code, out, err = self.run_cmd(argv[1:])
        self.assertNotEqual(code, 2, err + out)


class PersonRoad(CommandCase):
    programme = PROGRAMME_SENIOR_PERSON

    def setUp(self):
        super().setUp()
        self.git_name("meera")
        self.stop_brief(rnd=2)

    def override(self, reason="settled"):
        return self.run_cmd(["record", str(self.review), "--override", reason])

    def test_a_person_settles_overrides_fixes_and_the_review_is_offered(self):
        data = self.next_json()
        self.assertEqual(data["skill"], "settle-paper")
        self.stop_brief(PERSON_FIX, rnd=2)
        code, out, err = self.override("a person settles")
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")


ASK = (
    "### FND-01 The cancellation limit\n- **Attribute:** BRF-J04\n"
    "- **Weight:** ask\n- **Quote:** \"under 8 in 100 bookings\"\n"
    "- **Why:** Only the owner can settle the limit.\n"
    "- **Rule:** Ask the sponsor. Owner sponsor. Kind limit.\n"
    "- **Status:** open\n"
)


class AskWeight(CommandCase):
    def pass_with_ask(self, status="in-review"):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', f'status = "{status}"')
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n' + ASK,
            encoding="utf-8",
        )

    def test_check_accepts_weight_ask(self):
        self.pass_with_ask()
        codes = {f.code for f in checker.check(self.review)}
        self.assertNotIn("REV-M02", codes)
        self.assertEqual(codes, set())

    def test_pass_with_an_open_ask_offers_the_writer_not_the_next_paper(self):
        self.pass_with_ask()
        time.sleep(1.1)
        self.record()
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.assertNotEqual(data["skill"], "write-requirements")

    def test_approval_is_refused_while_an_ask_is_open(self):
        self.pass_with_ask(status="approved")
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")
        self.assertNotEqual(data.get("paper"), "prd")

    def test_after_the_writer_closes_the_ask_the_lane_goes_on(self):
        self.pass_with_ask()
        time.sleep(1.1)
        self.record()
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace("- **Status:** open\n", "- **Status:** accepted\n"),
            encoding="utf-8",
        )
        text = self.brief.read_text(encoding="utf-8").replace('status = "in-review"', 'status = "approved"')
        self.brief.write_text(text, encoding="utf-8")
        time.sleep(1.1)
        self.record()
        data = self.next_json()
        self.assertIn(data["skill"], ("write-requirements", "review-paper", None))

    def test_record_counts_open_asks(self):
        self.pass_with_ask()
        sent = dict(STDIN_BRIEF, skill="review-paper")
        code, out, err = self.record(self.review, json.dumps(sent))
        self.assertEqual(code, 0, err + out)
        data = json.loads(sorted((self.root / "runs").rglob("*.json"))[-1].read_text(encoding="utf-8"))
        self.assertEqual(data.get("asks"), 1)

    def test_review_and_writers_say_ask(self):
        review = skill("review-paper").lower()
        self.assertIn("ask", review)
        self.assertIn("does not stop a pass", review)
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("ask", text)
                self.assertIn("accepted", text)

    def test_the_changed_cases_say_when_ask_is_right_and_when_it_is_wrong(self):
        right = plant.load(ROOT / "evals/product/check-prd-faulty-mend.toml")
        note = plant.load(ROOT / "tests/carried/prd/cases/prd-next-seven-days.toml")
        wrong = plant.load(ROOT / "tests/carried/prd/cases/prd-answer-asks-less.toml")
        self.assertEqual(str(right.get("weight") or "").lower(), "ask")
        self.assertIn("ask", (right.get("expected") or "").lower())
        self.assertEqual((note.get("expected") or "").strip(), "A note.")
        self.assertIn("must fix", (wrong.get("expected") or "").lower())
        self.assertIn("ask would be wrong", (wrong.get("expected") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            for name in (
                "evals/product/check-prd-faulty-mend.toml",
                "tests/carried/prd/cases/prd-next-seven-days.toml",
                "tests/carried/prd/cases/prd-answer-asks-less.toml",
            ):
                target = plant.plant(ROOT / name, Path(tmp) / name.replace("/", "-"))
                self.assertEqual([f.line() for f in checker.check(target)], [], name)


class FirstRoundSize(unittest.TestCase):
    def test_shape_item_asks_size_smaller_worth_and_failure_in_the_first_round(self):
        text = skill("shape-item").lower()
        self.assertIn("how large the problem is today", text)
        self.assertIn("smaller version", text)
        self.assertIn("worth doing", text)
        self.assertIn("when we fail", text)
        self.assertIn("unless the intake or the context answers", text)
        self.assertIn("gain", text)

    def test_the_changed_intake_case_asks_for_a_smaller_version(self):
        case = plant.load(ROOT / "evals/product/make-brief-does-not-add-up.toml")
        self.assertIn("smaller version", (case.get("expected") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/product/make-brief-does-not-add-up.toml", Path(tmp) / "w")
            self.assertTrue(target.is_file())


class NamedGapIsAQuestion(unittest.TestCase):
    def test_both_writers_turn_a_named_gap_into_a_question(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("a gap the writer names", text)
                self.assertIn("question with its owner", text)

    def test_review_treats_until_x_confirms_with_no_question_as_ask(self):
        text = skill("review-paper").lower()
        self.assertIn("until", text)
        self.assertIn("confirms", text)
        self.assertIn("no question", text)
        self.assertIn("ask", text)

    def test_the_changed_review_case_asks_when_a_risk_waits_for_a_confirm(self):
        case = plant.load(ROOT / "tests/carried/brief/cases/brief-gap-until-confirms.toml")
        self.assertIn("until the sponsor confirms", case.get("quote_has", "").lower())
        self.assertIn("ask", (case.get("expected") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-gap-until-confirms.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


class OutsideRoleReply(unittest.TestCase):
    def test_writers_write_an_outside_reply_as_the_role_who_asked(self):
        form = 'said: <role who asked>, <date>. I asked <role> "<the question>". <Role> replied "<the reply>".'
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            with self.subTest(skill=name):
                self.assertIn(form, text)

    def test_settle_paper_reads_those_lines_before_saying_nobody_was_asked(self):
        text = skill("settle-paper").lower()
        self.assertIn("i asked", text)
        self.assertIn("replied", text)
        self.assertIn("nobody was asked", text)


class DontKnowWayForward(unittest.TestCase):
    def test_writers_ask_once_whether_to_go_on_with_it_open(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("do we go on with this open", text)
                self.assertIn("until when", text)
                self.assertIn("what holds or is counted meanwhile", text)
                self.assertIn("the owner's yes is status agreed-open", text)
                self.assertIn("on a target, a limit, money or personal data", text)
                self.assertIn("an agent too", text)

    def test_review_reads_whether_the_brief_still_holds_what_the_sponsor_can_judge(self):
        text = skill("review-paper").lower()
        self.assertIn("what the sponsor can judge", text)
        self.assertIn("after launch", text)

    def test_the_changed_case_lets_the_owner_leave_it_open_and_not_the_writer(self):
        case = plant.load(ROOT / "evals/product/check-brief-owner-bypassed.toml")
        expected = (case.get("expected") or "").lower()
        self.assertIn("owner", expected)
        self.assertIn("writer", expected)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(
                ROOT / "evals/product/check-brief-owner-bypassed.toml", Path(tmp) / "w"
            )
            self.assertEqual([f.line() for f in checker.check(target)], [])


class BehaviourChangeAndWithdraw(CommandCase):
    def setUp(self):
        super().setUp()
        self.brief = self.item / "brief.md"
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.brief)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", self.item / "intake.md")
        self.original = self.brief.read_text(encoding="utf-8")

    def record_brief(self):
        return self.run_cmd(["record", str(self.brief)], json.dumps(STDIN_BRIEF))

    def test_format_lets_a_behaviour_carry_replaced(self):
        section = next(sec for sec in formats.load("brief")["section"] if sec["key"] == "behaviour")
        self.assertIn("Replaced", section["fields"])

    def test_changed_with_replaced_and_an_honest_source_is_not_lost(self):
        self.record_brief()
        text = self.original.replace(
            "- **Says:** When staff move a booking, the member is told.\n"
            "- **Source:** intake\n",
            "- **Says:** When staff move a booking, the member is told within 1 minute.\n"
            "- **Source:** said: sponsor, 2026-12-29\n"
            "- **Replaced:** When staff move a booking, the member is told. intake, 2026-12-28\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])
        code, out, err = self.record_brief()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)

    def test_withdrawn_is_not_lost_and_the_prd_need_not_carry_it(self):
        self.record_brief()
        text = self.original.replace(
            "- **Says:** When staff move a booking, the member is told.\n"
            "- **Source:** intake\n",
            "- **Says:** withdrawn\n"
            "- **Source:** said: sponsor, 2026-12-29\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])
        code, out, err = self.record_brief()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)
        prd = self.item / "prd.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", prd)
        codes = {f.code for f in checker.check(prd)}
        self.assertNotIn("PRD-M42", codes)

    def test_changed_without_replaced_is_reported(self):
        self.record_brief()
        text = self.original.replace(
            "When staff move a booking, the member is told.",
            "Staff may tell the member.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record_brief()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)


QUESTION_OPEN = """
## Open questions

### OPQ-01 The self-booking target
- **Owner:** sponsor
- **Kind:** target
- **Options:** (a) 70% without staff. (b) 50% without staff.
- **Weighing:**
  (a) Gives: most bookings leave the desk. Costs: members must learn to book. Example: 7 in 10 bookings need no staff.
  (b) Gives: a smaller change. Costs: the desk still takes half the bookings. Example: 5 in 10 bookings need no staff.
- **Recommendation:** (a) The intake asks for 70%.
- **Reason:** The intake asks for 70% within 8 weeks.
"""

QUESTION_CONFIRMED = QUESTION_OPEN + """- **Answer:** (a) 70% without staff.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""


class OptionsOnlyWhileChoosing(CommandCase):
    def add_question(self, block: str):
        text = self.brief.read_text(encoding="utf-8")
        if "## Open questions" not in text:
            text += block
        self.brief.write_text(text, encoding="utf-8")

    def test_an_open_question_without_options_is_still_a_finding(self):
        self.add_question(
            "\n## Open questions\n\n### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
        )
        codes = {f.code for f in checker.check(self.brief)}
        self.assertIn("BRF-M19", codes)

    def test_a_point_the_owner_settled_before_options_needs_none(self):
        self.add_question(
            "\n## Open questions\n\n### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Answer:** 70% without staff, read 8 weeks after launch.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
        )
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])

    def test_a_fact_nobody_knows_needs_no_options(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text, encoding="utf-8")
        self.add_question(
            "\n## Open questions\n\n### OPQ-01 How many cancel today\n"
            "- **Owner:** sponsor\n- **Kind:** fact\n"
            "- **Answer:** not known\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
            "- **Finds out:** sponsor\n"
        )
        self.assertEqual([f.line() for f in checker.check(self.brief)], [])

    def test_an_answer_that_is_only_a_letter_needs_its_options(self):
        self.add_question(
            "\n## Open questions\n\n### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Answer:** (a).\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
        )
        codes = {f.code for f in checker.check(self.brief)}
        self.assertTrue(codes & {"BRF-M19", "BRF-M20"})

    def test_the_last_replaced_answer_missing_is_reported(self):
        self.add_question(QUESTION_CONFIRMED)
        self.record()
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** (b) 50% without staff.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_an_earlier_replaced_answer_missing_is_not_lost_and_stays_in_the_run_records(self):
        self.add_question(QUESTION_CONFIRMED)
        self.record()
        first = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "- **Answer:** (b) 50% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** (a) 70% without staff. sponsor, by a person, 2026-12-28\n",
        )
        self.brief.write_text(first, encoding="utf-8")
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        second = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (b) 50% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** (a) 70% without staff. sponsor, by a person, 2026-12-28\n",
            "- **Answer:** (a) 60% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n"
            "- **Replaced:** (b) 50% without staff. sponsor, by a person, 2026-12-28\n",
        )
        self.brief.write_text(second, encoding="utf-8")
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)
        blob = " ".join(path.read_text(encoding="utf-8") for path in (self.root / "runs").rglob("*.json"))
        self.assertIn("(a) 70% without staff.", blob)

    def test_an_answer_against_the_recommendation_still_calls_for_a_new_review(self):
        self.add_question(QUESTION_CONFIRMED.replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** (b) 50% without staff.",
        ))
        self.record()
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err + out)
        self.assertIn("review-paper", out)


class SmallRepairs(CommandCase):
    def test_the_settling_case_is_about_an_expectation_measure(self):
        case = plant.load(ROOT / "evals/product/settle-brief-owner-silent.toml")
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/product/settle-brief-owner-silent.toml", Path(tmp) / "w")
            review = (target.parent / "brief-review.md").read_text(encoding="utf-8")
            brief = (target.parent / "brief.md").read_text(encoding="utf-8")
        self.assertIn("EXP-03", review)
        self.assertNotIn("When staff move a booking, the member is told.", review)
        self.assertIn("Measure:", brief)
        self.assertEqual(case["right"], "not-known")

    def test_next_says_when_the_review_round_has_no_run_record(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text, encoding="utf-8")
        self.record()
        self.review.write_text(
            "+++\n"
            'paper = "review"\n'
            "format = 1\n"
            'of = "brief"\n'
            "round = 1\n"
            'verdict = "pass"\n'
            'reviewer = "Reviewer"\n'
            "+++\n\n"
            "## Findings\n",
            encoding="utf-8",
        )
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err + out)
        self.assertIn("brief-review.md", out)
        self.assertIn("no run record", out.lower())

    def test_review_treats_a_persons_name_as_a_finding_and_writers_bracket_the_role(self):
        review = skill("review-paper").lower()
        self.assertIn("name", review)
        self.assertIn("brought", review)
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("square brackets", text)
                self.assertIn("role", text)
                self.assertIn("person's name", text)
                self.assertIn("holds no person's name", text)

    def test_the_changed_case_plants_a_name_inside_brought_words(self):
        case = plant.load(ROOT / "tests/carried/brief/cases/brief-name-in-brought.toml")
        self.assertIn("name", (case.get("fault") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-name-in-brought.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


STDIN_PRD = dict(STDIN_BRIEF, skill="write-requirements")

JOURNEY = {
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
}


class JourneyOnRecord(CommandCase):
    def setUp(self):
        super().setUp()
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
        self.prd = self.item / "prd.md"

    def record_prd(self, journey=None):
        payload = dict(STDIN_PRD)
        if journey is not None:
            payload["journey"] = journey
        return self.run_cmd(["record", str(self.prd)], json.dumps(payload))

    def test_the_format_declares_the_moments_and_the_ids_a_cell_may_hold(self):
        fmt = formats.load("prd")
        table = fmt.get("journey") or {}
        self.assertTrue(table.get("moments"))
        self.assertIn("requirements", table.get("ids") or [])
        self.assertIn("rules", table.get("ids") or [])
        self.assertIn("questions", table.get("ids") or [])

    def test_the_first_run_without_a_table_is_refused(self):
        code, out, err = self.record_prd()
        self.assertEqual(code, 2, err + out)
        self.assertIn("journey", (err + out).lower())

    def test_an_empty_cell_is_refused(self):
        table = json.loads(json.dumps(JOURNEY))
        table["member"]["first"] = ""
        code, out, err = self.record_prd(table)
        self.assertEqual(code, 2, err + out)

    def test_an_id_the_paper_lacks_is_refused(self):
        table = json.loads(json.dumps(JOURNEY))
        table["member"]["first"] = "REQ-99"
        code, out, err = self.record_prd(table)
        self.assertEqual(code, 2, err + out)

    def test_the_run_record_keeps_the_table(self):
        code, out, err = self.record_prd(JOURNEY)
        self.assertEqual(code, 0, err + out)
        runs = list((self.root / "runs").rglob("*.json"))
        data = json.loads(runs[-1].read_text(encoding="utf-8"))
        self.assertEqual(data.get("journey"), JOURNEY)

    def test_a_later_run_whose_requirement_ids_did_not_change_needs_no_table(self):
        code, out, err = self.record_prd(JOURNEY)
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        code, out, err = self.record_prd()
        self.assertEqual(code, 0, err + out)

    def test_a_run_after_requirement_ids_changed_needs_the_table(self):
        code, out, err = self.record_prd(JOURNEY)
        self.assertEqual(code, 0, err + out)
        text = self.prd.read_text(encoding="utf-8").replace("### REQ-06", "### REQ-07")
        self.prd.write_text(text, encoding="utf-8")
        time.sleep(1.1)
        code, out, err = self.record_prd()
        self.assertEqual(code, 2, err + out)

    def test_checklist_prints_the_journey_moments_ids_and_shape(self):
        code, out, err = self.run_cmd(["checklist", "prd"])
        self.assertEqual(code, 0, err + out)
        lower = out.lower()
        self.assertIn("first", lower)
        self.assertIn("when something changes", lower)
        self.assertIn("requirements", lower)
        self.assertIn("rules", lower)
        self.assertIn("questions", lower)
        self.assertIn("design", lower)
        self.assertIn("alone", lower)
        self.assertIn("nothing", lower)
        code, brief_out, err = self.run_cmd(["checklist", "brief"])
        self.assertEqual(code, 0, err + brief_out)
        self.assertNotIn("when a limit is broken after launch", brief_out.lower())

    def test_a_table_built_from_what_checklist_printed_is_taken(self):
        code, out, err = self.run_cmd(["checklist", "prd"])
        self.assertEqual(code, 0, err + out)
        moments = []
        for line in out.splitlines():
            if line.lower().startswith("journey moments:"):
                moments = [part.strip() for part in line.split(":", 1)[1].split(";") if part.strip()]
        self.assertTrue(moments)
        table = {
            "member": {moment: "REQ-01" for moment in moments},
            "staff": {moment: "REQ-04" for moment in moments},
        }
        table["staff"][moments[0]] = "REQ-02"
        table["member"][moments[-1]] = "REQ-03"
        table["staff"][moments[-1]] = "REQ-05"
        table["member"][moments[1]] = "REQ-06"
        for row in table.values():
            for moment in moments:
                row[f"{moment} alone"] = "nothing"
        code, rec_out, rec_err = self.record_prd(table)
        self.assertEqual(code, 0, rec_err + rec_out)

    def test_a_table_of_design_everywhere_is_refused_and_names_the_requirement(self):
        fmt = formats.load("prd")
        moments = list((fmt.get("journey") or {}).get("moments") or [])
        table = {
            "member": {moment: "design" for moment in moments},
            "staff": {moment: "design" for moment in moments},
        }
        for row in table.values():
            for moment in moments:
                row[f"{moment} alone"] = "nothing"
        code, out, err = self.record_prd(table)
        self.assertEqual(code, 2, err + out)
        text = err + out
        self.assertIn("REQ-01", text)
        self.assertIn("REQ-06", text)

    def test_record_reports_every_wrong_journey_cell_in_one_refusal(self):
        table = json.loads(json.dumps(JOURNEY))
        table["member"]["first"] = ""
        table["member"]["when it is late"] = "REQ-99"
        table["staff"]["a moment nobody named"] = "REQ-04"
        code, out, err = self.record_prd(table)
        self.assertEqual(code, 2, err + out)
        text = (err + out).lower()
        self.assertIn("empty", text)
        self.assertIn("req-99", text)
        self.assertIn("a moment nobody named", text)

    def test_the_writer_hands_the_table_to_record_and_lists_no_moments(self):
        text = skill("write-requirements")
        self.assertIn("journey", text.lower())
        self.assertIn("record", text.lower())
        self.assertNotIn("when a limit is broken after launch", text.lower())

    def test_the_review_compares_its_table_only_after_making_its_own(self):
        text = skill("review-paper").lower()
        self.assertIn("after", text)
        self.assertIn("journey", text)

    def _prd_review(self, verdict="pass"):
        review = self.item / "prd-review.md"
        review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            f'verdict = "{verdict}"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        return review

    def test_a_writer_after_a_review_needs_no_table_when_no_requirement_changed(self):
        code, out, err = self.record_prd(JOURNEY)
        self.assertEqual(code, 0, err + out)
        review = self._prd_review()
        time.sleep(1.1)
        sent = dict(STDIN_PRD, skill="review-paper", journey=JOURNEY)
        code, out, err = self.run_cmd(["record", str(review)], json.dumps(sent))
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        code, out, err = self.record_prd()
        self.assertEqual(code, 0, err + out)

    def test_a_writer_after_an_override_needs_no_table_when_no_requirement_changed(self):
        self.git_name("meera")
        code, out, err = self.record_prd(JOURNEY)
        self.assertEqual(code, 0, err + out)
        review = self._prd_review("send-back")
        review.write_text(
            review.read_text(encoding="utf-8")
            + "\n### FND-01 A requirement names no other party\n"
            "- **Attribute:** PRD-J03\n- **Weight:** must fix\n"
            "- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
            "- **Status:** open\n"
            "- **Settled:** stands: the member is named in Affects\n"
            "- **Settled by:** senior-product, by a person, 2026-12-28\n",
            encoding="utf-8",
        )
        time.sleep(1.1)
        sent = dict(STDIN_PRD, skill="review-paper", journey=JOURNEY)
        code, out, err = self.run_cmd(["record", str(review)], json.dumps(sent))
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        code, out, err = self.run_cmd(["record", str(review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        code, out, err = self.record_prd()
        self.assertEqual(code, 0, err + out)

    def test_next_prints_the_table_run_for_the_reviewer_and_not_for_the_brief(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        time.sleep(1.1)
        sent = dict(STDIN_BRIEF, skill="review-paper")
        code, out, err = self.record(self.review, json.dumps(sent))
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "in-review"', 'status = "approved"'
        )
        self.brief.write_text(text, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        time.sleep(1.1)
        code, out, err = self.record_prd(JOURNEY)
        self.assertEqual(code, 0, err + out)
        runs = sorted((self.root / "runs").rglob("*.json"))
        table_run = None
        for path in runs:
            data = json.loads(path.read_text(encoding="utf-8"))
            if data.get("journey"):
                table_run = path
        self.assertIsNotNone(table_run)
        rel = str(table_run.relative_to(self.root))
        code, nxt, err = self.next_text()
        self.assertEqual(code, 0, err + nxt)
        self.assertIn("review-paper", nxt)
        lines = nxt.splitlines()
        self.assertIn(rel, lines)
        inputs = next(line for line in lines if line.startswith("inputs:"))
        self.assertNotIn(rel, inputs)

    def test_next_does_not_print_a_table_run_for_the_brief(self):
        self.brief.write_text(
            self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"'),
            encoding="utf-8",
        )
        (self.item / "prd.md").unlink()
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        code, brief_next, err = self.next_text()
        self.assertEqual(code, 0, err + brief_next)
        self.assertIn("review-paper", brief_next)
        self.assertNotIn("runs/", brief_next)


class OrdinaryCourseFirst(unittest.TestCase):
    def test_the_writer_settles_the_ordinary_course_before_the_rare_cases(self):
        text = skill("write-requirements").lower()
        self.assertIn("ordinary course", text)
        self.assertIn("what they are told", text)
        self.assertIn("in what order", text)
        self.assertIn("what they pay or are paid", text)
        self.assertIn("when it is over", text)
        self.assertLess(text.find("ordinary course"), text.find("rare"))
        self.assertIn("one simple rule", text)
        self.assertIn("only what was ordered", text)
        self.assertIn("what rested on", text)

    def test_the_review_weighs_how_often_and_how_bad(self):
        text = skill("review-paper").lower()
        self.assertIn("ordinary course", text)
        self.assertIn("how often", text)
        self.assertIn("how bad", text)
        self.assertIn("must fix", text)
        self.assertIn("note", text)
        self.assertIn("accepted as a risk", text)
        self.assertIn("design", text)

    def test_the_changed_case_misses_an_ordinary_step_and_a_rare_one(self):
        case = plant.load(ROOT / "tests/carried/prd/cases/prd-missing-step.toml")
        expected = (case.get("expected") or "").lower()
        self.assertIn("must fix", expected)
        self.assertIn("note", expected)
        self.assertIn("ordinary", expected)
        self.assertIn("rare", expected)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/prd/cases/prd-missing-step.toml", Path(tmp) / "w")
            paper = target.read_text(encoding="utf-8")
            self.assertNotIn("See which of the 6 Central study rooms are free", paper)
            self.assertNotIn("the rest of the slot stays unused until it ends", paper)
            self.assertEqual([f.line() for f in checker.check(target)], [])


class OneQuestionOneDecision(unittest.TestCase):
    def test_the_writers_split_a_question_and_keep_who_does_it_as_a_choice(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("one decision or one fact", text)
                self.assertIn("who does it", text)
                self.assertIn("choice", text)
                self.assertIn("names the one that would change", text)
                self.assertIn("breaks a limit", text)

    def test_the_review_reads_a_mixed_question_and_an_option_against_a_rule(self):
        text = skill("review-paper").lower()
        self.assertIn("one decision or one fact", text)
        self.assertIn("who does it", text)
        self.assertIn("names the one that would change", text)
        self.assertIn("ask", text)

    def test_the_changed_case_holds_a_fact_and_a_choice(self):
        case = plant.load(ROOT / "evals/product/check-prd-faulty-mend.toml")
        expected = (case.get("expected") or "").lower()
        self.assertIn("ask", expected)
        self.assertIn("fact", expected)
        self.assertIn("choice", expected)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "evals/product/check-prd-faulty-mend.toml", Path(tmp) / "w")
            paper = target.read_text(encoding="utf-8")
            self.assertIn("How many no-shows", paper)
            self.assertIn("who pauses", paper.lower())
            self.assertEqual([f.line() for f in checker.check(target)], [])


class WhoseWordItIs(unittest.TestCase):
    def test_the_writers_take_a_target_limit_money_or_personal_data_only_from_the_owner(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("counts only from the owner", text)
                self.assertIn("recommended option", text)
                self.assertIn("personal data", text)

    def test_the_review_writes_a_rule_on_those_as_an_ask(self):
        text = skill("review-paper").lower()
        self.assertIn("never as a rule to adopt", text)
        self.assertIn("ask", text)

    def test_the_changed_case_has_product_set_a_charge(self):
        case = plant.load(ROOT / "tests/carried/brief/cases/brief-said-product-charge.toml")
        blob = json.dumps(case).lower()
        self.assertIn("said: product", blob)
        self.assertIn("charge", blob)
        expected = (case.get("expected") or "").lower()
        self.assertIn("owner", expected)
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/brief/cases/brief-said-product-charge.toml", Path(tmp) / "w")
            paper = target.read_text(encoding="utf-8")
            self.assertIn("said: product", paper)
            self.assertRegex(paper.lower(), r"charge|costs")
            self.assertEqual([f.line() for f in checker.check(target)], [])


class CitedEntryCanBeFound(CommandCase):
    def setUp(self):
        super().setUp()
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.item / "brief.md")
        shutil.copy(ROOT / "evals/prd/base/context/programme.md", self.root / "context" / "programme.md")
        self.prd = self.item / "prd.md"

    def codes(self, path):
        return {f.code for f in checker.check(path)}

    def test_an_id_in_the_context_folder_is_found(self):
        self.assertEqual(self.codes(self.prd), set())
        self.assertIn("FCT-02", self.prd.read_text(encoding="utf-8"))

    def test_an_id_quoted_as_brought_in_this_paper_is_found(self):
        text = self.prd.read_text(encoding="utf-8").replace(
            "A member holds at most 2 upcoming bookings (FCT-02).",
            'A member holds at most 2 upcoming bookings (FCT-99).\n- **Source:** brought: "A member holds at most 2 upcoming bookings.", FCT-99, 2026-12-20',
        )
        self.prd.write_text(text, encoding="utf-8")
        found = self.codes(self.prd)
        self.assertFalse(any(code.endswith("M48") or code.endswith("M50") for code in found), found)
        self.assertNotIn("FCT-99", "".join(f.detail for f in checker.check(self.prd)))

    def test_an_id_quoted_as_brought_in_an_earlier_paper_is_found(self):
        brief = self.brief.read_text(encoding="utf-8")
        brief += '\nsaid: sponsor, 2026-12-20. brought: "A desk count of 4.", FCT-99, 2026-12-20\n'
        self.brief.write_text(brief, encoding="utf-8")
        text = self.prd.read_text(encoding="utf-8").replace("(FCT-02)", "(FCT-99)")
        self.prd.write_text(text, encoding="utf-8")
        details = " ".join(f.detail for f in checker.check(self.prd))
        self.assertNotIn("FCT-99", details)

    def test_an_id_found_nowhere_is_reported(self):
        text = self.prd.read_text(encoding="utf-8").replace("(FCT-02)", "(FCT-99)")
        self.prd.write_text(text, encoding="utf-8")
        details = " ".join(f.detail + f.code for f in checker.check(self.prd))
        self.assertIn("FCT-99", details)

    def test_an_id_of_another_shape_in_a_brought_line_is_left_alone(self):
        text = self.prd.read_text(encoding="utf-8").replace(
            "- **Source:** proposed\n",
            '- **Source:** brought: "Staff may cancel any booking.", kg:room-limit, 2026-12-20\n',
            1,
        )
        self.prd.write_text(text, encoding="utf-8")
        details = " ".join(f.detail for f in checker.check(self.prd))
        self.assertNotIn("kg:room-limit", details)

    def test_an_id_that_is_only_mentioned_in_a_standing_sentence_is_not_found(self):
        standing = self.root / "context" / "programme.md"
        standing.write_text(
            standing.read_text(encoding="utf-8") + "\nThe desk log also names FCT-99 in passing.\n",
            encoding="utf-8",
        )
        text = self.prd.read_text(encoding="utf-8").replace("(FCT-02)", "(FCT-99)")
        self.prd.write_text(text, encoding="utf-8")
        details = " ".join(f.detail for f in checker.check(self.prd))
        self.assertIn("FCT-99", details)

    def test_an_id_quoted_only_in_a_later_paper_or_a_review_is_not_found(self):
        brief = self.brief.read_text(encoding="utf-8").replace(
            "every booking goes through staff.",
            "every booking goes through staff (FCT-99).",
            1,
        )
        self.brief.write_text(brief, encoding="utf-8")
        (self.item / "prd-review.md").write_text(
            '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
            'brought: "A desk count of 4.", FCT-99, 2026-12-20\n',
            encoding="utf-8",
        )
        self.prd.write_text(
            self.prd.read_text(encoding="utf-8")
            + '\nbrought: "A desk count of 4.", FCT-99, 2026-12-20\n',
            encoding="utf-8",
        )
        details = " ".join(f.detail for f in checker.check(self.brief))
        self.assertIn("FCT-99", details)

    def test_an_id_quoted_with_quotation_marks_inside_the_words_is_found(self):
        text = self.prd.read_text(encoding="utf-8").replace(
            "A member holds at most 2 upcoming bookings (FCT-02).",
            'A member holds at most 2 upcoming bookings (FCT-99).\n'
            '- **Source:** brought: "the desk said "two at most".", FCT-99, 2026-12-20',
        )
        self.prd.write_text(text, encoding="utf-8")
        details = " ".join(f.detail for f in checker.check(self.prd))
        self.assertNotIn("FCT-99", details)

    def test_an_id_quoted_as_brought_in_the_intake_is_found(self):
        intake = self.item / "intake.md"
        intake.write_text(
            intake.read_text(encoding="utf-8")
            + '\nbrought: "A desk count of 4.", FCT-99, 2026-12-20\n',
            encoding="utf-8",
        )
        brief = self.brief.read_text(encoding="utf-8").replace(
            "every booking goes through staff.",
            "every booking goes through staff (FCT-99).",
            1,
        )
        self.brief.write_text(brief, encoding="utf-8")
        details = " ".join(f.detail for f in checker.check(self.brief))
        self.assertNotIn("FCT-99", details)

    def test_a_cited_id_that_is_nowhere_is_reported(self):
        brief = self.brief.read_text(encoding="utf-8").replace(
            "every booking goes through staff.",
            "every booking goes through staff (FCT-99).",
            1,
        )
        self.brief.write_text(brief, encoding="utf-8")
        self.assertIn("BRF-M50", {f.code for f in checker.check(self.brief)})
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", self.item / "prd.md")
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        prd = self.item / "prd.md"
        prd.write_text(prd.read_text(encoding="utf-8").replace("(FCT-02)", "(FCT-99)"), encoding="utf-8")
        self.assertIn("PRD-M48", {f.code for f in checker.check(prd)})


class TargetSaysWhoGaveIt(CommandCase):
    def setUp(self):
        super().setUp()
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", self.brief)

    def findings(self):
        return checker.check(self.brief)

    def test_rests_on_intake_passes(self):
        text = self.brief.read_text(encoding="utf-8")
        self.assertIn("- **Rests on:** intake", text)
        self.assertEqual([f.line() for f in self.findings()], [])

    def test_rests_on_a_said_line_passes(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Rests on:** intake",
            "- **Rests on:** said: sponsor, 2026-12-20",
            1,
        )
        self.brief.write_text(text, encoding="utf-8")
        self.assertEqual([f.line() for f in self.findings()], [])

    def test_rests_on_a_question_id_passes(self):
        text = self.brief.read_text(encoding="utf-8")
        text = text.replace('status = "approved"', 'status = "in-review"')
        text = text.replace("- **Rests on:** intake", "- **Rests on:** OPQ-01", 1)
        text += (
            "\n## Open questions\n\n### OPQ-01 The self-booking target\n"
            "- **Owner:** sponsor\n- **Kind:** target\n"
            "- **Options:** (a) 70%. (b) 50%.\n"
            "- **Weighing:**\n  (a) Gives: more self-booking. Costs: members learn. Example: 7 in 10.\n"
            "  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.\n"
            "- **Recommendation:** (a).\n- **Reason:** The intake asks for 70%.\n"
        )
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in self.findings()}
        self.assertNotIn("BRF-M41", codes)
        self.assertNotIn("BRF-M51", codes)

    def test_an_expectation_without_rests_on_is_reported(self):
        text = self.brief.read_text(encoding="utf-8").replace("- **Rests on:** intake\n", "", 1)
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in self.findings()}
        self.assertIn("BRF-M51", codes)

    def test_rests_on_a_question_the_paper_lacks_is_reported(self):
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Rests on:** intake", "- **Rests on:** OPQ-99", 1
        )
        self.brief.write_text(text, encoding="utf-8")
        codes = {f.code for f in self.findings()}
        self.assertIn("BRF-M41", codes)

    def test_the_example_and_clean_briefs_carry_rests_on(self):
        for path in (
            ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/review/base/items/INIT-LIB-001/brief.md",
            ROOT / "evals/settle/base/items/INIT-LIB-001/brief.md",
        ):
            text = path.read_text(encoding="utf-8")
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertEqual(text.count("- **Rests on:**"), 3)


class ProductFactsLookedUpFirst(unittest.TestCase):
    def test_the_requirements_skill_lists_todays_product_facts_apart(self):
        text = skill("write-requirements")
        step = text.split("## New paper", 1)[1].split("\n2. ", 1)[0]
        lower = step.lower()
        self.assertIn("today's product", lower)
        self.assertIn("apart", lower)
        self.assertIn("code:", step)
        self.assertIn("ask a person only for what was not brought", lower)
        self.assertEqual(text.lower().count("today's product"), 1)
        for needle in ("graphiti", "arth", "company graph", "code graph", "search service"):
            self.assertNotIn(needle, text.lower())

    def test_the_restored_case_states_the_unconfirmed_as_fact(self):
        case = plant.load(ROOT / "tests/carried/prd/cases/prd-unconfirmed-as-fact.toml")
        self.assertIn("unconfirmed", (case.get("fault") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/prd/cases/prd-unconfirmed-as-fact.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


MISSING_ROLE_QUESTION = """
## Open questions

### OPQ-01 Who holds the desk rule
- **Owner:** counsel
- **Kind:** choice
- **Options:** (a) Staff keep the desk rule. (b) Members keep it.
- **Weighing:**
  (a) Gives: staff keep the rule. Costs: members wait. Example: a booking at the desk.
  (b) Gives: members keep the rule. Costs: staff lose the list. Example: a member books alone.
- **Recommendation:** (a).
- **Reason:** no basis found
- **Answer:** not known
- **Status:** not-known
- **Finds out:** counsel
"""


class RoleNobodyHolds(CommandCase):
    def setUp(self):
        super().setUp()
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text + MISSING_ROLE_QUESTION, encoding="utf-8")

    def test_a_role_the_programme_lacks_is_printed_once_and_the_step_stays(self):
        before = self.next_json()
        self.assertEqual(before["skill"], "review-paper")
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        listed = [line for line in out.splitlines() if "counsel" in line.lower() and "finds out" not in line.lower()]
        self.assertEqual(len(listed), 1)
        after = self.next_json()
        self.assertEqual(after["skill"], before["skill"])
        self.assertEqual(after.get("output"), before.get("output"))
        self.assertEqual(after.get("missing_roles"), ["counsel"])


NOTE_STANDS = (
    "### FND-02 A small undecided point\n- **Attribute:** BRF-J04\n"
    "- **Weight:** note\n- **Quote:** \"Staff.\"\n- **Why:** A small point.\n"
    "- **Rule:** Name the member.\n- **Status:** open\n"
    "- **Settled:** stands: the member is already named\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)

NOT_KNOWN_CHOICE = """
## Open questions

### OPQ-01 Whether a smaller version would do
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) The full change. (b) A smaller version.
- **Weighing:**
  (a) Gives: the full change. Costs: more work. Example: every booking.
  (b) Gives: a smaller version. Costs: less of the target. Example: half the bookings.
- **Recommendation:** (a).
- **Reason:** no basis found
- **Answer:** not known
- **Status:** not-known
- **Finds out:** sponsor
"""


class RecordMatchesThePaper(CommandCase):
    def in_review(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")

    def test_paper_sha_is_kept_and_next_says_when_the_paper_changed(self):
        self.in_review()
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        data = json.loads(sorted((self.root / "runs").rglob("*.json"))[-1].read_text(encoding="utf-8"))
        self.assertTrue(data.get("paper_sha"))
        before = self.next_json()
        self.assertEqual(before["skill"], "review-paper")
        text = self.brief.read_text(encoding="utf-8") + "\nA later sentence.\n"
        self.brief.write_text(text, encoding="utf-8")
        code, printed, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("changed", printed.lower())
        self.assertIn("shape-item", printed)
        after = self.next_json()
        self.assertEqual(after["skill"], before["skill"])
        self.assertTrue(after.get("paper_changed"))

    def test_options_changed_after_not_known_are_listed_for_the_owner(self):
        self.in_review()
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + NOT_KNOWN_CHOICE, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        before = self.next_json()
        text = self.brief.read_text(encoding="utf-8").replace(
            "(a) The full change. (b) A smaller version.",
            "(a) The full change. (b) Wait a year.",
        )
        self.brief.write_text(text, encoding="utf-8")
        code, printed, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("OPQ-01", printed)
        self.assertIn("sponsor", printed)
        after = self.next_json()
        self.assertEqual(after["skill"], before["skill"])
        changed = after.get("options_changed") or []
        self.assertTrue(any(row.get("id") == "OPQ-01" for row in changed))

    def test_recording_after_the_options_change_still_lists_the_question(self):
        self.in_review()
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + NOT_KNOWN_CHOICE, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        text = self.brief.read_text(encoding="utf-8").replace(
            "(a) The full change. (b) A smaller version.",
            "(a) The full change. (b) Wait a year.",
        )
        self.brief.write_text(text, encoding="utf-8")
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        after = self.next_json()
        changed = after.get("options_changed") or []
        self.assertTrue(any(row.get("id") == "OPQ-01" for row in changed), after)

    def test_a_new_answer_clears_the_options_changed_list(self):
        self.in_review()
        self.brief.write_text(self.brief.read_text(encoding="utf-8") + NOT_KNOWN_CHOICE, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        text = self.brief.read_text(encoding="utf-8").replace(
            "(a) The full change. (b) A smaller version.",
            "(a) The full change. (b) Wait a year.",
        )
        text = text.replace(
            "- **Answer:** not known\n- **Status:** not-known\n- **Finds out:** sponsor\n",
            "- **Answer:** (a) The full change.\n- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-29\n- **Status:** confirmed\n",
        )
        self.brief.write_text(text, encoding="utf-8")
        time.sleep(1.1)
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        after = self.next_json()
        changed = after.get("options_changed") or []
        self.assertFalse(any(row.get("id") == "OPQ-01" for row in changed), after)

    def test_writers_say_what_to_do_with_notes_after_a_review(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name)
            fixes = text.split("## Fixes after a review", 1)[1].split("## ", 1)[0].lower()
            with self.subTest(skill=name):
                self.assertIn("notes", fixes)
                self.assertIn("serve the expectations", fixes)
                self.assertIn("another role", fixes)
                self.assertIn("leave the rest open", fixes)

    def test_the_changed_note_case_still_passes_check(self):
        case = plant.load(ROOT / "tests/carried/review/cases/review-note-with-rule.toml")
        self.assertIn("note", (case.get("fault") or "").lower())
        with tempfile.TemporaryDirectory() as tmp:
            target = plant.plant(ROOT / "tests/carried/review/cases/review-note-with-rule.toml", Path(tmp) / "w")
            self.assertEqual([f.line() for f in checker.check(target)], [])


class NotesTheSeniorLetStand(CommandCase):
    programme = PROGRAMME_SENIOR

    def test_next_lists_notes_the_senior_role_let_stand_and_the_step_stays(self):
        self.git_name("meera")
        self.stop_brief(SETTLED_STANDS + NOTE_STANDS, rnd=2)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        before = self.next_json()
        code, printed, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("FND-02", printed)
        after = self.next_json()
        self.assertEqual(after["skill"], before["skill"])
        notes = after.get("notes_stood") or []
        self.assertTrue(any(row.get("id") == "FND-02" for row in notes))
        data = json.loads(sorted((self.root / "runs").rglob("*.json"))[-1].read_text(encoding="utf-8"))
        kept = data.get("settled") or []
        self.assertTrue(any(row.get("id") == "FND-02" for row in kept), data)

    def test_a_note_let_stand_stays_listed_after_the_next_reviewer_accepts_it(self):
        self.git_name("meera")
        self.stop_brief(SETTLED_STANDS + NOTE_STANDS, rnd=2)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        text = self.review.read_text(encoding="utf-8").replace(
            "- **Status:** open\n- **Settled:** stands: the member is already named\n",
            "- **Status:** accepted\n- **Settled:** stands: the member is already named\n",
        )
        self.review.write_text(text, encoding="utf-8")
        time.sleep(1.1)
        sent = dict(STDIN_BRIEF, skill="review-paper")
        code, out, err = self.record(self.review, json.dumps(sent))
        self.assertEqual(code, 0, err + out)
        after = self.next_json()
        notes = after.get("notes_stood") or []
        self.assertTrue(any(row.get("id") == "FND-02" for row in notes), after)

    def test_an_open_note_with_no_stands_is_not_listed_after_an_override(self):
        self.git_name("meera")
        bare = (
            "### FND-02 A small undecided point\n- **Attribute:** BRF-J04\n"
            "- **Weight:** note\n- **Quote:** \"Staff.\"\n- **Why:** A small point.\n"
            "- **Rule:** Name the member.\n- **Status:** open\n"
        )
        self.stop_brief(SETTLED_STANDS + bare, rnd=2)
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "settled"])
        self.assertEqual(code, 0, err + out)
        after = self.next_json()
        notes = after.get("notes_stood") or []
        self.assertFalse(any(row.get("id") == "FND-02" for row in notes), after)


class SeniorRoleHeldOnlyByAgent(unittest.TestCase):
    def test_a_senior_role_held_only_by_an_agent_is_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "prayog.toml").write_text(PROGRAMME_SENIOR_AGENT_ONLY, encoding="utf-8")
            data = programme.load(root)
            self.assertEqual(data["programme"], "LIB")
            text = programme.report(root)
            self.assertIn("senior-product", text)
            self.assertIn("agent", text.lower())


if __name__ == "__main__":
    unittest.main()


