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


ENTRIES = (
    ("cli", "main"),
    ("checker", "run"),
    ("checklist", "run"),
    ("next", "run"),
    ("record", "run"),
    ("mount", "run"),
)


def functions_in(path: Path) -> dict[str, ast.FunctionDef]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    found = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            found[node.name] = node
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, ast.FunctionDef):
                    found[f"{node.name}.{item.name}"] = item
    return found


def imports_of(module: str) -> tuple[dict[str, str], dict[str, tuple[str, str]]]:
    modules_alias = {}
    names_alias = {}
    tree = ast.parse((PRAYOG / f"{module}.py").read_text(encoding="utf-8"))
    for item in ast.walk(tree):
        if isinstance(item, ast.ImportFrom) and item.module:
            if item.module == "prayog":
                for alias in item.names:
                    modules_alias[alias.asname or alias.name] = alias.name
            elif item.module.startswith("prayog."):
                owner = item.module.split(".", 1)[1]
                for alias in item.names:
                    names_alias[alias.asname or alias.name] = (owner, alias.name)
        elif isinstance(item, ast.Import):
            for alias in item.names:
                if alias.name.startswith("prayog."):
                    modules_alias[alias.asname or alias.name.split(".")[-1]] = alias.name.split(".")[-1]
    return modules_alias, names_alias


def calls_from(node: ast.AST, module: str, known: dict[str, set[str]]) -> set[tuple[str, str]]:
    found = set()
    modules_alias, names_alias = imports_of(module)
    methods = {}
    for owner, names in known.items():
        for name in names:
            short = name.split(".")[-1]
            methods.setdefault(short, []).append((owner, name))
    for item in ast.walk(node):
        if isinstance(item, ast.Name) and isinstance(item.ctx, ast.Load):
            if item.id in known.get(module, set()):
                found.add((module, item.id))
            if item.id in names_alias:
                found.add(names_alias[item.id])
        if isinstance(item, ast.Attribute):
            if isinstance(item.value, ast.Name) and item.value.id in modules_alias:
                other = modules_alias[item.value.id]
                if item.attr in known.get(other, set()):
                    found.add((other, item.attr))
            if item.attr in methods and len(methods[item.attr]) == 1:
                found.add(methods[item.attr][0])
            elif item.attr in known.get(module, set()):
                found.add((module, item.attr))
    return found


def module_tables(module: str, known: dict[str, set[str]]) -> dict[str, set[tuple[str, str]]]:
    tree = ast.parse((PRAYOG / f"{module}.py").read_text(encoding="utf-8"))
    held = {}
    for node in tree.body:
        if isinstance(node, ast.Assign):
            names = [target.id for target in node.targets if isinstance(target, ast.Name)]
            found = set()
            for item in ast.walk(node.value):
                if isinstance(item, ast.Name) and item.id in known.get(module, set()):
                    found.add((module, item.id))
            for name in names:
                held[name] = found
    return held


def reachable() -> set[tuple[str, str]]:
    known = {path.stem: set(functions_in(path)) for path in modules()}
    trees = {path.stem: functions_in(path) for path in modules()}
    tables = {path.stem: module_tables(path.stem, known) for path in modules()}
    seen = set()
    stack = list(ENTRIES)
    while stack:
        module, name = stack.pop()
        if (module, name) in seen or name not in trees.get(module, {}):
            continue
        seen.add((module, name))
        called = calls_from(trees[module][name], module, known)
        for item in ast.walk(trees[module][name]):
            if isinstance(item, ast.Name) and item.id in tables.get(module, {}):
                called |= tables[module][item.id]
        for dest in called:
            if dest not in seen:
                stack.append(dest)
    return seen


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

    def test_a_function_is_used_only_when_an_entry_point_reaches_it(self):
        reached = reachable()
        unused = []
        for path in modules():
            if path.stem == "__main__":
                continue
            for name in functions_in(path):
                if name.startswith("__") or name.endswith(".__init__"):
                    continue
                if (path.stem, name) not in reached:
                    unused.append(f"{path.stem}.{name}")
        self.assertEqual(unused, [], unused)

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
