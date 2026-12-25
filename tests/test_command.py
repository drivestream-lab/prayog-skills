"""Constitution tests that can already pass in phase 0."""
import ast
import io
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

COMMAND_MODULES = ("checker", "checklist", "next", "record", "mount")
NETWORK = {
    "socket", "ssl", "urllib", "http", "ftplib", "smtplib", "imaplib",
    "poplib", "telnetlib", "xmlrpc", "asyncio", "socketserver", "webbrowser",
}


def prayog_modules() -> list[Path]:
    return sorted((ROOT / "prayog").glob("*.py"))


class BuiltInOnly(unittest.TestCase):
    def test_only_built_in_modules_are_imported(self):
        allowed = set(sys.stdlib_module_names) | {"prayog"}
        for path in prayog_modules():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module.split(".")[0]]
                for name in names:
                    self.assertIn(name, allowed, f"{path.name} imports {name}")

    def test_no_network_module_is_imported(self):
        for path in prayog_modules():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = []
                if isinstance(node, ast.Import):
                    names = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.module:
                    names = [node.module.split(".")[0]]
                for name in names:
                    self.assertNotIn(name, NETWORK, f"{path.name} imports {name}")


class CommandList(unittest.TestCase):
    def run_cmd(self, argv) -> int:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            try:
                return main(argv)
            except SystemExit as err:
                return int(err.code)

    def test_phase_0_accepts_check_and_checklist_only(self):
        self.assertEqual(self.run_cmd(["check", str(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")]), 0)
        self.assertEqual(self.run_cmd(["checklist", "prd"]), 0)
        for name in ("path", "codes", "board", "wave", "learn", "doctor"):
            self.assertEqual(self.run_cmd([name]), 2, name)

    def test_accepted_commands_are_exactly_the_phase_list(self):
        result = subprocess.run(
            [sys.executable, "-m", "prayog", "-h"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONPATH": str(ROOT)},
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        listed = result.stdout
        self.assertIn("check", listed)
        self.assertIn("checklist", listed)
        self.assertIn("next", listed)
        self.assertIn("record", listed)
        self.assertIn("mount", listed)
        for name in ("board", "wave", "learn", "doctor", "path", "codes"):
            self.assertNotRegex(listed, rf"\b{name}\b")

    def test_one_module_per_command(self):
        for name in COMMAND_MODULES:
            self.assertTrue((ROOT / "prayog" / f"{name}.py").is_file(), name)
        cli = (ROOT / "prayog" / "cli.py").read_text(encoding="utf-8")
        self.assertNotIn("def header_field", cli)
        self.assertNotIn("tomllib", cli)
        self.assertNotIn("Is this paper well formed", cli)
        self.assertNotIn("What just happened?", cli)

    def test_code_contains_no_paper_or_skill_name(self):
        from prayog import formats
        names = list(formats.names())
        names += [formats.load(name)["skill"] for name in formats.names() if formats.load(name).get("skill") not in (None, "none")]
        for path in prayog_modules():
            text = path.read_text(encoding="utf-8")
            for name in names:
                self.assertNotRegex(text, rf"(?<![\w-]){name}(?![\w-])", f"{path.name} contains {name}")

    def test_code_contains_no_paper_path(self):
        needles = ("items/", "brief.md", "prd.md", "prd-review.md", "{id}", "{of}")
        for path in prayog_modules():
            text = path.read_text(encoding="utf-8")
            for needle in needles:
                self.assertNotIn(needle, text, f"{path.name} contains {needle}")

    def test_the_launcher_does_not_write_bytecode(self):
        text = (ROOT / "bin" / "prayog").read_text(encoding="utf-8")
        self.assertIn("PYTHONDONTWRITEBYTECODE", text)

    def test_the_launcher_runs_check(self):
        result = subprocess.run(
            [str(ROOT / "bin" / "prayog"), "check", str(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("pass", result.stdout)

    def test_the_launcher_refuses_python_older_than_3_11(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "python3"
            fake.write_text(
                f"#!{sys.executable}\n"
                "import os, sys\n"
                "if sys.argv[1:2] == ['-c'] and 'version_info' in sys.argv[2]:\n"
                "    raise SystemExit(1)\n"
                "os.execv(sys.executable, [sys.executable, *sys.argv[1:]])\n",
                encoding="utf-8",
            )
            fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
            env = {**os.environ, "PATH": tmp + os.pathsep + os.environ.get("PATH", "")}
            result = subprocess.run(
                [str(ROOT / "bin" / "prayog"), "check", str(ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md")],
                cwd=ROOT,
                capture_output=True,
                text=True,
                env=env,
            )
            self.assertEqual(result.returncode, 2, result.stderr)
            self.assertIn("3.11", result.stderr)


class ThreeDoors(unittest.TestCase):
    def test_cursor_copy_equals_the_constitution(self):
        constitution = (ROOT / "docs" / "constitution.md").read_text(encoding="utf-8")
        cursor = (ROOT / ".cursor" / "rules" / "constitution.mdc").read_text(encoding="utf-8")
        self.assertIn(constitution.strip(), cursor)

    def test_claude_and_agents_hold_the_pointer(self):
        claude = (ROOT / "CLAUDE.md").read_text(encoding="utf-8").strip()
        agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        self.assertEqual(claude, "@docs/constitution.md")
        self.assertIn("docs/constitution.md", agents)
        self.assertNotIn("Exit 0 pass", agents)


if __name__ == "__main__":
    unittest.main()
