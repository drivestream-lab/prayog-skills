"""Rules of the constitution that hold for the command, whatever it does."""
import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import cli  # noqa: E402

MODULES = sorted((ROOT / "prayog").glob("*.py"))
# Section 7 of docs/engineering-prd.md. A ninth needs the PRD changed first.
ALLOWED = {"mount", "next", "check", "checklist", "record", "board", "wave", "learn"}
BUILT_SO_FAR = {"check", "checklist"}
NETWORK = {"socket", "ssl", "http", "urllib", "ftplib", "smtplib", "poplib", "imaplib",
           "telnetlib", "xmlrpc", "socketserver", "asyncio", "webbrowser"}


def imported(path: Path) -> set[str]:
    names: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split(".")[0])
    return names


class Command(unittest.TestCase):
    def test_only_the_built_in_library(self):
        for path in MODULES:
            for name in imported(path) - {"prayog", "__future__"}:
                self.assertIn(name, sys.stdlib_module_names, f"{path.name} imports {name}")

    def test_no_module_can_open_a_network_connection(self):
        for path in MODULES:
            self.assertEqual(imported(path) & NETWORK, set(), path.name)

    def test_commands_are_the_ones_the_prd_lists(self):
        self.assertEqual(set(cli.commands()), BUILT_SO_FAR)
        self.assertLessEqual(BUILT_SO_FAR, ALLOWED)

    def test_cli_holds_no_rules(self):
        """cli.py reads arguments and sets exit codes. It never opens a paper or a format itself."""
        text = (ROOT / "prayog" / "cli.py").read_text(encoding="utf-8")
        for word in ("tomllib", "re.compile", "open("):
            self.assertNotIn(word, text)


class Doors(unittest.TestCase):
    """The constitution has one home. Each coding tool's file leads to it."""

    TEXT = (ROOT / "docs" / "constitution.md").read_text(encoding="utf-8")

    def test_cursor_rule_carries_the_same_text(self):
        rule = (ROOT / ".cursor" / "rules" / "constitution.mdc").read_text(encoding="utf-8")
        self.assertTrue(rule.startswith("---\n"))
        self.assertIn("alwaysApply: true", rule.split("---")[1])
        self.assertTrue(rule.endswith(self.TEXT), "copy docs/constitution.md into the Cursor rule again")

    def test_claude_file_is_only_the_pointer(self):
        self.assertEqual((ROOT / "CLAUDE.md").read_text(encoding="utf-8").strip(), "@docs/constitution.md")

    def test_agents_file_is_one_line_naming_the_constitution(self):
        lines = (ROOT / "AGENTS.md").read_text(encoding="utf-8").strip().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertIn("docs/constitution.md", lines[0])


if __name__ == "__main__":
    unittest.main()
