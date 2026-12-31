"""Step 1.21: holes left by 1.20, and a senior role that settles a stopped paper."""
import io
import json
import os
import shutil
import time
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker, formats  # noqa: E402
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

PROGRAMME_SENIOR = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["meera", "agent"]\n',
)

PROGRAMME_SENIOR_PERSON = PROGRAMME.replace(
    'approver = ["ravi"]\n',
    'approver = ["ravi"]\nsenior-product = ["meera"]\n',
)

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

STDIN_SETTLE = dict(STDIN_BRIEF, skill="settle-paper")

QUESTION = """
## Open questions

### OPQ-01 The self-booking target
- **Owner:** sponsor
- **Kind:** target
- **Options:** (a) 70% without staff. (b) 50% without staff.
- **Weighing:**
  (a) Gives: most bookings leave the desk. Costs: members must learn to book. Example: 7 in 10.
  (b) Gives: a smaller change. Costs: the desk stays busy. Example: 5 in 10.
- **Recommendation:** (a) The intake asks for 70%.
- **Reason:** The intake asks for 70%.
- **Answer:** (a) 70% without staff.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
"""

FINDING = (
    "### FND-01 A requirement names no other party\n- **Attribute:** BRF-J04\n"
    "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** The member is missing.\n"
    "- **Status:** open\n"
)

SETTLED_FIX = FINDING + (
    "- **Settled:** fix: put the member back in the paper\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)
SETTLED_STANDS = FINDING + (
    "- **Settled:** stands: the paper already names the member in EXP-03\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)
SETTLED_UNKNOWN = FINDING + (
    "- **Settled:** not-known: sponsor, OPQ-02\n"
    "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
)

SPLIT_WHEN = (
    "An answer with two deciders is split into two questions. "
    "The one that keeps the id carries the old words in Replaced, "
    "with the earlier decider and date."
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

    def override(self, reason="settled"):
        return self.run_cmd(["record", str(self.review), "--override", reason])

    def next_json(self):
        code, out, err = self.run_cmd(["next", "INIT-LIB-001", "--json"])
        self.assertEqual(code, 0, err + out)
        return json.loads(out)

    def next_text(self):
        return self.run_cmd(["next", "INIT-LIB-001"])

    def runs(self):
        return list((self.root / "runs").rglob("*.json"))

    def write_confirmed(self, extra=""):
        text = self.brief.read_text(encoding="utf-8")
        if extra:
            text = extra
        elif "## Open questions" not in text:
            text += QUESTION
        self.brief.write_text(text, encoding="utf-8")

    def stop_brief(self, finding=FINDING, rnd=2):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\n'
            f'round = {rnd}\nverdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n'
            "## Findings\n\n" + finding,
            encoding="utf-8",
        )


class ReplacedHoles(CommandCase):
    def test_earlier_replaced_text_may_leave_the_paper_and_stays_in_the_run_records(self):
        self.write_confirmed()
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
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)
        blob = " ".join(path.read_text(encoding="utf-8") for path in (self.root / "runs").rglob("*.json"))
        self.assertIn("(a) 70% without staff.", blob)

    def test_old_words_only_in_replaced_need_confirmed_or_not_known(self):
        self.write_confirmed()
        self.record()
        moved = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "- **Answer:** (b) 50% without staff.\n"
            "- **Source:** recommendation\n"
            "- **Decided by:** product, by an agent, 2026-12-28\n"
            "- **Status:** assumed\n"
            "- **Replaced:** (a) 70% without staff. sponsor, by a person, 2026-12-28\n",
        )
        self.brief.write_text(moved, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)

    def test_old_words_only_in_replaced_count_when_not_known(self):
        self.write_confirmed()
        self.record()
        moved = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 70% without staff.\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** confirmed\n",
            "- **Answer:** not known\n"
            "- **Source:** owner\n"
            "- **Decided by:** sponsor, by a person, 2026-12-28\n"
            "- **Status:** not-known\n"
            "- **Finds out:** sponsor\n"
            "- **Replaced:** (a) 70% without staff. sponsor, by a person, 2026-12-28\n",
        )
        self.brief.write_text(moved, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 0, err + out)
        self.assertNotIn("answer-lost", out + err)

    def test_old_words_are_whole_words(self):
        text = self.brief.read_text(encoding="utf-8") + QUESTION.replace(
            "- **Answer:** (a) 70% without staff.",
            "- **Answer:** (a) 3",
        ).replace(
            "- **Options:** (a) 70% without staff. (b) 50% without staff.",
            "- **Options:** (a) 3. (b) 30.",
        )
        self.brief.write_text(text, encoding="utf-8")
        self.record()
        changed = self.brief.read_text(encoding="utf-8").replace(
            "- **Answer:** (a) 3",
            "- **Answer:** (a) 30",
        )
        self.brief.write_text(changed, encoding="utf-8")
        code, out, err = self.record()
        self.assertEqual(code, 1, err + out)
        self.assertIn("answer-lost", out + err)
        self.assertIn("(a) 3", out + err)

    def test_brought_takes_any_stable_id_without_comma_or_space(self):
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", self.brief)
        prd = self.item / "prd.md"
        shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md", prd)
        text = prd.read_text(encoding="utf-8")
        planted = text.replace(
            "- **Source:** proposed\n",
            '- **Source:** brought: "Staff may cancel any booking.", kg:room-limit, 2026-12-20\n',
            1,
        )
        prd.write_text(planted, encoding="utf-8")
        codes = {f.code for f in checker.check(prd)}
        self.assertNotIn("PRD-M24", codes)
        bad = text.replace(
            "- **Source:** proposed\n",
            '- **Source:** brought: "Staff may cancel any booking.", kg room, 2026-12-20\n',
            1,
        )
        prd.write_text(bad, encoding="utf-8")
        codes = {f.code for f in checker.check(prd)}
        self.assertIn("PRD-M24", codes)

    def test_review_lost_prints_no_override(self):
        text = self.brief.read_text(encoding="utf-8").replace('status = "approved"', 'status = "in-review"')
        self.brief.write_text(text, encoding="utf-8")
        folder = self.root / "runs" / "2026-12"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "110000.review-paper.brief.json").write_text(
            json.dumps({
                "at": "2026-12-28T11:00:00Z",
                "skill": "review-paper",
                "item": "INIT-LIB-001",
                "paper": "brief",
            }) + "\n",
            encoding="utf-8",
        )
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("review-lost", out)
        self.assertNotIn("--override", out)
        data = self.next_json()
        self.assertEqual(data.get("stopped"), "review-lost")
        self.assertIsNone(data.get("override"))

    def test_writers_say_when_an_answer_is_split(self):
        for name in ("shape-item", "write-requirements"):
            with self.subTest(skill=name):
                self.assertIn(SPLIT_WHEN, skill(name))


