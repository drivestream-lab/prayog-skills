"""The contract lane (#124): breaking is computed, the stub is published, the gate matches the solution."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import contract_gate  # noqa: E402
import contract_lint  # noqa: E402

ID = "INIT-TST-001"


def doc(skill, act, lane, m):
    return (f"---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.9\nkind: initiative\nrepo: o/x\n"
            f"role: tech-lead\nlane: {lane}\nact: {act}\nactor: nikd10x\nactor-type: human\nmodel: n/a\n---\n"
            f"# {skill}\n\n## manifest\n\n```json\n{json.dumps(m)}\n```\n")


class Lane(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.api, self.meta = root / "tst-api", root / "tst-meta"
        self.api.mkdir()
        (self.meta / "docs" / "solution").mkdir(parents=True)
        (self.meta / "docs" / "contracts").mkdir(parents=True)
        self.env = {"id": "CTR-01", "type": "api", "provider": "tst-api", "consumers": ["tst-web"], "version": 2,
                    "breaking": False}
        (self.meta / "docs" / "solution" / f"{ID}.md").write_text(doc("write-solution", "author", "solution", {
            "item": ID, "contracts": [self.env], "order": ["tst-api", "tst-web"]}))
        (self.meta / "docs" / "contracts" / "ledger.yaml").write_text(
            "claims:\n  - {contract: CTR-01, version: 2, item: " + ID + ", breaking: false}\n")
        self.write(1, ["bought.id", "bought.by"], False)
        self.write(2, ["bought.id", "bought.by", "bought.at"], False)
        rev = self.api / "docs" / "contracts" / ID
        rev.mkdir(parents=True)
        rows = [{"id": f"C{i}", "verdict": "PASS", "quote": "x"} for i in range(1, 6)]
        (rev / "CTR-01-review.md").write_text(doc("review-contract", "judge", "contract", {
            "item": ID, "contract": "CTR-01", "version": 2, "round": 1, "rows": rows, "recommend": {"action": "pass"},
            "handoff": {"stage": "review-contract", "outcome": "pass", "next": "contract-pr-action",
                        "forge": {"title": "contract: CTR-01 v2", "body-from": "contracts/CTR-01/v2/contract.md",
                                  "comment-from": f"docs/contracts/{ID}/CTR-01-review.md",
                                  "includable": ["contracts/CTR-01/v2/"]}}}))

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, v, fields, breaking, stub=True, consumers=("tst-web",)):
        d = self.api / "contracts" / "CTR-01" / f"v{v}"
        d.mkdir(parents=True, exist_ok=True)
        if stub:
            (d / "stub.json").write_text("{}")
        (d / "contract.md").write_text(doc("write-contract", "author", "contract", {
            "item": ID, "contract": "CTR-01", "version": v, "type": "api", "provider": "tst-api",
            "consumers": list(consumers), "fields": fields, "errors": [], "examples": [],
            "stub": f"contracts/CTR-01/v{v}/stub.json" if stub else None, "spec": None, "breaking": breaking,
            "handoff": {"stage": "write-contract", "outcome": "pass", "next": "review-contract"}}))
        return d / "contract.md"

    def codes(self, errs):
        return [e.split(":")[0] for e in errs if not e.startswith("bad-stamp")]

    def test_an_additive_version_passes(self):
        self.assertEqual(self.codes(contract_lint.lint(self.api / "contracts/CTR-01/v2/contract.md")), [])
        self.assertEqual(self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")), [])

    def test_a_removed_field_is_breaking_whatever_is_declared(self):
        p = self.write(2, ["bought.id"], False)
        errs = contract_lint.lint(p)
        self.assertTrue(any(e.startswith("mislabelled-breaking") and "bought.by" in e for e in errs), errs)

    def test_the_stub_is_published(self):
        p = self.write(2, ["bought.id", "bought.by"], False, stub=False)
        self.assertIn("missing-stub", self.codes(contract_lint.lint(p)))

    def test_the_gate_holds_the_solution_envelope(self):
        self.write(2, ["bought.id", "bought.by"], False, consumers=("tst-web", "tst-mobile"))
        self.assertIn("envelope-mismatch", self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")))

    def test_the_gate_needs_this_items_claim(self):
        (self.meta / "docs" / "contracts" / "ledger.yaml").write_text("claims: []\n")
        self.assertIn("unclaimed-version", self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")))


if __name__ == "__main__":
    unittest.main()


class SpecWaves(unittest.TestCase):
    """#195: a repo's waves declare the contracts the signed solution gives it."""

    def test_provides_and_needs_follow_the_solution(self):
        import spec_lint
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            api, meta = root / "tst-api", root / "tst-meta"
            api.mkdir()
            (meta / "docs" / "solution").mkdir(parents=True)
            (meta / "docs" / "solution" / f"{ID}.md").write_text(doc("write-solution", "author", "solution", {
                "item": ID, "contracts": [{"id": "CTR-01", "type": "api", "provider": "tst-api",
                                           "consumers": ["tst-web"], "version": 2, "breaking": False},
                                          {"id": "CTR-05", "type": "event", "provider": "tst-notify",
                                           "consumers": ["tst-api"], "version": 1, "breaking": False}]}))
            wm = {"work": [{"wave": 1, "provides": ["CTR-01@v2"], "tasks": []},
                           {"wave": 2, "needs": ["CTR-09@v1"], "tasks": []}]}
            codes = [e.split(":")[0] for e in spec_lint.contract_waves(wm, ID, api)]
            self.assertEqual(sorted(codes), ["undeclared-need", "unknown-contract"])
            wm["work"][1]["needs"] = ["CTR-05@v1"]
            self.assertEqual(spec_lint.contract_waves(wm, ID, api), [])


class PerContractDrops(unittest.TestCase):
    def test_a_contract_gate_drops_only_its_own_review(self):
        import prayog_manifest as pm
        tpl = "docs/contracts/{id}/{contract}-review.md"
        self.assertTrue(pm._instance_match(tpl, "docs/contracts/INIT-A-001/CTR-03-review.md", "INIT-A-001",
                                           {"contract": "CTR-03"}))
        self.assertFalse(pm._instance_match(tpl, "docs/contracts/INIT-A-001/CTR-02-review.md", "INIT-A-001",
                                            {"contract": "CTR-03"}))


class LaterSigner(unittest.TestCase):
    def test_a_later_signer_reads_the_review_the_first_signer_dropped(self):
        import subprocess
        import tempfile
        import contract_gate
        with tempfile.TemporaryDirectory() as d:
            r = Path(d)
            g = lambda *a: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                          check=True, capture_output=True)
            g("init", "-q")
            (r / "docs").mkdir()
            (r / "docs" / "review.md").write_text("the review\n")
            g("add", "-A"); g("commit", "-qm", "review")
            g("rm", "-q", "docs/review.md"); g("commit", "-qm", "drop")
            self.assertEqual(contract_gate.dropped_copy(r, "docs/review.md").read_text().strip(), "the review")
            self.assertIsNone(contract_gate.dropped_copy(r, "docs/other.md"))
