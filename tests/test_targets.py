"""Every question names what it clears (`targets:`), and only its targets are asked or settled
(references/question-message.md § Targets): untargeted, bad-target, unregistered-assumed; the readiness "asked"
checks read targets (mentioned is not settled); the PRD's status is the answered close (close-mismatch); a rival
carries an answered assumption or reopens it and asks again."""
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
from prayog import manifest as pm
from prayog.rules.papers import prd as prd_lint
from prayog.rules.papers import questions as questions_lint
from prayog.rules.papers import readiness as readiness_lint

FX = ROOT / "tests" / "fixtures"
ID = "INIT-FX-030"


def asm_q(n: int, rnd: int, i: int, k: int, applies: str, targets: str, answer: str = "A — confirmed",
          question: str = "Does the platform keep past entries (assumption ASM-01)?") -> str:
    """A persisted assumption question checked by its checker, closing its targets."""
    return f"""
## Q{n} — Does the platform keep past entries · round {rnd}, {i} of {k}

- question: {question}
- scenario: The shape rests on assumption ASM-01; the platform engineer checks it.
- example: The platform keeps the last entry for the device.
- recommendation: A — the platform engineer read the store's retention setting.
- rests-on: the store's retention setting [observed: the platform engineer's answer]
- options:

| option | text | pros | cons | closes |
|---|---|---|---|---|
| **A** | Confirmed | the shape stands | none | confirmed |
| **B** | Refuted | no build on a false fact | reshape | refuted |

- raiser: product-manager
- blocks: true
- kind: assumption
- evidence: none
- asked-to: Platform engineer
- closes: A=confirmed, B=refuted
- checked-by: Platform engineer — the store's retention setting, ops/store.yaml
- answer: {answer}
- answered-by: owner
- round: {rnd}
- applies-to: {applies}
- targets: {targets}
"""


def edit_manifest(path: Path, fn) -> None:
    text = path.read_text(encoding="utf-8")
    m = re.search(r"```json\n(.*?)\n```", text, re.S)
    data = json.loads(m.group(1))
    fn(data)
    path.write_text(text[:m.start(1)] + json.dumps(data, indent=2) + text[m.end(1):], encoding="utf-8")


def asm(data: dict, **kw) -> None:
    a = next(x for x in data["assumptions"] if x["id"] == "ASM-01")
    a.update(kw)


class Fixture(unittest.TestCase):
    base = "readiness/good-candidate-2"

    def setUp(self) -> None:
        self.d = Path(tempfile.mkdtemp())
        shutil.copytree(FX / self.base, self.d / "ws")
        self.docs = self.d / "ws" / "docs"
        self.log = self.docs / "readiness" / ID / "questions.md"

    def tearDown(self) -> None:
        shutil.rmtree(self.d)

    def add(self, block: str, head: tuple[str, str] | None = None) -> None:
        text = self.log.read_text(encoding="utf-8")
        if head:
            text = text.replace(*head)
        self.log.write_text(text + block, encoding="utf-8")

    def codes(self, errs: list[str], *want: str) -> list[str]:
        return [e for e in errs if e.split(":", 1)[0] in want or e.startswith(tuple(f"question-log: {w}" for w in want))]