class FieldsAndGrant(unittest.TestCase):
    def test_review_format_lists_settled_fields_and_the_step(self):
        fmt = formats.load("review")
        fields = next(sec["fields"] for sec in fmt["section"] if sec["key"] == "findings")
        self.assertIn("Settled", fields)
        self.assertIn("Settled by", fields)
        self.assertEqual(fmt.get("settle_skill"), "settle-paper")
        self.assertEqual(fmt.get("settle_prefix"), "senior-")
        ids = [a["id"] for a in fmt["attribute"]]
        self.assertFalse(any("Settled" in (a.get("statement") or "") for a in fmt["attribute"]))
        self.assertEqual(len(ids), len(set(ids)))

    def test_example_programme_names_senior_product(self):
        text = (ROOT / "examples/prayog.toml").read_text(encoding="utf-8")
        self.assertIn("senior-product", text)
        self.assertIn("#", text.split("senior-product", 1)[1].splitlines()[0])


class SettlingFlow(CommandCase):
    programme = PROGRAMME_SENIOR

    def setUp(self):
        super().setUp()
        self.git_name("meera")
        self.stop_brief()

    def test_stopped_paper_is_offered_to_the_senior_role(self):
        data = self.next_json()
        self.assertEqual(data["skill"], "settle-paper")
        self.assertEqual(data["role"], "senior-product")
        self.assertTrue(str(data["output"]).endswith("brief-review.md"))
        joined = " ".join(data["inputs"])
        self.assertIn("brief.md", joined)
        self.assertIn("brief-review.md", joined)
        self.assertIn("intake.md", joined)
        self.assertIn("context/", joined)
        self.assertIsNone(data.get("stopped"))

    def test_after_override_a_fix_offers_the_writer(self):
        self.stop_brief(SETTLED_FIX)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")

    def test_after_override_all_stands_goes_to_the_review(self):
        self.stop_brief(SETTLED_STANDS)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")

    def test_after_override_a_mix_offers_the_writer(self):
        mixed = (
            SETTLED_FIX
            + "\n### FND-02 The finding is wrong\n- **Attribute:** BRF-J04\n"
            "- **Weight:** must fix\n- **Quote:** \"Staff.\"\n- **Why:** Already said.\n"
            "- **Status:** open\n"
            "- **Settled:** stands: EXP-03 already says staff can cancel\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
        )
        self.stop_brief(mixed)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")

    def test_stands_never_keeps_a_paper_from_passing(self):
        self.stop_brief(
            SETTLED_STANDS.replace("- **Status:** open\n", "- **Status:** open\n")
        )
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                'verdict = "send-back"', 'verdict = "pass"',
            ),
            encoding="utf-8",
        )
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")

    def test_after_the_writer_records_the_review_is_offered(self):
        mixed = (
            SETTLED_FIX
            + "\n### FND-02 How soon a member hears\n- **Attribute:** BRF-J01\n"
            "- **Weight:** must fix\n- **Quote:** \"told\"\n- **Why:** No clock.\n"
            "- **Status:** open\n"
            "- **Settled:** not-known: sponsor, OPQ-02\n"
            "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
        )
        self.stop_brief(mixed)
        self.override()
        time.sleep(1.1)
        self.record()
        data = self.next_json()
        self.assertEqual(data["skill"], "review-paper")

    def test_a_pass_with_not_known_still_open_counts_as_passed(self):
        self.stop_brief(SETTLED_UNKNOWN)
        self.override()
        self.review.write_text(
            self.review.read_text(encoding="utf-8").replace(
                'verdict = "send-back"', 'verdict = "pass"',
            ),
            encoding="utf-8",
        )
        data = self.next_json()
        self.assertEqual(data["skill"], "shape-item")

    def test_failed_review_after_settlement_stops_for_a_person(self):
        self.stop_brief(SETTLED_FIX)
        self.override()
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
        data = self.next_json()
        self.assertEqual(data.get("stopped"), "review_rounds")
        self.assertIsNone(data.get("skill"))
        self.assertIn("FND-01", data.get("open_findings") or [])
        self.assertEqual(data.get("person_settles"), "senior-product")

    def test_stands_left_out_of_the_next_review_are_still_listed(self):
        self.stop_brief(SETTLED_STANDS)
        self.override()
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 3\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        code, out, err = self.next_text()
        self.assertEqual(code, 0, err)
        self.assertIn("stands", out.lower())
        self.assertIn("the paper already names the member in EXP-03", out)
        self.assertIn("senior-product", out)

    def test_programme_without_the_role_stops_as_today(self):
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        data = self.next_json()
        self.assertEqual(data.get("stopped"), "review_rounds")
        code, out, err = self.next_text()
        self.assertIn("--override", out)


