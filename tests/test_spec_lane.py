"""Spec-lane validators against one base package and edits (tests/fixtures/spec-lane/).

The base is a complete, passing spec package: a meta clone with the live PRD
and a service repo with grounding, spec, work-manifest, ADR, tests, coverage
and review. Each case in cases.json applies a few edits in a temporary copy
and names the finding the validator must report (or none for a good case).
"""

from __future__ import annotations

import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import adr_lint  # noqa: E402
import ground_lint  # noqa: E402
import review_lint  # noqa: E402
import spec_gate  # noqa: E402
import spec_lint  # noqa: E402
import tests_lint  # noqa: E402
import walk_check  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "spec-lane"
ID = "INIT-FX-030"
J = re.compile(r"```json\n(.*?)\n```", re.S)
RUN = {
    "ground_lint": lambda p: ground_lint.lint(p),
    "spec_lint": lambda p: spec_lint.lint(p),
    "tests_lint": lambda p: tests_lint.lint(p),
    "review_lint": lambda p: review_lint.lint(p),
    "adr_lint": lambda p: adr_lint.lint(p),
    "spec_gate": lambda p: spec_gate.gate(ID, "initiative", p, "spec"),
    "walk_spec": lambda p: [f for c in walk_check.walk("spec", ID, p)["checks"] for f in c["findings"]],
}


def _walk(obj, path):
    for k in path[:-1]:
        obj = obj[k]
    return obj, path[-1]


def apply(root: Path, edit: dict) -> None:
    f = root / edit["file"]
    op = edit["op"]
    if op == "delete":
        f.unlink()
        return
    if op == "copy":
        dest = root / edit["to"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(f, dest)
        return
    if op == "write":
        f.write_text(edit["text"], encoding="utf-8")
        return
    text = f.read_text(encoding="utf-8")
    if op == "replace":
        assert edit["old"] in text, f"{edit['old'][:40]!r} not in {edit['file']}"
        f.write_text(text.replace(edit["old"], edit["new"], 1), encoding="utf-8")
        return
    if op == "json-set":
        doc = json.loads(text)
        o, k = _walk(doc, edit["path"])
        o[k] = edit["value"]
        f.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        return
    m = json.loads(J.search(text).group(1))
    o, k = _walk(m, edit["path"])
    if op == "manifest-set":
        o[k] = edit["value"]
    elif op == "manifest-del":
        del o[k]
    elif op == "manifest-append":
        o[k].append(edit["value"])
    f.write_text(J.sub(lambda _: "```json\n" + json.dumps(m, indent=2) + "\n```", text, count=1), encoding="utf-8")


class SpecLaneTest(unittest.TestCase):
    def test_next_block_follows_the_workflow(self) -> None:
        import prayog_manifest as pm
        review = pm.next_step("review-spec", "pass", ID, others=["fx-web"], notes=["S8 should-fix"])
        self.assertEqual(review[0], f"Next: /commit-workspace → /open-pr → /sign-gate spec (design-decider) "
                                    f"→ /sync-board → /build-task {ID} (software-engineer)")
        self.assertEqual(review[1], f"Also: /ground-prd {ID} — in fx-web")
        self.assertEqual(review[2], "Notes: S8 should-fix")
        back = pm.next_step("review-spec", "product", ID)
        self.assertEqual(back, [f"Next: /write-prd revise-live {ID} — product-manager, in the meta repo; "
                                f"then /ground-prd {ID} here"])
        judge = pm.next_step("write-tests", "pass", ID)
        self.assertIn("in a new chat or a sub-agent", judge[0])
        self.assertEqual(pm.next_step("ground-prd", "pass", ID),
                         [f"Next: /commit-workspace → /write-spec {ID} — tech-lead, this repo"])
        outline = pm.next_step("write-outline", "pass", ID)[0]
        self.assertIn("(optional: /sign-gate outline (intent-decider) on a pull request)", outline)

    def test_other_repos_are_programme_repos_only(self) -> None:
        import prayog_manifest as pm
        prd = {"ids": {"contracts": [{"id": "CTR-01", "provider": "api", "consumer": "web"},
                                     {"id": "CTR-02", "provider": "OutsideService", "consumer": "api"}]}}
        self.assertEqual(pm.other_repos(prd, "org/api", ["api", "web"]), ["web"])

    def test_gate_reports_accepted_risks(self) -> None:
        case = next(c for c in json.loads((FIX / "cases.json").read_text(encoding="utf-8"))
                    if c["name"] == "gate prints accepted risks")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d) / "pkg"
            shutil.copytree(FIX / "base", root)
            for e in case["edits"]:
                apply(root, e)
            self.assertEqual(spec_gate.gate(ID, "initiative", root / "fx-api", "spec"), [])
            risks = spec_gate.accepted_risks(ID, "initiative", root / "fx-api", "spec")
            self.assertEqual(len(risks), 1)
            self.assertTrue(risks[0].startswith("S8:"), risks)

    def test_walk_record_names_the_stuck_state(self) -> None:
        cases = {c["name"]: c for c in json.loads((FIX / "cases.json").read_text(encoding="utf-8"))}
        for name, state in (("review unescalated-exhaustion at round 5", "review loop exhausted (round 5 of 5)"),
                            ("ground good-needs-input", "waiting on the product-manager")):
            with self.subTest(case=name), tempfile.TemporaryDirectory() as d:
                root = Path(d) / "pkg"
                shutil.copytree(FIX / "base", root)
                for e in cases[name]["edits"]:
                    apply(root, e)
                rec = walk_check.walk("spec", ID, root / "fx-api")["record"]
                self.assertEqual(rec["state"], state, rec)
                self.assertTrue(rec["unblock"])

    def test_walk_record(self) -> None:
        w = walk_check.walk("spec", ID, FIX / "base" / "fx-api")
        self.assertTrue(w["pass"], w)
        self.assertEqual((w["record"]["review"], w["record"]["test_cases"], w["record"]["negative_cases"]), ("pass", 3, 2))

    def test_cases(self) -> None:
        cases = json.loads((FIX / "cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["name"]), tempfile.TemporaryDirectory() as d:
                root = Path(d) / "pkg"
                shutil.copytree(FIX / "base", root)
                for e in case.get("edits", []):
                    apply(root, e)
                findings = RUN[case["run"]](root / case["target"])
                want = case.get("expect")
                if want is None:
                    self.assertEqual(findings, [], f"{case['name']}: expected clean, got {findings[:3]}")
                else:
                    # the code opens the finding, or a nested one (e.g. "adr: <file>: thin-options: …")
                    code = re.compile(rf"(^|: ){re.escape(want)}: ")
                    self.assertTrue(any(code.search(f) for f in findings),
                                    f"{case['name']}: expected {want}, got {findings[:3]}")


if __name__ == "__main__":
    unittest.main()
