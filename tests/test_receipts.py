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
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import check  # noqa: E402
import receipt  # noqa: E402
from test_forge_gate_fixes import fake_gh_run  # noqa: E402

FX = ROOT / "tests" / "fixtures"
ID = "INIT-FX-030"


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
        git(repo, "add", "-A"); git(repo, "commit", "-qm", "papers")
        facts = git(repo, "rev-parse", "HEAD")
        if dropped:
            for d in check.check("spec", ID, repo)["drop"]:
                git(repo, "rm", "-rq", d)
            git(repo, "commit", "-qm", "drop")
        head = git(repo, "rev-parse", "HEAD")
        pr = {"headRefOid": head, "isDraft": False, "author": {"login": "builder"}, "commits": []}
        out = fake_gh_run(tmp, pr, 0, "spec", ID, "--pr", "9", "--facts-ref", facts, "--signer", "decider",
                          "--actor-type", "human", "--repo", str(repo), "--upstream", f"acme/fx-meta#3@{facts}")
        self.assertEqual(out.returncode, 0, out.stdout)
        return repo, out.stdout, head

    def test_corner_cases(self) -> None:
        for case in json.loads((FX / "receipts" / "cases.json").read_text(encoding="utf-8")):
            with self.subTest(case=case["name"]), tempfile.TemporaryDirectory() as d:
                repo, text, head = self.signed_package(Path(d), case["dropped"])
                for e in case["edits"]:
                    with (repo / e["file"]).open("a", encoding="utf-8") as f:
                        f.write(e["append"])
                (Path(d) / "att.md").write_text(text if case["attested"] else "LGTM\n", encoding="utf-8")
                merged = head if case["merged_head"] == "attested" else "f" * 40
                (Path(d) / "pr.json").write_text(json.dumps({"number": 9, "headRefOid": merged, "state": "MERGED"}))
                r = subprocess.run([sys.executable, str(ROOT / "scripts" / "receipt.py"), "spec", ID, "--repo", str(repo),
                                    "--attestation", str(Path(d) / "att.md"), "--pr-json", str(Path(d) / "pr.json")],
                                   capture_output=True, text=True)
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
