"""Build lane: task_lint (the task record), task_lint plan, and task_gate (tests/fixtures/build-lane/).

The base is a service repo with one item (INIT-SHOP-012, kind initiative, two
tasks in wave 1), the TSK-W1-01 record, and the bound teams in
.github/prayog/policy.json. pr/happy.json is that task's pull request: opened
and coded by dev-c, verified by qa-b after the last push, approved on the head
by rev-d. Each test copies the base, changes one thing and names the finding.
"""

from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.commands import check
from prayog.rules.gates import task as task_gate
from prayog.rules.papers import task as task_lint

FIX = ROOT / "tests" / "fixtures" / "build-lane"
ID = "INIT-SHOP-012"
REC = f"docs/spec/{ID}/tasks/TSK-W1-01.md"
J = re.compile(r"```json\n(.*?)\n```", re.S)
HAPPY = json.loads((FIX / "pr" / "happy.json").read_text(encoding="utf-8"))
ESCALATION = """
## Q1 — The public read returns the note · round 1, 1 of 1

- question: Spec behaviour BEH-01 (suggest by prefix) does not say whether GET /suggest hides archived names; change it?
- scenario: building task TSK-W1-01 (suggest endpoint), src/api/suggest.py returns archived names too.
- example: GET /suggest?q=sh returns ["shoes (archived)"].
- recommendation: A — reopen the spec lane, so the signed scope stays true.
- rests-on: the signed spec names this scope [observed: the spec]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Reopen the spec lane | the spec stays true | one more spec round |
| **B** | Keep it as built | no change | archived names show |

- raiser: software-engineer
- blocks: true
- kind: spec-change
- answer: {answer}
- round: 1
- applies-to: 1
{by}"""
def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                          check=True, capture_output=True, text=True).stdout.strip()
LANE = ROOT / "tests" / "fixtures" / "build-lane"
SHOP = "INIT-SHOP-012"
from prayog.rules.papers import spec as spec_lint
SPEC = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
FX_ID = "INIT-FX-030"


def codes(findings: list[str]) -> set[str]:
    return {f.split(":", 1)[0] for f in findings}


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "shop-api"
        shutil.copytree(FIX / "base" / "shop-api", self.repo)
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.addCleanup(os.environ.pop, "PRAYOG_PR_JSON", None)

    def record(self, rel: str = REC) -> Path:
        return self.repo / rel

    def edit_manifest(self, fn, rel: str = REC) -> None:
        p = self.record(rel)
        text = p.read_text(encoding="utf-8")
        m = json.loads(J.search(text).group(1))
        fn(m)
        p.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1), encoding="utf-8")

    def set_kind(self, kind: str) -> None:
        for p in (self.repo / "docs" / "spec" / ID).rglob("*.md"):
            p.write_text(p.read_text(encoding="utf-8").replace("kind: initiative", f"kind: {kind}"), encoding="utf-8")
        self.edit_manifest(lambda m: m.update(branch=m["branch"].replace("initiative/", f"{kind}/")))
        self.edit_manifest(lambda m: m["handoff"].get("forge", {}).update(head_ref=m["branch"]))

    def single_task(self) -> None:
        wm = self.repo / "docs" / "spec" / ID / "manifest.yaml"
        doc = json.loads(wm.read_text(encoding="utf-8"))
        doc["work"][0]["tasks"] = doc["work"][0]["tasks"][:1]
        wm.write_text(json.dumps(doc, indent=2), encoding="utf-8")

    def to_shortcut(self, m: dict) -> None:
        m.update(flow="shortcut", base="develop")
        m["handoff"] = {"stage": "build-task", "outcome": "shortcut"}

    def gate(self, facts: dict, kind: str = "initiative") -> list[str]:
        f = self.tmp / "pr.json"
        f.write_text(json.dumps(facts), encoding="utf-8")
        os.environ["PRAYOG_PR_JSON"] = str(f)
        return task_gate.gate(ID, kind, self.repo, "task")

    def policy(self, **kv) -> None:
        p = self.repo / ".github" / "prayog" / "policy.json"
        doc = json.loads(p.read_text(encoding="utf-8"))
        doc.update(kv)
        p.write_text(json.dumps(doc), encoding="utf-8")


