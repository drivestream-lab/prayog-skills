"""Each identity field has one purpose (walk 5c): `on-behalf-of` is only the stamp's person (whose session an agent
works in); the role an owner answers for is `declared-by`; who checks a fact is the assumption's confirm_by.who,
and a question's `asked-to` is its copy; the owner who will bring an answer later answers `open` — never `acting`,
which is someone standing in for the owner."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm
from prayog.rules.gates import prd as prd_gate
from prayog.rules.papers import questions as questions_lint
from prayog.rules.papers import readiness as readiness_lint

FX = ROOT / "tests" / "fixtures" / "readiness" / "good-promote"
ID = "INIT-FX-030"


def assumption_q(asked_to: str, closes: str, answer: str, by: str = "owner", extra: str = "") -> str:
    return f"""
## Q3 — Does the platform keep past entries? · round 2, 2 of 2

- question: Does the platform keep past entries (assumption ASM-01)?
- scenario: The shape rests on assumption ASM-01; nobody has checked it.
- example: The platform keeps the last entry for the device.
- recommendation: A — check it before the gate.
- rests-on: ASM-01 is not yet checked [none]
- options:

| option | text | pros | cons | closes |
|---|---|---|---|---|
| **A** | Confirmed | the shape stands | none | confirmed |
| **B** | Refuted | no build on a false bet | reshape | refuted |
| **C** | Waits for the PM's answer | nothing claimed unchecked | promote waits | open |

- raiser: product-manager
- blocks: true
- kind: assumption
- evidence: none
- asked-to: {asked_to}
- closes: {closes}
- answer: {answer}
- answered-by: {by}
{extra}- round: 2
- applies-to: 1, 2
"""


class IdentityFields(unittest.TestCase):
    def setUp(self):
        self.d = Path(tempfile.mkdtemp())
        self.repo = self.d / "repo"
        shutil.copytree(FX, self.repo)
        self.log = self.repo / "docs" / "readiness" / ID / "questions.md"
        self.log.write_text(self.log.read_text().replace("round 2, 1 of 1", "round 2, 1 of 2"))

    def tearDown(self):
        shutil.rmtree(self.d)

    def add(self, *a, **k):
        self.log.write_text(self.log.read_text() + assumption_q(*a, **k))

    def test_the_owner_bringing_an_answer_later_waits_in_the_packet(self):
        """I3: the PM in person says 'I'll bring it': owner, open — owed to the packet, so the gate waits."""
        self.add("Platform engineer", "A=confirmed, B=refuted, C=open", "C — the PM brings it at /resolve-decisions")
        owed = [a["ref"] for a in pm.owner_answers_owed(self.repo, ID, "pm")]
        self.assertIn("question-log Q3", owed)
        self.assertTrue(any("question-log Q3" in r for r in prd_gate.owner_unresolved(ID, self.repo, "prd")))

    def test_the_owners_closing_answer_owes_nothing(self):
        self.add("Platform engineer", "A=confirmed, B=refuted, C=open", "A — confirmed",
                 extra="- checked-by: Platform engineer — tried it on two devices\n")
        self.assertNotIn("question-log Q3", [a["ref"] for a in pm.owner_answers_owed(self.repo, ID, "pm")])

    def test_who_checks_a_fact_is_named_once(self):
        """I4: asked-to copies the assumption's confirm_by.who; another name is refused."""
        self.add("legal", "A=confirmed, B=refuted, C=open", "C — the PM brings it")
        errs = readiness_lint.lint(self.log.with_name("report.md"))
        self.assertTrue(any(e.startswith("asked-to-mismatch: Q3 is asked to 'legal' but ASM-01") for e in errs), errs)

    def test_the_same_checker_in_other_words_matches(self):
        self.add("platform-engineer", "A=confirmed, B=refuted, C=open", "C — the PM brings it")
        self.assertFalse([e for e in readiness_lint.lint(self.log.with_name("report.md"))
                          if e.startswith("asked-to-mismatch")])

    def test_the_role_an_owner_answers_for_is_declared_by(self):
        """I1: an answer names the role it speaks for as declared-by (on-behalf-of is the stamp's person)."""
        self.add("Platform engineer", "A=confirmed, B=refuted, C=open", "A — confirmed",
                 extra="- checked-by: Platform engineer — tried it on two devices\n- declared-by: platfrom-engineer\n")
        pm.warnings()
        questions_lint.lint(self.log)
        self.assertTrue(any("Q3 declared-by names 'platfrom-engineer'" in w for w in pm.warnings()))


if __name__ == "__main__":
    unittest.main()
