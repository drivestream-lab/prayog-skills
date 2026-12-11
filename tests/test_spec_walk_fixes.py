"""#165: the spec-lane walk findings (stamp rules by skill-version, cross-repo contract reads, task file
plans, grounding questions, ADR context paths, the questions stamp and the stale Next advice)."""
from __future__ import annotations

import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import adr_lint  # noqa: E402
import board_plan  # noqa: E402
import ground_lint  # noqa: E402
import prd_lint  # noqa: E402
import spec_lint  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import review_lint  # noqa: E402

PRD = ROOT / "tests" / "fixtures" / "board" / "shop-meta" / "docs" / "prd" / "INIT-SHOP-012.md"
SPEC = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
FX_ID = "INIT-FX-030"


def stamped(dst: Path, version: str, act: str) -> Path:
    """A copy of the board fixture's PRD stamped by write-prd at `version` with `act`."""
    shutil.copytree(PRD.parents[2], dst)
    prd = dst / "docs" / "prd" / PRD.name
    text = prd.read_text(encoding="utf-8").replace("skill-version: 3.0.0-rc.6",
                                                   f"skill-version: {version}\nact: {act}")
    prd.write_text(text, encoding="utf-8")
    return prd


class StampRuleSinceTest(unittest.TestCase):
    """P2: a stamp-vocabulary change never fails an artifact stamped before it (stamp.since)."""

    def test_an_rc7_write_prd_act_fails_too(self) -> None:
        """rc.9 carries no legacy: an older stamp fails the same rule a new one does."""
        with tempfile.TemporaryDirectory() as d:
            prd = stamped(Path(d) / "meta", "3.0.0-rc.7", "write-prd")
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = prd_lint.main(["prd_lint.py", str(prd)])
            self.assertEqual(rc, 1, buf.getvalue())
            self.assertIn("bad-stamp: act 'write-prd'", buf.getvalue())
            # board_plan reads the same PRD as its source: no bad-source
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, [])
            self.assertEqual(errs, [])

    def test_a_new_stamp_still_fails(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            prd = stamped(Path(d) / "meta", "3.0.0-rc.8", "write-prd")
            self.assertIn("bad-stamp: act 'write-prd'; write-prd records the act 'author' (stamp.acts)",
                          prd_lint.lint(prd))
            # the board reads a merged PRD's id and title only (#167 PB-I11): prd_lint belongs to the prd gate
            out, errs = board_plan.plan("INIT-SHOP-012", "initiative", "org/shop-meta", {"reached": ["prd"]}, prd, [])
            self.assertEqual(errs, [])

    def test_version_order(self) -> None:
        k = pm.version_key
        self.assertLess(k("3.0.0-rc.7"), k("3.0.0-rc.8"))
        self.assertLess(k("3.0.0-rc.9"), k("3.0.0-rc.10"))
        self.assertLess(k("3.0.0-rc.10"), k("3.0.0"))
        self.assertIsNone(k("n/a"))


class ConsumerReadsProviderSpecTest(unittest.TestCase):
    """P3: a consumer's write-spec may read the provider repo's spec for the CTR it consumes."""
    PROVIDER = f"../fx-api/docs/spec/{FX_ID}/spec.md"

    def package(self, d: str, role: str) -> Path:
        shutil.copytree(SPEC, Path(d) / "base")
        repo = Path(d) / "base" / "fx-api"
        report = repo / "docs" / "grounding" / FX_ID / "report.md"
        report.write_text(report.read_text(encoding="utf-8").replace('"role": "provider"', f'"role": "{role}"'),
                          encoding="utf-8")
        spec = repo / "docs" / "spec" / FX_ID / "spec.md"
        spec.write_text(spec.read_text(encoding="utf-8").replace(
            '    "src/app/routes.py"\n', f'    "src/app/routes.py",\n    "{self.PROVIDER}",\n'
            f'    "acme/fx-api:docs/spec/{FX_ID}/spec.md"\n', 1), encoding="utf-8")
        return spec

    def test_a_consumer_may_read_the_provider_spec(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            errs = spec_lint.lint(self.package(d, "consumer"))
            self.assertFalse([e for e in errs if e.startswith("borrowed-answer")], errs)

    def test_a_provider_may_not(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            errs = spec_lint.lint(self.package(d, "provider"))
            self.assertIn(f"borrowed-answer: read {self.PROVIDER!r} is outside the read scope", errs)


class LaterTaskUsesAnEarlierCreateTest(unittest.TestCase):
    """P4: a later task may modify or reference a file an earlier task creates."""

    def task(self, tid: str, files: list[dict], paths: list[str]) -> dict:
        return {"id": tid, "title": "t", "kind": "feature", "implements": ["REQ-01"], "files": files,
                "context": {"spec-sections": ["behaviour"], "code-paths": paths},
                "exit": {"criteria": ["c"], "proof": {"kind": "unit", "command": "pytest"}}}

    def errs(self, work: list[dict]) -> list[str]:
        wm = {"apiVersion": "prayog/v1", "kind": "WorkManifest", "initiative": FX_ID, "area": "names", "work": work}
        out, _ = spec_lint.check_work_manifest(wm, FX_ID, SPEC / "fx-api", {"behaviour": ""}, {}, {"REQ-01"})
        return [e for e in out if e.startswith(("bad-file-action", "thin-context"))]

    def test_earlier_wave_and_earlier_in_the_same_wave(self) -> None:
        new = "src/app/queue.py"
        make = self.task("TSK-W1-01", [{"path": new, "action": "create"}], [])
        same = self.task("TSK-W1-02", [{"path": new, "action": "modify"}], [new])
        later = self.task("TSK-W2-01", [{"path": new, "action": "modify"}], [new])
        self.assertEqual(self.errs([{"wave": 1, "tasks": [make, same]}, {"wave": 2, "tasks": [later]}]), [])

    def test_a_task_before_the_create_still_fails(self) -> None:
        new = "src/app/queue.py"
        first = self.task("TSK-W1-01", [{"path": new, "action": "modify"}], [new])
        make = self.task("TSK-W1-02", [{"path": new, "action": "create"}], [])
        errs = self.errs([{"wave": 1, "tasks": [first, make]}])
        self.assertTrue(any(e.startswith("bad-file-action: TSK-W1-01 action modify") for e in errs), errs)
        self.assertTrue(any(e.startswith("thin-context: TSK-W1-01 context path") for e in errs), errs)


ASK_BODY = (ROOT / "tests" / "test_ask.py").read_text(encoding="utf-8").split('BODY = """', 1)[1].split('"""', 1)[0]


class GroundingQuestionTest(unittest.TestCase):
    """P5 and P12: a grounding question needs no applies-to (one document: 1), and the first record writes
    the log's stamp."""

    def ask(self, log: Path, meta: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "scripts" / "ask.py"), "record", str(log)],
                              input=ASK_BODY + f"\n<!-- meta\nraiser: tech-lead\nblocks: true\nround: 1\n{meta}"
                                                  f"answer: A\n-->\n", capture_output=True, text=True)

    def test_first_record_stamps_the_log_and_defaults_applies_to(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(SPEC, Path(d) / "base")
            log = Path(d) / "base" / "fx-api" / "docs" / "grounding" / FX_ID / "questions.md"
            log.unlink(missing_ok=True)
            r = self.ask(log, "")
            self.assertEqual(r.returncode, 1)
            self.assertIn("missing: actor, actor-type", r.stdout)
            r = self.ask(log, "actor: lead-a\nactor-type: human\n")
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            fm = pm.frontmatter(text)
            self.assertEqual((fm["skill"], fm["lane"], fm["act"], fm["role"], fm["kind"], fm["actor"], fm["model"]),
                             ("ground-prd", "spec", "judge", "tech-lead", "initiative", "lead-a", "n/a"))
            self.assertIn("- applies-to: 1", text)
            self.assertNotIn("- actor:", text)  # the stamp's, not the question's
            self.assertIn("PASS", subprocess.run([sys.executable, str(ROOT / "scripts" / "questions_lint.py"),
                                                  str(log)], capture_output=True, text=True).stdout)


class AdrContextTopLevelFileTest(unittest.TestCase):
    """P6: a top-level file (README.md, no slash) is a path of this repo for an ADR's context."""

    def test_readme_counts_and_a_missing_file_does_not(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(SPEC, Path(d) / "base")
            repo = Path(d) / "base" / "fx-api"
            adr = repo / "docs" / "specification" / "adr" / "adr-0001-typed-error-body.md"
            (repo / "README.md").write_text("# fx-api\n", encoding="utf-8")
            adr.write_text(adr.read_text(encoding="utf-8").replace("`src/app/routes.py`", "`README.md`"),
                           encoding="utf-8")
            self.assertFalse([e for e in adr_lint.lint(adr) if e.startswith("uncontextual-adr")])
            adr.write_text(adr.read_text(encoding="utf-8").replace("`README.md`", "`NOTES.md`"), encoding="utf-8")
            self.assertTrue([e for e in adr_lint.lint(adr) if e.startswith("uncontextual-adr")])


class JudgeBriefTest(unittest.TestCase):
    """P8: the review-spec sub-agent brief may name where the repo is, and nothing more."""

    def test_the_repo_location_is_the_only_variable_part(self) -> None:
        tail = ". Read only the files your read scope allows; you have no other context."
        self.assertTrue(review_lint.brief_ok(f"Run /review-spec {FX_ID}{tail}", FX_ID))
        self.assertTrue(review_lint.brief_ok(f"Run /review-spec {FX_ID} in the repo at /work/fx-api{tail}", FX_ID,
                                             "/work/fx-api"))
        self.assertFalse(review_lint.brief_ok(f"Run /review-spec {FX_ID} in the repo at /work/fx-api{tail}", FX_ID))
        self.assertFalse(review_lint.brief_ok(f"Run /review-spec {FX_ID} in the repo at /work/fx-api{tail} "
                                              f"SDC-01 is settled.", FX_ID, "/work/fx-api"))
        self.assertFalse(review_lint.brief_ok(f"Run /review-spec {FX_ID} in the repo at a b{tail}", FX_ID, "a b"))


class StaleAdviceTest(unittest.TestCase):
    """P9 and P10: no `Also: /ground-prd` for a repo already grounded, and no `/open-pr` once it is open."""
    PRD = {"ids": {"contracts": [{"id": "CTR-01", "provider": "acme/fx-api", "consumer": "acme/fx-web"}]}}

    def test_also_skips_a_counterpart_already_grounded(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            web = Path(d) / "fx-web"
            (web / "docs" / "spec" / FX_ID).mkdir(parents=True)
            api = Path(d) / "fx-api"
            api.mkdir()
            prog = ["acme/fx-api", "acme/fx-web"]
            self.assertEqual(pm.other_repos(self.PRD, "acme/fx-api", prog, root=api, iid=FX_ID), ["fx-web"])
            subprocess.run(["git", "init", "-q", str(web)], check=True)
            # grounded on a branch, then dropped at the spec gate: the clone's history still shows it
            g = ["git", "-C", str(web), "-c", "user.name=a", "-c", "user.email=a@example.com"]
            (web / "docs" / "grounding" / FX_ID).mkdir(parents=True)
            (web / "docs" / "grounding" / FX_ID / "report.md").write_text("r\n")
            subprocess.run([*g, "add", "-A"], check=True)
            subprocess.run([*g, "commit", "-qm", "grounding"], check=True)
            subprocess.run([*g, "rm", "-rq", "docs/grounding"], check=True)
            subprocess.run([*g, "commit", "-qm", "drop"], check=True)
            self.assertEqual(pm.other_repos(self.PRD, "acme/fx-api", prog, root=api, iid=FX_ID), [])

    def test_unblock_names_the_open_pull_request(self) -> None:
        sm, rm = {"x": 1}, {"recommend": {"action": "pass"}}
        with mock.patch.object(pm, "open_pr", return_value=6):
            state, unblock = ground_lint.spec_state(SPEC / "fx-api", FX_ID, [], {"verdict": "in"}, sm, rm)
        self.assertEqual(state, "the spec pull request #6 is open")
        self.assertNotIn("/open-pr", unblock)
        self.assertIn("/sign-gate spec", unblock)
        with mock.patch.object(pm, "open_pr", return_value=None):
            self.assertIn("/open-pr", ground_lint.spec_state(SPEC / "fx-api", FX_ID, [], {"verdict": "in"}, sm, rm)[1])


if __name__ == "__main__":
    unittest.main()
