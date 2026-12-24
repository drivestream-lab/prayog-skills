"""Constitution rules that can already pass in phase 0, and the command list."""
import ast
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog.cli import main  # noqa: E402

PHASE_0_COMMANDS = {"check", "checklist"}
COMMAND_MODULES = {"check": "checker.py", "checklist": "checklist.py"}
NETWORK_MODULES = {
    "socket", "ssl", "urllib", "urllib.request", "http", "http.client",
    "ftplib", "smtplib", "imaplib", "poplib", "xmlrpc", "xmlrpc.client",
}


def prayog_modules() -> list[Path]:
    return sorted((ROOT / "prayog").glob("*.py"))


def imported_names(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    names = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            names.update(alias.name.split(".")[0] for alias in node.names)
            names.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            names.add(node.module.split(".")[0])
            names.add(node.module)
    return names


class BuiltInOnly(unittest.TestCase):
    def test_command_modules_import_only_the_built_in_library(self):
        allowed_local = {"prayog"}
        stdlib = set(sys.stdlib_module_names)
        for path in prayog_modules():
            for name in imported_names(path):
                top = name.split(".")[0]
                self.assertTrue(
                    top in stdlib or top in allowed_local,
                    f"{path.name} imports {name}, which is not built-in",
                )


class NoNetwork(unittest.TestCase):
    def test_no_command_module_imports_a_network_module(self):
        for path in prayog_modules():
            found = imported_names(path) & NETWORK_MODULES
            self.assertEqual(found, set(), f"{path.name} imports {sorted(found)}")


class CommandList(unittest.TestCase):
    def test_the_program_accepts_only_the_phase_0_commands(self):
        source = (ROOT / "prayog/cli.py").read_text(encoding="utf-8")
        self.assertIn('add_parser("check"', source)
        self.assertIn('add_parser("checklist"', source)
        for banned in ("path", "codes", "next", "record", "mount", "board", "wave", "learn"):
            self.assertNotIn(f'add_parser("{banned}"', source)

    def test_each_command_has_its_own_module(self):
        for command, module in COMMAND_MODULES.items():
            self.assertTrue((ROOT / "prayog" / module).is_file(), f"{command} has no module {module}")

    def test_cli_holds_no_check_or_checklist_logic(self):
        source = (ROOT / "prayog/cli.py").read_text(encoding="utf-8")
        self.assertNotIn("checker.check", source)
        self.assertNotIn("formats.load", source)


class ThreeDoors(unittest.TestCase):
    def test_the_cursor_copy_equals_the_constitution(self):
        constitution = (ROOT / "docs/constitution.md").read_text(encoding="utf-8")
        cursor = (ROOT / ".cursor/rules/constitution.mdc").read_text(encoding="utf-8")
        body = cursor[cursor.find("# Constitution of prayog-skills"):]
        self.assertEqual(constitution.strip(), body.strip())

    def test_claude_and_agents_hold_only_the_pointer(self):
        self.assertEqual((ROOT / "CLAUDE.md").read_text(encoding="utf-8").strip(), "@docs/constitution.md")
        self.assertEqual(
            (ROOT / "AGENTS.md").read_text(encoding="utf-8").strip(),
            "Read and follow docs/constitution.md before doing anything in this repository.",
        )


class HelpDoesNotOfferOtherCommands(unittest.TestCase):
    def test_unknown_command_is_refused_by_the_parser(self):
        with self.assertRaises(SystemExit) as caught:
            main(["path", "prd", "INIT-LIB-001"])
        self.assertNotEqual(caught.exception.code, 0)


if __name__ == "__main__":
    unittest.main()
