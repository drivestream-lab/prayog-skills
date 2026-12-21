"""Sources and callouts (references/sources.md): refuse only a missing mandatory upstream; statuses are what git
shows; every non-signed source is called out; the gate accepts callouts and refuses an unsigned mandatory one."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm

ID = "INIT-TST-001"

from support import git  # noqa: E402
class Sources(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.meta = Path(self.tmp.name) / "tst-meta"
        self.meta.mkdir()
        git(self.meta, "init", "-q", "-b", "develop")
        (self.meta / "docs" / "prd").mkdir(parents=True)
        (self.meta / "docs" / "prd" / f"{ID}.md").write_text("prd v1\n")
        git(self.meta, "add", "-A")
        git(self.meta, "commit", "-qm", "prd")
        self.sha = git(self.meta, "rev-parse", "HEAD")

    def tearDown(self):
        self.tmp.cleanup()

    def prd(self, status, sha=None):
        return {"artifact": "prd", "repo": "tst-meta", "path": f"docs/prd/{ID}.md", "commit": sha or self.sha,
                "status": status}

    def codes(self, m):
        return sorted({e.split(":")[0] for e in pm.check_sources(m, "map-impact", self.meta, ID)})

    def test_a_signed_upstream_passes_without_a_callout(self):
        self.assertEqual(self.codes({"sources": [self.prd("signed")]}), [])

    def test_a_missing_mandatory_upstream_is_refused(self):
        self.assertEqual(self.codes({"sources": []}), ["missing-source"])

    def test_a_status_is_what_git_shows(self):
        self.assertEqual(self.codes({"sources": [self.prd("unsigned")],
                                     "callouts": [{"source": "prd", "what": "x"}]}), ["wrong-source-status"])

    def test_a_stale_upstream_is_fine_when_called_out(self):
        old = self.sha
        (self.meta / "docs" / "prd" / f"{ID}.md").write_text("prd v2\n")
        git(self.meta, "commit", "-qam", "prd v2")
        self.assertEqual(self.codes({"sources": [self.prd("stale", old)]}), ["uncalled-out"])
        self.assertEqual(self.codes({"sources": [self.prd("stale", old)],
                                     "callouts": [{"source": "prd", "what": "the PRD changed after it was read",
                                                   "effect": "REQ-03 may have moved"}]}), [])

    def test_a_partial_read_is_a_judgment_with_a_callout(self):
        self.assertEqual(self.codes({"sources": [self.prd("partial")],
                                     "callouts": [{"source": "prd", "what": "one repo unreadable"}]}), [])

    def test_an_upstream_signed_by_the_same_gate_needs_no_callout(self):
        self.assertTrue(pm.same_gate("impact", "write-solution"))
        self.assertFalse(pm.same_gate("prd", "write-solution"))

    def test_an_upstream_the_same_gate_drops_needs_no_callout(self):
        self.assertTrue(pm.same_gate("prd-candidate", "evaluate-prd"))   # no gate signs it; the prd gate drops it
        self.assertFalse(pm.same_gate("prd-candidate", "write-solution"))


    def test_the_gate_accepts_callouts_and_refuses_an_unsigned_mandatory_upstream(self):
        import json
        git(self.meta, "switch", "-q", "-c", f"initiative/{ID}-solution")
        (self.meta / "docs" / "solution").mkdir(parents=True)
        (self.meta / "docs" / "solution" / f"{ID}.md").write_text("solution\n")
        git(self.meta, "add", "-A")
        git(self.meta, "commit", "-qm", "solution, not merged")
        sol = git(self.meta, "rev-parse", "HEAD")
        git(self.meta, "switch", "-q", "develop")
        plan = {"sources": [{"artifact": "solution", "repo": "tst-meta", "path": f"docs/solution/{ID}.md",
                             "commit": sol, "status": "unsigned"}],
                "callouts": [{"source": "solution", "what": "the solution is not signed yet", "effect": "order may move"}]}
        (self.meta / "docs" / "plan").mkdir(parents=True)
        (self.meta / "docs" / "plan" / f"{ID}.md").write_text(f"# plan\n\n## manifest\n\n```json\n{json.dumps(plan)}\n```\n")
        risks, refuse = pm.gate_source_risks("plan", ID, self.meta)
        self.assertTrue(risks and "not signed yet" in risks[0])
        self.assertTrue(refuse and refuse[0].startswith("unsigned-upstream"))
        git(self.meta, "merge", "-q", "--no-ff", f"initiative/{ID}-solution", "-m", "solution gate")
        self.assertEqual(pm.gate_source_risks("plan", ID, self.meta)[1], [])


class WalkTimeCitations(unittest.TestCase):
    """no artifact cites a paper deleted before it."""
    def test_which_papers_outlive_which(self):
        self.assertTrue(pm.outlived_by("outline", "prd", "initiative"))            # dropped at promote
        self.assertTrue(pm.outlived_by("readiness-report", "prd", "initiative"))   # dropped at the prd gate
        self.assertTrue(pm.outlived_by("impact-questions", "solution", "initiative"))
        self.assertTrue(pm.outlived_by("contract-questions", "contract", "initiative"))  # a contract is kept
        self.assertFalse(pm.outlived_by("change-review", "closeout", "initiative"))      # dropped together
        self.assertFalse(pm.outlived_by("prd", "spec", "initiative"))              # the PRD outlives the spec

    def test_a_path_to_a_dropped_paper_is_found_and_prose_is_left_to_the_judges(self):
        text = "| PDC-01 | shape | outline — Q3 |\nsee docs/readiness/INIT-TST-001/report.md\n## manifest\n{}"
        found = pm.walk_time_citations(text, "prd", ID, "initiative")
        self.assertEqual(len(found), 1)  # the path (a fact); "outline — Q3" is prose: no regex for meaning
        self.assertIn("docs/readiness/INIT-TST-001/report.md", found[0])
        self.assertEqual(pm.walk_time_citations("| PDC-01 | shape | PDC-01 (outline Q3, kept in the manifest) |",
                                                "spec", ID, "initiative"), [])


if __name__ == "__main__":
    unittest.main()
