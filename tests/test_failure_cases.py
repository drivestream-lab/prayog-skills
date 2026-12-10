"""#174: the failure-case walk findings (PK1 intake grounding; PK3, PK4, PK4a, PK5, PK6, PK6b, PK16, minors).

PK1: a kind with no prd gate on its path (bug, enhancement, …) grounds its spec on the triaged intake issue.
The bug and enhancement items here are the spec-lane base package grounded on an intake issue
(tests/intake_grounding.py) and walked through the spec gate.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import check  # noqa: E402
import ground_lint  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import spec_gate  # noqa: E402
import walk_check  # noqa: E402
from intake_grounding import ground_on_intake  # noqa: E402

FX = ROOT / "tests" / "fixtures" / "spec-lane" / "base"


def codes(findings) -> set[str]:
    return {str(f).split(":", 1)[0] for f in findings}


class IntakeGroundingTest(unittest.TestCase):
    """PK1: bug and enhancement through the spec gate, grounded on the intake issue."""

    def make(self, iid: str, kind: str) -> Path:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        for d in ("fx-api", "fx-meta"):
            shutil.copytree(FX / d, tmp / d)
        return ground_on_intake(tmp, iid, kind)

    def test_the_grounding_source_is_derived_from_the_kind_path(self) -> None:
        for kind in pm.contract()["kind_graphs"]:
            want = "prd" if "prd" in pm.kind_path(kind) else ("intake" if "spec" in pm.kind_path(kind) else None)
            self.assertEqual(pm.grounding_source(kind), want, kind)

    def test_bug_and_enhancement_pass_the_spec_gate(self) -> None:
        for iid, kind in (("BUG-FX-31", "bug"), ("ENH-FX-004", "enhancement")):
            with self.subTest(kind=kind):
                repo = self.make(iid, kind)
                r = check.check("spec", iid, repo)
                self.assertEqual(r["verdict"], "PASS", r["findings"])
                self.assertIn(f"docs/grounding/{iid}/", r["drop"])
                w = walk_check.walk("spec", iid, repo)
                self.assertTrue(w["pass"], w["checks"])
                self.assertIn("ground_lint", [c["check"] for c in w["checks"]])  # ground-prd is on the path
                self.assertEqual(spec_gate.gate(iid, kind, repo, "spec"), [])
                # the sign names the triaged intake issue as the attestation's upstream
                flags = check._attest_flags("spec", iid, kind, repo, None)
                self.assertIn("--upstream drivestream-lab/fx-api#31", flags)

    def test_an_initiative_still_checks_its_prd_source(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        shutil.copytree(FX / "fx-api", tmp / "fx-api")  # no meta clone beside it
        self.assertIn("prd-source-unchecked", codes(spec_gate.gate("INIT-FX-030", "initiative", tmp / "fx-api", "spec")))

    def test_a_bug_needs_its_intake_snapshot(self) -> None:
        repo = self.make("BUG-FX-31", "bug")
        report = repo / "docs" / "grounding" / "BUG-FX-31" / "report.md"
        snap = report.parent / "intake.md"
        text = snap.read_text(encoding="utf-8")
        cases = {
            "unquoted-req": text.replace("a waiting state shows, and it turns into a failure after 10 s\"",
                                         "the page reloads itself\""),
            "unmarked-intake": text.replace("<!-- prayog-board: BUG-FX-31 -->", ""),
            "untriaged-intake": text.replace("| kind | bug |", "| kind | chore |"),
        }
        for code, body in cases.items():
            with self.subTest(code=code):
                snap.write_text(body, encoding="utf-8")
                self.assertIn(code, codes(ground_lint.lint(report)))
        snap.unlink()
        found = ground_lint.lint(report)
        self.assertIn("ungrounded-intake", codes(found))
        r = check.check("write-spec", "BUG-FX-31", repo)
        self.assertIn("ungrounded-prd", codes(f["message"] for f in r["findings"]))  # write-spec's grounding gate


# --- PK16: an open escalation in a task record stops build-task ---------------------------------------------

ESCALATION = """
## Q1 of 1 — The public read returns the note

