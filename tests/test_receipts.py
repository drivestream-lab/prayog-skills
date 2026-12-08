"""Gate receipts (#104): every step checks its upstream gate's receipt; a broken one names the repair.

Corner cases (tests/fixtures/receipts/cases.json): merged without a gate, edited after a gate, an admin
bypass (merged at a head the attestation does not sign), and papers left on the tree. The attestation is
the one attest.py prints for the spec package; receipt.py reads it and the merged pull request offline.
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
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import check  # noqa: E402
import receipt  # noqa: E402
from test_forge_gate_fixes import fake_gh_run  # noqa: E402

FX = ROOT / "tests" / "fixtures"
ID = "INIT-FX-030"
# the policy.json launchpad generates (the parts the accept rules read): a human and an agent decider
POLICY = {"independent": True, "agents": ["agent-bot"],
          "autonomy": {"sign": {"*": {"*": "human"}, "spec": {"*": "agent"}}},
          "gates": {"spec": {"decider_team": "fx-design", "deciders": ["decider", "agent-bot", "builder"],
                             "attesters": ["agent-bot"]},
                    "harness": {"deciders": ["keeper"]}}}


def review(who: str, body: str, at: str, oid: str, editor: str = "") -> dict:
    return {"author": {"login": who}, "body": body, "state": "APPROVED", "submittedAt": at,
            "commit": {"oid": oid}, "editor": {"login": editor}}


def comment(who: str, body: str, at: str, editor: str = "") -> dict:
    return {"author": {"login": who}, "body": body, "createdAt": at, "editor": {"login": editor}}


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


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
        git(repo, "commit", "-qm", "drop")  # attest.py signs only once the drop is committed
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
                posts = [review("decider", "```yaml\n" + text + "```\n", "2026-12-01T10:00:00Z", merged)] \
                    if case["attested"] else [review("decider", "LGTM", "2026-12-01T10:00:00Z", merged)]
                (Path(d) / "pr.json").write_text(json.dumps({
                    "number": 9, "headRefOid": merged, "state": "MERGED", "author": {"login": "builder"},
                    "commits": [{"authors": [{"login": "builder"}]}], "reviews": posts, "comments": []}))
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "receipt.py"), "spec", ID, "--repo", str(repo),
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
            att = receipt.parse_attestation("Approved.\n\n" + text)
            self.assertEqual((att["gate"], att["item"], att["kind"], att["head"]), ("spec", ID, "initiative", head))
            self.assertIn(f"docs/spec/{ID}/spec.md", att["digests"])
            self.assertEqual(att["upstream-heads"][0]["pull-request"], "3")
            self.assertEqual(att["stamp"]["actor-type"], "human")

            self.assertEqual(att["digest-algorithm"], "sha256")


class AcceptRulesTest(unittest.TestCase):
    """PB1: the receipt applies policy-gate's accept rules to reviews and comments read together in time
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
            att, ignored = receipt.choose("spec", ID, "initiative", repo, pr)
            self.assertEqual(att and att["head"], head)
            self.assertTrue(any(i.startswith("builder: builder is an author") for i in ignored), ignored)
            self.assertEqual(receipt.check("spec", ID, "initiative", repo, att, pr, ignored), [])
            # alone, the probe is no receipt, and the refusal says why it was ignored
            alone = self.pr(head, comment("builder", text, "2026-12-01T11:00:00Z"))
            att, ignored = receipt.choose("spec", ID, "initiative", repo, alone)
            out = receipt.check("spec", ID, "initiative", repo, att, alone, ignored)
            self.assertTrue(out[0].startswith("missing-receipt:") and "builder is an author" in out[0], out)

    def test_the_other_accept_rules(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            cases = {"stranger": ("stranger", "", "is not a fx-design decider"),
                     "edited": ("decider", "builder", "edited by builder"),
                     "agent where autonomy lets it sign": ("agent-bot", "", "")}
            for name, (who, editor, why) in cases.items():
                with self.subTest(name):
                    pr = self.pr(head, comment(who, text, "2026-12-01T10:00:00Z", editor))
                    att, ignored = receipt.choose("spec", ID, "initiative", repo, pr)
                    if why:
                        self.assertIsNone(att)
                        self.assertIn(why, ignored[0])
                    else:  # autonomy.sign.spec lets an agent sign
                        self.assertIsNotNone(att, ignored)
            bad = text.replace(next(iter(receipt.parse_attestation(text)["digests"].values())), "0" * 64)
            att, ignored = receipt.choose("spec", ID, "initiative", repo,
                                          self.pr(head, comment("decider", bad, "2026-12-01T10:00:00Z")))
            self.assertIsNone(att)
            self.assertIn("digest mismatch", ignored[0])

    def test_reviews_and_comments_are_read_in_time_order(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo, text, head = self.signed_package(Path(d), True)
            early = text.replace("actor: decider", "actor: agent-bot")
            pr = self.pr(head, review("decider", text, "2026-12-01T12:00:00Z", head),
                         comment("agent-bot", early, "2026-12-01T09:00:00Z"))
            att, _ = receipt.choose("spec", ID, "initiative", repo, pr)
            self.assertEqual(att["stamp"]["actor"], "decider")  # the review is later, though comments come second
            pr = self.pr(head, review("decider", text, "2026-12-01T08:00:00Z", head),
                         comment("agent-bot", early, "2026-12-01T09:00:00Z"))
            att, _ = receipt.choose("spec", ID, "initiative", repo, pr)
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
            with mock.patch.object(receipt, "merged_prs", lambda r, i: sorted(
                    listing, key=lambda p: p["mergedAt"], reverse=True)), \
                    mock.patch.object(receipt, "view", lambda r, n: views[n]):
                pr = receipt.fetch("spec", ID, "initiative", repo, None)
                self.assertEqual(pr["number"], 7)
                att, ignored = receipt.choose("spec", ID, "initiative", repo, pr)
                self.assertEqual(receipt.check("spec", ID, "initiative", repo, att, pr, ignored), [])
                # without the repair, the original's bypass is what the receipt finds
                listing.pop(1)
                pr = receipt.fetch("spec", ID, "initiative", repo, None)
                self.assertEqual(pr["number"], 6)
                att, ignored = receipt.choose("spec", ID, "initiative", repo, pr)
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


if __name__ == "__main__":
    unittest.main()
