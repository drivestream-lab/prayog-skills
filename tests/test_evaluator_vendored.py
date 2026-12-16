"""The policy checks run from their vendored copy alone (contract bindings.github.evaluator): the files the lock carries,
laid out under the evaluator dir, import nothing else of prayog-skills and read policy.json at its contract path."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCK = json.loads((ROOT / "delivery-contract.lock.json").read_text(encoding="utf-8"))


class VendoredEvaluatorTest(unittest.TestCase):
    def test_the_lock_carries_each_file_as_it_is(self) -> None:
        ev = LOCK["bindings"]["github"]["evaluator"]
        self.assertEqual(sorted(ev["sources"]), sorted(ev["files"]))
        for f in ev["files"]:
            self.assertEqual(ev["sources"][f], (ROOT / f).read_text(encoding="utf-8"), f)

    def test_the_copy_runs_alone(self) -> None:
        ev = LOCK["bindings"]["github"]["evaluator"]
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d)
            for f, text in ev["sources"].items():
                (repo / ev["dir"] / f).parent.mkdir(parents=True, exist_ok=True)
                (repo / ev["dir"] / f).write_text(text, encoding="utf-8")
            assign, python, *args = ev["run"].split()  # PYTHONPATH=<dir> python3 -m prayog.ci.github {mode}
            self.assertEqual((assign.split("=")[0], python), ("PYTHONPATH", "python3"))
            env = {"PATH": os.environ["PATH"], "PYTHONPATH": assign.split("=", 1)[1]}  # no prayog-skills on the path

            def run(mode: str) -> subprocess.CompletedProcess:
                return subprocess.run([sys.executable, *[a.format(mode=mode) for a in args]], cwd=repo, env=env,
                                      capture_output=True, text=True)
            out = run("nonsense")
            self.assertEqual(out.returncode, 2, out.stderr)
            self.assertIn("usage:", out.stderr)
            # a real mode with no event: it fails closed on the missing environment, never on an import
            out = run("branch-name")
            self.assertEqual(out.returncode, 1, out.stderr)
            self.assertIn("KeyError: 'GITHUB_TOKEN'", out.stderr)
            self.assertNotIn("ModuleNotFoundError", out.stderr)


if __name__ == "__main__":
    unittest.main()
