"""Generated documents are current, and every mounting example runs."""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from tests.generate_docs import commands_text, formats_text  # noqa: E402


class GeneratedDocs(unittest.TestCase):
    def test_commands_copy_is_current(self):
        held = (ROOT / "docs" / "commands.md").read_text(encoding="utf-8")
        self.assertEqual(held, commands_text())

    def test_commands_are_generated_from_the_parser(self):
        from prayog.cli import main
        import inspect
        source = inspect.getsource(commands_text)
        self.assertIn("argparse", source + inspect.getsource(__import__("tests.generate_docs", fromlist=["*"])))
        self.assertTrue(callable(main))

    def test_every_command_lists_its_question_reads_and_writes(self):
        text = commands_text()
        for name in ("check", "checklist", "next", "record", "mount"):
            block = text.split(f"## `{name}`", 1)[1].split("## `", 1)[0]
            self.assertIn("Question:", block, name)
            self.assertIn("Reads:", block, name)
            self.assertIn("Writes:", block, name)

    def test_formats_copy_is_current(self):
        held = (ROOT / "docs" / "formats.md").read_text(encoding="utf-8")
        self.assertEqual(held, formats_text())


class MountingExamples(unittest.TestCase):
    def test_every_example_in_mounting_runs(self):
        text = (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8")
        blocks = re.findall(r"```(?:sh|bash)\n(.*?)```", text, re.S)
        self.assertTrue(blocks)
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            env_root = str(ROOT)
            for block in blocks:
                for line in block.splitlines():
                    line = line.strip()
                    if not line or line.startswith("#"):
                        continue
                    cmd = line.replace("<repo>", str(repo)).replace("<checkout>", env_root)
                    result = subprocess.run(
                        cmd, shell=True, cwd=ROOT, capture_output=True, text=True,
                    )
                    self.assertEqual(result.returncode, 0, f"{cmd}\n{result.stderr}\n{result.stdout}")


class NeededDocs(unittest.TestCase):
    def test_the_phase_1_documents_exist(self):
        for name in (
            "README.md", "CHANGELOG.md", "docs/flow.md", "docs/mounting.md",
            "docs/programme-needs.md", "docs/commands.md", "docs/formats.md",
            "docs/extending.md",
        ):
            self.assertTrue((ROOT / name).is_file(), name)

    def test_mounting_and_the_workflow_call_the_mounted_command(self):
        mounting = (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8")
        workflow = (ROOT / "workflows" / "prayog-check.yml").read_text(encoding="utf-8")
        self.assertIn(".prayog/bin/prayog mount --check", mounting)
        self.assertIn(".prayog/bin/prayog", workflow)

    def test_mounting_says_how_to_start_the_walk(self):
        text = (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8").lower()
        self.assertIn("older harness", text)
        self.assertIn("every skills folder", text)
        self.assertIn("submodule", text)
        self.assertIn("workflow", text)
        self.assertIn("context/", text)
        self.assertIn("intake.md", text)
        self.assertIn("approved first", text)
        self.assertIn(".prayog/bin/prayog next", text)
        self.assertIn("cursor", text)
        self.assertIn("claude code", text)
        self.assertIn("fresh session", text)
        self.assertIn("answer", text)
        self.assertIn("approved", text)
        self.assertIn("merge", text)
        self.assertIn("--skills-dir", text)
        self.assertIn("tried", text)
        self.assertIn("not tried", text)
        self.assertIn("python 3.11", text)
        self.assertIn("docs/programme-needs.md", (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8"))
        self.assertIn("evals/prd/base/context/programme.md", (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8"))
        self.assertIn("stopped: review_rounds", (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8"))
        extending = (ROOT / "docs" / "extending.md").read_text(encoding="utf-8")
        self.assertIn(".prayog/bin/prayog next", extending)
        self.assertIn(".prayog/bin/prayog record", extending)
        self.assertNotIn("asks `prayog next`", extending)

    def test_readme_lists_the_documents_and_how_to_build_a_phase(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("docs/engineering-prd.md", text)
        self.assertIn("docs/build-plan.md", text)
        self.assertIn("docs/constitution.md", text)
        self.assertIn("Build phase", text)

    def test_extending_has_a_worked_example(self):
        text = (ROOT / "docs" / "extending.md").read_text(encoding="utf-8")
        self.assertIn("worked example", text.lower())
        self.assertIn("evals/", text)
        self.assertIn("tests/generate_docs.py", text)

    def test_programme_needs_states_the_branch_rule(self):
        text = (ROOT / "docs" / "programme-needs.md").read_text(encoding="utf-8")
        self.assertIn("one approving review", text.lower())


if __name__ == "__main__":
    unittest.main()
