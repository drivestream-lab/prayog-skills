"""Item id formats per kind (contract item_id.formats, governance item_ids): render, validate, the
prayog ids CLI triage-item runs, and the gates' refusal of an id outside its kind's format."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm

PRAYOG = str(ROOT / "bin" / "prayog")
FX_API = ROOT / "tests" / "fixtures" / "spec-lane" / "base" / "fx-api"

IDS = {"item_ids": pm.id_formats({}), "programme_code": "SHOP",
       "repo_codes": {"shop-meta": "META", "shop-api": "API", "shop-web": "WEB"}}
from support import git  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


def cli(*args: str, stdin: str = "") -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, PRAYOG, "ids", *args], capture_output=True, text=True, input=stdin)


class RenderTest(unittest.TestCase):
    def test_default_formats_render(self) -> None:
        self.assertEqual(pm.render_item_id("initiative", IDS), "INIT-SHOP-001")
        self.assertEqual(pm.render_item_id("enhancement", IDS, existing=["ENH-SHOP-004", "ENH-SHOP-009", "INIT-SHOP-020"]),
                         "ENH-SHOP-010")
        self.assertEqual(pm.render_item_id("bug", IDS, "shop-api", 31), "BUG-API-31")
        self.assertEqual(pm.render_item_id("chore", IDS, "shop-web", 58), "CHR-WEB-58")
        self.assertEqual(pm.render_item_id("incident-fix", IDS, "shop-api", 77), "INC-API-77")
        self.assertEqual(pm.render_item_id("data-migration", IDS, existing=["DATA-MIGRATION-SHOP-002"]),
                         "DATA-MIGRATION-SHOP-003")

    def test_every_rendered_id_matches_the_outer_rule(self) -> None:
        for kind in pm.contract()["kinds"]:
            self.assertTrue(pm.item_id_ok(pm.render_item_id(kind, IDS, "shop-api", 31)), kind)

    def test_governance_overrides_merge_over_the_defaults(self) -> None:
        ids = dict(IDS, item_ids={"spike": "SPK-{repo}-{issue}", "*": "{KIND}-{prog}-{nnnn}"})
        self.assertEqual(pm.render_item_id("spike", ids, "shop-api", 9), "SPK-API-9")
        self.assertEqual(pm.render_item_id("rollout", ids), "ROLLOUT-SHOP-0001")
        self.assertEqual(pm.render_item_id("initiative", ids), "INIT-SHOP-001")  # the default stays

    def test_refusals_name_the_fix(self) -> None:
        for kind, ids, kw, code in (("initiative", {"repo_codes": IDS["repo_codes"]}, {}, "no-programme-code"),
                                    ("bug", {"programme_code": "SHOP"}, {"issue": 3}, "no-repo-code"),
                                    ("bug", IDS, {"repo": "shop-api"}, "no-issue")):
            with self.assertRaises(pm.ItemIdError) as e:
                pm.render_item_id(kind, ids, **kw)
            self.assertTrue(str(e.exception).startswith(code + ":"), str(e.exception))
        with self.assertRaisesRegex(pm.ItemIdError, "^taken:"):
            pm.render_item_id("bug", IDS, "shop-api", 31, existing=["BUG-API-31"])
        with self.assertRaisesRegex(pm.ItemIdError, "^bad-format:.*\\{team\\}"):
            pm.render_item_id("bug", dict(IDS, item_ids={"bug": "BUG-{team}-{issue}"}), "shop-api", 1)


class ValidateTest(unittest.TestCase):
    def test_ids_inside_the_format_pass(self) -> None:
        for iid, kind in (("INIT-SHOP-012", "initiative"), ("INIT-SHOP-1234", "initiative"),
                          ("BUG-API-31", "bug"), ("BUG-WEB-7", "bug"), ("SPIKE-SHOP-002", "spike")):
            self.assertEqual(pm.item_id_problems(iid, kind, IDS), [], iid)

    def test_ids_outside_the_format_are_refused_with_format_and_example(self) -> None:
        for iid, kind in (("rk-bug-7", "bug"), ("BUG-031", "bug"), ("INIT-SHOP-12", "initiative"),
                          ("INIT-FX-012", "initiative"), ("BUG-OPS-3", "bug"), ("ENH-SHOP-004", "initiative")):
            (msg,) = pm.item_id_problems(iid, kind, IDS)
            self.assertTrue(msg.startswith("bad-item-id:"), msg)
            self.assertIn(pm.id_format(kind, IDS), msg)
            self.assertIn("e.g. " + pm.item_id_example(kind, IDS), msg)

    def test_without_written_formats_only_the_outer_rule_applies(self) -> None:
        self.assertEqual(pm.item_id_problems("demo-item-a1b2", "initiative", {}), [])
        self.assertTrue(pm.item_id_problems("not an id", "initiative", {})[0].startswith("bad-item-id:"))

    def test_policy_is_read_from_the_lock_path(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / pm.binding()["policy_json"]["path"]
            p.parent.mkdir(parents=True)
            p.write_text(json.dumps({"org": "o", **IDS}), encoding="utf-8")
            self.assertEqual(pm.id_policy(Path(d)), IDS)
            self.assertEqual(pm.id_policy(Path(d) / "nowhere"), {})


class CliTest(unittest.TestCase):
    def test_propose_scans_existing_ids_and_check_refuses(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            meta = Path(d)
            (meta / ".prayog").mkdir()
            (meta / ".prayog" / "delivery-o.yaml").write_text("programme_code: SHOP\nrepos:\n  shop-api: {code: API}\n",
                                                             encoding="utf-8")
            (meta / ".prayog" / "programme.json").write_text(json.dumps({"repos": {
                "shop-meta": {"role": "meta"}, "shop-api": {"role": "service"}, "shop-web": {"role": "service"}}}))
            r = cli("propose", "--kind", "initiative", "--meta", str(meta), "--existing-text", "-", "--json",
                    stdin="<!-- prayog-board: INIT-SHOP-012 -->\nINIT-SHOP-003/shop-api/W1\n")
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            self.assertEqual(json.loads(r.stdout)["id"], "INIT-SHOP-013")
            r = cli("propose", "--kind", "bug", "--repo", "shop-api", "--issue", "31", "--meta", str(meta))
            self.assertEqual(r.returncode, 0)
            self.assertIn("BUG-API-31", r.stdout)
            self.assertIn("Next:", r.stdout)
            r = cli("check", "rk-bug-7", "--kind", "bug", "--meta", str(meta))
            self.assertEqual(r.returncode, 1)
            self.assertIn("BUG-{repo}-{issue} (e.g. BUG-API-31)", r.stdout)
            r = cli("propose", "--kind", "bug", "--repo", "shop-web", "--issue", "4", "--meta", str(meta))
            self.assertEqual(r.returncode, 1)
            self.assertIn("set repos.shop-web.code", r.stdout)

    def test_usage_errors(self) -> None:
        self.assertEqual(cli("propose", "--kind", "nope").returncode, 2)
        self.assertEqual(cli("check", "--kind", "bug").returncode, 2)


class GateTest(unittest.TestCase):
    """prayog check refuses an id outside its kind's format once policy.json carries the formats."""

    def gate(self, code: str) -> dict:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "fx-api"
            shutil.copytree(FX_API, repo)
            p = repo / pm.binding()["policy_json"]["path"]
            p.parent.mkdir(parents=True, exist_ok=True)
            data = json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {}
            p.write_text(json.dumps(data | IDS | {"programme_code": code}), encoding="utf-8")
            r = subprocess.run([sys.executable, PRAYOG, "check", "spec", "INIT-FX-030", "--repo", str(repo), "--json"],
                               capture_output=True, text=True)
            return json.loads(r.stdout)

    def test_gate_refuses_an_id_outside_the_format(self) -> None:
        out = self.gate("SHOP")
        self.assertEqual(out["verdict"], "FAIL")
        self.assertEqual([f["code"] for f in out["findings"]], ["bad-item-id"])
        self.assertIn("INIT-{prog}-{nnn} (e.g. INIT-SHOP-001)", out["findings"][0]["message"])

    def test_gate_takes_an_id_inside_the_format(self) -> None:
        self.assertNotIn("bad-item-id", [f["code"] for f in self.gate("FX")["findings"]])


