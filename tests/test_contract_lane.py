"""The contract lane: breaking is computed, the spec is carried, the gate matches the solution."""
import json
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog import manifest as pm  # noqa: E402
from prayog.rules.gates import contract as contract_gate
from prayog.rules.papers import contract as contract_lint
from prayog.rules.papers import contract_review as contract_review_lint

ID = "INIT-TST-001"
from test_solution_lane import ENTRY, PACKET  # noqa: E402
from support import git, programme  # noqa: E402
FIT = """
## Q7 — Does CTR-01 v2 serve tst-web · round 1, 1 of 1

- question: Does CTR-01 v2 serve tst-web's real use?
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | fits | builds on it | none |
| **B** | misfits | names what is missing | a new round |

- raiser: tech-lead
- kind: contract-fit
- asked-to: tst-web
- blocks: true
- answer: {fit}
- answered-by: {by}
"""
QLOG = "## Q1 which store?\n\n- raiser: tech-lead\n- kind: contract-scope\n- blocks: true\n- answer: {answer}\n" + \
    FIT.replace("{fit}", "A — fits").replace("{by}", "owner")


SECTIONS = ("summary", "operations", "fields", "errors", "examples", "compatibility", "callouts")


def doc(skill, act, lane, m, body=""):
    return (f"---\ncontract-version: 3\nskill: {skill}\nskill-version: 3.0.0-rc.9\nkind: initiative\nrepo: o/x\n"
            f"role: tech-lead\nlane: {lane}\nact: {act}\nactor: nikd10x\nactor-type: human\nmodel: n/a\n---\n"
            f"# {skill}\n\n{body}## manifest\n\n```json\n{json.dumps(m)}\n```\n")


def field(name, **kw):
    return {"name": name, "type": kw.pop("type", "string"), "required": kw.pop("required", False),
            "example": kw.pop("example", "x"), **kw}


