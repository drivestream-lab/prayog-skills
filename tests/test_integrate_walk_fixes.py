"""Integrate-branch walk findings (#172): the receipt query, the kind after the drop, and the spec receipt
after the integrate drop. (PB-J1 is in test_close_side and test_contract_structure; PB-J5 in test_close_side.)
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import attest  # noqa: E402
import check  # noqa: E402
import prayog_manifest as pm  # noqa: E402
import receipt  # noqa: E402
from test_forge_gate_fixes import fake_gh_run  # noqa: E402
import test_receipts  # noqa: E402
from test_receipts import review  # noqa: E402

FX = ROOT / "tests" / "fixtures"
ID = "INIT-SHOP-012"


def selections(query: str) -> dict:
    """A GraphQL query's selection tree ({field: subtree}), arguments and variables skipped. Raises
    ValueError on unbalanced braces or parentheses, the way GitHub answers a parse error."""
    body = re.sub(r"\([^()]*(?:\{[^{}]*\}[^()]*)*\)", "", query)  # (args), including {field: …} objects
    if "(" in body or ")" in body:
        raise ValueError("unbalanced parentheses")
    root: dict = {}
    stack, last = [root], None
    for tok in re.findall(r"[{}]|[A-Za-z_][A-Za-z0-9_]*", body):
        if tok == "{":
            if last is None:
                raise ValueError("a selection set without a field")
            stack[-1][last] = stack[-1].get(last) or {}
            stack.append(stack[-1][last])
            last = None
        elif tok == "}":
            stack.pop()
            if not stack:
                raise ValueError("a closing brace with nothing open")
            last = None
        else:
            stack[-1].setdefault(tok, {})
            last = tok
    if len(stack) != 1:
        raise ValueError(f"{len(stack) - 1} brace(s) left open")
    return root


FAKE_GH = '''#!{python}
import json, re, sys
q = next(a[6:] for a in sys.argv if a.startswith("query="))
depth = 0
for ch in q:
    depth += {{"{{": 1, "}}": -1}}.get(ch, 0)
    if depth < 0:
        break
if depth != 0:
    print(json.dumps({{"errors": [{{"message": "Parse error on \\"}}\\" (RCURLY)"}}]}}))
    sys.exit(1)
print(open({answer!r}).read())
'''


class ReceiptQueryTest(unittest.TestCase):
    """PB-J2: an extra '}' in VIEW_Q made GitHub answer a parse error, so every receipt was missing-receipt."""

    def test_queries_parse_into_the_shape_view_reads(self) -> None:
        for q in (receipt.VIEW_Q, receipt.LIST_Q, attest.PR_Q):
            selections(q)
        pr = selections(receipt.VIEW_Q)["query"]["repository"]["pullRequest"]
        for field in ("number", "title", "state", "mergedAt", "headRefOid", "headRefName", "author", "commits",
                      "reviews", "comments"):
            self.assertIn(field, pr)
        commit = pr["commits"]["nodes"]["commit"]
        self.assertEqual(set(commit), {"oid", "parents", "authors", "committer", "signature"})
        self.assertIn("editor", pr["reviews"]["nodes"])
        self.assertEqual(set(selections(attest.PR_Q)["query"]["repository"]["pullRequest"]),
                         {"headRefOid", "isDraft", "author", "commits"})
        with self.assertRaises(ValueError):  # the shipped bug: one brace too many after committer{…}
            selections(receipt.VIEW_Q.replace("signature{isValid wasSignedByGitHub}}}}", "signature{isValid wasSignedByGitHub}}}}}"))

    def test_view_through_a_gh_that_parses_the_query(self) -> None:
        answer = {"data": {"repository": {"pullRequest": {
            "number": 28, "title": f"integrate: {ID}", "state": "MERGED", "mergedAt": "2026-12-08T10:00:00Z",
            "headRefOid": "a" * 40, "headRefName": f"initiative/{ID}-integrate", "author": {"login": "agent-bot"},
            "commits": {"nodes": []}, "reviews": {"nodes": []}, "comments": {"nodes": []}}}}}
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "answer.json").write_text(json.dumps(answer))
            gh = tmp / "bin" / "gh"
            gh.parent.mkdir()
            gh.write_text(FAKE_GH.format(python=sys.executable, answer=str(tmp / "answer.json")))
            gh.chmod(0o755)
            repo = tmp / "repo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                            "https://github.com/acme/shop-api.git"], check=True)
            env = {"PATH": f"{gh.parent}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0"}
            with mock.patch.dict(os.environ, env):
                pr = receipt.view(repo, 28)
                self.assertEqual((pr["number"], pr["headRefName"]), (28, f"initiative/{ID}-integrate"))
                # a parse error is loud, never "no pull request" (that read as missing-receipt everywhere)
                bad = receipt.VIEW_Q.replace("signature{isValid wasSignedByGitHub}}}}", "signature{isValid wasSignedByGitHub}}}}}")
                with mock.patch.object(receipt, "VIEW_Q", bad), self.assertRaises(receipt.GraphQLError):
                    receipt.view(repo, 28)
                out = subprocess.run([sys.executable, str(ROOT / "scripts" / "receipt.py"), "spec", ID,
                                      "--repo", str(repo), "--kind", "initiative", "--pr", "28"],
                                     capture_output=True, text=True, env=os.environ | env)
                self.assertNotIn("graphql-error", out.stdout)
                self.assertIn("missing-receipt", out.stdout)  # read fine; it just carries no spec attestation


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


class KindAfterTheDropTest(unittest.TestCase):
    """PB-J3: after the integrate drop the papers that carried `kind:` are gone; the branch and the drop
    still name it, so --kind is needed only when they disagree."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(FX / "close-side" / "feature", self.tmp / "feature")
        self.repo = self.tmp / "feature" / "shop-api"
        git(self.repo, "init", "-q", "-b", "develop")
        git(self.repo, "remote", "add", "origin", "https://github.com/acme/shop-api.git")
        git(self.repo, "add", "-A"); git(self.repo, "commit", "-qm", "papers")
        git(self.repo, "checkout", "-qb", f"initiative/{ID}-integrate")
        self.facts = git(self.repo, "rev-parse", "HEAD")
        git(self.repo, "rm", "-rq", f"docs/spec/{ID}", f"tests/acceptance/{ID}")
        git(self.repo, "commit", "-qm", "drop")
        self.head = git(self.repo, "rev-parse", "HEAD")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_kind_comes_from_the_branch_or_the_drop(self) -> None:
        self.assertEqual(pm.item_kind(self.repo, ID), (None, []))
        self.assertEqual(pm.resolve_kind(self.repo, ID), ("initiative", []))
        self.assertEqual(pm.kind_at(self.repo, self.facts, ID), "initiative")
        git(self.repo, "checkout", "-qb", "scratch")  # a branch that names no kind: the drop still does
        self.assertEqual(pm.resolve_kind(self.repo, ID), ("initiative", []))
        git(self.repo, "checkout", "-qb", f"bug/{ID}-integrate")
        kind, bad = pm.resolve_kind(self.repo, ID)
        self.assertIsNone(kind)
        self.assertIn("ambiguous-kind", bad[0])
        self.assertIn(f"branch bug/{ID}-integrate: bug", bad[0])
        self.assertEqual(pm.resolve_kind(self.repo, ID, "initiative"), ("initiative", []))

    def test_check_after_the_drop_names_the_flags_it_needs(self) -> None:
        run = lambda *a: subprocess.run([sys.executable, str(ROOT / "scripts" / "check.py"), "integrate", ID,  # noqa: E731
                                         "--repo", str(self.repo), *a], capture_output=True, text=True)
        out = run()
        self.assertNotIn("unknown-kind", out.stdout)
        self.assertIn(f"check.py integrate {ID} --ref {self.head[:12]}^", out.stdout)
        out = run("--ref", self.facts)
        self.assertEqual(out.returncode, 0, out.stdout)
        sign = next(ln for ln in out.stdout.splitlines() if ln.startswith("Next: sign on HEAD"))
        self.assertIn(f"--facts-ref {self.facts}", sign)
        self.assertNotIn("--kind", sign)  # attest.py finds it on its own
        self.assertIn("--upstream <owner/name>#<PR>@<head> (the merged spec pull request", sign)
        self.assertIn(f"receipt.py spec {ID}", sign)
        self.assertEqual(check._attest_flags("integrate", ID, "bug", self.repo, self.facts).split()[:2],
                         ["--kind", "bug"])  # a kind attest.py would not find names --kind

    def test_attest_after_the_drop_needs_no_kind(self) -> None:
        pr = {"headRefOid": self.head, "isDraft": False, "author": {"login": "agent-bot"}, "commits": []}
        out = fake_gh_run(self.tmp, pr, 0, "integrate", ID, "--pr", "28", "--facts-ref", self.facts,
                          "--signer", "release-lead", "--actor-type", "human", "--repo", str(self.repo))
        self.assertNotIn("unknown-kind", out.stdout)
        self.assertIn("add --upstream", out.stdout)  # the one flag it still needs, named
        out = fake_gh_run(self.tmp, pr, 0, "integrate", ID, "--pr", "28", "--facts-ref", self.facts,
                          "--signer", "release-lead", "--actor-type", "human", "--repo", str(self.repo),
                          "--upstream", f"acme/shop-api#7@{self.facts}")
        self.assertEqual(out.returncode, 0, out.stdout)
        self.assertIn("  kind: initiative", out.stdout)

    def test_receipt_reads_the_kind_from_the_merged_pull_request(self) -> None:
        pr = {"number": 28, "headRefName": f"initiative/{ID}-integrate", "reviews": [], "comments": []}
        self.assertEqual(set(receipt.pr_kinds("integrate", ID, pr).values()), {"initiative"})
        att = "attestation:\n  item: " + ID + "\n  kind: bug\n  gate: integrate\n"
        pr["reviews"] = [review("decider", att, "2026-12-08T10:00:00Z", "a" * 40)]
        empty = self.tmp / "empty"
        empty.mkdir()
        kind, bad = pm.resolve_kind(empty, ID, None, receipt.pr_kinds("integrate", ID, pr))
        self.assertIsNone(kind)
        self.assertIn("ambiguous-kind", bad[0])