class ItemIdBindingTest(unittest.TestCase):
    IDS = {"item_ids": pm.id_formats({}), "programme_code": "SHOP",
           "repo_codes": {"shop-meta": "META", "shop-api": "API", "shop-web": "WEB"}}

    def test_another_repo_or_issue_is_refused(self) -> None:
        self.assertEqual(pm.item_id_problems("BUG-API-48", "bug", self.IDS, "shop-api", 48), [])
        wrong_repo = pm.item_id_problems("BUG-WEB-48", "bug", self.IDS, "shop-api", 48)
        self.assertIn("not this intake's {repo} API (shop-api) and {issue} 48 (e.g. BUG-API-48)", wrong_repo[0])
        self.assertTrue(pm.item_id_problems("BUG-API-31", "bug", self.IDS, "shop-api", 48))
        self.assertEqual(pm.item_id_problems("BUG-WEB-48", "bug", self.IDS), [])  # unbound: the shape only
        self.assertIn("(e.g. BUG-API-48)", pm.item_id_problems("bug-48", "bug", self.IDS, "shop-api", 48)[0])

    def test_the_cli_takes_the_repo_from_the_origin(self) -> None:
        tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, tmp, ignore_errors=True)
        pol = tmp / ".github" / "prayog" / "policy.json"
        pol.parent.mkdir(parents=True)
        pol.write_text(json.dumps(self.IDS), encoding="utf-8")
        git(tmp, "init", "-q")
        git(tmp, "remote", "add", "origin", "git@github.com:example-org/shop-api.git")
        cli = lambda *a: subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ids", *a, "--policy", str(tmp)],  # noqa: E731
                                        capture_output=True, text=True)
        self.assertEqual(cli("check", "BUG-API-48", "--kind", "bug", "--issue", "48").returncode, 0)
        out = cli("check", "BUG-WEB-48", "--kind", "bug", "--issue", "48")
        self.assertEqual(out.returncode, 1)
        self.assertIn("e.g. BUG-API-48", out.stdout)

    def test_an_abandoned_pull_request_head_counts(self) -> None:
        from prayog.commands import item_ids
        self.assertIn("pr-heads", pm.contract()["item_id"]["nnn_sources"])
        seen = "enhancement/ENH-SHOP-002-TSK-W1-01\n"  # a closed, unmerged pull request's head (branch deleted)
        self.assertEqual(pm.render_item_id("enhancement", self.IDS,
                                           existing=item_ids.existing_ids("enhancement", self.IDS, [], seen)),
                         "ENH-SHOP-003")


