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
from support import codes  # noqa: E402
from prayog.rules.papers import spec as spec_lint
SPEC = ROOT / "tests" / "fixtures" / "spec-lane" / "base"
FX_ID = "INIT-FX-030"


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
        self.assertTrue(any("TCS-002" in f for f in found))

    def test_test_that_does_not_name_its_case(self) -> None:
        t = self.repo / "tests" / "acceptance" / ID / "test_suggest.py"
        t.write_text(t.read_text(encoding="utf-8").replace("tcs_002", "empty"), encoding="utf-8")
        self.assertIn("unnamed-case-test", codes(task_lint.lint(self.record())))

    def test_case_the_task_does_not_cover(self) -> None:
        self.edit_manifest(lambda m: m["cases"].append({"case": "TCS-003", "test": m["cases"][0]["test"]}))
        self.assertIn("bad-case", codes(task_lint.lint(self.record())))

    def test_escalation_is_not_a_deviation(self) -> None:
        self.edit_manifest(lambda m: m.update(deviations=[{"q": "Q1", "kind": "spec-change",
                                                           "decision": "the cache needs a new interface"}]))
        self.assertIn("escalation-not-deviation", codes(task_lint.lint(self.record())))

    def test_owner_decision_needs_the_owner(self) -> None:
        self.edit_manifest(lambda m: m.update(deviations=[{"q": "Q1", "kind": "acceptance-change",
                                                           "decision": "TCS-002 asserts an empty list"}]))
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

    def test_shortcut_on_a_feature_flow_is_wrong(self) -> None:
        self.edit_manifest(self.to_shortcut)
        self.assertIn("wrong-flow", codes(task_lint.lint(self.record())))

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

    def test_a_contract_the_wave_needs_is_a_recorded_source(self) -> None:
        rel = f"contracts/{ID}-CTR-01/v1/contract.md"
        self.edit_work_manifest(lambda d: d["work"][0].update(needs=["CTR-01@v1"]))
        got = task_lint.lint(self.record())
        self.assertIn("missing-source", codes(got))
        self.assertIn(rel, " ".join(got))
        self.edit_manifest(lambda m: m["sources"].append({"artifact": "contract", "repo": "shop-common", "path": rel,
                                                          "commit": "HEAD", "status": "signed"}))
        self.assertEqual(task_lint.lint(self.record()), [])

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

    def test_a_case_test_lives_where_the_team_keeps_it(self) -> None:
        """#14, #15: the record names each case's test wherever the team keeps it, in any language; the file must
        be there and name its case id. prayog parses no test names and no runner's flags."""
        c = self.repo / "test" / "unit" / "test_suggest_tcs.c"
        c.parent.mkdir(parents=True)
        c.write_text("/* TCS-001 */\nvoid test_tcs_001_prefix_returns_matches(void) { TEST_ASSERT(1); }\n")
        rel = "test/unit/test_suggest_tcs.c"
        self.edit_manifest(lambda m: (m["cases"][0].update(test=f"{rel}::test_tcs_001_prefix_returns_matches"),
                                      m["files"].append(rel)))
        self.edit_work_manifest(lambda d: d["work"][0]["tasks"][0]["exit"]["proof"].update(command="ceedling test:all"))
        self.assertEqual(task_lint.lint(self.record()), [])
        self.edit_manifest(lambda m: m["cases"][0].update(test="test/unit/test_gone.c::test_tcs_001"))
        self.assertIn("missing-case-test", codes(task_lint.lint(self.record())))
        c.write_text("void test_prefix_returns_matches(void) {}\n")
        self.edit_manifest(lambda m: m["cases"][0].update(test=f"{rel}::test_prefix_returns_matches"))
        self.assertIn("unnamed-case-test", codes(task_lint.lint(self.record())))


class PlanTest(Base):
    def test_feature_plan(self) -> None:
        lines, refuse = task_lint.plan(self.repo, ID, "TSK-W1-01", None)
        self.assertEqual(refuse, [])
        text = "\n".join(lines)
        self.assertIn("branch:  initiative/INIT-SHOP-012-TSK-W1-01", text)
        self.assertIn("base:    feature/INIT-SHOP-012", text)
        self.assertIn("mention: @example-org/shop-api-design", text)
        self.assertIn("Next: check hold → build TSK-W1-01", text)

    def test_a_single_task_bug_follows_the_feature_flow(self) -> None:
        self.single_task()
        self.set_kind("bug")
        text = "\n".join(task_lint.plan(self.repo, ID, "TSK-W1-01", None)[0])
        self.assertIn(f"base:    feature/{ID}", text)
        self.assertIn("flow:    feature (bug, 1 task(s))", text)

    def test_unknown_task(self) -> None:
        self.assertIn("unknown-task", codes(task_lint.plan(self.repo, ID, "TSK-W2-01", None)[1]))


