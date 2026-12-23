"""/map-impact's check: citations read back with git, outs are searched again, harness never counts."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from prayog.rules.papers import impact as impact_lint

ID = "INIT-TST-001"


from support import git  # noqa: E402
def repo(root: Path, name: str, files: dict[str, str]) -> tuple[Path, str]:
    r = root / name
    r.mkdir()
    git(r, "init", "-q", "-b", "develop")
    for rel, text in files.items():
        (r / rel).parent.mkdir(parents=True, exist_ok=True)
        (r / rel).write_text(text)
    git(r, "add", "-A")
    git(r, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed")
    return r, git(r, "rev-parse", "HEAD")


STAMP = ("---\ncontract-version: 3\nskill: map-impact\nskill-version: 3.0.0-rc.9\nkind: initiative\n"
         "repo: o/tst-meta\nrole: tech-lead\nlane: solution\nact: author\nactor: nikd10x\nactor-type: human\n"
         "model: n/a\n---\n")
QUESTIONS = ("# Questions\n\n## Q1 — Is tst-analytics in? · round 1, 1 of 1\n\n- question: Is it in?\n- blocks: true\n"
             "- kind: impact\n- options:\n  - A: in\n  - B: out\n- answer:\n")


def with_estimate(path: Path, change) -> None:
    """Edit the paper's json manifest in place (an estimate added to it)."""
    import re as _re
    text = path.read_text(encoding="utf-8")
    m = _re.search(r"```json\n(.*?)\n```", text, _re.S)
    doc = json.loads(m.group(1))
    change(doc)
    path.write_text(text[:m.start(1)] + json.dumps(doc) + text[m.end(1):], encoding="utf-8")


