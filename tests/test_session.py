"""Session modes (docs/governor.md): attended vs governed, declared by PRAYOG_GOVERNOR; a governed run reads the
forge only where the governor declares it, and every read it cannot make is NOT CHECKED HERE, never a pass."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from prayog import manifest as pm  # noqa: E402
from prayog import session  # noqa: E402
from prayog.commands import stamp  # noqa: E402
from prayog.facts import forge, teams  # noqa: E402
from prayog.facts import pr as pr_facts  # noqa: E402

GOVERNED = {"PRAYOG_GOVERNOR": "gov", "PRAYOG_ON_BEHALF_OF": "lena", "PRAYOG_MODEL": "m-1"}
LANE = ROOT / "tests" / "fixtures" / "build-lane"
SHOP = "INIT-SHOP-012"


def git(repo: Path, *a: str) -> str:
    return subprocess.run(["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.com", *a],
                          capture_output=True, text=True, check=True).stdout.strip()


class ModeTest(unittest.TestCase):
    def test_declared_never_guessed(self) -> None:
        self.assertEqual((session.mode({}), session.forge({})), ("attended", "gh"))
        self.assertEqual((session.mode(GOVERNED), session.forge(GOVERNED)), ("governed", "none"))
        self.assertEqual(session.forge(GOVERNED | {"PRAYOG_FORGE": "gh"}), "gh")
        # an agent runtime alone is an attended session: who steers is declared, not inferred from the runtime
        self.assertEqual(session.mode({"CLAUDECODE": "1"}), "attended")
        self.assertEqual(session.forge({"PRAYOG_FORGE": "none"}), "gh")  # attended reads the session's gh

    def test_a_governed_run_names_its_person_and_model(self) -> None:
        self.assertEqual(session.problems(GOVERNED), [])
        bare = {"PRAYOG_GOVERNOR": "gov"}
        self.assertEqual([p.split(" ")[0] for p in session.problems(bare)], ["PRAYOG_ON_BEHALF_OF", "PRAYOG_MODEL"])
        self.assertIn("PRAYOG_FORGE is 'yes'", session.problems(GOVERNED | {"PRAYOG_FORGE": "yes"})[0])
        self.assertEqual(session.problems({"PRAYOG_FORGE": "yes"}), [])  # attended: not read


class StampTest(unittest.TestCase):
    def test_governed_stamp_comes_from_the_governor(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            st, problem = stamp.identity(Path(d), None, GOVERNED | {"CLAUDECODE": "1"})
            self.assertIsNone(problem)
            self.assertEqual(st, {"actor": "claude-code", "actor-type": "agent", "on-behalf-of": "lena",
                                  "model": "m-1"})
            st, problem = stamp.identity(Path(d), None, {"PRAYOG_GOVERNOR": "gov"})
            self.assertEqual(st, {})
            self.assertIn("PRAYOG_ON_BEHALF_OF is not set", problem)

    def test_governed_person_never_comes_from_git_or_gh(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(["git", "init", "-q", d], check=True)
            subprocess.run(["git", "-C", d, "config", "user.name", "someone-else"], check=True)
            self.assertEqual(session.person(Path(d), {"PRAYOG_GOVERNOR": "gov"}), ("", ""))
            self.assertEqual(session.person(Path(d), {"PRAYOG_GOVERNOR": "gov", "PATH": ""}), ("", ""))


class NoForgeTest(unittest.TestCase):
    """a governed run without PRAYOG_FORGE=gh never runs gh: a gh that records every call proves it."""

    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        bin_dir = self.tmp / "bin"
        bin_dir.mkdir()
        self.calls = self.tmp / "gh-calls"
        (bin_dir / "gh").write_text(f"#!/bin/sh\necho \"$@\" >> '{self.calls}'\necho '[]'\n")
        (bin_dir / "gh").chmod(0o755)
        self.env = {**os.environ, "PATH": f"{bin_dir}{os.pathsep}{os.environ['PATH']}", **GOVERNED}
        for v in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT", "PRAYOG_FORGE"):
            self.env.pop(v, None)
        self.repo = self.tmp / "shop-api"
        shutil.copytree(LANE / "base" / "shop-api", self.repo)
        git(self.repo, "init", "-q")
        git(self.repo, "remote", "add", "origin", "https://github.com/example-org/shop-api.git")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "base")

    def run_prayog(self, *a: str, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), *a], capture_output=True, text=True,
                              cwd=self.repo, env=env or self.env)

    def assert_no_gh(self) -> None:
        self.assertFalse(self.calls.exists(), self.calls.read_text() if self.calls.exists() else "")

    def test_the_seam_refuses_to_run_gh(self) -> None:
        with mock.patch.dict(os.environ, self.env, clear=True):
            self.assertIsNone(forge.gh("api", "user", cwd=self.repo))
            self.assertIsNone(pr_facts.view(self.repo, 1))
            with self.assertRaises(teams.TeamsUnreadable) as e:
                teams.members("org", "team", self.repo)
            self.assertIn("this session reads no forge (governed by gov", str(e.exception))
            self.assertEqual(pm.open_pr(self.repo)[0], None)
            self.assertIn("this session reads no forge", pm.open_pr(self.repo)[1])
        self.assert_no_gh()
        with mock.patch.dict(os.environ, self.env | {"PRAYOG_FORGE": "gh"}, clear=True):
            self.assertIsNotNone(forge.gh("api", "user", cwd=self.repo))  # declared: the read runs
        self.assertTrue(self.calls.exists())

    def test_paper_checks_run_with_no_forge(self) -> None:
        out = self.run_prayog("check", "build-task", SHOP)
        self.assertNotEqual(out.returncode, pm.HELD_EXIT, out.stdout)
        self.assertIn(f"NOT CHECKED HERE  whether {SHOP} is held", out.stdout)
        unchecked = json.loads(self.run_prayog("check", "build-task", SHOP, "--json").stdout)["unchecked"]
        self.assertTrue(unchecked[0].startswith(f"whether {SHOP} is held"), unchecked)
        self.assert_no_gh()

    def test_a_receipt_with_no_forge_is_unchecked_never_a_pass(self) -> None:
        out = self.run_prayog("receipt", "spec", SHOP, "--kind", "initiative")
        self.assertEqual(out.returncode, pm.UNCHECKED_EXIT, out.stdout + out.stderr)
        self.assertIn("NOT CHECKED HERE  the spec receipt", out.stdout)
        self.assertIn("UNCHECKED  spec receipt", out.stdout)
        self.assertNotIn("PASS", out.stdout)
        self.assert_no_gh()

    def test_the_task_gate_with_no_forge_names_the_way_in(self) -> None:
        out = self.run_prayog("gate", "task", str(self.repo), SHOP)
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("this session reads no forge", out.stdout)
        self.assertIn("--pr-json", out.stdout)
        self.assert_no_gh()

    def test_session_command(self) -> None:
        out = self.run_prayog("session", "--json")
        d = json.loads(out.stdout)
        self.assertEqual((out.returncode, d["mode"], d["governor"], d["person"], d["forge"]),
                         (0, "governed", "gov", "lena", "none"))
        self.assertEqual(d["stamp"]["on-behalf-of"], "lena")
        out = self.run_prayog("session", env={k: v for k, v in self.env.items() if k != "PRAYOG_MODEL"})
        self.assertEqual(out.returncode, 1, out.stdout)
        self.assertIn("MISSING  PRAYOG_MODEL is not set", out.stdout)
        self.assert_no_gh()


if __name__ == "__main__":
    unittest.main()