class SpecReceiptAfterIntegrateTest(unittest.TestCase):
    """PB-J4: the integrate gate drops the spec package by design (drop-at integrate); the spec receipt
    does not call that stale while the integrate receipt holds."""

    def test_dropped_by_the_integrate_gate_is_not_stale(self) -> None:
        helper = test_receipts.ReceiptTest()
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = helper.signed_package(Path(d), True)
            iid = "INIT-FX-030"
            git(repo, "rm", "-rq", f"docs/spec/{iid}")  # the integrate drop, later on develop
            git(repo, "commit", "-qm", "integrate drop")
            pr = {"number": 9, "headRefOid": head, "state": "MERGED", "author": {"login": "builder"},
                  "commits": [{"authors": [{"login": "builder"}]}],
                  "reviews": [review("decider", "```yaml\n" + text + "```\n", "2026-12-01T10:00:00Z", head)],
                  "comments": []}
            att, ignored = receipt.choose("spec", iid, "initiative", repo, pr)
            self.assertIsNotNone(att, ignored)
            with mock.patch.object(receipt, "later_receipt_holds", return_value=True) as later:
                self.assertEqual(receipt.check("spec", iid, "initiative", repo, att, pr, ignored), [])
                later.assert_called_once_with("integrate", iid, "initiative", repo)
            with mock.patch.object(receipt, "later_receipt_holds", return_value=False):
                refuse = receipt.check("spec", iid, "initiative", repo, att, pr, ignored)
            self.assertTrue(refuse)
            self.assertTrue(all(r.startswith("stale-receipt:") and "the integrate gate drops it by design, but no "
                                "integrate receipt holds" in r for r in refuse), refuse)


if __name__ == "__main__":
    unittest.main()
