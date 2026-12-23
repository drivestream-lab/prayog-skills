"""prayog board-bind: a programme whose setup recorded only the board's name still binds (walk 216, L13: B1)."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tests"))

from support import fake_gh  # noqa: E402

PROJECTS = {"projects": [{"number": 17, "title": "Acme Board", "url": "https://github.com/orgs/acme/projects/17",
                          "closed": False},
                         {"number": 3, "title": "Other", "url": "https://github.com/orgs/acme/projects/3",
                          "closed": False}]}


def meta(d: Path, board: dict) -> Path:
    repo = d / "acme-meta"
    (repo / ".prayog").mkdir(parents=True)
    (repo / ".prayog" / "programme.json").write_text(json.dumps({"org": "acme", "board": board}), encoding="utf-8")
    return repo


def bind(repo: Path, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "board-bind", "--repo", str(repo)],
                          capture_output=True, text=True, env={**os.environ, **(env or {})})


def lists(projects: dict) -> str:
    return (f"if args[:2] == ['project', 'list']:\n    print(json.dumps({projects!r}))\n"
            f"else:\n    sys.exit(1)\n")


class BoardBind(unittest.TestCase):
    def test_number_and_url_in_programme_json_bind_without_the_forge(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = meta(Path(d), {"name": "Acme Board", "number": 17, "url": "https://x/17"})
            r = bind(repo, fake_gh(Path(d), "sys.exit(1)"))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("BOUND  #17 https://x/17  (from programme.json)", r.stdout)

    def test_a_name_alone_binds_by_the_one_project_with_that_title(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = meta(Path(d), {"name": "Acme Board"})
            r = bind(repo, fake_gh(Path(d), lists(PROJECTS)))
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertIn("BOUND  #17 https://github.com/orgs/acme/projects/17  (from forge)", r.stdout)

    def test_no_or_several_projects_with_the_name_is_unbound(self) -> None:
        twice = {"projects": PROJECTS["projects"] + [dict(PROJECTS["projects"][0], number=18)]}
        for projects, want in (({"projects": []}, "0 open Projects"), (twice, "2 open Projects")):
            with self.subTest(want=want), tempfile.TemporaryDirectory() as d:
                repo = meta(Path(d), {"name": "Acme Board"})
                r = bind(repo, fake_gh(Path(d), lists(projects)))
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("unbound-board", r.stdout)
                self.assertIn(want, r.stdout)

    def test_no_board_at_all_is_unbound(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            r = bind(meta(Path(d), {}))
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("unbound-board: programme.json names no board", r.stdout)

    def test_a_session_that_reads_no_forge_says_not_checked(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            repo = meta(Path(d), {"name": "Acme Board"})
            r = bind(repo, {"PRAYOG_GOVERNOR": "test", "PRAYOG_FORGE": ""})
            self.assertEqual(r.returncode, 4, r.stdout)
            self.assertIn("NOT CHECKED HERE", r.stdout)


if __name__ == "__main__":
    unittest.main()
