"""D5: no dead code under prayog/, no private call across modules, names hold, time is passed in."""
import ast
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PRAYOG = ROOT / "prayog"
NAME = re.compile(r"^test_[a-z0-9]+(?:_[a-z0-9_]+)?\.py$")
FORBIDDEN = re.compile(r"(^|_)(walk|step)(_|$)|20\d{2}|_\d{3}(_|$)", re.I)


def modules() -> list[Path]:
    return sorted(p for p in PRAYOG.glob("*.py") if p.name != "__init__.py")


def defined(path: Path) -> list[tuple[str, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = []
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            found.append((path.stem, node.name))
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, ast.FunctionDef) and not item.name.startswith("__"):
                    found.append((path.stem, f"{node.name}.{item.name}"))
    return found


def loads(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            found.add(node.id)
        elif isinstance(node, ast.Attribute):
            found.add(node.attr)
    return found


def tests_loads() -> set[str]:
    found = set()
    for path in (ROOT / "tests").rglob("*.py"):
        found |= loads(path)
    return found


class DeadCode(unittest.TestCase):
    def test_every_function_under_prayog_is_used_by_prayog(self):
        used = set()
        for path in modules():
            used |= loads(path)
        test_used = tests_loads()
        unused = []
        only_tests = []
        for path in modules():
            for mod, name in defined(path):
                short = name.split(".")[-1]
                if short in used:
                    continue
                if short in test_used:
                    only_tests.append(f"{mod}.{name}")
                else:
                    unused.append(f"{mod}.{name}")
        self.assertEqual(unused, [], unused)
        self.assertEqual(only_tests, [], only_tests)

    def test_no_module_calls_a_private_function_of_another(self):
        faults = []
        for path in modules():
            tree = ast.parse(path.read_text(encoding="utf-8"))
            aliases = {}
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom) and node.module and node.module.startswith("prayog"):
                    for alias in node.names:
                        aliases[alias.asname or alias.name] = alias.name
                elif isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.startswith("prayog"):
                            aliases[alias.asname or alias.name.split(".")[-1]] = alias.name.split(".")[-1]
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute) and node.attr.startswith("_") and not node.attr.startswith("__"):
                    if isinstance(node.value, ast.Name) and node.value.id in aliases:
                        faults.append(f"{path.name} calls {aliases[node.value.id]}.{node.attr}")
                    if isinstance(node.value, ast.Attribute) and node.value.attr in aliases:
                        faults.append(f"{path.name} calls {node.value.attr}.{node.attr}")
        self.assertEqual(faults, [], faults)

    def test_each_test_file_follows_the_name_rule(self):
        files = sorted((ROOT / "tests").glob("test_*.py"))
        self.assertTrue(files)
        for path in files:
            with self.subTest(name=path.name):
                self.assertRegex(path.name, NAME)
                self.assertIsNone(FORBIDDEN.search(path.stem), path.name)

    def test_time_is_passed_in_and_not_waited_for(self):
        for path in (ROOT / "tests").rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    func = node.func
                    if isinstance(func, ast.Attribute) and func.attr == "sleep":
                        self.fail(f"{path.name} waits with sleep")
                    if isinstance(func, ast.Name) and func.id == "sleep":
                        self.fail(f"{path.name} waits with sleep")
        record = (PRAYOG / "record.py").read_text(encoding="utf-8")
        self.assertRegex(record, r"def write\([^)]*\bnow\b")
        write_body = record.split("def write", 1)[1].split("def run", 1)[0]
        self.assertNotIn("datetime.now", write_body)


if __name__ == "__main__":
    unittest.main()
