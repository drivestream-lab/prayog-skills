"""prayog board-links: the item's non-task pull requests as Project items (found by their non-closing `item:`
line), and the signed plan's order as native blocked-by dependencies, with the Order field as the fallback when
the forge refuses one. gh is a fake."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))
from support import fake_gh  # noqa: E402

ID, ITEM = "INIT-SHOP-012", "org/shop-meta#5"
PROGRAMME = ROOT / "tests" / "fixtures" / "board" / "shop-meta" / ".prayog" / "programme.json"


def pr(n: int, head: str, state: str, body: str = f"item: {ITEM}\nrepo: #9", base: str = "develop") -> dict:
    return {"number": n, "url": f"https://github.com/org/x/pull/{n}", "headRefName": head, "baseRefName": base,
            "state": state, "body": body}


PRS = {
    "org/shop-meta": [pr(1, f"initiative/{ID}", "MERGED"), pr(2, f"initiative/{ID}-closure", "OPEN"),
                      pr(3, "develop", "OPEN", base="main"), pr(4, "initiative/INIT-SHOP-099", "MERGED", "item: org/x#1")],
    "org/shop-api": [pr(11, f"initiative/{ID}", "MERGED"), pr(12, f"initiative/{ID}-TSK-W1-01", "MERGED",
                                                                  f"item: {ITEM}\ntask: org/shop-api#30"),
                     pr(13, f"initiative/{ID}-W1", "CLOSED"), pr(14, f"initiative/{ID}-contract-CTR-01", "MERGED"),
                     pr(15, f"initiative/{ID}-integrate", "OPEN", f"Closes {ITEM}")],
    "org/shop-design": [pr(21, f"initiative/{ID}-solution", "MERGED")],
}


class Fixture(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.log = self.tmp / "calls.jsonl"

    def run_links(self, script: str, *args: str) -> subprocess.CompletedProcess:
        env = os.environ | fake_gh(self.tmp, f"open({str(self.log)!r}, 'a').write(json.dumps(args) + '\\n')\n"
                                             + script) | {"PRAYOG_FORGE": "gh"}
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "board-links", *args],
                              capture_output=True, text=True, env=env, cwd=self.tmp)

    def calls(self) -> list[list[str]]:
        return [json.loads(x) for x in self.log.read_text().splitlines()] if self.log.is_file() else []


class PullRequestItemsTest(Fixture):
    def test_every_non_task_pull_request_of_the_item_with_its_lane_and_status(self) -> None:
        script = f"prs = {json.dumps(PRS)!r}\nprint(json.dumps(json.loads(prs)[args[args.index('-R') + 1]]))"
        r = self.run_links(script, "prs", "--id", ID, "--kind", "initiative", "--item", ITEM,
                           "--programme", str(PROGRAMME), "--repo", "org/shop-meta", "--repo", "org/shop-api",
                           "--repo", "org/shop-design")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        got = [(p["repo"], p["number"], p["gate"], p["Lane"], p["Status"]) for p in json.loads(r.stdout)]
        self.assertEqual(got, [
            ("org/shop-meta", 1, "prd", "pm", "done"), ("org/shop-meta", 2, "closure", None, "in-progress"),
            ("org/shop-meta", 3, "release", None, "in-progress"),
            ("org/shop-api", 11, "spec", "spec", "done"), ("org/shop-api", 13, "wave", "integrate", "stopped"),
            ("org/shop-api", 14, "contract", "contract", "done"),
            ("org/shop-design", 21, "solution", "solution", "done")])
        # a task's pull request (its ticket links it), another item's, and one with no `item:` line are not items

    def test_a_session_that_reads_no_forge_says_not_checked(self) -> None:
        env = os.environ | {"PRAYOG_GOVERNOR": "test", "PRAYOG_FORGE": ""}
        r = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "board-links", "prs", "--id", ID,
                            "--kind", "initiative", "--item", ITEM, "--programme", str(PROGRAMME),
                            "--repo", "org/shop-api"], capture_output=True, text=True, env=env)
        self.assertEqual(r.returncode, 4, r.stdout + r.stderr)


class DependenciesTest(Fixture):
    PLAN = {"schema_version": 3, "tickets": [
        {"key": f"{ID}/shop-api/W1", "blocked_by": [], "fields": {"Order": 1}},
        {"key": f"{ID}/shop-web/W1", "blocked_by": [f"{ID}/shop-api/W1"], "fields": {"Order": 2}},
        {"key": f"{ID}/shop-api/W2", "blocked_by": [f"{ID}/shop-api/W1"], "fields": {"Order": 3}}]}
    ISSUES = {f"{ID}/shop-api/W1": "org/shop-api#40", f"{ID}/shop-web/W1": "org/shop-web#7",
              f"{ID}/shop-api/W2": "org/shop-api#41"}
    # issue 40's REST id is 9040; shop-api#41 already has it; a cross-repo POST is refused
    GH = ("path = args[1] if args[0] == 'api' else ''\n"
          "if path.endswith('/issues/40'): print(9040)\n"
          "elif path.endswith('/dependencies/blocked_by') and '-X' not in args:\n"
          "    print(json.dumps([9040] if '/41/' in path else []))\n"
          "elif '-X' in args and 'shop-web' in path:\n"
          "    sys.stderr.write('HTTP 422: cross-repository dependencies are not allowed'); sys.exit(1)\n")

    def files(self, plan: dict | None = None) -> tuple[str, str]:
        (self.tmp / "plan.json").write_text(json.dumps(plan or self.PLAN))
        (self.tmp / "issues.json").write_text(json.dumps(self.ISSUES))
        return str(self.tmp / "plan.json"), str(self.tmp / "issues.json")

    def test_a_dry_run_names_what_it_would_add_and_writes_nothing(self) -> None:
        plan, issues = self.files()
        r = self.run_links(self.GH, "deps", "--plan", plan, "--issues", issues)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(r.stdout.splitlines(), [f"ADD  {ID}/shop-web/W1 blocked by {ID}/shop-api/W1",
                                                 f"HAVE  {ID}/shop-api/W2 blocked by {ID}/shop-api/W1"])
        self.assertFalse([c for c in self.calls() if "-X" in c])

    def test_a_refused_cross_repo_dependency_falls_back_to_order_and_never_fails(self) -> None:
        plan, issues = self.files()
        r = self.run_links(self.GH, "deps", "--plan", plan, "--issues", issues, "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith(f"ORDER-ONLY  {ID}/shop-web/W1 blocked by {ID}/shop-api/W1: the forge "
                                            f"refused the dependency (HTTP 422"), r.stdout)
        self.assertIn("the Order field carries the order", r.stdout)
        self.assertIn(["api", "repos/org/shop-web/issues/7/dependencies/blocked_by", "-X", "POST",
                       "-F", "issue_id=9040"], self.calls())

    def test_a_refused_contract_dependency_falls_back_to_the_ticket_body(self) -> None:
        plan, issues = self.files({"tickets": [
            {"key": f"{ID}/contract/CTR-01", "blocked_by": [], "fields": {"Order": None}},
            {"key": f"{ID}/shop-web/W1", "blocked_by": [f"{ID}/contract/CTR-01"], "fields": {"Order": 2}}]})
        Path(issues).write_text(json.dumps(self.ISSUES | {f"{ID}/contract/CTR-01": "org/shop-api#40"}))
        r = self.run_links(self.GH, "deps", "--plan", plan, "--issues", issues, "--apply")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith(f"BODY-ONLY  {ID}/shop-web/W1 blocked by {ID}/contract/CTR-01"), r.stdout)
        self.assertIn("the ticket's body carries it", r.stdout)

    def test_an_accepted_dependency_is_added(self) -> None:
        plan, issues = self.files()
        r = self.run_links(self.GH.replace("'shop-web' in path", "False"), "deps", "--plan", plan, "--issues",
                           issues, "--apply")
        self.assertIn(f"ADDED  {ID}/shop-web/W1 blocked by {ID}/shop-api/W1", r.stdout)

    def test_a_ticket_with_no_issue_is_refused(self) -> None:
        plan, issues = self.files({"tickets": [{"key": f"{ID}/shop-web/W2", "blocked_by": [f"{ID}/shop-api/W1"]}]})
        r = self.run_links(self.GH, "deps", "--plan", plan, "--issues", issues)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(f"no-issue: {ID}/shop-web/W2 has no issue in the issues file", r.stdout)


if __name__ == "__main__":
    unittest.main()