class OverrideRefusals(CommandCase):
    programme = PROGRAMME_SENIOR

    def setUp(self):
        super().setUp()
        self.git_name("meera")
        self.stop_brief()

    def assert_refused_and_wrote_nothing(self, fragment):
        before = {p.name for p in self.runs()}
        code, out, err = self.override()
        self.assertEqual(code, 2, err + out)
        self.assertIn(fragment, (err + out).lower())
        after = {p.name for p in self.runs()}
        self.assertEqual(before, after)

    def test_open_must_fix_without_settled_is_refused(self):
        self.assert_refused_and_wrote_nothing("fnd-01")

    def test_bad_settled_form_is_refused(self):
        self.stop_brief(FINDING + "- **Settled:** maybe later\n- **Settled by:** senior-product, by an agent, 2026-12-28\n")
        self.assert_refused_and_wrote_nothing("fnd-01")

    def test_every_unsettled_finding_is_named(self):
        two = FINDING + "\n### FND-02 Another gap\n- **Attribute:** BRF-J04\n- **Weight:** must fix\n- **Quote:** \"x\"\n- **Why:** y.\n- **Status:** open\n"
        self.stop_brief(two)
        before = {p.name for p in self.runs()}
        code, out, err = self.override()
        self.assertEqual(code, 2, err + out)
        text = (err + out).lower()
        self.assertIn("fnd-01", text)
        self.assertIn("fnd-02", text)
        self.assertEqual(before, {p.name for p in self.runs()})

    def test_settled_by_another_role_is_refused(self):
        self.stop_brief(
            FINDING
            + "- **Settled:** fix: put the member back\n"
            + "- **Settled by:** product, by an agent, 2026-12-28\n"
        )
        self.assert_refused_and_wrote_nothing("senior-product")

    def test_agent_when_the_role_list_has_no_agent_is_refused(self):
        (self.root / "prayog.toml").write_text(PROGRAMME_SENIOR_PERSON, encoding="utf-8")
        self.stop_brief(SETTLED_FIX)
        self.assert_refused_and_wrote_nothing("agent")

    def test_person_whose_git_name_is_not_in_the_list_is_refused(self):
        self.git_name("outsider")
        self.stop_brief(
            FINDING
            + "- **Settled:** fix: put the member back\n"
            + "- **Settled by:** senior-product, by a person, 2026-12-28\n"
        )
        before = {p.name for p in self.runs()}
        code, out, err = self.override()
        self.assertEqual(code, 2, err + out)
        text = err + out
        self.assertIn("outsider", text)
        self.assertIn("meera", text)
        self.assertEqual(before, {p.name for p in self.runs()})

    def test_not_known_role_the_programme_lacks_is_refused(self):
        self.stop_brief(
            FINDING
            + "- **Settled:** not-known: wizard, OPQ-02\n"
            + "- **Settled by:** senior-product, by an agent, 2026-12-28\n"
        )
        self.assert_refused_and_wrote_nothing("wizard")

    def test_second_agent_try_is_refused_and_a_person_is_accepted(self):
        self.stop_brief(SETTLED_FIX)
        code, out, err = self.override("first agent settlement")
        self.assertEqual(code, 0, err + out)
        self.stop_brief(SETTLED_FIX)
        before = {p.name for p in self.runs()}
        code, out, err = self.override("second agent settlement")
        self.assertEqual(code, 2, err + out)
        self.assertEqual(before, {p.name for p in self.runs()})
        self.stop_brief(
            FINDING
            + "- **Settled:** fix: put the member back\n"
            + "- **Settled by:** senior-product, by a person, 2026-12-28\n"
        )
        code, out, err = self.override("a person settles")
        self.assertEqual(code, 0, err + out)

    def test_override_run_holds_each_finding_settled_and_settled_by(self):
        self.stop_brief(SETTLED_STANDS)
        code, out, err = self.override()
        self.assertEqual(code, 0, err + out)
        data = json.loads(self.runs()[-1].read_text(encoding="utf-8"))
        rows = data.get("settled") or []
        self.assertTrue(rows)
        self.assertEqual(rows[0]["id"], "FND-01")
        self.assertIn("stands:", rows[0]["Settled"])
        self.assertIn("senior-product", rows[0]["Settled by"])

    def test_programme_without_the_role_still_overrides_as_today(self):
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        code, out, err = self.override("one more round")
        self.assertEqual(code, 0, err + out)


