"""prayog check on parallel tasks: which task record a build-task check reads, and the task gate's Next.

Tasks of a wave run in parallel, so an item has several task records. prayog check reads the one --task names,
else the one the checked-out task branch names ({kind}/{id}-{task}), else the only one; several and none
named is refused with the fix. The task gate has no signer, so its Next names what policy-review needs.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog.commands import check
from test_build_lane import HAPPY, ID, Base  # noqa: E402

TASKS = Path("docs") / "spec" / ID / "tasks"


class ParallelTaskRecordTest(Base):
    def setUp(self) -> None:
        super().setUp()
        # a second task in flight, whose record is not finished: checking it must fail, checking TSK-W1-01 not
        (self.repo / TASKS / "TSK-W1-02.md").write_text("# Task record, not written yet\n", encoding="utf-8")

    def run_check(self, *extra: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "check", "build-task", ID,
                               "--repo", str(self.repo), "--json", *extra], capture_output=True, text=True)

    def test_task_names_the_record(self) -> None:
        r = json.loads(self.run_check("--task", "TSK-W1-01").stdout)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["handoff"]["path"], f"{TASKS.as_posix()}/TSK-W1-01.md")
        bad = json.loads(self.run_check("--task", "TSK-W1-02").stdout)
        self.assertEqual(bad["verdict"], "FAIL")
        self.assertNotIn("ambiguous-task", [f["code"] for f in bad["findings"]])
        gone = json.loads(self.run_check("--task", "TSK-W1-09").stdout)
        self.assertEqual(gone["findings"][0]["code"], "missing-artifact")

    def test_several_records_and_no_task_named_is_refused(self) -> None:
        r = json.loads(self.run_check().stdout)
        self.assertEqual(r["verdict"], "FAIL")
        f = r["findings"][0]
        self.assertEqual(f["code"], "ambiguous-task")
        self.assertIn("TSK-W1-01, TSK-W1-02", f["message"])
        self.assertIn("pass --task", f["message"])

    def test_the_task_branch_names_the_record(self) -> None:
        g = lambda *a: subprocess.run(["git", "-C", str(self.repo), *a], check=True, capture_output=True)  # noqa: E731
        g("init", "-q"); g("checkout", "-qb", f"initiative/{ID}-TSK-W1-01")
        # (in a checkout task_lint also checks the recorded commits, which the fixture does not hold)
        for task in ("TSK-W1-01", "TSK-W1-02"):
            g("checkout", "-qB", f"initiative/{ID}-{task}")
            r = check.check_step("build-task", ID, self.repo)
            self.assertNotIn("ambiguous-task", [f["code"] for f in r["findings"]])
            self.assertEqual(r["handoff"]["path"], f"{TASKS.as_posix()}/{task}.md")

    def test_one_record_needs_no_task(self) -> None:
        (self.repo / TASKS / "TSK-W1-02.md").unlink()
        self.assertEqual(json.loads(self.run_check().stdout)["verdict"], "PASS")


class TaskGateNextTest(Base):
    def test_next_names_the_level_not_a_sign(self) -> None:
        f = self.tmp / "pr.json"
        f.write_text(json.dumps(HAPPY), encoding="utf-8")
        os.environ["PRAYOG_PR_JSON"] = str(f)
        r = check.check_gate("task", ID, self.repo, "initiative", [])
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        line = r["next"][0]
        self.assertNotIn("commit the drop", line)
        self.assertNotIn("(none", line)
        self.assertIn("no one signs the task gate; its pull request merges on an approval of its head by someone "
                      "who is not its author or last pusher and task/verified added by someone who is not an author "
                      "(task_gates.levels.verified)", line)
        self.policy(task_gate="reviewed")
        line = check.check_gate("task", ID, self.repo, "initiative", [])["next"][0]
        self.assertIn("who is not its author or last pusher (task_gates.levels.reviewed)", line)

    def test_a_signed_gate_leaves_its_approval_to_its_pull_request(self) -> None:
        r = check.check("spec", "INIT-FX-030", ROOT / "tests" / "fixtures" / "spec-lane" / "base" / "fx-api")
        self.assertEqual(r["next"], [])  # only a gate no one signs names how it passes


if __name__ == "__main__":
    unittest.main()