class Targets(Fixture):
    def test_a_question_names_what_it_clears(self) -> None:
        text = self.log.read_text(encoding="utf-8")
        self.log.write_text(text.replace("- targets: R18\n", "", 1), encoding="utf-8")
        self.assertTrue(any(e.startswith("untargeted: Q1") for e in questions_lint.lint(self.log)))
        self.log.write_text(text.replace("- targets: R18\n", "- targets: REQ-01\n", 1), encoding="utf-8")
        self.assertTrue(any(e.startswith("bad-target: Q1 targets REQ-01, which is not") for e in questions_lint.lint(self.log)))
        self.log.write_text(text.replace("- targets: E1\n", "- targets: ASM-77\n", 1), encoding="utf-8")
        self.assertTrue(any(e.startswith("bad-target: Q2 targets ASM-77, which the item's papers do not define")
                            for e in questions_lint.lint(self.log)))
        self.log.write_text(text.replace("- targets: R18\n", "- targets: ASM-01, R4\n", 1), encoding="utf-8")
        self.assertEqual(self.codes(questions_lint.lint(self.log), "untargeted", "bad-target"), [])

    def test_an_earlier_rounds_answer_keeps_a_target_a_revise_closed(self) -> None:
        """A revise closes a settled OPQ and replaces it everywhere it was cited; the answered question that
        settled it is history, so its target is not checked against today's papers. The current round's
        questions still are."""
        text = self.log.read_text(encoding="utf-8")
        q1 = text.replace("- targets: R18\n", "- targets: OPQ-77\n", 1)
        self.log.write_text(q1, encoding="utf-8")
        self.assertEqual(self.codes(questions_lint.lint(self.log), "bad-target"), [])
        q2 = q1.replace("- targets: E1\n", "- targets: OPQ-78\n", 1)
        self.log.write_text(q2, encoding="utf-8")
        self.assertTrue(any(e.startswith("bad-target: Q2 targets OPQ-78, which the item's papers do not define")
                            for e in questions_lint.lint(self.log)))

    def test_an_assumed_fact_is_an_entry_of_the_register(self) -> None:
        text = self.log.read_text(encoding="utf-8")
        line = "- rests-on: the item's papers this question cites [observed: the papers named in the scenario]"
        for fact, bad in (("[assumed]", True), ("[assumed: ASM-09]", True), ("[assumed: ASM-01]", False)):
            self.log.write_text(text.replace(line, line + f"; visitors retry once {fact}", 1), encoding="utf-8")
            got = self.codes(questions_lint.lint(self.log), "unregistered-assumed")
            self.assertEqual(bool(got), bad, (fact, got))

    def test_mentioned_is_not_asked(self) -> None:
        """An open assumption named in a question's words but not in its targets is still unasked."""
        cand = self.docs / "prd" / ID / "2.md"
        edit_manifest(cand, lambda m: asm(m, kind="fact", confirm_by={"who": "Platform engineer",
                                                                      "stage": "readiness"}))
        report = self.docs / "readiness" / ID / "report.md"
        q = asm_q(3, 2, 2, 2, "2", "R8", answer="A — confirmed")
        self.add(q, ("round 2, 1 of 1", "round 2, 1 of 2"))
        self.assertTrue(self.codes(readiness_lint.lint(report), "unasked-kill-assumption"))
        self.log.write_text(self.log.read_text(encoding="utf-8").replace("- targets: R8", "- targets: ASM-01"),
                            encoding="utf-8")
        self.assertEqual(self.codes(readiness_lint.lint(report), "unasked-kill-assumption", "unasked-unknown"), [])


class CarryAndReopen(Fixture):
    """#8: an assumption answered for candidate 1 is carried by candidate 2 (status kept, not asked again) or
    reopened by it (status open, asked again) — both pass re-asked and bad-reopen."""

    def setUp(self) -> None:
        super().setUp()
        self.c1, self.c2 = self.docs / "prd" / ID / "1.md", self.docs / "prd" / ID / "2.md"
        self.report = self.docs / "readiness" / ID / "report.md"
        settled = dict(status="confirmed", evidence="declared", status_note="Platform engineer, ops/store.yaml")
        edit_manifest(self.c1, lambda m: asm(m, **settled))
        self.settled = settled
        self.add(asm_q(3, 2, 2, 3, "1", "ASM-01"), ("round 2, 1 of 1", "round 2, 1 of 3"))

    def errs(self) -> list[str]:
        return self.codes(readiness_lint.lint(self.report) + prd_lint.lint(self.c2), "re-asked", "bad-reopen",
                          "uncarried-answer")

    def test_carried_keeps_the_status_and_is_not_asked_again(self) -> None:
        edit_manifest(self.c2, lambda m: asm(m, **self.settled))
        self.assertEqual(self.errs(), [])
        self.add(asm_q(4, 2, 3, 3, "2", "ASM-01"))
        self.assertTrue(any(e.startswith("re-asked: Q4 asks ASM-01 (settled by Q3)") for e in self.errs()))

    def test_reopened_is_open_and_asked_again(self) -> None:
        edit_manifest(self.c2, lambda m: (asm(m, status="open"), m.__setitem__(
            "reopens", [{"ref": "ASM-01", "why": "candidate 2 keeps entries in a new store"}])))
        self.add(asm_q(4, 2, 3, 3, "2", "ASM-01"))
        self.assertEqual(self.errs(), [])
        edit_manifest(self.c2, lambda m: asm(m, **self.settled))
        self.assertTrue(any(e.startswith("bad-reopen: ASM-01 is reopened but confirmed") for e in self.errs()))

    def test_naming_it_in_words_never_counts_as_asking_it_again(self) -> None:
        edit_manifest(self.c2, lambda m: asm(m, **self.settled))
        self.add(asm_q(4, 2, 3, 3, "2", "R8"))   # mentions ASM-01, targets a row: not a re-ask
        self.assertEqual(self.codes(self.errs(), "re-asked"), [])