class TaskLintTest(Base):
    def test_good_record_passes(self) -> None:
        self.assertEqual(task_lint.lint(self.record()), [])

    def test_check_py_build_task_passes_and_hands_to_the_task_pr(self) -> None:
        r = check.check_step("build-task", ID, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        self.assertEqual(r["handoff"]["artifact"], "task-record")
        self.assertIn("/open-pr", r["next"][0])
        self.assertIn("/review-change", r["next"][0])

    def test_out_of_scope_file(self) -> None:
        self.edit_manifest(lambda m: m["files"].append("src/api/billing.py"))
        self.assertIn("out-of-scope-file", codes(task_lint.lint(self.record())))

    def test_task_scope_deviation_allows_a_file(self) -> None:
        def dev(m):
            m["files"].append("src/api/names.py")
            m["deviations"] = [{"q": "Q1", "kind": "task-scope", "decision": "split the name list out",
                                "files": ["src/api/names.py"]}]
        self.edit_manifest(dev)
        self.assertEqual(task_lint.lint(self.record()), [])

    def test_missing_case_test(self) -> None:
        self.edit_manifest(lambda m: m.update(cases=m["cases"][:1]))
        found = task_lint.lint(self.record())
        self.assertIn("untested-case", codes(found))
        self.assertTrue(any("TCS-02" in f for f in found))

    def test_test_that_does_not_name_its_case(self) -> None:
        t = self.repo / "tests" / "acceptance" / ID / "test_suggest.py"
        t.write_text(t.read_text(encoding="utf-8").replace("tcs_02", "empty"), encoding="utf-8")
        self.assertIn("unnamed-case-test", codes(task_lint.lint(self.record())))

    def test_case_the_task_does_not_cover(self) -> None:
        self.edit_manifest(lambda m: m["cases"].append({"case": "TCS-03", "test": m["cases"][0]["test"]}))
        self.assertIn("bad-case", codes(task_lint.lint(self.record())))

    def test_escalation_is_not_a_deviation(self) -> None:
        self.edit_manifest(lambda m: m.update(deviations=[{"q": "Q1", "kind": "spec-change",
                                                           "decision": "the cache needs a new interface"}]))
        self.assertIn("escalation-not-deviation", codes(task_lint.lint(self.record())))

    def test_owner_decision_needs_the_owner(self) -> None:
        self.edit_manifest(lambda m: m.update(deviations=[{"q": "Q1", "kind": "acceptance-change",
                                                           "decision": "TCS-02 asserts an empty list"}]))
        self.assertIn("unasked-owner-decision", codes(task_lint.lint(self.record())))

    def test_stamp_act_and_actor(self) -> None:
        p = self.record()
        p.write_text(p.read_text(encoding="utf-8").replace("act: code\n", "act: review\n")
                     .replace("actor-type: human\nmodel: n/a", "actor-type: agent\non-behalf-of: arjun\nmodel: n/a"), encoding="utf-8")
        found = [f for f in task_lint.lint(p) if f.startswith("bad-stamp:")]
        self.assertEqual(len(found), 3, found)  # act, model n/a, model missing

    def test_wrong_base_and_forge(self) -> None:
        self.edit_manifest(lambda m: m.update(base="develop"))
        self.assertTrue({"bad-base", "bad-forge"} <= codes(task_lint.lint(self.record())))

    def test_shortcut_record(self) -> None:
        self.single_task()
        self.set_kind("bug")
        self.edit_manifest(self.to_shortcut)
        self.assertEqual(task_lint.lint(self.record()), [])
        self.assertIn("/close-wave", task_lint.after_pass(self.record())[0])

    def test_shortcut_on_a_feature_flow_is_wrong(self) -> None:
        self.edit_manifest(self.to_shortcut)
        self.assertIn("wrong-flow", codes(task_lint.lint(self.record())))

    def test_grown_shortcut_gives_the_commands(self) -> None:
        self.set_kind("bug")
        self.edit_manifest(self.to_shortcut)  # TSK-W1-01 took the shortcut; the spec now has two tasks
        lines, refuse = task_lint.plan(self.repo, ID, "TSK-W1-02", None)
        self.assertIn("grown-shortcut", codes(refuse))
        self.assertIn("git switch -c feature/INIT-SHOP-012 origin/develop", refuse[0])

    def test_recorded_commits_are_checked_in_a_checkout(self) -> None:
        run = lambda *a: subprocess.run(["git", "-C", str(self.repo), *a], capture_output=True, text=True, check=True)
        run("init", "-q")
        run("-c", "user.name=t", "-c", "user.email=t@example.com", "add", ".")
        run("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "base")
        (self.repo / "src" / "api" / "extra.py").write_text("X = 1\n", encoding="utf-8")
        run("add", ".")
        run("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "build")
        sha = run("rev-parse", "HEAD").stdout.strip()
        self.edit_manifest(lambda m: m.update(commits=[sha, "abcdef1"]))
        found = task_lint.lint(self.record())
        self.assertIn("unrecorded-file", codes(found))
        self.assertIn("unknown-commit", codes(found))


    # read scope, case tests, the proof, later modifies ---------------------------------

    def edit_work_manifest(self, fn) -> None:
        wm = self.repo / "docs" / "spec" / ID / "manifest.yaml"
        doc = json.loads(wm.read_text(encoding="utf-8"))
        fn(doc)
        wm.write_text(json.dumps(doc, indent=2), encoding="utf-8")

    def test_read_scope_includes_files_earlier_tasks_create(self) -> None:
        self.edit_work_manifest(lambda d: d["work"].append({"wave": 2, "tasks": [{
            "id": "TSK-W2-01", "title": "ranking", "kind": "feature", "implements": ["REQ-03"],
            "files": [{"path": "src/api/rank.py", "action": "create"}], "context": {"spec-sections": ["behaviour"]},
            "depends_on": [], "exit": {"criteria": ["x"], "proof": {"kind": "unit", "command": "x", "expected": "x"}}}]}))
        self.assertEqual(task_lint.earlier_creates(self.repo, ID, "TSK-W1-02"), ["src/api/suggest.py"])
        self.assertEqual(task_lint.earlier_creates(self.repo, ID, "TSK-W2-01"), ["src/api/cache.py", "src/api/suggest.py"])
        self.assertEqual(task_lint.earlier_creates(self.repo, ID, "TSK-W1-01"), [])
        # TSK-W1-01 has no earlier task: reading what a later task creates is borrowed
        self.edit_manifest(lambda m: m["read"].append("src/api/cache.py"))
        self.assertIn("borrowed-answer", codes(task_lint.lint(self.record())))

    def test_a_later_task_reads_an_earlier_tasks_file(self) -> None:
        # TSK-W1-02 depends on TSK-W1-01, which creates src/api/suggest.py: in its read scope without a code-path
        self.edit_work_manifest(lambda d: d["work"][0]["tasks"][1]["context"].update({"code-paths": []}))
        rec = self.repo / "docs" / "spec" / ID / "tasks" / "TSK-W1-02.md"
        text = self.record().read_text(encoding="utf-8").replace("TSK-W1-01", "TSK-W1-02")
        rec.write_text(text, encoding="utf-8")
        self.edit_manifest(lambda m: m.update(read=["src/api/suggest.py"]), rel=f"docs/spec/{ID}/tasks/TSK-W1-02.md")
        found = task_lint.lint(rec)
        self.assertFalse([f for f in found if f.startswith("borrowed-answer")], found)

    def test_a_later_task_modifies_a_file_an_earlier_task_creates(self) -> None:
        """A page an earlier task creates may be modified by a later one: spec_lint accepts the manifest
        and task_lint the record, with no task-scope deviation."""
        from prayog.rules.papers import spec as spec_lint
        self.edit_work_manifest(lambda d: d["work"][0]["tasks"][1]["files"].append(
            {"path": "src/api/suggest.py", "action": "modify"}))
        (self.repo / "src" / "api" / "suggest.py").unlink()  # spec time: TSK-W1-01 has not built it yet
        wm = json.loads((self.repo / "docs" / "spec" / ID / "manifest.yaml").read_text(encoding="utf-8"))
        errs, _ = spec_lint.check_work_manifest(wm, ID, self.repo, {"behaviour": "", "interfaces": ""}, {},
                                                {"REQ-01", "REQ-02", "REQ-03"})
        self.assertFalse([e for e in errs if "suggest.py" in e], errs)
        # build time: TSK-W1-02's record lists the earlier task's file; no deviation, no out-of-scope-file
        rec = self.repo / "docs" / "spec" / ID / "tasks" / "TSK-W1-02.md"
        rec.write_text(self.record().read_text(encoding="utf-8").replace("TSK-W1-01", "TSK-W1-02"), encoding="utf-8")
        self.edit_manifest(lambda m: m.update(files=["src/api/cache.py", "src/api/suggest.py"] + m["files"][2:]),
                           rel=f"docs/spec/{ID}/tasks/TSK-W1-02.md")
        found = task_lint.lint(rec)
        self.assertFalse([f for f in found if f.startswith("out-of-scope-file")], found)

    def test_a_case_that_passed_first_says_why(self) -> None:
        """a test that never failed first is recorded with failed-first: false and a why."""
        self.edit_manifest(lambda m: m["cases"][1].update({"failed-first": False}))
        self.assertIn("unexplained-pass-first", codes(task_lint.lint(self.record())))
        self.edit_manifest(lambda m: m["cases"][1].update({"why": "the router already returns [] for an empty prefix"}))
        self.assertEqual(task_lint.lint(self.record()), [])
        self.edit_manifest(lambda m: m["cases"][1].update({"failed-first": "no"}))
        self.assertIn("bad-manifest", codes(task_lint.lint(self.record())))

    def test_named_case_test_function_must_exist(self) -> None:
        self.edit_manifest(lambda m: m["cases"][0].update(
            test=f"tests/acceptance/{ID}/test_suggest.py::test_nope"))
        found = task_lint.lint(self.record())
        self.assertIn("unknown-case-test", codes(found))
        self.assertTrue(any("'test_nope'" in f for f in found), found)

    def test_vitest_titles_and_parametrize_ids_count_as_defined(self) -> None:
        js = 'describe("ordering page", () => {\n  it("TCS-01 shows the menu", () => {});\n});\n'
        self.assertTrue(task_lint.defines_test(js, "TCS-01 shows the menu"))
        self.assertTrue(task_lint.defines_test(js, "ordering page"))
        self.assertTrue(task_lint.defines_test("def test_tcs_01(x):\n", "test_tcs_01[a-b]"))
        self.assertFalse(task_lint.defines_test(js, "TCS-02 hides it"))

    def test_proof_filter_must_select_each_case_test(self) -> None:
        test = f"tests/acceptance/{ID}/test_suggest.py::test_tcs_01_prefix_returns_matches"
        self.assertIsNone(task_lint.proof_misses("pytest -k suggest", test, self.repo))  # the file name matches
        self.assertIsNone(task_lint.proof_misses("pytest -k 'tcs_01 or tcs_02'", test, self.repo))
        self.assertIn("does not select", task_lint.proof_misses("pytest -k order", test, self.repo))
        self.assertIn("does not select", task_lint.proof_misses("pytest -k 'suggest and not prefix'", test, self.repo))
        self.assertIsNone(task_lint.proof_misses(f"pytest tests/acceptance/{ID}/", test, self.repo))
        (self.repo / "tests" / "unit").mkdir()
        self.assertIn("do not include", task_lint.proof_misses("pytest tests/unit", test, self.repo))
        self.assertIn("does not match", task_lint.proof_misses("npx vitest run -t 'pantry'", test, self.repo))
        self.edit_work_manifest(lambda d: d["work"][0]["tasks"][0]["exit"]["proof"].update(command="pytest -k order"))
        found = task_lint.lint(self.record())
        self.assertIn("proof-misses-case", codes(found))
        self.assertTrue(any("name the test or its file so the proof selects it" in f for f in found), found)


class PlanTest(Base):
    def test_feature_plan(self) -> None:
        lines, refuse = task_lint.plan(self.repo, ID, "TSK-W1-01", None)
        self.assertEqual(refuse, [])
        text = "\n".join(lines)
        self.assertIn("branch:  initiative/INIT-SHOP-012-TSK-W1-01", text)
        self.assertIn("base:    feature/INIT-SHOP-012", text)
        self.assertIn("mention: @example-org/shop-api-design", text)
        self.assertIn("prayog receipt spec INIT-SHOP-012", text)

    def test_single_task_bug_takes_the_shortcut(self) -> None:
        self.single_task()
        self.set_kind("bug")
        text = "\n".join(task_lint.plan(self.repo, ID, "TSK-W1-01", None)[0])
        self.assertIn("base:    develop", text)
        self.assertIn("flow:    shortcut", text)

    def test_unknown_task(self) -> None:
        self.assertIn("unknown-task", codes(task_lint.plan(self.repo, ID, "TSK-W2-01", None)[1]))


class TaskGateTest(Base):
    def test_happy_task(self) -> None:
        self.assertEqual(self.gate(HAPPY), [])

    def test_check_py_task_gate(self) -> None:
        f = self.tmp / "pr.json"
        f.write_text(json.dumps(HAPPY), encoding="utf-8")
        os.environ["PRAYOG_PR_JSON"] = str(f)
        r = check.check_gate("task", ID, self.repo, "initiative", [])
        self.assertEqual(r["verdict"], "PASS", r["findings"])

    def test_verify_then_push_removes_the_label(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["headRefOid"] = "4" * 40
        facts["commits"].append({"oid": "4" * 40, "committedDate": "2026-12-07T11:00:00Z",
                                 "authors": [{"login": "dev-c"}]})
        facts["labels"] = []
        facts["labelEvents"].append({"event": "unlabeled", "label": "task/verified",
                                     "actor": "github-actions[bot]", "created_at": "2026-12-07T11:00:05Z"})
        found = self.gate(facts)
        self.assertIn("unverified", codes(found))
        self.assertIn("needs-approval", codes(found))  # rev-d's approval is on the old head
        self.assertTrue(any("stale after a push" in f for f in found))

    def test_reverified_after_push_passes(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["headRefOid"] = "4" * 40
        facts["commits"].append({"oid": "4" * 40, "committedDate": "2026-12-07T11:00:00Z",
                                 "authors": [{"login": "dev-c"}]})
        facts["labelEvents"] += [{"event": "unlabeled", "label": "task/verified", "actor": "github-actions[bot]",
                                  "created_at": "2026-12-07T11:00:05Z"},
                                 {"event": "labeled", "label": "task/verified", "actor": "qa-b",
                                  "created_at": "2026-12-07T11:30:00Z"}]
        facts["reviews"].append({"author": {"login": "rev-d"}, "state": "APPROVED", "commit": {"oid": "4" * 40}})
        self.assertEqual(self.gate(facts), [])

    def test_record_is_read_at_the_pr_head_not_the_checkout(self) -> None:
        """run from another task's checkout, task_gate reads the record at the PR's headRefOid."""
        run = lambda *a: subprocess.run(["git", "-C", str(self.repo), "-c", "user.name=t", "-c",
                                         "user.email=t@example.com", *a], capture_output=True, text=True, check=True)
        run("init", "-q", "-b", "initiative/INIT-SHOP-012-TSK-W1-01")
        run("add", "."); run("commit", "-qm", "W1-01 with its record")
        head = run("rev-parse", "HEAD").stdout.strip()
        rec = self.repo / REC
        oids = [c for c in (task_lint.pm.manifest(rec.read_text(encoding="utf-8"))[0] or {})["commits"]]
        run("switch", "-q", "-c", "initiative/INIT-SHOP-012-TSK-W1-02")
        rec.unlink(); run("commit", "-qam", "another task's checkout, without W1-01's record")
        facts = copy.deepcopy(HAPPY)
        facts["headRefOid"] = head
        facts["commits"] = [dict(c, oid=o) for c, o in zip(facts["commits"] * 2, oids + [head])]
        facts["reviews"] = [dict(r, commit={"oid": head}) for r in facts["reviews"]]
        found = self.gate(facts)
        self.assertNotIn("missing-task-record", codes(found), found)
        self.assertEqual(found, [])
        # the head lacks the record: refused, naming the head, wherever it runs from
        run("switch", "-q", "initiative/INIT-SHOP-012-TSK-W1-01")
        facts["headRefOid"] = run("rev-parse", "initiative/INIT-SHOP-012-TSK-W1-02").stdout.strip()
        found = self.gate(facts)
        self.assertIn("missing-task-record", codes(found))

    def test_label_older_than_the_last_push(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["labelEvents"][0]["created_at"] = "2026-12-07T09:10:00Z"
        self.assertIn("stale-verified", codes(self.gate(facts)))

    def test_author_who_verifies_is_refused(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["labelEvents"][0]["actor"] = "dev-c"
        found = self.gate(facts)
        self.assertEqual(codes(found), {"not-independent"})
        self.assertIn("independence.verifier", found[0])

    def test_commit_author_who_approves_is_refused(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["commits"][0]["authors"].insert(0, {"login": "rev-d"})  # the git author (GitHub lists it first)
        self.assertIn("not-independent", codes(self.gate(facts)))
        facts = copy.deepcopy(HAPPY)
        facts["commits"][0]["committer"] = {"login": "rev-d"}
        self.assertIn("not-independent", codes(self.gate(facts)))

    def test_co_author_trailer_is_not_an_author(self) -> None:
        """a Co-Authored-By co-author (GitHub lists it after the git author) never counts."""
        facts = copy.deepcopy(HAPPY)
        facts["commits"][0]["authors"].append({"login": "rev-d"})
        facts["commits"][-1]["authors"].append({"login": "qa-b"})
        self.assertEqual(self.gate(facts), [])

    def test_verify_independent_off(self) -> None:
        self.policy(independent=False)
        facts = copy.deepcopy(HAPPY)
        facts["labelEvents"][0]["actor"] = "dev-c"
        self.assertEqual(self.gate(facts), [])

    def test_agent_verifier_needs_autonomy(self) -> None:
        self.policy(agents=[{"login": "shop-agent[bot]", "type": "app", "model": "m"}])
        facts = copy.deepcopy(HAPPY)
        facts["labelEvents"][0]["actor"] = "shop-agent[bot]"
        self.assertIn("verifier-not-allowed", codes(self.gate(facts)))
        self.policy(autonomy={"verify": {"*": "agent"}})
        self.assertEqual(self.gate(facts), [])

    def test_verifiers_team(self) -> None:
        self.policy(verifiers=["qa-e"])
        self.assertIn("verifier-not-allowed", codes(self.gate(HAPPY)))

    def test_levels_are_cumulative(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["reviews"] = []
        self.policy(task_gate="verified")
        self.assertEqual(self.gate(facts), [])
        self.policy(task_gate="reviewed")
        self.assertEqual(codes(self.gate(facts)), {"needs-approval"})
        self.policy(task_gate="open")
        facts["labels"] = []
        self.assertEqual(self.gate(facts), [])

    def test_code_owners_route_reviews_and_gate_nothing(self) -> None:
        """CODEOWNERS is review routing only: no task gate level reads it, so a policy.json still on the
        retired code-owner level is refused, never read as reviewed."""
        self.policy(task_gate="code-owner")
        self.assertEqual(codes(self.gate(HAPPY)), {"bad-level"})

    def test_guarded_path_at_every_level(self) -> None:
        self.policy(task_gate="open")
        facts = copy.deepcopy(HAPPY)
        facts["files"].append({"path": ".github/workflows/ci.yml"})
        self.assertIn("needs-guarded-approval", codes(self.gate(facts)))

    def test_wrong_base_draft_and_stale_record(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts.update(baseRefName="develop", isDraft=True)
        facts["commits"] = facts["commits"][1:]
        self.assertTrue({"wrong-base", "draft-pr", "stale-record"} <= codes(self.gate(facts)))

    def test_not_a_task_branch(self) -> None:
        facts = dict(HAPPY, headRefName="initiative/INIT-SHOP-012")
        self.assertIn("not-a-task-pr", codes(self.gate(facts)))

    def test_shortcut_pr_goes_to_the_integration_branch(self) -> None:
        self.single_task()
        self.set_kind("bug")
        self.edit_manifest(self.to_shortcut)
        facts = dict(HAPPY, headRefName="bug/INIT-SHOP-012-TSK-W1-01", baseRefName="develop")
        self.assertEqual(self.gate(facts, "bug"), [])
        self.assertIn("wrong-base", codes(self.gate(dict(facts, baseRefName="feature/INIT-SHOP-012"), "bug")))

    def test_cli_reads_pr_json(self) -> None:
        r = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "gate", "task", str(self.repo), ID,
                            "--pr-json", str(FIX / "pr" / "happy.json")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("PASS  task gate", r.stdout)


class OpenEscalationTest(unittest.TestCase):
    def test_build_task_refuses_an_open_escalation(self) -> None:
        from prayog.rules.papers import task as task_lint
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(ROOT / "tests" / "fixtures" / "build-lane" / "base" / "shop-api", tmp / "shop-api")
        rec = tmp / "shop-api" / "docs" / "spec" / "INIT-SHOP-012" / "tasks" / "TSK-W1-01.md"
        clean = rec.read_text(encoding="utf-8")
        self.assertEqual(task_lint.lint(rec), [])
        rec.write_text(clean + ESCALATION.format(answer="", by=""), encoding="utf-8")
        found = task_lint.lint(rec)
        self.assertIn("open-escalation", codes(found))
        self.assertTrue(any("design-decider team" in f and "/build-task INIT-SHOP-012 TSK-W1-01" in f for f in found),
                        found)
        rec.write_text(clean + ESCALATION.format(answer="A", by="- answered-by: policy"), encoding="utf-8")
        self.assertIn("policy-answered-escalation", codes(task_lint.lint(rec)))
        rec.write_text(clean + ESCALATION.format(answer="A", by="- answered-by: owner"), encoding="utf-8")
        self.assertEqual(task_lint.lint(rec), [])


class ShortcutTaskGateTest(unittest.TestCase):
    def setUp(self) -> None:
        import os
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.addCleanup(os.environ.pop, "PRAYOG_PR_JSON", None)
        self.repo = self.tmp / "shop-api"
        shutil.copytree(LANE / "base" / "shop-api", self.repo)
        self.happy = json.loads((LANE / "pr" / "happy.json").read_text(encoding="utf-8"))

    def facts(self, facts: dict) -> None:
        import os
        f = self.tmp / "pr.json"
        f.write_text(json.dumps(facts), encoding="utf-8")
        os.environ["PRAYOG_PR_JSON"] = str(f)

    def shortcut_bug(self) -> None:
        """One task, kind bug, the record on the shortcut (base develop)."""
        wm = self.repo / "docs" / "spec" / SHOP / "manifest.yaml"
        doc = json.loads(wm.read_text(encoding="utf-8"))
        doc["work"][0]["tasks"] = doc["work"][0]["tasks"][:1]
        wm.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        for f in (self.repo / "docs" / "spec" / SHOP).rglob("*.md"):
            f.write_text(f.read_text(encoding="utf-8").replace("kind: initiative", "kind: bug"), encoding="utf-8")
        rec = self.repo / "docs" / "spec" / SHOP / "tasks" / "TSK-W1-01.md"
        text = rec.read_text(encoding="utf-8")
        m = json.loads(J.search(text).group(1))
        m.update(flow="shortcut", base="develop", branch=f"bug/{SHOP}-TSK-W1-01")
        m["handoff"] = {"stage": "build-task", "outcome": "shortcut"}
        rec.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1), encoding="utf-8")

    def test_the_shortcut_task_gate_reads_the_record_at_the_facts_head(self) -> None:
        from prayog.rules.gates import task as task_gate
        self.shortcut_bug()
        git(self.repo, "init", "-q"); git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "task")
        facts_head = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "rm", "-rq", f"docs/spec/{SHOP}"); git(self.repo, "commit", "-qm", "integrate drop")
        head = git(self.repo, "rev-parse", "HEAD")
        facts = json.loads(json.dumps(self.happy))
        facts.update(headRefName=f"bug/{SHOP}-TSK-W1-01", baseRefName="develop", headRefOid=head)
        facts["commits"] += [{"oid": facts_head, "committedDate": "2026-12-07T09:40:00Z", "authors": [{"login": "dev-c"}]},
                             {"oid": head, "committedDate": "2026-12-07T09:50:00Z", "authors": [{"login": "dev-c"}]}]
        facts["reviews"][0]["commit"]["oid"] = head
        facts["labelEvents"][0]["created_at"] = "2026-12-07T10:00:00Z"
        self.facts(facts)
        found = task_gate.gate(SHOP, "bug", self.repo, "task")
        self.assertNotIn("missing-task-record", codes(found), found)
        self.assertEqual(found, [])
        # prayog gate task --ref <facts-head> --pr-json works too (the forge is read from the live clone)
        out = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "gate", "task", str(self.repo), SHOP, "--kind",
                              "bug", "--ref", facts_head, "--pr-json", str(self.tmp / "pr.json")],
                             capture_output=True, text=True)
        self.assertIn("PASS  task gate", out.stdout, out.stdout)

    def test_a_stop_when_nobody_may_verify_or_review(self) -> None:
        from prayog.rules.gates import task as task_gate
        pol = self.repo / ".github" / "prayog" / "policy.json"
        doc = json.loads(pol.read_text(encoding="utf-8"))
        doc.update(guarded_paths=[], agents=["build-bot"],
                   gates={g: {"decider_team": "shop-api-design", "deciders": ["lead-h"], "attesters": []}
                          for g in ("spec", "wave", "integrate")})
        pol.write_text(json.dumps(doc), encoding="utf-8")
        facts = json.loads(json.dumps(self.happy))
        facts["author"] = {"login": "build-bot"}  # the agent opened and coded it
        facts["commits"].append({"oid": "3333333333333333333333333333333333333333",
                                 "committedDate": "2026-12-07T09:40:00Z", "authors": [{"login": "lead-h"}]})
        facts["headRefOid"] = "3333333333333333333333333333333333333333"
        facts["reviews"] = [{"author": {"login": "lead-h"}, "state": "APPROVED",
                             "commit": {"oid": "3333333333333333333333333333333333333333"}}]
        facts["labelEvents"] = [{"event": "labeled", "label": "task/verified", "actor": "lead-h",
                                 "created_at": "2026-12-07T10:00:00Z"}]
        self.facts(facts)
        found = task_gate.gate(SHOP, "initiative", self.repo, "task")
        self.assertTrue({"no-eligible-verifier", "no-eligible-reviewer"} <= codes(found), found)
        stop = next(f for f in found if f.startswith("no-eligible-verifier"))
        self.assertIn("@example-org/shop-api-design", stop)
        self.assertIn("who may act", stop)
        # a second person in the team: someone may act, so no stop (only the independence refusals)
        doc["gates"]["spec"]["deciders"].append("lead-k")
        pol.write_text(json.dumps(doc), encoding="utf-8")
        self.assertFalse({"no-eligible-verifier", "no-eligible-reviewer"} & codes(task_gate.gate(SHOP, "initiative", self.repo, "task")))


class LaterTaskUsesAnEarlierCreateTest(unittest.TestCase):
    """a later task may modify or reference a file an earlier task creates."""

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


if __name__ == "__main__":
    unittest.main()
