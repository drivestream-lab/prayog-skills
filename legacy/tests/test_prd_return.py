"""A major judgement of the promoted PRD returns it as candidate 1; the papers of the earlier pass stay until the
signing pull request and count for nothing. And the write-prd checks walk 216 asked for (C27, C45, C47, C48)."""
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog.commands import check
from prayog.rules.papers import evaluate, prd, readiness

FX = Path(__file__).resolve().parent / "fixtures"
ID = "INIT-FX-030"


def manifest(p: Path) -> dict:
    return json.loads(re.search(r"```json\n(.*?)\n```", p.read_text(), re.S).group(1))


def write_manifest(p: Path, m: dict) -> None:
    t = p.read_text()
    mm = re.search(r"```json\n(.*?)\n```", t, re.S)
    p.write_text(t[:mm.start(1)] + json.dumps(m, indent=2) + t[mm.end(1):])


def git(r: Path, *a: str) -> None:
    subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)


class Walk:
    """The post-promote walk in a git repo; `major()` makes readiness's judgement of the promoted PRD major;
    `back()` returns the PRD as candidate 1."""

    def __init__(self, d: Path):
        self.meta = d / "fx-meta"
        self.meta.mkdir()
        git(self.meta, "init", "-q", "-b", "develop")
        (self.meta / ".prayog").mkdir()
        (self.meta / ".prayog" / "programme.json").write_text('{"branches": {"integration": "develop"}}\n')
        self.commit("seed")
        git(self.meta, "switch", "-q", "-c", f"initiative/{ID}")
        fx = FX / "walk" / "post-promote"
        for f in fx.rglob("*.md"):
            (self.meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
            (self.meta / f.relative_to(fx)).write_text(f.read_text())
        self.live = self.meta / "docs" / "prd" / f"{ID}.md"
        self.one = self.meta / "docs" / "prd" / ID / "1.md"
        self.two = self.meta / "docs" / "prd" / ID / "2.md"
        self.report = self.meta / "docs" / "readiness" / ID / "report.md"
        self.evaluation = self.meta / "docs" / "readiness" / ID / "evaluation.md"

    def commit(self, msg: str) -> None:
        git(self.meta, "add", "-A")
        git(self.meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", msg)

    def major(self) -> None:
        m = manifest(self.live)
        m["handoff"] = {"stage": "write-prd", "outcome": "promoted"}   # before the fold: no forge
        write_manifest(self.live, m)
        r = manifest(self.report)
        last = max(r["candidates"], key=lambda c: c["n"])
        last["handover"] = "no"
        last["rows"]["R3"] = {"verdict": "FAIL", "quote": "REQ-01: no observable result"}
        r["recommend"].update(action="revise", n=last["n"])
        r["handoff"]["outcome"] = "findings"
        write_manifest(self.report, r)

    def back(self) -> None:
        text = self.live.read_text()
        self.one.write_text(text.replace("---\n", "---\ncandidate: 1\n", 1))
        m = manifest(self.live)
        m["assumptions"][0]["from_outline"] = "visitors return within 30 days"   # as the candidate carried it
        m.update(candidate=1, promote=None, returned=1, handoff={"stage": "write-prd", "outcome": "pass"})
        write_manifest(self.one, m)
        self.live.unlink()

    def next_line(self, step: str) -> str:
        """The step's own Next line (prayog check)."""
        return [ln for ln in check.check(step, ID, self.meta)["next"] if ln.startswith("Next:")][0]


class MajorReturnsAsCandidateOne(unittest.TestCase):
    def test_a_major_judgement_names_write_prd_never_the_fold(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            self.assertEqual(readiness.lint(w.report), [])
            w.commit("major")
            line = w.next_line("run-readiness")
            self.assertTrue(line.startswith(f"Next: /write-prd {ID} in fx-meta — "), line)
            self.assertNotIn("fold", line.split(" — ")[0])
            self.assertNotIn("/open-pr", line)

    def test_the_returned_candidate_restarts_the_walk_at_candidate_one(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            w.back()
            self.assertEqual(prd.lint(w.one), [])          # the returned candidate 1 is a candidate
            w.commit("returned")
            # the earlier pass's papers stay and count for nothing: candidate 2, the evaluation, the judgement
            self.assertEqual(check.reached_nodes("initiative", ID, w.meta)[-1], "write-prd@candidate-1")
            self.assertTrue(prd.superseded(w.two) and evaluate.stale(w.evaluation) and readiness.stale(w.report))
            self.assertTrue(w.next_line("write-prd").startswith(f"Next: /run-readiness {ID} in fx-meta"))

    def test_a_candidate_two_and_an_evaluation_of_the_earlier_pass_are_drafted_again(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            w.back()
            self.assertTrue(any(e.startswith("superseded-candidate") for e in prd.lint(w.two)))
            self.assertTrue(any(e.startswith("superseded-evaluation") for e in evaluate.lint(w.evaluation)))
            for p in (w.two, w.evaluation):  # written in this pass: they carry candidate 1's returned
                m = manifest(p)
                m["returned"] = 1
                write_manifest(p, m)
            self.assertFalse(any(e.startswith("superseded") for e in prd.lint(w.two) + evaluate.lint(w.evaluation)))

    def test_a_fold_after_a_major_judgement_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            self.assertEqual(prd.lint(w.live), [])
            w.major()
            m = manifest(w.live)
            m["handoff"] = manifest(FX / "walk" / "post-promote" / "docs" / "prd" / f"{ID}.md")["handoff"]  # folded
            write_manifest(w.live, m)
            self.assertTrue(any(e.startswith("fold-after-major") for e in prd.lint(w.live)), prd.lint(w.live))

    def test_the_return_moves_the_live_prd(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.major()
            text = w.live.read_text()
            w.back()
            w.live.write_text(text)   # left behind
            self.assertTrue(any(e.startswith("returned-live-left") for e in prd.lint(w.one)))

    def test_a_promote_with_no_evaluation_of_this_pass_is_unasked(self):
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            w.evaluation.unlink()
            self.assertTrue(any(e.startswith("promote-unasked") for e in prd.lint(w.live)), prd.lint(w.live))


class WritePrdChecks(unittest.TestCase):
    """Walk 216: a kill the prose states but the manifest does not (C27); an assumption a readiness answer raised
    (C45); a decision that refines a live one (C47); the knock-on edits a decision made (C48)."""

    def lint(self, edit) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            w = Walk(Path(d))
            m = manifest(w.live)
            text = edit(m, w.live.read_text())
            w.live.write_text(text)
            write_manifest(w.live, m)
            return prd.lint(w.live)

    def test_a_kill_in_the_prose_with_kills_shape_false_is_refused(self):
        def edit(m, text):
            m["assumptions"][0]["kills_shape"] = False
            return text.replace("| ASM-01 | Browsers offer past entries |",
                                "| ASM-01 | Browsers offer past entries; the shape fails without them |")
        self.assertTrue(any(e.startswith("kill-drift: ASM-01") for e in self.lint(edit)))

        def negated(m, text):
            m["assumptions"][0]["kills_shape"] = False
            return text.replace("| ASM-01 | Browsers offer past entries |",
                                "| ASM-01 | Browsers offer past entries; does not kill the shape |")
        self.assertFalse(any(e.startswith("kill-drift") for e in self.lint(negated)))

    def test_raised_by_names_an_answered_readiness_question(self):
        def edit(m, text):
            m["assumptions"][0]["raised_by"] = "readiness Q99"
            return text
        self.assertTrue(any(e.startswith("bad-raised-by: ASM-01") for e in self.lint(edit)))

    def test_a_refinement_keeps_the_decision_it_refines_live(self):
        def refines(target):
            def edit(m, text):
                shape = next(x for x in m["decisions"] if x["kind"] == "shape")
                m["decisions"].append(dict(shape, id="PDC-90", source_stage="readiness", q="Q1", refines=target))
                return text.replace("## decisions\n", "## decisions\n| PDC-90 | Shape, narrowed | x | y | readiness |\n", 1)
            return edit
        shape_id = next(x for x in manifest(FX / "walk" / "post-promote" / "docs" / "prd" / f"{ID}.md")["decisions"]
                        if x["kind"] == "shape")["id"]
        errs = self.lint(refines(shape_id))
        self.assertFalse(any(e.startswith(("conflicting-decisions", "bad-refines")) for e in errs), errs)
        self.assertTrue(any(e.startswith("bad-refines: PDC-90") for e in self.lint(refines("PDC-77"))))

    def test_knock_on_names_ids_the_prd_defines(self):
        def edit(m, text):
            m["decisions"][0]["knock_on"] = ["REQ-01", "MSG-77"]
            return text
        errs = self.lint(edit)
        self.assertTrue(any("dangling-id: MSG-77" in e for e in errs), errs)
        self.assertFalse(any("REQ-01" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