class BuildEntryTest(unittest.TestCase):
    """A task starts from its upstream as signed (pm.gate_upstream as the item runs it: the plan, the repo's spec, each
    contract it consumes — the shared check, prayog upstream), once its wave is not waiting in the plan and every
    task of the repo's earlier waves is merged. Real git repos side by side: what is merged is what counts."""

    def setUp(self) -> None:
        from support import git
        self.git = git
        self.tmp = Path(tempfile.mkdtemp()).resolve()
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        facts = {"branches": {"integration": "develop"}, "repos": {"shop-meta": {"role": "meta"}, "shop-design": {"role": "solution-design"},
                           "shop-api": {"role": "service"}, "shop-common": {"role": "service"}}}
        self.meta = self.repo("shop-meta", {".prayog/programme.json": json.dumps(facts)})
        sol = {"item": ID, "contracts": [{"id": "CTR-01", "version": 1, "type": "library", "provider": "shop-common",
                                          "consumers": ["shop-api"]}]}
        self.design = self.repo("shop-design", {f"docs/solution/{ID}.md": self.paper(sol)})
        self.common = self.repo("shop-common", self.work([{"wave": 1, "provides": ["CTR-01@v1"],
                                                            "tasks": [{"id": "TSK-W1-01"}]}]))
        self.api = self.repo("shop-api", self.work([{"wave": 1, "tasks": [{"id": "TSK-W1-01"}]},
                                                    {"wave": 2, "needs": ["CTR-01@v1"],
                                                     "tasks": [{"id": "TSK-W2-01"}]}]))

    @staticmethod
    def paper(m: dict) -> str:
        return f"# p\n\n## manifest\n\n```json\n{json.dumps(m)}\n```\n"

    @staticmethod
    def work(waves: list[dict]) -> dict[str, str]:
        return {f"docs/spec/{ID}/manifest.yaml": json.dumps({"initiative": ID, "work": waves}),
                f"docs/spec/{ID}/test-cases.md": "# cases\n"}

    def repo(self, name: str, files: dict[str, str]) -> Path:
        r = self.tmp / name
        r.mkdir()
        self.git(r, "init", "-q", "-b", "develop")
        self.commit(r, files, "seed")
        return r

    def commit(self, r: Path, files: dict[str, str], msg: str) -> None:
        for rel, text in files.items():
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_text(text, encoding="utf-8")
        (r / ".keep").write_text(msg, encoding="utf-8")
        self.git(r, "add", "-A")
        self.git(r, "commit", "-qm", msg)

    def sign_plan(self) -> None:
        plan = {"item": ID, "covers": ["shop-common", "shop-api"],
                "order": [{"repo": "shop-common", "wave": 1}, {"repo": "shop-api", "wave": 1},
                          {"repo": "shop-api", "wave": 2}]}
        self.commit(self.design, {f"docs/plan/{ID}.md": self.paper(plan)}, "plan gate")

    def refusals(self, task: str) -> list[str]:
        return task_lint.plan(self.api, ID, task, "initiative")[1]

    def test_a_task_waits_for_the_signed_plan(self) -> None:
        self.commit(self.common, {f"contracts/{ID}-CTR-01/v1/contract.md": "# CTR-01\n"}, "contract gate")
        self.git(self.design, "checkout", "-qb", f"initiative/{ID}-plan")
        self.sign_plan()   # on the plan's lane branch only: not signed
        self.git(self.design, "checkout", "-q", "develop")
        got = self.refusals("TSK-W1-01")
        self.assertEqual(codes(got), {"unsigned-upstream"})
        self.assertIn(f"docs/plan/{ID}.md (plan, the plan gate's) is not on shop-design's develop", got[0])
        self.git(self.design, "merge", "-q", f"initiative/{ID}-plan")
        self.assertEqual(task_lint.plan(self.api, ID, "TSK-W1-01", "initiative")[1], [])

    def test_one_service_repo_has_no_plan_and_waits_for_the_spec(self) -> None:
        shutil.rmtree(self.common)
        facts = {"branches": {"integration": "develop"}, "repos": {"shop-meta": {"role": "meta"}, "shop-design": {"role": "solution-design"},
                           "shop-api": {"role": "service"}}}
        self.commit(self.meta, {".prayog/programme.json": json.dumps(facts)}, "one service")
        self.commit(self.design, {f"docs/solution/{ID}.md": self.paper({"item": ID, "contracts": []})}, "no contract")
        self.assertEqual(task_lint.plan(self.api, ID, "TSK-W1-01", "initiative")[1], [])
        self.git(self.api, "checkout", "-qb", f"initiative/{ID}")   # the spec on its work branch only: not signed
        self.commit(self.api, {f"docs/spec/{ID}/test-cases.md": "# cases, revised\n"}, "spec revised")
        self.git(self.api, "branch", "-qD", "develop")
        self.git(self.api, "branch", "-q", "develop", f"initiative/{ID}~1")
        self.assertEqual(task_lint.plan(self.api, ID, "TSK-W1-01", "initiative")[1], [])

    def test_a_wave_waits_for_its_provider_wave_in_the_signed_plan(self) -> None:
        self.sign_plan()
        got = self.refusals("TSK-W2-01")
        self.assertIn("wave-waiting", codes(got))
        self.assertIn("shop-common W1 (CTR-01@v1, released)", next(r for r in got if r.startswith("wave-waiting")))
        # the provider's wave merged: its only task's record on feature/{id}
        self.git(self.common, "checkout", "-qb", f"feature/{ID}")
        self.commit(self.common, {f"docs/spec/{ID}/tasks/TSK-W1-01.md": "x"}, "TSK-W1-01")
        self.assertNotIn("wave-waiting", codes(self.refusals("TSK-W2-01")))

    def test_a_wave_waits_for_every_earlier_task_of_its_repo(self) -> None:
        self.sign_plan()
        got = self.refusals("TSK-W2-01")
        self.assertIn("earlier-wave-open", codes(got))
        self.assertIn("TSK-W1-01", next(r for r in got if r.startswith("earlier-wave-open")))
        self.git(self.api, "checkout", "-qb", f"feature/{ID}")
        self.commit(self.api, {f"docs/spec/{ID}/tasks/TSK-W1-01.md": "x"}, "TSK-W1-01 merged")
        self.assertNotIn("earlier-wave-open", codes(self.refusals("TSK-W2-01")))

    def test_a_needed_contract_is_read_as_published_on_its_provider(self) -> None:
        self.sign_plan()
        rel = f"contracts/{ID}-CTR-01/v1/contract.md"
        self.git(self.common, "checkout", "-qb", f"initiative/{ID}-contract-CTR-01")
        self.commit(self.common, {rel: "# CTR-01\n"}, "contract")   # its lane branch: not published
        got = self.refusals("TSK-W2-01")
        self.assertIn("unsigned-upstream", codes(got))
        self.assertIn(f"{rel} (contract, the contract gate's) is not on shop-common's develop", " ".join(got))
        self.git(self.common, "checkout", "-q", "develop")
        self.git(self.common, "merge", "-q", f"initiative/{ID}-contract-CTR-01")
        lines, refuse = task_lint.plan(self.api, ID, "TSK-W2-01", "initiative")
        self.assertNotIn("unsigned-upstream", codes(refuse))
        tip = self.git(self.common, "rev-parse", "develop")
        self.assertIn(f"needs:   CTR-01@v1 {rel} in shop-common at {tip}", "\n".join(lines))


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
        self.assertEqual(codes(self.gate(facts)), {"missing-label"})  # the prayog check removed it on the push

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

    def test_author_who_verifies_is_refused(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["labelEvents"][0]["actor"] = "dev-c"
        self.assertEqual(codes(self.gate(facts)), {"label-by-author"})

    def test_a_commit_author_or_committer_who_labels_is_refused(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["commits"][0]["authors"].insert(0, {"login": "qa-b"})  # the git author (GitHub lists it first)
        self.assertEqual(codes(self.gate(facts)), {"label-by-author"})
        facts = copy.deepcopy(HAPPY)
        facts["commits"][0]["committer"] = {"login": "qa-b"}
        self.assertEqual(codes(self.gate(facts)), {"label-by-author"})

    def test_co_author_trailer_is_not_an_author(self) -> None:
        """a Co-Authored-By co-author (GitHub lists it after the git author) never counts."""
        facts = copy.deepcopy(HAPPY)
        facts["commits"][0]["authors"].append({"login": "rev-d"})
        facts["commits"][-1]["authors"].append({"login": "qa-b"})
        self.assertEqual(self.gate(facts), [])

    def test_a_bot_that_is_not_an_author_may_verify(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["labelEvents"][0]["actor"] = "shop-agent[bot]"
        self.assertEqual(self.gate(facts), [])

    def test_the_reviewed_level_needs_no_label(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts["labels"], facts["labelEvents"] = [], []
        self.assertEqual(codes(self.gate(facts)), {"missing-label"})
        self.policy(task_gate="reviewed")
        self.assertEqual(self.gate(facts), [])

    def test_code_owners_route_reviews_and_gate_nothing(self) -> None:
        """CODEOWNERS is review routing only: no task gate level reads it, so a policy.json still on the
        retired code-owner level is refused, never read as reviewed."""
        self.policy(task_gate="code-owner")
        self.assertEqual(codes(self.gate(HAPPY)), {"bad-level"})

    def test_wrong_base_draft_and_stale_record(self) -> None:
        facts = copy.deepcopy(HAPPY)
        facts.update(baseRefName="develop", isDraft=True)
        facts["commits"] = facts["commits"][1:]
        self.assertTrue({"wrong-base", "draft-pr", "stale-record"} <= codes(self.gate(facts)))

    def test_not_a_task_branch(self) -> None:
        facts = dict(HAPPY, headRefName="initiative/INIT-SHOP-012")
        self.assertIn("not-a-task-pr", codes(self.gate(facts)))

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