- question: Spec behaviour BEH-01 (suggest by prefix) does not say whether GET /suggest hides archived names; change it?
- scenario: building task TSK-W1-01 (suggest endpoint), src/api/suggest.py returns archived names too.
- example: GET /suggest?q=sh returns ["shoes (archived)"].
- recommendation: A — reopen the spec lane, so the signed scope stays true.
- options:
  - A: Reopen the spec lane. Pros: the spec stays true. Cons: one more spec round.
  - B: Keep it as built. Pros: no change. Cons: archived names show.
- raiser: software-engineer
- blocks: true
- kind: spec-change
- answer: {answer}
- round: 1
- applies-to: 1
{by}"""


class OpenEscalationTest(unittest.TestCase):
    def test_build_task_refuses_an_open_escalation(self) -> None:
        import task_lint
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


# --- PK4 / PK4a: a chore's close-wave, and a grown shortcut resumed by following its stop -------------------

def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


CHR = "CHR-API-7"
STAMP = ("---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.8\nkind: chore\nrepo: acme/shop-api\n"
         "role: {role}\nlane: {lane}\nact: {act}\nactor: dev-c\nactor-type: human\nmodel: n/a\n---\n")


def chore_record(task: str, sha: str, files: list[str]) -> str:
    br = f"chore/{CHR}-{task}"
    m = {"task": task, "wave": 1, "flow": "shortcut", "branch": br, "base": "develop", "cases": [], "files": files,
         "commits": [sha], "deviations": [],
         "handoff": {"stage": "build-task", "outcome": "shortcut", "next": pm.outcome_target("build-task", "shortcut")}}
    return (STAMP.format(skill="build-task", role="software-engineer", lane="build", act="code")
            + f"\n# Task record — {CHR} {task}\n\n## built\nThe run section in the README.\n\n## cases\nNone "
              f"(a chore: the repo's own tests).\n\n## deviations\nNone.\n\n## manifest\n```json\n"
            + json.dumps(m, indent=2) + "\n```\n")


def chore_closeout() -> str:
    m = {"repo": "shop-api", "wave": 1, "reqs": [],
         "tasks": [{"task": "TSK-W1-01", "pull-request": None, "merged": False,
                    "coded": {"actor": "dev-c", "actor-type": "human"}}],
         "risks": ["none: documentation only"], "learnings": [],
         "handoff": {"stage": "close-wave", "outcome": "shortcut", "next": "task-pr-action",
                     "forge": {"title": f"chore: {CHR}", "body-from": f"docs/spec/{CHR}/closeout/W1.md",
                               "head_ref": f"chore/{CHR}-TSK-W1-01", "base_ref": "develop",
                               "includable": [f"docs/spec/{CHR}/closeout/W1.md"]}}}
    return (STAMP.format(skill="close-wave", role="tech-lead", lane="integrate", act="close")
            + f"\n# Closeout — {CHR} wave 1 (shortcut)\n\n## requirements-met\nNo requirement (a chore): TSK-W1-01."
              f"\n\n## leftover-risk\n- none: documentation only\n\n## manifest\n```json\n"
            + json.dumps(m, indent=2) + "\n```\n")


class ChoreTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        origin = self.tmp / "origin.git"
        subprocess.run(["git", "init", "-q", "--bare", "-b", "develop", str(origin)], check=True)
        self.repo = self.tmp / "shop-api"
        subprocess.run(["git", "clone", "-q", str(origin), str(self.repo)], check=True, capture_output=True)
        git(self.repo, "config", "remote.origin.pushurl", str(origin))  # papers name the GitHub repo they are in
        git(self.repo, "config", "remote.origin.url", "https://github.com/acme/shop-api.git")
        git(self.repo, "switch", "-q", "-c", "develop")
        (self.repo / "README.md").write_text("# shop-api\n", encoding="utf-8")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "base"); git(self.repo, "push", "-q", "-u", "origin", "develop")
        # TSK-W1-01 takes the single-task shortcut: code, record and the shortcut closeout on its branch
        self.t1 = f"chore/{CHR}-TSK-W1-01"
        git(self.repo, "switch", "-q", "-c", self.t1)
        (self.repo / "README.md").write_text("# shop-api\n\n## Run\n`make run`\n", encoding="utf-8")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "run section")
        sha = git(self.repo, "rev-parse", "HEAD")
        d = self.repo / "docs" / "spec" / CHR
        (d / "tasks").mkdir(parents=True); (d / "closeout").mkdir()
        (d / "tasks" / "TSK-W1-01.md").write_text(chore_record("TSK-W1-01", sha, ["README.md"]), encoding="utf-8")
        (d / "closeout" / "W1.md").write_text(chore_closeout(), encoding="utf-8")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "record and closeout")
        git(self.repo, "push", "-q", "-u", "origin", self.t1)

    def test_a_chore_passes_close_wave_without_a_manifest(self) -> None:
        self.assertFalse((self.repo / "docs" / "spec" / CHR / "manifest.yaml").exists())
        r = check.check("close-wave", CHR, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        b = check.check("build-task", CHR, self.repo)
        self.assertEqual(b["verdict"], "PASS", b["findings"])

    def test_a_grown_shortcut_resumes_by_following_its_stop(self) -> None:
        import task_lint
        _, refuse = task_lint.plan(self.repo, CHR, "TSK-W1-02", None)
        self.assertEqual(codes(refuse), {"grown-shortcut"}, refuse)
        stop = refuse[0]
        for cmd in (f"git switch -c feature/{CHR} origin/develop && git push -u origin feature/{CHR}",
                    f"task_lint.py to-feature . {CHR}", f"gh pr edit <TSK-W1-01 pull request> --base feature/{CHR}",
                    f"git switch -c chore/{CHR}-TSK-W1-02 origin/feature/{CHR}", f"/build-task {CHR} TSK-W1-02"):
            self.assertIn(cmd, stop)
        # follow it: (1) cut feature/{id}; (2) rewrite the first record on its branch, commit, push
        git(self.repo, "switch", "-q", "-c", f"feature/{CHR}", "origin/develop")
        git(self.repo, "push", "-q", "-u", "origin", f"feature/{CHR}")
        git(self.repo, "switch", "-q", self.t1)
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "task_lint.py"), "to-feature", ".", CHR],
                             cwd=self.repo, capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertFalse((self.repo / "docs" / "spec" / CHR / "closeout" / "W1.md").exists())
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "move to the feature flow"); git(self.repo, "push", "-q")
        # (3) the retarget is a forge act; the record now targets feature/{id}, and build-task passes on it
        r = check.check("build-task", CHR, self.repo)
        self.assertEqual(r["verdict"], "PASS", r["findings"])
        m = pm.manifest((self.repo / "docs" / "spec" / CHR / "tasks" / "TSK-W1-01.md").read_text(encoding="utf-8"))[0]
        self.assertEqual((m["flow"], m["base"], m["handoff"]["next"], m["handoff"]["forge"]["base_ref"]),
                         ("feature", f"feature/{CHR}", "task-pr-action", f"feature/{CHR}"))
        # (4) TSK-W1-02 from feature/{id}: the plan is the feature flow, no refusal
        git(self.repo, "switch", "-q", "-c", f"chore/{CHR}-TSK-W1-02", f"origin/feature/{CHR}")
        lines, refuse = task_lint.plan(self.repo, CHR, "TSK-W1-02", None)
        self.assertEqual(refuse, [])
        self.assertIn(f"base:    feature/{CHR}", lines)


# --- PK6 / PK6b: the task gate on the shortcut after the integrate drop; nobody left to verify ---------------

LANE = ROOT / "tests" / "fixtures" / "build-lane"
SHOP = "INIT-SHOP-012"
J = re.compile(r"```json\n(.*?)\n```", re.S)


class TaskGateTest(unittest.TestCase):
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
        m["handoff"] = {"stage": "build-task", "outcome": "shortcut", "next": "close-wave"}
        rec.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1), encoding="utf-8")

    def test_the_shortcut_task_gate_reads_the_record_at_the_facts_head(self) -> None:
        import task_gate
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
        # task_gate.py --ref <facts-head> --pr-json works too (the forge is read from the live clone)
        out = subprocess.run([sys.executable, str(ROOT / "scripts" / "task_gate.py"), str(self.repo), SHOP, "--kind",
                              "bug", "--ref", facts_head, "--pr-json", str(self.tmp / "pr.json")],
                             capture_output=True, text=True)
        self.assertIn("PASS  task gate", out.stdout, out.stdout)

    def test_a_stop_when_nobody_may_verify_or_review(self) -> None:
        import task_gate
        pol = self.repo / ".github" / "prayog" / "policy.json"
        doc = json.loads(pol.read_text(encoding="utf-8"))
        doc.update(owners=[], guarded_paths=[], agents=["build-bot"],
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


# --- PK3: an attestation field added later follows stamp.since ---------------------------------------------

class AttestationSinceTest(unittest.TestCase):
    def att(self, version: str, **extra) -> dict:
        return {"item": "INIT-SHOP-012", "kind": "initiative", "gate": "release", "repo": "acme/shop-api",
                "pull-request": "9", "head": "a" * 40, "facts-head": "a" * 40, "digests": {}, "artifact-paths": [],
                "upstream-heads": [], "stamp": {"skill": "sign-gate", "skill-version": version}, **extra}

    def test_a_merged_attestation_without_digest_algorithm_warns(self) -> None:
        import receipt
        self.assertIn("attestation.digest-algorithm", pm.contract()["stamp_since"])
        pm.warnings()
        self.assertEqual(receipt.digest_problem(self.att("3.0.0-rc.8"), "release", ROOT), "")
        self.assertTrue(any("digest-algorithm" in w for w in pm.warnings()))
        self.assertIn("lacks digest-algorithm", receipt.digest_problem(self.att("3.0.0-rc.9"), "release", ROOT))
        self.assertIn("is not sha256", receipt.digest_problem(self.att("3.0.0-rc.8", **{"digest-algorithm": "md5"}),
                                                              "release", ROOT))
        self.assertEqual(receipt.digest_problem(self.att("3.0.0-rc.9", **{"digest-algorithm": "sha256"}), "release",
                                                ROOT), "")


# --- PK5: the item ticket lives where the intake issue is; minors: code hints, programme-wide {nnn} ---------

class BoardAndIdsTest(unittest.TestCase):
    def test_a_bug_item_ticket_is_in_the_service_repo_that_holds_its_intake(self) -> None:
        import board_plan
        board = ROOT / "tests" / "fixtures" / "board"
        facts = json.loads((board / "BUG-API-31.facts.json").read_text(encoding="utf-8"))
        out, errs = board_plan.plan("BUG-API-31", "bug", "org/shop-api", facts, None,
                                    [(board / "shop-api" / "docs" / "spec" / "BUG-API-31" / "manifest.yaml", "org/shop-api")])
        self.assertEqual(errs, [])
        item = next(t for t in out["tickets"] if t["kind"] == "item")
        self.assertEqual((item["repo"], item["adopt"]), ("org/shop-api", "intake"))
        self.assertEqual(pm.contract()["board"]["tickets"]["item"]["repo_role"], "any")
        task = next(t for t in out["tickets"] if t["kind"] == "task")
        self.assertIn(pm.contract()["board"]["marker"].format(key=task["key"]), task["body"])

    def test_a_missing_code_is_recommended_from_the_programme_not_the_org(self) -> None:
        with self.assertRaises(pm.ItemIdError) as e:
            pm.render_item_id("initiative", {"repo_codes": {"order-desk-api": "API", "order-desk-web": "WEB"}})
        self.assertIn("programme_code (recommended: OD, from order-desk)", str(e.exception))
        with self.assertRaises(pm.ItemIdError) as e:
            pm.render_item_id("bug", {"repo_codes": {"order-desk-web": "WEB"}}, repo="order-desk-api", issue=3)
        self.assertIn("repos.order-desk-api.code (recommended: API", str(e.exception))

    def test_nnn_is_counted_programme_wide(self) -> None:
        import item_ids
        self.assertEqual((pm.contract()["item_id"]["nnn_scope"], pm.contract()["item_id"]["nnn_sources"]),
                         ("programme", ["intake-markers", "branches", "pr-heads", "merge-subjects"]))
        ids = {"programme_code": "OD", "repo_codes": {"order-desk-meta": "META", "order-desk-api": "API"}}
        # what every repo shows: meta's harness branch, api's merge subject of another harness change
        seen = ("refs/heads/harness/HARNESS-OD-001\n"
                "Merge pull request #31 from acme/harness/HARNESS-OD-002\n")
        self.assertEqual(pm.render_item_id("harness", ids, existing=item_ids.existing_ids("harness", ids, [], seen)),
                         "HARNESS-OD-003")


if __name__ == "__main__":
    unittest.main()