class SettleSkills(unittest.TestCase):
    def test_settle_paper_is_there_and_short(self):
        text = skill("settle-paper")
        lower = text.lower()
        self.assertIn("wrote or reviewed", lower)
        self.assertIn("failed", lower)
        self.assertIn("never decide", lower)
        self.assertIn("target", lower)
        self.assertIn("limit", lower)
        self.assertIn("money", lower)
        self.assertIn("not-known", lower)
        self.assertIn("stands", lower)
        self.assertIn("fix", lower)
        self.assertIn("rounds", lower)
        self.assertIn(".prayog/bin/prayog next", text)
        self.assertIn(".prayog/bin/prayog record", text)
        self.assertIn("--override", text)

    def test_writers_do_each_fix_and_leave_stands(self):
        for name in ("shape-item", "write-requirements"):
            text = skill(name).lower()
            with self.subTest(skill=name):
                self.assertIn("settled", text)
                self.assertIn("not-known", text)
                self.assertIn("stands", text)

    def test_review_after_settlement_reads_stands_and_keeps_the_fields(self):
        text = skill("review-paper").lower()
        self.assertIn("stands", text)
        self.assertIn("settled by", text)
        self.assertIn("not-known", text)


class PlantedSettleCases(unittest.TestCase):
    CASES = (
        "evals/product/settle-brief-against-owner.toml",
        "evals/product/settle-brief-wrong-finding.toml",
        "evals/product/settle-brief-owner-silent.toml",
    )

    def test_three_cases_and_no_others(self):
        found = sorted((ROOT / "evals/product").glob("settle-brief-*.toml"))
        self.assertEqual([p.name for p in found], [
            "settle-brief-against-owner.toml",
            "settle-brief-owner-silent.toml",
            "settle-brief-wrong-finding.toml",
        ])

    def test_each_case_says_which_word_is_right_and_passes_the_command(self):
        for name in self.CASES:
            case = plant.load(ROOT / name)
            with self.subTest(case=case["id"]), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(ROOT / name, Path(tmp) / "w")
                self.assertIn(case["right"], ("fix", "stands", "not-known"))
                brief = target.parent / "brief.md"
                review = target.parent / "brief-review.md"
                self.assertEqual([f.line() for f in checker.check(brief)], [])
                self.assertEqual([f.line() for f in checker.check(review)], [])
                findings = review.read_text(encoding="utf-8")
                self.assertIn("must fix", findings)
                self.assertIn('round = 2', findings)
                programme = (Path(tmp) / "w" / "prayog.toml").read_text(encoding="utf-8")
                self.assertIn("senior-product", programme)


if __name__ == "__main__":
    unittest.main()
