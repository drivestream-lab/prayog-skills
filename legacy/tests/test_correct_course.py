"""/correct-course routes a change found mid-way to a question kind, its owner and the lane that reopens (#196).
tests/fixtures/correct-course/routes.json walks every row of the skill's route table: the kind is the contract's,
`prayog ask` records it in the log of the lane that reopens, and refuses it in another lane's log (a product
kind, owned by the PM, may be raised from any lane)."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from prayog import manifest as pm

ROOT = Path(__file__).resolve().parent.parent
ROUTES = json.loads((ROOT / "tests" / "fixtures" / "correct-course" / "routes.json").read_text(encoding="utf-8"))
SKILL = (ROOT / "skills" / "correct-course" / "SKILL.md").read_text(encoding="utf-8")
BODY = """## Q1 — {changed} · round 1, 1 of 1

What do we do now that {changed}?

**When:** found mid-way through the item.

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | Reopen: {reopens} | the change is owned | the lane redoes work |
| **B** | Carry on as written | no rework | the change is lost |

**Example to paste:** Reopen it.

**Recommendation:** A
**Why:** the change is real and has an owner
**Rests on:** the change was found in the work [observed: the finding]
**Decision:** {kind} — the {owner}'s

Reply **A**, **B**, or your own words. I'll wait.

<!-- meta
raiser: tech-lead
blocks: {blocks}
round: 1
applies-to: 1
targets: R1
answer:
-->
"""


def record(lane: str, route: dict) -> subprocess.CompletedProcess:
    with tempfile.TemporaryDirectory() as d:
        log = Path(d) / "q" / "questions.md"
        log.parent.mkdir()
        log.write_text(f"---\nlane: {lane}\n---\n\n# Questions\n\n", encoding="utf-8")
        owner = pm.contract()["decision_kinds"][route["kind"]]["owner"]
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ask", "record", str(log), "--open"],
                              input=BODY.format(owner=owner, **route), capture_output=True, text=True)


class Routes(unittest.TestCase):
    def test_the_fixtures_walk_every_row_of_the_route_table(self):
        table = set(re.findall(r"^\| [^|]+ \| `([a-z-]+)` \|", SKILL, re.M))
        self.assertEqual({r["kind"] for r in ROUTES}, table)

    def test_each_route_is_recorded_in_the_lane_that_reopens_and_refused_elsewhere(self):
        lanes = list(pm.contract()["lanes"])
        for route in ROUTES:
            lane = pm.contract()["decision_kinds"][route["kind"]]["lane"]
            with self.subTest(kind=route["kind"]):
                ok = record(lane, route)
                self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
                # a product (pm) kind may be raised from any lane; every other kind only in its own lane
                other = next((x for x in lanes if pm.kind_problems(route["kind"], x)), None)
                self.assertTrue(other or lane == "pm", route["kind"])
                if other:
                    self.assertIn("bad-kind", record(other, route).stdout)


if __name__ == "__main__":
    unittest.main()