class ImpactLint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta, _ = repo(root, "tst-meta", {"README.md": "meta",
                                               ".prayog/programme.json": '{"branches": {"integration": "develop"}}'})
        _, self.api = repo(root, "tst-api", {"src/items.py": "def bought(i):\n    bus.emit(\"item.bought\", i)\n",
                                             ".claude/skills/x/SKILL.md": "item.bought everywhere\n"})
        _, self.an = repo(root, "tst-analytics", {"src/counters.py": "@subscribe(\"item.*\")\ndef count(e): pass\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rows, questions=True, sources=("workspace",)):
        d = self.meta / "docs" / "impact"
        d.mkdir(parents=True, exist_ok=True)
        m = {"item": ID, "code_access": list(sources), "read": [], "repos": rows,
             "handoff": {"stage": "map-impact", "outcome": "pass"}}
        (d / f"{ID}.md").write_text(STAMP + "# Impact\n\n## manifest\n\n```json\n" + json.dumps(m) + "\n```\n")
        if questions:
            (d / f"{ID}-questions.md").write_text(QUESTIONS)
        return d / f"{ID}.md"

    def api_in(self, quote='bus.emit("item.bought"', line=2, path="src/items.py"):
        return {"repo": "tst-api", "verdict": "in", "why": "REQ-03", "link": "event",
                "evidence": [{"source": "workspace", "at": f"tst-api@{self.api}", "path": path, "line": line,
                              "quote": quote}]}

    def codes(self, p):
        return [e.split(":")[0] for e in impact_lint.lint(p) if not e.startswith("bad-stamp")]

    def test_a_good_map_passes(self):
        p = self.write([self.api_in(), {"repo": "tst-analytics", "verdict": "maybe", "why": "item.*", "q": "Q1", "link": "event",
                                        "evidence": [{"source": "workspace", "at": f"tst-analytics@{self.an}",
                                                      "path": "src/counters.py", "line": 1,
                                                      "quote": '@subscribe("item.*")'}]}])
        self.assertEqual(self.codes(p), [])

    def test_an_estimate_is_best_effort_and_well_formed(self):
        p = self.write([self.api_in()])
        with_estimate(p, lambda m: m.update(estimate={"weeks": 6, "calendar": "2027-W05–2027-W10"}))
        self.assertNotIn("malformed-weeks", self.codes(p))
        with_estimate(p, lambda m: m.update(estimate={"weeks": 1.5, "calendar": "2027-W10–2027-W05"}))
        self.assertEqual(self.codes(p).count("malformed-weeks"), 2)

    def test_a_made_up_citation_is_refused(self):
        p = self.write([self.api_in(quote='bus.emit("item.renamed"')])
        self.assertIn("unverified-evidence", self.codes(p))

    def test_the_wildcard_out_from_the_lemon_walk_is_caught(self):
        p = self.write([self.api_in(), {"repo": "tst-analytics", "verdict": "out", "why": "nothing",
                                        "searched": ["item.bought", "item.*"]}])
        errs = impact_lint.lint(p)
        self.assertTrue(any(e.startswith("out-contradicted") and "item.*" in e for e in errs), errs)

    def test_an_out_must_say_what_it_searched(self):
        p = self.write([self.api_in(), {"repo": "tst-analytics", "verdict": "out", "why": "nothing"}])
        self.assertIn("unsearched-out", self.codes(p))

    def test_harness_files_never_count(self):
        p = self.write([self.api_in(quote="item.bought everywhere", line=1, path=".claude/skills/x/SKILL.md")])
        self.assertIn("harness-evidence", self.codes(p))

    def test_a_maybe_is_asked(self):
        p = self.write([self.api_in(), {"repo": "tst-analytics", "verdict": "maybe", "why": "item.*", "q": "Q1", "link": "event",
                                        "evidence": [{"source": "workspace", "at": f"tst-analytics@{self.an}",
                                                      "path": "src/counters.py", "line": 1,
                                                      "quote": '@subscribe("item.*")'}]}], questions=False)
        self.assertIn("unasked-maybe", self.codes(p))

    def test_no_code_access_is_refused(self):
        p = self.write([self.api_in()], sources=("catalog",))
        self.assertIn("no-code-access", self.codes(p))


    def test_every_catalog_repo_has_a_row_and_a_link(self):
        (self.meta / ".prayog" / "programme.json").write_text(json.dumps({"branches": {"integration": "develop"}, "repos": {
            "tst-meta": {"role": "meta", "status": "live"}, "tst-api": {"role": "service", "status": "live"},
            "tst-billing": {"role": "service", "status": "live"}, "tst-old": {"role": "service", "status": "archived"}}}))
        row = self.api_in()
        del row["link"]
        errs = impact_lint.lint(self.write([row]))
        self.assertEqual(sorted(set(self.codes(self.write([row])))), ["missing-link", "unmapped-repo"])
        self.assertEqual([e.split(":")[1].split()[0] for e in errs if e.startswith("unmapped-repo")], ["tst-billing"])

    def test_an_archived_repo_is_no_target(self):
        self.test_every_catalog_repo_has_a_row_and_a_link()  # writes programme.json with tst-old archived
        old = {**self.api_in(), "repo": "tst-old"}
        self.assertIn("archived-repo", self.codes(self.write([self.api_in(), old])))
        self.assertNotIn("archived-repo", self.codes(self.write([self.api_in(), {**old, "verdict": "out", "searched": ["x"]}])))

    def test_an_unreadable_repo_is_a_called_out_maybe(self):
        legacy = {"repo": "tst-legacy", "verdict": "out", "why": "catalog", "access": "catalog-only"}
        self.assertIn("bad-access", self.codes(self.write([self.api_in(), legacy])))
        legacy.update(verdict="maybe", q="Q1", link="call")
        d = self.meta / "docs" / "impact"
        p = self.write([self.api_in(), legacy])
        text = p.read_text().replace('"repos"', '"callouts": [{"source": "code", "what": "tst-legacy is not readable"}], "repos"')
        p.write_text(text)
        self.assertNotIn("bad-access", self.codes(p))


if __name__ == "__main__":
    unittest.main()
