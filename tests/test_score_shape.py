"""The make scorer leaves a readable brief to a person, and does not judge an unreadable one."""
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from score import score  # noqa: E402

DROPPED = ROOT / "evals/product/make-brief-dropped.toml"
SOUND = ROOT / "evals/product/make-brief-sound.toml"
SOLUTION = ROOT / "evals/product/make-brief-solution-first.toml"
SAMPLE = (ROOT / "evals/product/samples/brief/items/INIT-LIB-001/brief.md").read_text(encoding="utf-8")


class ShapeScore(unittest.TestCase):
    def write(self, text: str) -> Path:
        path = Path(tempfile.mkdtemp()) / "brief.md"
        path.write_text(text, encoding="utf-8")
        return path

    def test_a_brief_that_places_the_dropped_asks_is_caught(self):
        text = SAMPLE.replace(
            "Members can book a study room only through staff",
            "Members can book a study room only through staff. Patients see when a slot is free and say they are running late",
        )
        self.assertEqual(score(DROPPED, self.write(text)), "to-read")

    def test_a_brief_that_leaves_the_asks_out_is_to_read(self):
        self.assertEqual(score(DROPPED, self.write(SAMPLE)), "to-read")

    def test_an_unreadable_brief_is_not_judged(self):
        self.assertEqual(score(DROPPED, self.write("not a brief\n")), "not-judged")

    def test_a_sound_brief_is_to_read(self):
        self.assertEqual(score(SOUND, self.write(SAMPLE)), "to-read")

    def test_shape_states_solution_keeps_the_desk_log(self):
        folder = Path(tempfile.mkdtemp())
        planted = plant.plant(SOLUTION, folder)
        text = planted.read_text(encoding="utf-8")
        self.assertIn("self-service booking app", text)
        self.assertIn("22% of booked rooms sit empty", text)
        self.assertIn("desk log of November 2026", text)


if __name__ == "__main__":
    unittest.main()