class Lane(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.api, self.meta, self.design = root / "tst-api", root / "tst-meta", root / "tst-design"
        self.api.mkdir()
        programme(self.meta, {"tst-design": "solution-design", "tst-api": "service", "tst-web": "service"})
        web = root / "tst-web"
        (web / "src").mkdir(parents=True)
        (web / "src" / "a.ts").write_text("fetch('/bought')\n")
        git(web, "init", "-q", "-b", "develop")
        git(web, "add", "-A")
        git(web, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed")
        self.web_sha = git(web, "rev-parse", "HEAD")
        (self.design / "docs" / "solution").mkdir(parents=True)
        self.env = {"id": "CTR-01", "api": "tst-items-api", "type": "api", "provider": "tst-api", "consumers": ["tst-web"], "version": 2,
                    "breaking": False}
        (self.design / "docs" / "solution" / f"{ID}.md").write_text(doc("write-solution", "author", "solution", {
            "item": ID, "contracts": [self.env], "order": ["tst-api", "tst-web"]}))
        self.write(1, [field("bought.id"), field("bought.by")], False)
        self.write(2, [field("bought.id"), field("bought.by"), field("bought.at")], False)
        rev = self.api / "docs" / "contracts" / ID
        rev.mkdir(parents=True)
        (rev / "CTR-01-questions.md").write_text(FIT.format(fit="A — fits", by="owner"))
        rows = [{"id": f"I{i}", "verdict": "PASS", "quote": "x"} for i in range(1, 6)]
        (rev / "CTR-01-review.md").write_text(doc("review-contract", "judge", "contract", {
            "item": ID, "contract": "CTR-01", "version": 2, "code_access": ["workspace"], "read": [],
            "sources": [{"artifact": "contract", "path": f"contracts/{ID}-CTR-01/v2/contract.md"}],
            "judge": {"mode": "new-chat"}, "round": 1, "rows": rows, "recommend": {"action": "pass", "reasons": [{"id": "1", "text": "x", "rows": ["I1"]}]},
            "consumers": [{"repo": "tst-web", "verdict": "fits", "note": "x",
                           "evidence": {"at": f"tst-web@{self.web_sha}", "path": "src/a.ts", "line": 1,
                                        "quote": "fetch('/bought')"}}],
            "handoff": {"stage": "review-contract", "outcome": "pass",
                        "forge": {"title": "contract: CTR-01 v2", "body-from": f"contracts/{ID}-CTR-01/v2/contract.md",
                                  "comment-from": f"docs/contracts/{ID}/CTR-01-review.md",
                                  "includable": [f"contracts/{ID}-CTR-01/v2/"]}}}))

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, v, fields, breaking, spec=True, consumers=("tst-web",), **extra):
        d = self.api / "contracts" / f"{ID}-CTR-01" / f"v{v}"
        d.mkdir(parents=True, exist_ok=True)
        if spec:
            (d / "openapi.json").write_text(json.dumps({"openapi": "3.1.0", "paths": {"/bought": {"get": {
                "responses": {"200": {"content": {"application/json": {"example": {"id": "b1"}}}}}}}}}))
        (d / "contract.md").write_text(doc("write-contract", "author", "contract", {
            "item": ID, "contract": "CTR-01", "api": "tst-items-api", "version": v, "type": "api", "provider": "tst-api",
            "code_access": ["workspace"], "read": [],
            "consumers": list(consumers), "fields": fields, "errors": [], "examples": [],
            "spec": f"contracts/{ID}-CTR-01/v{v}/openapi.json" if spec else None,
            "breaking": breaking, "review": {"cycle": 1, "status": "resolved", "entries": [], "comments": []},
            "handoff": {"stage": "write-contract", "outcome": "pass"}, **extra},
            "".join(f"## {s}\n\nx\n\n" for s in SECTIONS)))
        return d / "contract.md"

    def codes(self, errs):
        return [e.split(":")[0] for e in errs if not e.startswith("bad-stamp")]

    def test_a_contract_and_its_review_name_their_code_access(self):
        """#245: a contract reads its consumers' code; the paper and its review name the source."""
        review = self.api / "docs" / "contracts" / ID / "CTR-01-review.md"
        contract = self.api / f"contracts/{ID}-CTR-01/v2/contract.md"
        for p, lint in ((contract, contract_lint.lint), (review, contract_review_lint.lint)):
            p.write_text(p.read_text().replace('"code_access": ["workspace"], "read": [], ', ""))
            self.assertIn("no-code-access", self.codes(lint(p)), p.name)

    def test_each_contract_question_names_its_owner(self):
        """#246 D17: the contract lane has two personas; a question names its kind (the owner) and a lane raiser."""
        log = self.api / "docs" / "contracts" / ID / "CTR-01-questions.md"
        p = self.api / f"contracts/{ID}-CTR-01/v2/contract.md"
        log.write_text(QLOG.format(answer="A").replace("- kind: contract-scope\n", ""))
        self.assertIn("unowned-question", self.codes(contract_lint.lint(p)))
        log.write_text(QLOG.format(answer="A").replace("raiser: tech-lead", "raiser: product-manager"))
        self.assertIn("unowned-question", self.codes(contract_lint.lint(p)))
        log.write_text(QLOG.format(answer="A").replace("raiser: tech-lead", "raiser: quality-engineer"))
        self.assertNotIn("unowned-question", self.codes(contract_lint.lint(p)))

    def test_each_consumer_team_signs_off_its_fit(self):
        """#246 D4: the gate refuses until every consumer team answered fits, in person; unread is asked."""
        log = self.api / "docs" / "contracts" / ID / "CTR-01-questions.md"
        gate = lambda: self.codes(contract_gate.gate(ID, "initiative", self.api, "contract"))
        log.write_text("")
        self.assertIn("unsigned-consumer", gate())
        for fit, by in (("", ""), ("A — fits", "acting"), ("B — misfits: no refund field", "owner")):
            log.write_text(FIT.format(fit=fit, by=by))
            self.assertIn("unsigned-consumer", gate(), (fit, by))
        log.write_text(FIT.format(fit="A — fits", by="owner"))
        self.assertNotIn("unsigned-consumer", gate())
        review = self.api / "docs" / "contracts" / ID / "CTR-01-review.md"
        head, body = review.read_text().split("```json\n", 1)
        m = json.loads(body.split("\n```", 1)[0])
        m["consumers"] = [{"repo": "tst-web", "verdict": "unread", "evidence": None, "note": "no access"}]
        review.write_text(head + "```json\n" + json.dumps(m) + "\n```\n")
        self.assertNotIn("unasked-consumer", self.codes(contract_review_lint.lint(review)))
        log.write_text("")
        self.assertIn("unasked-consumer", self.codes(contract_review_lint.lint(review)))

    def test_a_consumers_fit_is_read_back(self):
        review = self.api / "docs" / "contracts" / ID / "CTR-01-review.md"
        review.write_text(review.read_text().replace('"line": 1,', '"line": 2,', 1))
        self.assertIn("unverified-evidence", self.codes(contract_review_lint.lint(review)))

    def test_an_additive_version_passes(self):
        self.assertEqual(self.codes(contract_lint.lint(self.api / f"contracts/{ID}-CTR-01/v2/contract.md")), [])
        self.assertEqual(self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")), [])

    def test_an_open_contract_question_holds_the_gate(self):
        log = self.api / "docs" / "contracts" / ID / "CTR-01-questions.md"
        log.write_text(QLOG.format(answer=""))
        errs = contract_gate.gate(ID, "initiative", self.api, "contract")
        self.assertIn(f"unanswered-blocking-question: docs/contracts/{ID}/CTR-01-questions.md Q1", errs)
        log.write_text(QLOG.format(answer="A"))
        self.assertEqual(self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")), [])

    def test_nothing_open_crosses_the_contract_gate(self):
        """A3: an open register entry refuses the gate; the owner's review (contract-gaps) asks it and every
        unanswered contract question, default or not, and the gate refuses until the review holds them."""
        from prayog.rules.papers import contract_gaps
        asm = {"id": "ASM-04", "assumption": "tst-web reads bought.at", "kind": "code", "evidence": "assumed",
               "kills_shape": False, "confirm_by": {"who": "tech-lead", "stage": "contract"}, "status": "open"}
        p = self.write(2, [field("bought.id"), field("bought.by"), field("bought.at")], False, assumptions=[asm])
        gate = lambda: self.codes(contract_gate.gate(ID, "initiative", self.api, "contract"))
        self.assertIn("assumption-open-at-gate", gate())
        self.assertIn("review-unresolved", gate(), "the sweep finds it; the review does not hold it")
        self.assertEqual([contract_gaps.entry_from(e) for e in contract_gaps.sweep(p)["entries"]],
                         ["review open-assumption ASM-04"])
        log = self.api / "docs" / "contracts" / ID / "CTR-01-questions.md"
        log.write_text(QLOG.format(answer="").replace("blocks: true", "blocks: false", 1)
                       + FIT.format(fit="A — fits", by="owner"))
        self.assertIn("review open-question Q1", [contract_gaps.entry_from(e) for e in contract_gaps.sweep(p)["entries"]])
        log.write_text(FIT.format(fit="A — fits", by="owner"))
        self.write(2, [field("bought.id"), field("bought.by"), field("bought.at")], False, assumptions=[
            dict(asm, status="confirmed", evidence="observed", status_note="tech-lead read tst-web src/a.ts:1")])
        self.assertEqual(gate(), [])
        self.write(2, [field("bought.id"), field("bought.by"), field("bought.at")], False, review=None)
        self.assertIn("review-unresolved", gate(), "the owner reviews every contract, an empty review in one line")

    def test_a_contracts_owner_decisions_wait_in_its_own_packet(self):
        d = self.api / "docs" / "contracts" / ID
        entry = ENTRY.replace("solution-design", "contract-scope")
        (d / "CTR-01-questions.md").write_text(entry.format(answer="A — the existing store", by="acting")
                                               + FIT.format(fit="A — fits", by="owner"))
        (d / "CTR-02-decisions.md").write_text("unrelated contract")  # another contract's packet never counts
        review = d / "CTR-01-review.md"
        self.assertIn("owner-decisions-unpacked", self.codes(contract_review_lint.lint(review)))
        self.assertIn("owner-decisions-unresolved", self.codes(contract_gate.gate(ID, "initiative", self.api,
                                                                                    "contract")))
        packet = PACKET.replace("solution-design", "contract-scope").replace("solution-questions", "contract-questions")
        (d / "CTR-01-decisions.md").write_text(packet.format(status="resolved", answer="A — the existing store")
                                               .replace("- round: 1\n- applies-to: 1\n- from",
                                                        "- answered-by: owner\n- round: 1\n- applies-to: 1\n- from"))
        self.assertEqual(self.codes(contract_review_lint.lint(review)), [], contract_review_lint.lint(review))
        self.assertEqual(self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")), [])

    def test_at_the_cap_upstream_goes_back_to_the_solution(self):
        d = self.api / "docs" / "contracts" / ID
        esc = ENTRY.replace("solution-design", "contract-escalation").replace("blocks: false", "blocks: true")
        (d / "CTR-01-questions.md").write_text(esc.format(answer="C — upstream: the envelope is wrong", by="owner"))
        review = d / "CTR-01-review.md"
        text = review.read_text()
        hist = [{"round": r, "action": "findings", "failed": ["I1"]} for r in range(1, 5)]
        m = {"round": 5, "history": hist, "carried": [{"row": "I1", "status": "still-open"}],
             "escalation": {"q": "Q1", "choice": "upstream", "why": "tst-web needs a field the solution left out"}}
        text = text.replace('"round": 1, "rows": [{"id": "I1", "verdict": "PASS"',
                            json.dumps(m)[1:-1] + ', "rows": [{"id": "I1", "verdict": "FAIL"')
        for action in ("findings", "solution"):
            review.write_text(text.replace('"recommend": {"action": "pass"', f'"recommend": {{"action": "{action}"')
                              .replace('"outcome": "pass"', f'"outcome": "{action}"'))
            codes = self.codes(contract_review_lint.lint(review))
            self.assertEqual("wrong-next-step" in codes, action == "findings", (action, codes))

    def test_a_removed_field_is_breaking_whatever_is_declared(self):
        p = self.write(2, [field("bought.id")], False)
        errs = contract_lint.lint(p)
        self.assertTrue(any(e.startswith("mislabelled-breaking") and "bought.by" in e for e in errs), errs)

    def test_the_contract_gate_refuses_catalogue_drift(self):
        """#218: a contract gate reads the design clone's impact map against the meta repo's catalogue."""
        gate = lambda: self.codes(contract_gate.gate(ID, "initiative", self.api, "contract"))
        self.assertNotIn("catalog-drift", gate())
        (self.meta / ".prayog" / "service-catalog-tst.yaml").write_text("services:\n  tst-api: {type: service}\n")
        (self.design / "docs" / "impact").mkdir(parents=True)
        (self.design / "docs" / "impact" / f"{ID}.md").write_text(doc("map-impact", "author", "solution", {
            "item": ID, "repos": [{"repo": "tst-api", "verdict": "in", "why": "x"}],
            "catalog": {"tst-api": "000000000000"}}))
        self.assertIn("catalog-drift", gate())

    def test_a_solution_held_in_the_meta_repo_is_not_the_signed_solution(self):
        """The design papers live in the solution-design repo programme.json names: a solution the meta repo holds,
        or one beside it under any other name, is never read."""
        gate = lambda: contract_gate.gate(ID, "initiative", self.api, "contract")
        sol = self.design / "docs" / "solution" / f"{ID}.md"
        for elsewhere in (self.meta, self.meta.parent / "tst-design-old"):
            (elsewhere / "docs" / "solution").mkdir(parents=True, exist_ok=True)
            (elsewhere / "docs" / "solution" / f"{ID}.md").write_text(sol.read_text())
        sol.unlink()
        (refusal,) = gate()
        self.assertTrue(refusal.startswith(f"solution-unchecked: no docs/solution/{ID}.md on tst-design's integration "
                                           f"branch"), refusal)

    def test_the_locator_names_a_programme_without_its_design_repo(self):
        programme(self.meta, {"tst-api": "service", "tst-web": "service"})
        with self.assertRaisesRegex(pm.DesignRepoError, "^no-design-repo: tst-meta/.prayog/programme.json lists no "
                                                        "solution-design repo"):
            pm.design_repo(self.api)
        (refusal,) = contract_gate.gate(ID, "initiative", self.api, "contract")
        self.assertTrue(refusal.startswith("solution-unchecked: no-design-repo:"), refusal)
        programme(self.meta, {"tst-design": "solution-design", "tst-design-2": "solution-design"})
        with self.assertRaisesRegex(pm.DesignRepoError, "lists 2 solution-design repos"):
            pm.design_repo(self.api)
        self.assertEqual(pm.design_name(self.api), None)
        programme(self.meta, {"tst-design": "solution-design"})
        self.assertEqual(pm.design_repo(self.api), self.design.resolve())
        self.assertEqual(pm.design_repo(self.design), self.design.resolve())

    def test_an_api_contract_carries_its_spec_in_any_format(self):
        """#219: an api or event contract carries its machine-readable spec, in the format the team uses (OpenAPI,
        protobuf, a frame layout); the check reads no format and runs nothing. A library has no spec."""
        p = self.api / f"contracts/{ID}-CTR-01/v2/contract.md"
        lint = lambda: self.codes(contract_lint.lint(p))
        self.assertEqual(lint(), [])
        proto = p.parent / "frame.proto"
        proto.write_text('syntax = "proto3";\nmessage Bought { string id = 1; }\n')
        p.write_text(p.read_text().replace("v2/openapi.json", "v2/frame.proto"))
        self.assertEqual(lint(), [])                                          # protobuf is a spec like any other
        p.write_text(p.read_text().replace("v2/frame.proto", "v2/gone.proto"))
        self.assertIn("missing-spec", lint())                                 # the named spec is in the repo
        p = self.write(2, [field("bought.id"), field("bought.by"), field("bought.at")], False, spec=False)
        self.assertIn("missing-spec", lint())
        p.write_text(p.read_text().replace('"type": "api"', '"type": "library"'))
        self.assertNotIn("missing-spec", lint())                              # a library is released, not specced

    def test_the_gate_holds_the_solution_envelope(self):
        self.write(2, [field("bought.id"), field("bought.by")], False, consumers=("tst-web", "tst-mobile"))
        self.assertIn("envelope-mismatch", self.codes(contract_gate.gate(ID, "initiative", self.api, "contract")))

    def test_a_version_the_solution_does_not_name_is_refused(self):
        """The signed solution is the only claim on a version: a contract it does not name is not provided here,
        and a contract file at its version that says another is an envelope mismatch."""
        gate = lambda **kw: self.codes(contract_gate.gate(ID, "initiative", self.api, "contract", **kw))
        self.assertIn("not-provided-here", gate(instance={"contract": "CTR-09"}))
        self.assertNotIn("envelope-mismatch", gate(instance={"contract": "CTR-01"}))
        self.env["version"] = 3                                  # the solution moved on to v3
        (self.design / "docs" / "solution" / f"{ID}.md").write_text(doc("write-solution", "author", "solution", {
            "item": ID, "contracts": [self.env], "order": ["tst-api", "tst-web"]}))
        self.assertIn("missing-artifact", gate())                 # v2 is not the version it names
        p = self.write(2, [field("bought.id"), field("bought.by"), field("bought.at")], False)
        (p.parent.parent / "v3").mkdir()
        (p.parent.parent / "v3" / "contract.md").write_text(p.read_text())
        self.assertIn("envelope-mismatch", gate())


    def test_the_previous_version_of_the_interface_may_come_from_another_item(self):
        import shutil
        old = self.api / "contracts" / f"{ID}-CTR-01" / "v1"
        other = self.api / "contracts" / "INIT-TST-000-CTR-02" / "v1"
        other.parent.mkdir(parents=True)
        shutil.move(str(old), str(other))  # v1 of the same api was written by an earlier item
        p = self.write(2, [field("bought.id")], False)
        self.assertTrue(any(e.startswith("mislabelled-breaking") for e in contract_lint.lint(p)))


    def test_compatibility_follows_the_rules_not_the_label(self):
        # a value added to a closed set breaks consumers that handle every value; marked extensible it does not
        self.write(1, [field("order.status", values=["placed", "paid"])], False)
        p = self.write(2, [field("order.status", values=["placed", "paid", "cancelled"])], False)
        self.assertTrue(any(e.startswith("mislabelled-breaking") and "closed set" in e for e in contract_lint.lint(p)))
        self.write(1, [field("order.status", values=["placed", "paid"], extensible=True)], False)
        p = self.write(2, [field("order.status", values=["placed", "paid", "cancelled"], extensible=True)], False)
        self.assertFalse(any(e.startswith("mislabelled-breaking") for e in contract_lint.lint(p)))
        self.write(1, [field("order.note")], False)
        p = self.write(2, [field("order.note", required=True)], False)
        self.assertTrue(any("made required" in e for e in contract_lint.lint(p)))

    def test_a_required_field_breaks_only_what_consumers_send(self):
        """A required field added to a response consumers only read breaks no one; added to a request (or with no
        direction stated) it breaks every consumer that does not send it."""
        self.write(1, [field("order.id")], False)
        p = self.write(2, [field("order.id"), field("order.total", required=True, **{"in": "response"})], False)
        self.assertFalse(any(e.startswith("mislabelled-breaking") for e in contract_lint.lint(p)))
        for where in ({"in": "request"}, {}):
            p = self.write(2, [field("order.id"), field("order.total", required=True, **where)], False)
            self.assertTrue(any("added as required" in e for e in contract_lint.lint(p)), where)
        p = self.write(2, [field("order.id"), field("order.total", **{"in": "reply"})], False)
        self.assertIn("bad-manifest", self.codes(contract_lint.lint(p)))

    def test_breaking_is_the_same_on_every_machine(self):
        """Breaking is computed from the fields alone: no installed tool changes the verdict."""
        import shutil
        self.write(1, [field("order.id")], False)
        p = self.write(2, [field("order.id"), field("order.note")], False)
        with mock.patch.object(shutil, "which", return_value="/usr/bin/oasdiff"):
            self.assertFalse(any(e.startswith("mislabelled-breaking") for e in contract_lint.lint(p)))

    def test_fields_are_typed_with_examples(self):
        p = self.write(2, ["bought.id"], False)
        self.assertIn("untyped-field", self.codes(contract_lint.lint(p)))


    def test_the_review_checks_each_consumers_real_use(self):
        rev = self.api / "docs" / "contracts" / ID / "CTR-01-review.md"
        self.assertNotIn("unchecked-consumer", self.codes(contract_review_lint.lint(rev)))
        text = rev.read_text()
        head, body = text.split("```json\n", 1)
        m = json.loads(body.split("\n```", 1)[0])
        m["consumers"][0]["evidence"] = None
        rev.write_text(head + "```json\n" + json.dumps(m) + "\n```\n")
        self.assertIn("unchecked-consumer", self.codes(contract_review_lint.lint(rev)))


if __name__ == "__main__":
    unittest.main()


class SpecWaves(unittest.TestCase):
    """a repo's waves declare the contracts the signed solution gives it."""

    def test_provides_and_needs_follow_the_solution(self):
        from prayog.rules.papers import spec as spec_lint
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            api, design = root / "tst-api", root / "tst-design"
            api.mkdir()
            programme(root / "tst-meta", {"tst-design": "solution-design", "tst-api": "service"})
            (design / "docs" / "solution").mkdir(parents=True)
            (design / "docs" / "solution" / f"{ID}.md").write_text(doc("write-solution", "author", "solution", {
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
        from prayog import manifest as pm
        tpl = "docs/contracts/{id}/{contract}-review.md"
        self.assertTrue(pm._instance_match(tpl, "docs/contracts/INIT-A-001/CTR-03-review.md", "INIT-A-001",
                                           {"contract": "CTR-03"}))
        self.assertFalse(pm._instance_match(tpl, "docs/contracts/INIT-A-001/CTR-02-review.md", "INIT-A-001",
                                            {"contract": "CTR-03"}))
