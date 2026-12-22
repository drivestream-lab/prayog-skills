"""A pull request hold or a gate refusal sends the version back to its producer; the review runs
again before the gate; a gate refuses at most defaults.gate_rounds times, then its owner decides."""
from __future__ import annotations

import contextlib
import io
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.commands import check
from prayog.commands import frontier
from prayog import manifest as pm
from prayog.commands import send_back
from prayog import session

for _v in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT"):
    os.environ.pop(_v, None)

ID = "INIT-TST-001"
QLOG = f"""# Solution questions

## Q1 — the solution gate refused twice · round 3, 1 of 1
- question: Extend the solution gate once, accept, or stop?
- kind: solution-escalation
- raiser: design-decider
- blocks: true
- answer: extend
- answered-by: lena
"""


def run(*args: str) -> tuple[int, str]:
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        rc = send_back.main(["prayog send-back", *args])
    return rc, out.getvalue()


class SendBack(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self.tmp.name)
        subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
        self.work, self.review = self.repo / "solution.md", self.repo / "review.md"
        self.work.write_text("v1")
        self.review.write_text("r1")
        self.real, self.person = check.handoff_path, session.person
        session.person = lambda repo, env=None: ("lena", "test")
        check.handoff_path = lambda node, *a, **k: (
            self.work if node in ("write-solution", "write-spec") else
            self.review if node in ("review-solution", "review-spec") else None, [], None)

    def tearDown(self):
        check.handoff_path, session.person = self.real, self.person
        self.tmp.cleanup()

    def refuse(self, at: str = "gate", gate: str = "solution") -> tuple[int, str]:
        return run(gate, ID, "--at", at, "--reason", "D3: the cancel path has no owner", "--finding", "D3",
                   "--kind", "initiative", "--repo", str(self.repo))

    def revise(self, n: int) -> None:
        self.work.write_text(f"v{n}")
        self.review.write_text(f"r{n}")

    def frontier_view(self, gate: str = "solution") -> tuple[dict, dict, dict]:
        f = frontier.Frontier.__new__(frontier.Frontier)
        f.iid, f.kind, f.c = ID, "initiative", pm.contract()
        prod, rev = pm.send_back_route("initiative", gate, "gate")
        f.entries = [{"step": prod, "repo": "r", "instance": None, "state": "done"},
                     {"step": rev, "repo": "r", "instance": None, "state": "done"}]
        e = {"state": "runnable", "type": "gate", "gate": gate, "repo": "r", "instance": None}
        f.sent_back(gate, self.repo, {}, e)
        return f.entries[0], f.entries[1], e

    def test_every_lane_routes_back_to_its_producer(self):
        for gate, producer in {"prd": "write-prd", "solution": "write-solution", "contract": "write-contract",
                               "spec": "write-spec", "plan": "plan-build", "task": "build-task",
                               "wave": "close-wave"}.items():
            self.assertEqual(pm.send_back_route("initiative", gate, "pr")[0], producer, gate)

    def test_a_refusal_goes_to_the_producer_then_the_review_then_the_gate(self):
        rc, out = self.refuse(gate="spec")
        self.assertEqual(rc, 0, out)
        self.assertTrue((self.repo / f"docs/send-back/{ID}/spec.md").is_file())
        prod, rev, gate = self.frontier_view("spec")
        self.assertEqual((prod["state"], gate["state"]), ("runnable", "waiting"))
        self.assertIn("refused at the gate", prod["reason"])
        self.assertIn("D3", prod["reason"])
        self.work.write_text("v2")  # the producer revised: the review runs again
        prod, rev, gate = self.frontier_view("spec")
        self.assertEqual((prod["state"], rev["state"], gate["state"]), ("done", "runnable", "waiting"))
        self.review.write_text("r2")  # re-reviewed: back at the gate
        prod, rev, gate = self.frontier_view("spec")
        self.assertEqual((rev["state"], gate["state"]), ("done", "runnable"))

    def test_a_solution_refusal_returns_to_the_fold_as_the_prd_gate_does(self):
        """The fold is the solution gate's last step, as the PRD's: no review sits between it and the gate."""
        self.assertEqual(pm.send_back_route("initiative", "solution", "gate"), ("write-solution", None))
        self.assertEqual(pm.send_back_route("initiative", "prd", "gate"), ("write-prd", None))

    def test_no_second_send_back_before_the_producer_revises(self):
        self.assertEqual(self.refuse()[0], 0)
        rc, out = self.refuse()
        self.assertEqual(rc, 1)
        self.assertIn("still with /write-solution", out)

    def test_a_reason_is_required(self):
        rc, out = run("solution", ID, "--at", "gate", "--reason", " ", "--kind", "initiative", "--repo", str(self.repo))
        self.assertEqual(rc, 1)
        self.assertIn("reason", out)

    def test_a_pull_request_hold_goes_back_and_does_not_use_gate_rounds(self):
        rc, out = self.refuse(at="pr", gate="spec")
        self.assertEqual(rc, 0, out)
        self.assertIn("back to /write-spec", out)
        st = pm.send_back_state("initiative", "spec", ID, self.repo)
        self.assertEqual((st["refusals"], st["last"]["at"]), (0, "pr"))

    def test_the_cap_escalates_and_the_owner_extends_once(self):
        cap = pm.contract()["gate_rounds"]
        for n in range(cap):
            self.assertEqual(self.refuse()[0], 0)
            self.revise(n + 2)
        rc, out = self.refuse()
        self.assertEqual(rc, 1)
        self.assertIn("solution-escalation", out)
        self.assertIn("last round", self.frontier_view()[2]["reason"])
        rc, out = run("solution", ID, "--escalated", "extend", "--question", "Q1", "--kind", "initiative",
                      "--repo", str(self.repo))
        self.assertEqual(rc, 1)  # no such question in the lane's log yet
        self.assertIn("no question Q1", out)
        qpath = self.repo / pm.contract()["artifacts"]["solution-questions"]["path"].replace("{id}", ID)
        qpath.parent.mkdir(parents=True, exist_ok=True)
        qpath.write_text(QLOG)
        real = pm.artifact_files
        pm.artifact_files = lambda art, iid, repo: [qpath.relative_to(self.repo).as_posix()] \
            if art == "solution-questions" else real(art, iid, repo)
        try:
            rc, out = run("solution", ID, "--escalated", "extend", "--question", "Q1", "--kind", "initiative",
                          "--repo", str(self.repo))
        finally:
            pm.artifact_files = real
        self.assertEqual(rc, 0, out)
        self.assertEqual(self.refuse()[0], 0)  # one more round
        self.revise(9)
        self.assertEqual(self.refuse()[0], 1)  # an extension is once

    def test_the_gate_drops_its_record_when_it_passes(self):
        self.refuse()
        drops = pm.send_back_drops("solution", ID, "initiative", self.repo)
        self.assertEqual(drops, [f"docs/send-back/{ID}/solution.md"])
        self.assertIn(f"docs/send-back/{ID}/solution.md", pm.send_back_drops("plan", ID, "initiative", self.repo))
        self.assertEqual(pm.send_back_drops("prd", ID, "initiative", self.repo), [])


if __name__ == "__main__":
    unittest.main()
