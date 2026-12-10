"""/map-impact's check (#192): citations read back with git, outs are searched again, harness never counts."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import impact_lint  # noqa: E402

ID = "INIT-TST-001"


def git(repo, *a):
    return subprocess.run(["git", "-C", str(repo), *a], check=True, capture_output=True, text=True).stdout.strip()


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
QUESTIONS = ("# Questions\n\n## Q1 of 1 — Is tst-analytics in?\n\n- question: Is it in?\n- blocks: true\n"
             "- kind: impact\n- options:\n  - A: in\n  - B: out\n- answer:\n")


class ImpactLint(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.meta, _ = repo(root, "tst-meta", {"README.md": "meta"})
        _, self.api = repo(root, "tst-api", {"src/items.py": "def bought(i):\n    bus.emit(\"item.bought\", i)\n",
                                             ".claude/skills/x/SKILL.md": "item.bought everywhere\n"})
        _, self.an = repo(root, "tst-analytics", {"src/counters.py": "@subscribe(\"item.*\")\ndef count(e): pass\n"})

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, rows, questions=True, sources=("workspace",)):
        d = self.meta / "docs" / "impact"
        d.mkdir(parents=True, exist_ok=True)
        m = {"item": ID, "sources": list(sources), "repos": rows,
             "handoff": {"stage": "map-impact", "outcome": "pass", "next": "write-solution"}}
        (d / f"{ID}.md").write_text(STAMP + "# Impact\n\n## manifest\n\n```json\n" + json.dumps(m) + "\n```\n")
        if questions:
            (d / f"{ID}-questions.md").write_text(QUESTIONS)
        return d / f"{ID}.md"

    def api_in(self, quote='bus.emit("item.bought"', line=2, path="src/items.py"):
        return {"repo": "tst-api", "verdict": "in", "why": "REQ-03",
                "evidence": [{"source": "workspace", "at": f"tst-api@{self.api}", "path": path, "line": line,
                              "quote": quote}]}

    def codes(self, p):
        return [e.split(":")[0] for e in impact_lint.lint(p) if not e.startswith("bad-stamp")]

    def test_a_good_map_passes(self):
        p = self.write([self.api_in(), {"repo": "tst-analytics", "verdict": "maybe", "why": "item.*", "q": "Q1",
                                        "evidence": [{"source": "workspace", "at": f"tst-analytics@{self.an}",
                                                      "path": "src/counters.py", "line": 1,
                                                      "quote": '@subscribe("item.*")'}]}])
        self.assertEqual(self.codes(p), [])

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
        p = self.write([self.api_in(), {"repo": "tst-analytics", "verdict": "maybe", "why": "item.*", "q": "Q1",
                                        "evidence": [{"source": "workspace", "at": f"tst-analytics@{self.an}",
                                                      "path": "src/counters.py", "line": 1,
                                                      "quote": '@subscribe("item.*")'}]}], questions=False)
        self.assertIn("unasked-maybe", self.codes(p))

    def test_no_code_access_is_refused(self):
        p = self.write([self.api_in()], sources=("catalog",))
        self.assertIn("no-code-access", self.codes(p))


if __name__ == "__main__":
    unittest.main()
