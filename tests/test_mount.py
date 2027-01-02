"""mount places one release by role, never touches a paper, and --check catches a hand edit."""
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402


def run_mount(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(argv)
    return code, out.getvalue(), err.getvalue()


class MountByRole(unittest.TestCase):
    def test_meta_layout_and_the_launcher_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            code, out, err = run_mount(["mount", str(repo), "--role", "meta"])
            record = json.loads((repo / ".prayog" / "mount.json").read_text(encoding="utf-8"))
            release = json.loads((ROOT / "release.json").read_text(encoding="utf-8"))
            self.assertEqual(record["release"], release["release"])
            self.assertEqual(code, 0, err)
            self.assertTrue((repo / ".prayog" / "mount.json").is_file())
            self.assertTrue((repo / ".prayog" / "bin" / "prayog").is_file())
            self.assertTrue((repo / ".prayog" / "prayog" / "cli.py").is_file())
            self.assertTrue((repo / ".prayog" / "formats" / "brief.toml").is_file())
            self.assertTrue((repo / ".claude" / "skills" / "review-paper" / "SKILL.md").is_file())
            self.assertTrue((repo / ".github" / "workflows" / "prayog-check.yml").is_file())
            self.assertTrue((repo / "prayog.toml").is_file())
            self.assertTrue((repo / "items").is_dir())
            self.assertTrue((repo / "context").is_dir())
            self.assertTrue((repo / "runs").is_dir())
            result = subprocess.run(
                [str(repo / ".prayog" / "bin" / "prayog"), "checklist", "brief"],
                cwd=repo,
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_service_role_has_no_programme_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-rides"
            repo.mkdir()
            code, _, err = run_mount(["mount", str(repo), "--role", "service"])
            self.assertEqual(code, 0, err)
            self.assertFalse((repo / "prayog.toml").exists())
            self.assertTrue((repo / "items").is_dir())

    def test_mounting_twice_changes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            before = {
                str(p.relative_to(repo)): p.read_bytes()
                for p in repo.rglob("*") if p.is_file()
            }
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            after = {
                str(p.relative_to(repo)): p.read_bytes()
                for p in repo.rglob("*") if p.is_file()
            }
            self.assertEqual(before, after)

    def test_a_paper_is_never_touched(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            paper = repo / "items" / "INIT-LIB-001" / "brief.md"
            paper.parent.mkdir(parents=True)
            paper.write_text("keep me\n", encoding="utf-8")
            (repo / "prayog.toml").write_text("programme = \"LIB\"\n", encoding="utf-8")
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            self.assertEqual(paper.read_text(encoding="utf-8"), "keep me\n")
            self.assertEqual((repo / "prayog.toml").read_text(encoding="utf-8"), "programme = \"LIB\"\n")

    def test_a_hand_edit_is_caught(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            skill = repo / ".claude" / "skills" / "review-paper" / "SKILL.md"
            skill.write_text(skill.read_text(encoding="utf-8") + "\n# edited\n", encoding="utf-8")
            cwd = Path.cwd()
            try:
                os.chdir(repo)
                code, out, err = run_mount(["mount", "--check"])
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 1)
            self.assertIn("SKILL.md", out + err)

    def test_mount_does_not_commit(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            subprocess.run(["git", "init"], cwd=repo, check=True, capture_output=True)
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            log = subprocess.run(
                ["git", "log", "--oneline"], cwd=repo, capture_output=True, text=True,
            )
            self.assertEqual(log.stdout.strip(), "")

    def test_dry_run_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            code, out, err = run_mount(["mount", str(repo), "--role", "meta", "--dry-run", "--json"])
            self.assertEqual(code, 0, err)
            data = json.loads(out)
            self.assertTrue(data["files"])
            self.assertEqual(list(repo.iterdir()), [])

    def test_skills_dir_is_honoured(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            code, _, err = run_mount([
                "mount", str(repo), "--role", "meta", "--skills-dir", "skills",
            ])
            self.assertEqual(code, 0, err)
            self.assertTrue((repo / "skills" / "shape-item" / "SKILL.md").is_file())
            self.assertFalse((repo / ".claude" / "skills").exists())

    def test_an_empty_mount_record_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            (repo / ".prayog" / "mount.json").write_text("{}\n", encoding="utf-8")
            cwd = Path.cwd()
            try:
                os.chdir(repo)
                code, out, err = run_mount(["mount", "--check"])
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 2)
            self.assertIn("refused", err + out)

    def test_a_wrong_release_in_the_mount_record_fails_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            path = repo / ".prayog" / "mount.json"
            record = json.loads(path.read_text(encoding="utf-8"))
            record["release"] = "9.9.9"
            path.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            cwd = Path.cwd()
            try:
                os.chdir(repo)
                code, out, err = run_mount(["mount", "--check"])
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 1)
            text = out + err
            self.assertIn("9.9.9", text)
            self.assertIn("mount.json", text)
            self.assertIn("release.json", text)

    def test_a_missing_mounted_file_fails_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            (repo / ".prayog" / "formats" / "brief.toml").unlink()
            cwd = Path.cwd()
            try:
                os.chdir(repo)
                code, out, err = run_mount(["mount", "--check"])
            finally:
                os.chdir(cwd)
            self.assertEqual(code, 1)
            self.assertIn("brief.toml", out + err)

    def test_a_later_mount_removes_a_file_the_release_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            leftover = repo / ".claude" / "skills" / "shape-item" / "SKILL.md"
            self.assertTrue(leftover.is_file())
            record = json.loads((repo / ".prayog" / "mount.json").read_text())
            record["files"] = [row for row in record["files"] if "shape-item" not in row["path"]]
            # Pretend the previous release listed a file this release does not.
            ghost = repo / ".prayog" / "old-skill.md"
            ghost.write_text("gone\n", encoding="utf-8")
            record["files"].append({"path": ".prayog/old-skill.md", "sha256": "00"})
            (repo / ".prayog" / "mount.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
            code, out, err = run_mount(["mount", str(repo), "--role", "meta", "--dry-run"])
            self.assertEqual(code, 0, err)
            self.assertIn("remove", out)
            self.assertIn("old-skill.md", out)
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            self.assertFalse(ghost.exists())

    def test_changing_the_skills_dir_removes_the_old_skill_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            self.assertEqual(run_mount(["mount", str(repo), "--role", "meta"])[0], 0)
            old = repo / ".claude" / "skills" / "shape-item" / "SKILL.md"
            self.assertTrue(old.is_file())
            code, out, err = run_mount([
                "mount", str(repo), "--role", "meta", "--skills-dir", "skills", "--dry-run",
            ])
            self.assertEqual(code, 0, err)
            self.assertIn("remove", out)
            self.assertEqual(run_mount([
                "mount", str(repo), "--role", "meta", "--skills-dir", "skills",
            ])[0], 0)
            self.assertFalse(old.exists())
            self.assertTrue((repo / "skills" / "shape-item" / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