class CloseMismatch(Fixture):
    """#3: the PRD's status of an answered assumption is the answer's close."""
    base = "walk/post-promote"

    def test_the_live_prd_holds_the_answered_close(self) -> None:
        live = self.docs / "prd" / f"{ID}.md"
        self.add(asm_q(3, 2, 2, 2, "1", "ASM-01", answer="B — refuted"), ("round 2, 1 of 1", "round 2, 1 of 2"))
        self.assertTrue(any(e.startswith("close-mismatch: ASM-01 is 'confirmed' here, but readiness Q3 closed it "
                                         "refuted") for e in prd_lint.lint(live)))
        self.log.write_text(self.log.read_text(encoding="utf-8").replace("answer: B — refuted", "answer: A — confirmed"),
                            encoding="utf-8")
        self.assertEqual(self.codes(prd_lint.lint(live), "close-mismatch"), [])

    def test_a_later_answer_to_the_same_assumption_wins(self) -> None:
        live = self.docs / "prd" / f"{ID}.md"
        self.add(asm_q(3, 2, 2, 3, "1", "ASM-01", answer="B — refuted"), ("round 2, 1 of 1", "round 2, 1 of 3"))
        self.add(asm_q(4, 2, 3, 3, "1", "ASM-01", answer="A — confirmed"))
        self.assertEqual(self.codes(prd_lint.lint(live), "close-mismatch"), [])


class PacketHoldsChoices(Fixture):
    """#5: a fact its checker answered is that role's answer, never an owner item in the packet; an owner's choice
    answered for them waits there; a fact the PM brings waits there as a fact, outside the cap."""
    base = "readiness/good-owner-packet"

    def setUp(self) -> None:
        super().setUp()
        self.packet = self.log.with_name("decisions.md")

    def fact(self, by: str, answer: str = "A — confirmed") -> None:
        self.add(asm_q(3, 2, 2, 2, "1", "ASM-01", answer=answer).replace("answered-by: owner", f"answered-by: {by}"),
                 ("round 2, 1 of 1", "round 2, 1 of 2"))

    def owed(self) -> list[str]:
        return [a["ref"] for a in pm.owner_answers_owed(self.d / "ws", ID, "pm")]

    def test_a_fact_its_checker_answered_is_never_owed(self) -> None:
        self.fact("Platform engineer")
        self.assertEqual(self.codes(questions_lint.lint(self.log), "role-answered-choice"), [])
        self.assertNotIn("question-log Q3", self.owed())

    def test_a_role_answers_only_the_fact_it_checks(self) -> None:
        self.fact("Platform engineer", answer="B — refuted")
        self.assertEqual(self.codes(questions_lint.lint(self.log), "role-answered-choice"), [])
        text = self.log.read_text(encoding="utf-8")
        for bad in (text.replace("- answered-by: Platform engineer", "- answered-by: legal"),
                    text.replace("- checked-by: Platform engineer — the store's retention setting, ops/store.yaml\n",
                                 "")):
            self.log.write_text(bad, encoding="utf-8")
            self.assertTrue(self.codes(questions_lint.lint(self.log), "role-answered-choice"))

    def test_an_owner_choice_answered_for_them_is_owed(self) -> None:
        self.fact("acting")
        self.assertIn("question-log Q3", self.owed())

    def test_a_checked_fact_in_the_packet_is_refused(self) -> None:
        self.fact("Platform engineer")
        entry = asm_q(3, 1, 3, 3, "1", "ASM-01", answer="").replace("- answered-by: owner\n", "") + \
            "- from: question-log Q3\n- provisional: A — confirmed\n"
        text = self.packet.read_text(encoding="utf-8").replace("1 of 2", "1 of 3").replace("2 of 2", "2 of 3")
        self.packet.write_text(text + entry, encoding="utf-8")
        self.assertTrue(any("fact-in-packet: Q3" in e for e in questions_lint.lint(self.packet, review=False)))
        self.packet.write_text(text, encoding="utf-8")
        self.assertEqual(self.codes(questions_lint.lint(self.packet, review=False), "fact-in-packet"), [])

    def test_a_brought_fact_waits_outside_the_cap(self) -> None:
        cap = pm.contract()["decision_packet"]["cap"]
        head, _, rest = self.packet.read_text(encoding="utf-8").partition("## Q1")
        q2 = "## Q2" + rest.split("## Q2", 1)[1]
        k = cap + 1
        entries = [q2.replace("## Q2 — Which candidate do you promote · round 1, 2 of 2",
                              f"## Q{i} — Which candidate do you promote · round 1, {i} of {k}")
                   .replace("from: question-log Q2", f"from: question-log Q{i}") for i in range(1, k + 1)]
        over = head + "\n".join(entries)
        self.packet.write_text(over, encoding="utf-8")
        self.assertTrue(self.codes(questions_lint.lint(self.packet, review=False), "packet-over-cap"))
        brought = over.replace(f"- from: question-log Q{k}\n", f"- from: question-log Q{k}\n"
                                                                 f"- brought-by: platform team, by Friday\n")
        self.packet.write_text(brought, encoding="utf-8")
        self.assertEqual(self.codes(questions_lint.lint(self.packet, review=False), "packet-over-cap"), [])


if __name__ == "__main__":
    unittest.main()