class ItemFromBranch(unittest.TestCase):
    """the item a branch names comes from the contract's branch patterns, never a hand-written shape."""
    def test_every_branch_kind_names_its_item(self):
        for br in ("initiative/INIT-SAP-001", "initiative/INIT-SAP-001-solution",
                   "initiative/INIT-SAP-001-contract-CTR-02", "initiative/INIT-SAP-001-TSK-W1-01",
                   "initiative/INIT-SAP-001-W2", "initiative/INIT-SAP-001-integrate", "feature/INIT-SAP-001"):
            self.assertEqual(pm.item_from_branch(br), "INIT-SAP-001", br)
        self.assertEqual(pm.item_from_branch("bug/BUG-API-31-TSK-W1-01"), "BUG-API-31")
        self.assertIsNone(pm.item_from_branch("develop"))



class Revisions(unittest.TestCase):
    """A rejected PRD is re-triaged as the next revision of its id (#248, contract item_id.revision)."""

    def test_every_format_takes_an_optional_three_digit_revision(self) -> None:
        for iid, kind in (("INIT-SHOP-010-001", "initiative"), ("BUG-API-31-002", "bug")):
            self.assertEqual(pm.item_id_problems(iid, kind, IDS), [], iid)
        for iid in ("INIT-SHOP-010-01", "INIT-SHOP-010-0001", "INIT-SHOP-010-001-002", "INIT-SHOP-010-A01"):
            self.assertTrue(pm.item_id_problems(iid, "initiative", IDS), iid)

    def test_a_revision_keeps_its_base_number_and_counts_up(self) -> None:
        self.assertEqual(pm.render_item_id("initiative", IDS, existing=["INIT-SHOP-010-001"]), "INIT-SHOP-011")
        self.assertEqual(pm.next_revision("INIT-SHOP-010", "initiative", IDS, []), "INIT-SHOP-010-001")
        self.assertEqual(pm.next_revision("INIT-SHOP-010-001", "initiative", IDS,
                                          ["INIT-SHOP-010-002", "INIT-SHOP-011-005"]), "INIT-SHOP-010-003")
        with self.assertRaises(pm.ItemIdError):
            pm.next_revision("INIT-SHOP-1", "initiative", IDS, [])

    def test_the_cli_proposes_the_next_revision(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            meta = Path(d)
            (meta / ".prayog").mkdir()
            (meta / ".prayog" / "delivery-o.yaml").write_text("programme_code: SHOP\n", encoding="utf-8")
            (meta / ".prayog" / "programme.json").write_text(json.dumps({"repos": {"shop-meta": {"role": "meta"}}}))
            r = cli("propose", "--kind", "initiative", "--meta", str(meta), "--revision-of", "INIT-SHOP-010",
                    "--existing-text", "-", "--json", stdin="initiative/INIT-SHOP-010-001-solution\n")
            self.assertEqual(json.loads(r.stdout)["id"], "INIT-SHOP-010-002", r.stdout)
            self.assertEqual(cli("check", "INIT-SHOP-010", "--kind", "initiative", "--revision-of",
                                 "INIT-SHOP-009").returncode, 2)

    def test_the_evaluator_takes_a_revision_from_policy_json(self) -> None:
        from prayog.rules import policy
        cfg = {"item_ids": {"initiative": "INIT-{prog}-{nnn}", "bug": "BUG-{repo}-{issue}"},
               "programme_code": "SHOP", "repo_codes": {"shop-api": "API"}, "item_id_revision": "-{rrr}"}
        self.assertTrue(policy.item_id_matches(cfg, "initiative", "INIT-SHOP-010-001"))
        self.assertFalse(policy.item_id_matches(cfg, "initiative", "INIT-SHOP-010-01"))
        self.assertEqual(policy.item_id_fields(cfg, "bug", "BUG-API-31-001"), {"repo": "API", "issue": "31"})
        self.assertFalse(policy.item_id_matches({**cfg, "item_id_revision": ""}, "initiative", "INIT-SHOP-010-001"))

    def test_a_revisions_branch_names_the_revision(self) -> None:
        self.assertEqual(pm.item_from_branch("initiative/INIT-SHOP-010-001-TSK-W1-01"), "INIT-SHOP-010-001")
        self.assertEqual(pm.item_from_branch("initiative/INIT-SHOP-010-TSK-W1-01"), "INIT-SHOP-010")


if __name__ == "__main__":
    unittest.main()
