"""Spec-lane validators against one base package and edits (tests/fixtures/spec-lane/).

The base is a complete, passing spec package: a meta clone with the live PRD
and a service repo with grounding, spec, work-manifest, ADR, tests, coverage
and review. Each case in cases.json applies a few edits in a temporary copy
and names the finding the validator must report (or none for a good case).
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.rules.papers import adr as adr_lint
from prayog.rules.papers import ground as ground_lint
from prayog.rules.papers import spec_review as review_lint
from prayog.rules.gates import spec as spec_gate
from prayog.rules.papers import spec_gaps
from prayog.rules.papers import spec as spec_lint
from prayog.rules.papers import tests as tests_lint

FIX = ROOT / "tests" / "fixtures" / "spec-lane"
ID = "INIT-FX-030"
J = re.compile(r"```json\n(.*?)\n```", re.S)
RUN = {
    "ground_lint": lambda p: ground_lint.lint(p),
    "spec_lint": lambda p: spec_lint.lint(p),
    "tests_lint": lambda p: tests_lint.lint(p),
    "review_lint": lambda p: review_lint.lint(p),
    "adr_lint": lambda p: adr_lint.lint(p),
    "spec_gate": lambda p: spec_gate.gate(ID, "initiative", p, "spec"),
    "spec_gaps": lambda p: [f"{e['check']}: {e['what']}" for e in spec_gaps.sweep(p)["entries"]],
    "walk_spec": lambda p: [f["message"] for f in check.check("spec", ID, p)["findings"]],
}
import subprocess  # noqa: E402
from prayog import manifest as pm
from prayog.commands import check
SPEC = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
FX_ID = "INIT-FX-030"
ASK_BODY = (ROOT / "tests" / "test_ask.py").read_text(encoding="utf-8").split('BODY = """', 1)[1].split('"""', 1)[0].replace(
    "[assumed: ASM-01]", "[observed: contract CTR-01]")   # the grounding register holds no entry for it


def _walk(obj, path):
    for k in path[:-1]:
        obj = obj[k]
    return obj, path[-1]


def apply(root: Path, edit: dict) -> None:
    f = root / edit["file"]
    op = edit["op"]
    if op == "delete":
        f.unlink()
        return
    if op == "copy":
        dest = root / edit["to"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
        return
    if op == "write":
        f.write_text(edit["text"], encoding="utf-8")
        return
    text = f.read_text(encoding="utf-8")
    if op == "replace":
        assert edit["old"] in text, f"{edit['old'][:40]!r} not in {edit['file']}"
        f.write_text(text.replace(edit["old"], edit["new"], 1), encoding="utf-8")
        return
    if op == "json-set":
        doc = json.loads(text)
        o, k = _walk(doc, edit["path"])
        o[k] = edit["value"]
        f.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        return
    m = json.loads(J.search(text).group(1))
    o, k = _walk(m, edit["path"])
    if op == "manifest-set":
        o[k] = edit["value"]
    elif op == "manifest-del":
        del o[k]
    elif op == "manifest-append":
        o[k].append(edit["value"])
    f.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1), encoding="utf-8")


class SpecLaneTest(unittest.TestCase):
    def test_a_proof_runs_where_the_team_runs_it(self) -> None:
        """A task's proof is a command, or — for evidence that runs on a rig, a schedule, a store review — where it
        runs; its kind is the team's words. A proof with neither is refused (no-proof), as is an acceptance test
        that names no proof."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            shutil.copytree(SPEC, root, dirs_exist_ok=True)
            spec = root / "fx-api" / "docs" / "spec" / ID / "spec.md"
            man = root / "fx-api" / "docs" / "spec" / ID / "manifest.yaml"
            proof = lambda **p: apply(root, {"file": f"fx-api/docs/spec/{ID}/manifest.yaml", "op": "json-set",
                                             "path": ["work", 0, "tasks", 0, "exit", "proof"], "value": p})
            codes = lambda: [e.split(":")[0] for e in spec_lint.lint(spec)]
            proof(kind="HIL run on the bench", where="the nightly rig run, in before the integrate gate",
                  expected="every frame decoded")
            self.assertNotIn("no-proof", codes())
            proof(kind="HIL run on the bench", expected="every frame decoded")
            self.assertIn("no-proof", codes())
            text = spec.read_text()
            spec.write_text(text.replace('"proof": "unit"', '"proof": "a statistical evaluation on the holdout set"', 1))
            self.assertNotIn("bad-manifest", codes())
            spec.write_text(text.replace('"proof": "unit"', '"proof": ""', 1))
            self.assertIn("bad-manifest", codes())

    def test_the_tests_writer_learns_the_harness_from_grounding(self) -> None:
        """#17: no fixed tests/README.md — the harness (test command, where tests live) is the grounding
        report's; a README outside the read scope is a borrowed answer."""
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            shutil.copytree(SPEC, root, dirs_exist_ok=True)
            cov = root / "fx-api" / "docs" / "spec" / ID / "test-cases.md"
            self.assertNotIn("borrowed-answer", [e.split(":")[0] for e in tests_lint.lint(cov)])
            apply(root, {"file": f"fx-api/docs/spec/{ID}/test-cases.md", "op": "manifest-append",
                         "path": ["read"], "value": "tests/README.md"})
            self.assertIn("borrowed-answer", [e.split(":")[0] for e in tests_lint.lint(cov)])

    def test_next_block_follows_the_workflow(self) -> None:
        from prayog import manifest as pm
        api = Path("/nowhere/fx-api/docs/spec") / ID / "review.md"
        meta = Path("/nowhere/fx-meta/docs/outline") / f"{ID}.md"
        review = pm.next_step("review-spec", "pass", ID, path=api, others=["fx-web"], notes=["S8 should-fix"])
        self.assertEqual(review, [f"Next: /resolve-spec {ID} in fx-api — /review-spec pass; S8 should-fix; "
                                  f"also /ground-solution {ID} in fx-web"])
        self.assertEqual(pm.next_step("resolve-spec", "pass", ID, path=api),
                         [f"Next: /commit-workspace in fx-api → /open-pr → design-decider approves the spec pull "
                          f"request → /sync-board → /plan-build {ID} — /resolve-spec pass"])
        self.assertEqual(pm.next_step("review-spec", "failed", ID, path=api),
                         [f"Next: nothing for {ID} in fx-api — /review-spec failed"])
        judge = pm.next_step("write-tests", "pass", ID, path=api)
        self.assertIn("in a new chat or a sub-agent", judge[0])
        self.assertEqual(pm.next_step("ground-solution", "pass", ID, path=api),
                         [f"Next: /write-spec {ID} in fx-api — /ground-solution pass"])
        outline = pm.next_step("write-outline", "pass", ID, path=meta)
        self.assertEqual(outline, [f"Next: /write-prd {ID} in fx-meta — /write-outline pass"])  # no gate

    def test_other_repos_are_programme_repos_only(self) -> None:
        from prayog import manifest as pm
        self.assertEqual(pm.other_repos({"api", "web", "OutsideService"}, "org/api", ["api", "web"]), ["web"])

    def test_gate_reports_accepted_risks(self) -> None:
        case = next(c for c in json.loads((FIX / "cases.json").read_text(encoding="utf-8"))
                    if c["name"] == "gate prints accepted risks")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "pkg"
            shutil.copytree(FIX / "base", root)
            for e in case["edits"]:
                apply(root, e)
            self.assertEqual(spec_gate.gate(ID, "initiative", root / "fx-api", "spec"), [])
            risks = spec_gate.accepted_risks(ID, "initiative", root / "fx-api", "spec")
            self.assertEqual(len(risks), 1)
            self.assertTrue(risks[0].startswith("S8:"), risks)

    def test_walk_record_names_the_stuck_state(self) -> None:
        cases = {c["name"]: c for c in json.loads((FIX / "cases.json").read_text(encoding="utf-8"))}
        for name, state in (("review unescalated-exhaustion at round 5", "review loop exhausted (round 5 of 5)"),
                            ("ground good-needs-input", "waiting on the product-manager")):
            with self.subTest(case=name), tempfile.TemporaryDirectory() as d:
                root = Path(d) / "pkg"
                shutil.copytree(FIX / "base", root)
                for e in cases[name]["edits"]:
                    apply(root, e)
                rec = check.check("spec", ID, root / "fx-api", record=True)["record"]
                self.assertEqual(rec["state"], state, rec)
                self.assertTrue(rec["unblock"])

    def test_walk_record(self) -> None:
        r = check.check("spec", ID, FIX / "base" / "fx-api", record=True)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual((r["record"]["review"], r["record"]["test_cases"], r["record"]["negative_cases"]), ("pass", 3, 2))

    def test_cases(self) -> None:
        cases = json.loads((FIX / "cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["name"]), tempfile.TemporaryDirectory() as d:
                root = Path(d) / "pkg"
                shutil.copytree(FIX / "base", root)
                for e in case.get("edits", []):
                    apply(root, e)
                findings = RUN[case["run"]](root / case["target"])
                want = case.get("expect")
                if want is None:
                    self.assertEqual(findings, [], f"{case['name']}: expected clean, got {findings[:3]}")
                else:
                    # the code opens the finding, or a nested one (e.g. "adr: <file>: thin-options: …")
                    code = re.compile(rf"(^|: ){re.escape(want)}: ")
                    self.assertTrue(any(code.search(f) for f in findings),
                                    f"{case['name']}: expected {want}, got {findings[:3]}")


class ConsumerReadsProviderSpecTest(unittest.TestCase):
    """a consumer's write-spec may read the provider repo's spec for the CTR it consumes."""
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


class GroundingQuestionTest(unittest.TestCase):
    """a grounding question needs no applies-to (one document: 1), and the first record writes
    the log's stamp."""

    def ask(self, log: Path, meta: str, agent: bool) -> subprocess.CompletedProcess:
        """The session is the identity: git user.name lead-a, gh unreachable, an agent runtime or none."""
        import os
        env = {k: v for k, v in os.environ.items() if k not in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT",
                                                                 "GH_TOKEN", "GITHUB_TOKEN")}
        env.update(GH_CONFIG_DIR=str(log.parents[3] / ".no-gh"), GIT_CONFIG_COUNT="1",
                   GIT_CONFIG_KEY_0="user.name", GIT_CONFIG_VALUE_0="lead-a", **({"AI_AGENT": "claude-code"} if agent else {}))
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ask", "record", str(log)],
                              input=ASK_BODY + f"\n<!-- meta\nraiser: tech-lead\nblocks: true\nround: 1\ntargets: G1\n{meta}"
                                                  f"answer: A\n-->\n", capture_output=True, text=True, env=env)

    def test_the_log_is_stamped_like_the_steps_paper(self) -> None:
        """Role from the contract, identity from the session — an agent's stamp names its model and the person."""
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(SPEC, Path(d) / "base")
            log = Path(d) / "base" / "fx-api" / "docs" / "grounding" / FX_ID / "questions.md"
            log.unlink(missing_ok=True)
            r = self.ask(log, "", agent=True)
            self.assertEqual(r.returncode, 1)
            self.assertIn("names its model", r.stdout)
            r = self.ask(log, "model: claude-opus-5-5\n", agent=True)
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            fm = pm.frontmatter(text)
            self.assertEqual((fm["skill"], fm["lane"], fm["act"], fm["role"], fm["kind"], fm["actor"],
                              fm["actor-type"], fm["on-behalf-of"], fm["model"]),
                             ("ground-solution", "spec", "judge", "tech-lead", "initiative", "claude-code", "agent",
                              "lead-a", "claude-opus-5-5"))
            self.assertIn("- applies-to: 1", text)
            self.assertNotIn("- model:", text)  # the stamp's, not the question's
            self.assertIn("PASS", subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "lint", "questions",
                                                  str(log)], capture_output=True, text=True).stdout)

    def test_a_person_stamps_as_themself(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            shutil.copytree(SPEC, Path(d) / "base")
            log = Path(d) / "base" / "fx-api" / "docs" / "grounding" / FX_ID / "questions.md"
            log.unlink(missing_ok=True)
            self.assertEqual(self.ask(log, "", agent=False).returncode, 0)
            fm = pm.frontmatter(log.read_text(encoding="utf-8"))
            self.assertEqual((fm["actor"], fm["actor-type"], fm["model"]), ("lead-a", "human", "n/a"))
            self.assertNotIn("on-behalf-of", fm)


class AdrContextTopLevelFileTest(unittest.TestCase):
    """a top-level file (README.md, no slash) is a path of this repo for an ADR's context."""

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
    """the review-spec sub-agent brief may name where the repo is, and nothing more."""

    def test_the_repo_location_is_the_only_variable_part(self) -> None:
        tail = ". Read only the files your read scope allows; you have no other context."
        self.assertTrue(pm.brief_ok(f"Run /review-spec {FX_ID}{tail}", "review-spec", FX_ID))
        self.assertTrue(pm.brief_ok(f"Run /review-spec {FX_ID} in the repo at /work/fx-api{tail}", "review-spec", FX_ID,
                                             "/work/fx-api"))
        self.assertFalse(pm.brief_ok(f"Run /review-spec {FX_ID} in the repo at /work/fx-api{tail}", "review-spec", FX_ID))
        self.assertFalse(pm.brief_ok(f"Run /review-spec {FX_ID} in the repo at /work/fx-api{tail} "
                                              f"SDC-01 is settled.", "review-spec", FX_ID, "/work/fx-api"))
        self.assertFalse(pm.brief_ok(f"Run /review-spec {FX_ID} in the repo at a b{tail}", "review-spec", FX_ID, "a b"))


if __name__ == "__main__":
    unittest.main()
