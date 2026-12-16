"""Gate receipts: every step checks its upstream gate's receipt; a broken one names the repair.

Corner cases (tests/fixtures/receipts/cases.json): merged without a gate, edited after a gate, an admin
bypass (merged at a head the attestation does not sign), and papers left on the tree. The attestation is
the one prayog attest prints for the spec package; prayog receipt reads it and the merged pull request offline.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog.commands import check
from prayog.commands import receipt
from support import GH_TEAMS_PY, fake_gh_run  # noqa: E402

FX = ROOT / "tests" / "fixtures"
ID = "INIT-FX-030"
# the policy.json the setup renders (the parts the accept rules read), with the fx-design team's people beside it
# (the fake gh serves them): a human and an agent decider
from support import independence  # noqa: E402
SPEC_SIGNS = ["docs/spec/{id}/spec.md", "docs/spec/{id}/manifest.yaml", "docs/spec/{id}/test-cases.md",
              "{adr_dir}/adr-{nnnn}-{slug}.md"]  # the lock's spec signs, as the setup renders them
POLICY = {**independence(), "org": "fx-org", "independent": True, "agents": ["agent-bot"],
          "autonomy": {"sign": {"*": {"*": "human"}, "spec": {"*": "agent"}}},
          "gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider", "agent-bot", "builder"],
                             "attesters": ["agent-bot"], "signs": SPEC_SIGNS},
                    "harness": {"deciders": ["keeper"]}}}
from prayog import manifest as pm
from test_integrate_lane import Fixture  # noqa: E402
def run(command: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), command, *args], capture_output=True, text=True)
import os  # noqa: E402
import re  # noqa: E402
import re  # noqa: E402
from prayog.facts import pr as pr_facts
from prayog.rules import policy
import test_receipts  # noqa: E402
SHOP_ITEM = "INIT-SHOP-012"


def choose(gate: str, iid: str, kind: str, repo: Path, pr: dict | None) -> tuple[dict | None, list[str]]:
    """The receipt's attestation and why each other one was ignored (receipt.judged)."""
    j = receipt.judged(gate, iid, kind, repo, pr)
    return j["att"], j["ignored"]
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
{teams}import json, re, sys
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


def review(who: str, body: str, at: str, oid: str, editor: str = "") -> dict:
    return {"author": {"login": who}, "body": body, "state": "APPROVED", "submittedAt": at,
            "commit": {"oid": oid}, "editor": {"login": editor}}


def comment(who: str, body: str, at: str, editor: str = "") -> dict:
    return {"author": {"login": who}, "body": body, "createdAt": at, "editor": {"login": editor}}


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.email=t@t", "-c", "user.name=t", *a],
                          check=True, capture_output=True, text=True).stdout.strip()


