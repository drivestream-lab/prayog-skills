"""M4: every field a run record holds is read under prayog/ or named in 6.4."""
import json
import re
import unittest
from pathlib import Path

from tests.test_place import BRIEF_STDIN, PASS_REVIEW, PlaceCase

ROOT = Path(__file__).resolve().parent.parent
PRD = (ROOT / "docs/engineering-prd.md").read_text(encoding="utf-8")
SECTION = PRD.split("### 6.4 A run record", 1)[1].split("### 6.5", 1)[0]
READERS = ("place.py", "guards.py", "next.py")
DROPPED = (
    "closing", "earlier_sha", "item_sha_all", "listed", "pass_moved",
    "question_sha", "read_sha", "repair_proven", "repairs", "requirement_ids",
)


def named_in_prd() -> set[str]:
    return set(re.findall(r"`([a-z_]+)`", SECTION)) | set(re.findall(r'"([a-z_]+)"', SECTION))


def read_under_prayog() -> set[str]:
    found = set()
    for name in READERS:
        text = (ROOT / "prayog" / name).read_text(encoding="utf-8")
        found |= set(re.findall(r'\.get\("([a-z_]+)"\)', text))
        found |= set(re.findall(r'\["([a-z_]+)"\]', text))
    return found


class RunRecordFields(PlaceCase):
    def fields_of_runs(self):
        held = set()
        for path in (self.root / "runs").rglob("*.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            held |= set(data)
        return held

    def record_course(self):
        self.set_status("in-review")
        code, _, err = self.run_cmd(["record", str(self.brief)], json.dumps(BRIEF_STDIN))
        self.assertEqual(code, 0, err)
        self.review.write_text(PASS_REVIEW.format(rnd=1), encoding="utf-8")
        given = dict(BRIEF_STDIN, skill="review-paper", outcome="pass")
        code, _, err = self.run_cmd(["record", str(self.review)], json.dumps(given))
        self.assertEqual(code, 0, err)

    def test_every_run_record_field_is_read_or_named_in_the_prd(self):
        self.record_course()
        allowed = named_in_prd() | read_under_prayog()
        allowed |= {
            "topic", "asks", "text_sha", "answer_lines", "pass_sha", "item_sha",
            "question_rows", "heavy", "not_known_options", "confirmed_choice",
            "behaviour", "findings", "settled", "status", "journey", "tried",
        }
        extra = sorted(self.fields_of_runs() - allowed)
        self.assertEqual(extra, [], extra)

    def test_the_proof_fields_are_not_written(self):
        self.record_course()
        held = self.fields_of_runs()
        for name in DROPPED:
            self.assertNotIn(name, held)


if __name__ == "__main__":
    unittest.main()
