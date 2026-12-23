"""NEXT comes from the step that ran: after a passing step, prayog check names one next command from that step's own
handoff outcome through the contract, and why — nothing inferred from other papers, times or claims. A step starts
from prayog upstream: its lane's branch and its signed upstream."""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_prd_return import ID, Walk, git, manifest, write_manifest  # noqa: E402

from prayog import manifest as pm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def prayog(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), *args], capture_output=True, text=True)


class NextFromTheStep(unittest.TestCase):
    def test_a_passing_step_ends_with_one_next_line_from_its_own_outcome(self):
        """The judge of the promoted PRD passed: its outcome leads to the fold — one line, nothing else."""
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.commit("promoted")
            r = prayog("check", "run-readiness", ID, "--repo", str(w.meta))
            self.assertEqual(r.returncode, 0, r.stdout)
            lines = r.stdout.splitlines()
            nexts = [ln for ln in lines if ln.startswith("Next:")]
            self.assertEqual(nexts, [f"Next: /write-prd {ID} fold in fx-meta — /run-readiness promoted pass: "
                                     f"candidate 1: fewer exposures; candidate 1: no new store"], r.stdout)
            self.assertEqual(lines[-1], nexts[0])
            for gone in ("Loop:", "Pending in", "Done in", "Next for", "Commit first:"):
                self.assertNotIn(gone, r.stdout)

    def test_uncommitted_papers_come_first_and_json_carries_the_same_lines(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.commit("promoted")
            w.report.write_text(w.report.read_text() + "\n")
            text = prayog("check", "run-readiness", ID, "--repo", str(w.meta)).stdout.splitlines()
            self.assertEqual(text[-2], f"Commit first: docs/readiness/{ID}/report.md (/commit-workspace)")
            import json
            js = json.loads(prayog("check", "run-readiness", ID, "--repo", str(w.meta), "--json").stdout)
            self.assertNotIn("frontier", js)
            self.assertEqual(js["next"], text[-2:])

    def test_a_judges_send_back_names_the_author_with_the_judges_reason(self):
        """A major judgement of the promoted PRD: the revise is /write-prd, and the why names the failing row and
        the judge's reason."""
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            r = manifest(w.report)
            r["recommend"]["reasons"] = [{"id": "1", "text": "REQ-01 has no observable result", "candidate": 1}]
            write_manifest(w.report, r)
            w.commit("major")
            out = prayog("check", "run-readiness", ID, "--repo", str(w.meta)).stdout
            nexts = [ln for ln in out.splitlines() if ln.startswith("Next:")]
            self.assertEqual(len(nexts), 1, out)
            cmd, why = nexts[0].split(" — ", 1)
            self.assertEqual(cmd, f"Next: /write-prd {ID} in fx-meta")
            self.assertTrue(why.startswith("/run-readiness promoted findings: failing candidate "), why)
            self.assertIn("R3", why)
            self.assertIn("REQ-01 has no observable result", why)

    def test_a_reshape_names_the_outline_with_the_judges_reason(self):
        with tempfile.TemporaryDirectory() as d:
            report = Path(d) / "fx-meta" / "docs" / "readiness" / ID / "report.md"
            report.parent.mkdir(parents=True)
            report.write_text('# Readiness\n\n## manifest\n\n```json\n{"stage": "candidate-1", "candidates": '
                              '[{"n": 1, "rows": {"R13": {"verdict": "FAIL"}}}], "recommend": {"action": "reshape", '
                              '"reasons": [{"text": "Q16 changes who holds a request"}]}, '
                              '"handoff": {"stage": "run-readiness", "outcome": "reshape"}}\n```\n')
            self.assertEqual(pm.next_step("run-readiness", "reshape", ID, path=report, at="candidate-1"),
                             [f"Next: /write-outline {ID} in fx-meta — /run-readiness candidate-1 reshape: failing "
                              f"candidate 1 R13; Q16 changes who holds a request"])


class RemovedCommands(unittest.TestCase):
    def test_frontier_and_claim_are_unknown_commands(self):
        for cmd in ("frontier", "claim"):
            with self.subTest(cmd):
                r = prayog(cmd, "write-prd", ID)
                self.assertEqual(r.returncode, 2)
                self.assertTrue(r.stdout.startswith(f"unknown command: {cmd}"), r.stdout)


class StepStart(unittest.TestCase):
    def test_upstream_refuses_a_lane_step_on_the_integration_branch_naming_the_lanes_branch(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.commit("promoted")
            git(w.meta, "switch", "-q", "develop")
            git(w.meta, "merge", "-q", "--ff-only", f"initiative/{ID}")
            r = prayog("upstream", "write-prd", ID, "--repo", str(w.meta))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn(f"REFUSE  wrong-branch: on develop: /write-prd papers go on initiative/{ID}", r.stdout)
            self.assertIn(f"git switch initiative/{ID}", r.stdout)


if __name__ == "__main__":
    unittest.main()