class ReceiptTest(unittest.TestCase):
    def signed_package(self, tmp: Path, dropped: bool) -> tuple[Path, str, str]:
        """The spec package, signed: (repo, attestation text, attested head)."""
        for d in ("fx-api", "fx-meta"):
            shutil.copytree(FX / "spec-lane" / "base" / d, tmp / d)
        repo = tmp / "fx-api"
        git(repo, "init", "-q"); git(repo, "config", "user.email", "t@t"); git(repo, "config", "user.name", "t")
        git(repo, "remote", "add", "origin", "https://github.com/drivestream-lab/fx-api.git")
        pol = repo / ".github" / "prayog" / "policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps(POLICY))
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "papers")
        facts = git(repo, "rev-parse", "HEAD")
        drops = check.check("spec", ID, repo)["drop"]
        for d in drops:
            git(repo, "rm", "-rq", d)
        git(repo, "commit", "-qm", "drop")  # prayog attest signs only once the drop is committed
        head = git(repo, "rev-parse", "HEAD")
        pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"}, "commits": []}
        out = fake_gh_run(tmp, pr, 0, "spec", ID, "--pr", "9", "--facts-ref", facts, "--signer", "decider",
                          "--actor-type", "human", "--repo", str(repo), "--upstream", f"acme/fx-meta#3@{facts}")
        self.assertEqual(out.returncode, 0, out.stdout)
        if not dropped:  # the papers came back on the merged tree (e.g. a later merge restored them)
            git(repo, "checkout", facts, "--", *[d.rstrip("/") for d in drops])
        return repo, out.stdout, head

    def test_corner_cases(self) -> None:
        for case in json.loads((FX / "receipts" / "cases.json").read_text(encoding="utf-8")):
            with self.subTest(case=case["name"]), tempfile.TemporaryDirectory() as d:
                repo, text, head = self.signed_package(Path(d), case["dropped"])
                for e in case["edits"]:
                    with (repo / e["file"]).open("a", encoding="utf-8") as f:
                        f.write(e["append"])
                merged = head if case["merged_head"] == "attested" else "f" * 40
                posts = [review("decider", text, "2026-12-01T10:00:00Z", merged)] \
                    if case["attested"] else [review("decider", "LGTM", "2026-12-01T10:00:00Z", merged)]
                (Path(d) / "pr.json").write_text(json.dumps({
                    "number": 9, "headRefOid": merged, "state": "MERGED", "author": {"login": "builder"},
                    "commits": [{"authors": [{"login": "builder"}]}], "reviews": posts, "comments": []}))
                r = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "receipt", "spec", ID, "--repo", str(repo),
                                    "--pr-json", str(Path(d) / "pr.json")], capture_output=True, text=True)
                if case["expect"] is None:
                    self.assertEqual(r.returncode, 0, r.stdout)
                else:
                    self.assertEqual(r.returncode, 1, r.stdout)
                    self.assertIn(f"REFUSE  {case['expect']}:", r.stdout)
                    self.assertIn(f"/sign-gate spec {ID} --repair", r.stdout)

    def test_parses_what_attest_prints(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            _, text, head = self.signed_package(Path(d), True)
            att = policy.parse_attestation("Approved.\n\n" + text)
            self.assertEqual((att["gate"], att["item"], att["kind"], att["head"]), ("spec", ID, "initiative", head))
            self.assertIn(f"docs/spec/{ID}/spec.md", att["digests"])
            self.assertEqual(att["upstream-heads"][0]["pull-request"], "3")
            self.assertEqual(att["stamp"]["actor-type"], "human")

            self.assertEqual(att["digest-algorithm"], "sha256")


class AcceptRulesTest(unittest.TestCase):
    """the receipt applies policy-gate's accept rules to reviews and comments read together in time
    order, and takes the latest accepted attestation on the merged head; a repair supersedes the original."""
    signed_package = ReceiptTest.signed_package

    def pr(self, head: str, *posts: dict) -> dict:
        return {"number": 6, "title": f"spec: {ID}", "headRefOid": head, "state": "MERGED",
                "author": {"login": "builder"}, "commits": [{"authors": [{"login": "builder"}], "parents": 1}],
                "reviews": [p for p in posts if "state" in p], "comments": [p for p in posts if "state" not in p]}

    def test_a_probe_attestation_by_an_author_is_ignored(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            probe = text.replace(head, "e" * 40)  # the author's probe on the pre-drop head, posted as a comment
            pr = self.pr(head, comment("builder", probe, "2026-12-01T11:00:00Z"),
                         review("decider", text, "2026-12-01T10:00:00Z", head))
            att, ignored = choose("spec", ID, "initiative", repo, pr)
            self.assertEqual(att and att["head"], head)
            self.assertTrue(any(i.startswith("builder: builder is an author") for i in ignored), ignored)
            self.assertEqual(receipt.check("spec", ID, "initiative", repo, att, pr, ignored), [])
            # alone, the probe is no receipt, and the refusal says why it was ignored
            alone = self.pr(head, comment("builder", text, "2026-12-01T11:00:00Z"))
            att, ignored = choose("spec", ID, "initiative", repo, alone)
            out = receipt.check("spec", ID, "initiative", repo, att, alone, ignored)
            self.assertTrue(out[0].startswith("missing-receipt:") and "builder is an author" in out[0], out)

    def test_an_author_signs_only_where_the_programme_allows_self_sign(self) -> None:
        """governance gate_self_sign (off by default): a one-person team's owner signs the paper they edited."""
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            alone = self.pr(head, comment("builder", text, "2026-12-01T11:00:00Z"))
            pol = repo / pm.contract()["policy_json"]["path"]
            data = json.loads(pol.read_text())
            att, ignored = choose("spec", ID, "initiative", repo, alone)
            self.assertIsNone(att)                       # off: the author's attestation is ignored
            pol.write_text(json.dumps(dict(data, gate_self_sign=True)))
            att, ignored = choose("spec", ID, "initiative", repo, alone)
            self.assertIsNone(att)                       # on, but the attestation does not say it: ignored
            self.assertTrue(any("builder is an author" in i for i in ignored), ignored)
            said = re.sub(r"(  facts-head: \w+\n)", r"\1  self-signed: true\n", text, count=1)
            alone = self.pr(head, comment("builder", said, "2026-12-01T11:00:00Z"))
            att, ignored = choose("spec", ID, "initiative", repo, alone)
            self.assertEqual(att and att["head"], head)  # on and said (self-signed: true): accepted
            self.assertEqual(receipt.check("spec", ID, "initiative", repo, att, alone, ignored), [])

    def test_the_other_accept_rules(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            cases = {"stranger": ("stranger", "", "is not a fx-design decider"),
                     "edited": ("decider", "builder", "edited by builder"),
                     "agent where autonomy lets it sign": ("agent-bot", "", "")}
            for name, (who, editor, why) in cases.items():
                with self.subTest(name):
                    pr = self.pr(head, comment(who, text, "2026-12-01T10:00:00Z", editor))
                    att, ignored = choose("spec", ID, "initiative", repo, pr)
                    if why:
                        self.assertIsNone(att)
                        self.assertIn(why, ignored[0])
                    else:  # autonomy.sign.spec lets an agent sign
                        self.assertIsNotNone(att, ignored)
            bad = text.replace(next(iter(policy.parse_attestation(text)["digests"].values())), "0" * 64)
            att, ignored = choose("spec", ID, "initiative", repo,
                                          self.pr(head, comment("decider", bad, "2026-12-01T10:00:00Z")))
            self.assertIsNone(att)
            self.assertIn("digest mismatch", ignored[0])

    def test_reviews_and_comments_are_read_in_time_order(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            early = text.replace("actor: decider", "actor: agent-bot")
            pr = self.pr(head, review("decider", text, "2026-12-01T12:00:00Z", head),
                         comment("agent-bot", early, "2026-12-01T09:00:00Z"))
            att, _ = choose("spec", ID, "initiative", repo, pr)
            self.assertEqual(att["stamp"]["actor"], "decider")  # the review is later, though comments come second
            pr = self.pr(head, review("decider", text, "2026-12-01T08:00:00Z", head),
                         comment("agent-bot", early, "2026-12-01T09:00:00Z"))
            att, _ = choose("spec", ID, "initiative", repo, pr)
            self.assertEqual(att["stamp"]["actor"], "agent-bot")

    def test_a_repair_wins_over_the_original(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            original = dict(self.pr("f" * 40, review("decider", text, "2026-12-01T10:00:00Z", head)), number=6)
            repair = dict(self.pr(head, review("decider", text, "2026-12-02T10:00:00Z", head)), number=7,
                          title=f"repair: spec {ID}")
            listing = [{"number": 6, "title": f"spec: {ID}", "headRefName": f"initiative/{ID}",
                        "mergedAt": "2026-12-01T10:05:00Z"},
                       {"number": 7, "title": f"repair: spec {ID}", "headRefName": f"initiative/{ID}",
                        "mergedAt": "2026-12-02T10:05:00Z"},
                       {"number": 8, "title": f"build: {ID} TSK-W1-01", "headRefName": f"task/{ID}-TSK-W1-01",
                        "mergedAt": "2026-12-03T10:05:00Z"}]
            views = {6: original, 7: repair, 8: self.pr(head)}
            with mock.patch.object(pr_facts, "merged", lambda r, i: sorted(
                    listing, key=lambda p: p["mergedAt"], reverse=True)), \
                    mock.patch.object(pr_facts, "view", lambda r, n: views[int(n)]):
                pr = receipt.fetch("spec", ID, "initiative", repo, None)
                self.assertEqual(pr["number"], 7)
                att, ignored = choose("spec", ID, "initiative", repo, pr)
                self.assertEqual(receipt.check("spec", ID, "initiative", repo, att, pr, ignored), [])
                # without the repair, the original's bypass is what the receipt finds
                listing.pop(1)
                pr = receipt.fetch("spec", ID, "initiative", repo, None)
                self.assertEqual(pr["number"], 6)
                att, ignored = choose("spec", ID, "initiative", repo, pr)
                self.assertEqual(receipt.check("spec", ID, "initiative", repo, att, pr, ignored)[0].split(":")[0],
                                 "bypassed-receipt")

    def test_forge_reads_are_retried(self) -> None:
        calls = []
        with mock.patch.dict("os.environ", {"PRAYOG_GH_RETRY_DELAYS": "0,0"}):
            out = receipt.pm.retry(lambda: calls.append(1) or (None if len(calls) < 3 else {"n": 1}))
        self.assertEqual((out, len(calls)), ({"n": 1}, 3))


class PlainApprovalReceiptTest(unittest.TestCase):
    """L4: a gate that signs nothing (harness) takes a decider's plain approval as its receipt; a gate
    that signs artifacts still needs the attestation."""
    HEAD = "a" * 40

    def pr(self, approver: str, oid: str | None = None, opener: str = "agent-bot") -> dict:
        return {"number": 1, "headRefOid": self.HEAD, "state": "MERGED", "author": {"login": opener},
                "commits": [{"authors": [{"login": opener}]}],
                "reviews": [{"author": {"login": approver}, "state": "APPROVED", "commit": {"oid": oid or self.HEAD}}]}

    def repo(self, d: str) -> Path:
        pol = Path(d) / ".github" / "prayog" / "policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps({"gates": {"harness": {"deciders": ["keeper"]}, "spec": {"deciders": ["keeper"]}}}))
        return Path(d)

    def test_harness_decider_approval_is_the_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(receipt.check("harness", "PIN-89716fd", "harness", self.repo(d), None, self.pr("keeper")), [])

    def test_harness_without_a_valid_approval_is_missing(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = self.repo(d)
            for pr in (self.pr("someone"), self.pr("keeper", oid="b" * 40), self.pr("keeper", opener="keeper")):
                out = receipt.check("harness", "PIN-89716fd", "harness", repo, None, pr)
                self.assertTrue(out and out[0].startswith("missing-receipt:"), out)

    def test_signing_gate_needs_the_attestation(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            out = receipt.check("spec", ID, "initiative", self.repo(d), None, self.pr("keeper"))
            self.assertTrue(out and out[0].startswith("missing-receipt:"), out)


class WaveReceiptNaTest(unittest.TestCase):
    """"""

    def setUp(self) -> None:
        self.fx = Fixture("feature")
        self.addCleanup(self.fx.close)

    def test_no_wave_gate_is_na_not_a_missing_receipt(self) -> None:
        for setting in ("none", "label"):
            with self.subTest(wave_signoff=setting):
                self.fx.policy(wave_signoff=setting)
                out = run("receipt", "wave", SHOP_ITEM, "--repo", str(self.fx.repo))
                self.assertEqual(out.returncode, 0, out.stdout)
                self.assertIn(f"N/A   wave receipt for {SHOP_ITEM}: no wave gate (wave_signoff {setting})", out.stdout)
                self.assertNotIn("missing-receipt", out.stdout)
                self.assertNotIn("--repair", out.stdout)

    def test_a_wave_gate_still_needs_its_receipt(self) -> None:
        self.fx.policy(wave_signoff="gate")
        pr = self.fx.tmp / "pr.json"
        pr.write_text(json.dumps({"number": 4, "headRefOid": "a" * 40, "headRefName": f"initiative/{SHOP_ITEM}-W1",
                                  "author": {"login": "builder"}, "commits": [], "reviews": [], "comments": []}))
        out = run("receipt", "wave", SHOP_ITEM, "--repo", str(self.fx.repo), "--pr-json", str(pr))
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("REFUSE  missing-receipt:", out.stdout)

    def test_a_gate_that_is_not_optional_is_never_na(self) -> None:
        self.assertIsNone(pm.optional_gate_off("integrate", self.fx.repo))


class ReceiptQueryTest(unittest.TestCase):
    """an extra '}' in VIEW_Q made GitHub answer a parse error, so every receipt was missing-receipt."""

    def test_queries_parse_into_the_shape_view_reads(self) -> None:
        for q in (pr_facts.VIEW_Q, pr_facts.LIST_Q):
            selections(q)
        pr = selections(pr_facts.VIEW_Q)["query"]["repository"]["pullRequest"]
        for field in ("number", "title", "state", "mergedAt", "isDraft", "headRefOid", "headRefName", "baseRefName",
                      "author", "commits", "reviews", "comments"):
            self.assertIn(field, pr)
        commit = pr["commits"]["nodes"]["commit"]
        self.assertEqual(set(commit), {"oid", "parents", "authors", "committer", "signature"})
        self.assertIn("editor", pr["reviews"]["nodes"])
        with self.assertRaises(ValueError):  # the shipped bug: one brace too many after committer{…}
            selections(pr_facts.VIEW_Q.replace("signature{isValid wasSignedByGitHub}}}}", "signature{isValid wasSignedByGitHub}}}}}"))

    def test_view_through_a_gh_that_parses_the_query(self) -> None:
        answer = {"data": {"repository": {"pullRequest": {
            "number": 28, "title": f"integrate: {SHOP_ITEM}", "state": "MERGED", "mergedAt": "2026-12-08T10:00:00Z",
            "headRefOid": "a" * 40, "headRefName": f"initiative/{SHOP_ITEM}-integrate", "author": {"login": "agent-bot"},
            "commits": {"nodes": []}, "reviews": {"nodes": []}, "comments": {"nodes": []}}}}}
        with tempfile.TemporaryDirectory() as d:
            tmp = Path(d)
            (tmp / "answer.json").write_text(json.dumps(answer))
            gh = tmp / "bin" / "gh"
            gh.parent.mkdir()
            gh.write_text(FAKE_GH.format(python=sys.executable, teams=GH_TEAMS_PY, answer=str(tmp / "answer.json")))
            gh.chmod(0o755)
            repo = tmp / "repo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
            subprocess.run(["git", "-C", str(repo), "remote", "add", "origin",
                            "https://github.com/acme/shop-api.git"], check=True)
            env = {"PATH": f"{gh.parent}{os.pathsep}{os.environ['PATH']}", "PRAYOG_GH_RETRY_DELAYS": "0"}
            with mock.patch.dict(os.environ, env):
                pr = pr_facts.view(repo, 28)
                self.assertEqual((pr["number"], pr["headRefName"]), (28, f"initiative/{SHOP_ITEM}-integrate"))
                # a parse error is loud, never "no pull request" (that read as missing-receipt everywhere)
                bad = pr_facts.VIEW_Q.replace("signature{isValid wasSignedByGitHub}}}}", "signature{isValid wasSignedByGitHub}}}}}")
                with mock.patch.object(pr_facts, "VIEW_Q", bad), self.assertRaises(pr_facts.GraphQLError):
                    pr_facts.view(repo, 28)
                out = subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "receipt", "spec", SHOP_ITEM,
                                      "--repo", str(repo), "--kind", "initiative", "--pr", "28"],
                                     capture_output=True, text=True, env=os.environ | env)
                self.assertNotIn("graphql-error", out.stdout)
                self.assertIn("missing-receipt", out.stdout)  # read fine; it just carries no spec attestation


class SpecReceiptAfterIntegrateTest(unittest.TestCase):
    """the integrate gate drops the spec package by design (drop-at integrate); the spec receipt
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
                  "reviews": [review("decider", text, "2026-12-01T10:00:00Z", head)],
                  "comments": []}
            att, ignored = choose("spec", iid, "initiative", repo, pr)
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
