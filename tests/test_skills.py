"""Rules every skill must keep, whatever it says."""
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from prayog import formats  # noqa: E402

SKILLS = sorted((ROOT / "skills").glob("*/SKILL.md"))


class Skills(unittest.TestCase):
    def test_there_are_skills(self):
        self.assertTrue(SKILLS)

    def test_header_names_the_folder(self):
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", text)
            self.assertIsNotNone(m, f"{path}: header must be name then description")
            self.assertEqual(m.group(1), path.parent.name)
            self.assertLessEqual(len(m.group(2)), 1024)

    def test_no_skill_calls_gh(self):
        """Skills reach GitHub only through a named capability, never the gh program."""
        for path in SKILLS:
            for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                self.assertIsNone(re.search(r"(^|[\s`(])gh(\s|`|$)", line), f"{path}:{n} mentions gh")

    def test_no_skill_restates_an_attribute(self):
        """Attributes live once, in the format. A skill points at the checklist instead."""
        ids = [a["id"] for name in formats.names() for a in formats.load(name)["attribute"]]
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            for ident in ids:
                self.assertNotIn(ident, text, f"{path} names {ident}")

    def test_no_skill_names_a_paper_path(self):
        """Paths live once, in the format. A skill asks the command where a paper goes."""
        parts: set[str] = set()
        for name in formats.names():
            path = formats.load(name)["path"]
            parts.add(path.split("{")[0])                      # the folder, such as items/
            parts.add(path.rsplit("/", 1)[-1].replace("{of}-", ""))  # the file, such as prd.md
        for path in SKILLS:
            text = path.read_text(encoding="utf-8")
            for part in parts:
                self.assertNotIn(part, text, f"{path} names the path part {part!r}")

    def test_no_skill_names_a_server_or_an_installer(self):
        """A skill names a capability. Which server provides it is the programme's business."""
        for path in SKILLS:
            text = path.read_text(encoding="utf-8").lower()
            for word in ("mcp__", "graphiti", "codebase-memory", "github", "launchpad"):
                self.assertNotIn(word, text, f"{path} names {word}")

    def test_skills_stay_short(self):
        for path in SKILLS:
            self.assertLessEqual(len(path.read_text(encoding="utf-8").splitlines()), 120, path)


if __name__ == "__main__":
    unittest.main()
