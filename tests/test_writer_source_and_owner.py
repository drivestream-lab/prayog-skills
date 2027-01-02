"""P7: a behaviour follows its question, and a heavy agreed-open needs the owner in person."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import checker  # noqa: E402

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

OWNED = """
## Open questions

### OPQ-01 How staff find a booking
- **Owner:** product
- **Kind:** choice
- **Options:** (a) By member name. (b) By room and time.
- **Weighing:**
  (a) Gives: staff type a name. Costs: two members can share a name. Example: staff search Asha.
  (b) Gives: the slot names the booking. Costs: staff need the room. Example: staff open Room 2 at 10:00.
- **Recommendation:** (b) The room and time are already on the desk list.
- **Reason:** no basis found
- **Answer:** By room and time.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-28
- **Status:** assumed
"""

DECIDED = """
## Open questions

### OPQ-01 How staff find a booking
- **Owner:** sponsor
- **Kind:** choice
- **Options:** (a) By member name. (b) By room and time.
- **Weighing:**
  (a) Gives: staff type a name. Costs: two members can share a name. Example: staff search Asha.
  (b) Gives: the slot names the booking. Costs: staff need the room. Example: staff open Room 2 at 10:00.
- **Recommendation:** (b) The room and time are already on the desk list.
- **Reason:** no basis found
- **Answer:** By room and time.
- **Source:** recommendation
- **Decided by:** product, by an agent, 2026-12-28
- **Status:** assumed
"""

MONEY = """
## Open questions

### OPQ-01 May the first release take a deposit
- **Owner:** sponsor
- **Kind:** money
- **Options:** (a) No deposit in the first release. (b) A deposit of one hour.
- **Weighing:**
  (a) Gives: members book with no payment. Costs: a no-show costs the library nothing extra to collect. Example: a member books and does not come.
  (b) Gives: a no-show leaves a deposit. Costs: payments come into scope. Example: a member pays for one hour.
- **Recommendation:** (a) Payments are out of scope.
- **Reason:** no basis found
- **Answer:** No deposit in the first release.
- **Source:** owner
- **Meanwhile:** No deposit is taken.
- **Look again:** 8 weeks after launch
- **Decided by:** {decided}
- **Status:** agreed-open
"""


def skill(name: str) -> str:
    return (ROOT / "skills" / name / "SKILL.md").read_text(encoding="utf-8")


class WriterSourceAndOwner(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "prayog.toml").write_text(PROGRAMME, encoding="utf-8")
        item = self.root / "items" / "INIT-LIB-001"
        item.mkdir(parents=True)
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/brief.md", item / "brief.md")
        shutil.copy(ROOT / "evals/brief/base/items/INIT-LIB-001/intake.md", item / "intake.md")
        self.brief = item / "brief.md"
        text = self.brief.read_text(encoding="utf-8").replace(
            'status = "approved"', 'status = "in-review"'
        )
        self.brief.write_text(text, encoding="utf-8")

    def tearDown(self):
        self.tmp.cleanup()

    def findings(self):
        return checker.check(self.brief)

    def source_from(self, questions: str):
        text = self.brief.read_text(encoding="utf-8").replace(
            "- **Source:** intake\n",
            "- **Source:** OPQ-01\n",
            1,
        )
        self.brief.write_text(text + questions, encoding="utf-8")

    def test_a_behaviour_sourced_from_a_question_the_writer_owns_is_reported(self):
        self.source_from(OWNED)
        held = [f for f in self.findings() if f.code == "BRF-M55" and f.where == "BHV-01"]
        self.assertTrue(held, [f.line() for f in self.findings()])

    def test_a_behaviour_sourced_from_a_question_the_writer_decided_is_reported(self):
        self.source_from(DECIDED)
        held = [f for f in self.findings() if f.code == "BRF-M55" and f.where == "BHV-01"]
        self.assertTrue(held, [f.line() for f in self.findings()])

    def write_money(self, decided: str):
        text = self.brief.read_text(encoding="utf-8") + MONEY.format(decided=decided)
        self.brief.write_text(text, encoding="utf-8")

    def test_agreed_open_on_money_by_an_agent_is_reported(self):
        self.write_money("sponsor, by an agent, 2026-12-28")
        codes = {f.code for f in self.findings()}
        self.assertIn("BRF-M54", codes)

    def test_agreed_open_on_money_by_another_role_in_person_is_reported(self):
        self.write_money("product, by a person, 2026-12-28")
        codes = {f.code for f in self.findings()}
        self.assertIn("BRF-M54", codes)

    def test_agreed_open_on_money_by_the_owner_in_person_passes(self):
        self.write_money("sponsor, by a person, 2026-12-28")
        self.assertEqual([f.line() for f in self.findings()], [])

    def test_review_treats_a_confirmed_open_point_as_the_finding(self):
        text = skill("review-paper")
        self.assertNotIn(
            "A confirmed answer that goes on with a point open is the owner's decision only when the owner gave it",
            text,
        )
        self.assertIn("agreed-open", text)
        self.assertIn("we go on with this open", text)
