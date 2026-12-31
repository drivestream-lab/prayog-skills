"""II-01 to II-05: the printed override, the walk guide, the sample PRD, the runner, and flow."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import run as plant  # noqa: E402
from prayog import checker  # noqa: E402

CLEAN_PRD = ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md"
REVIEW_PRD = ROOT / "evals/review/base/items/INIT-LIB-001/prd.md"
RUNNER = ROOT / "evals" / "run.py"

B01 = (
    "Every booking is held by one member, who may see it and cancel it. "
    "Staff at the Central desk may cancel or move any booking."
)
B07 = (
    "Only the member who booked confirms arrival, at the branch, "
    "from the start and before 15 minutes have passed."
)
R03_CAN = (
    "Confirm arrival from the start and before 15 minutes have passed. "
    "A booking still unconfirmed when 15 minutes have passed is released. "
    "After staff move a booking, RUL-10 says from when the 15 minutes run."
)
R03_OTHERWISE = (
    "When the member confirms once 15 minutes have passed, "
    "they are told the booking was released."
)
R06 = """### REQ-06 Staff book a room for a member
- **Who:** A staff member at the Central desk.
- **Can:** Book a free study room for a member who asks at the desk. The booking is held by that member. RUL-02, RUL-03, RUL-08, RUL-09 and RUL-11 hold.
- **Example:** A member with 0 upcoming bookings asks at the desk. A staff member books Room 4 for them on Friday 11:00 to 12:00. The member sees it under their bookings, and the booking record shows staff made it.
- **Otherwise:** When the room is taken or the member already holds 2 upcoming bookings, nothing is booked and the staff member is told why.
- **Expectation:** EXP-01
- **Affects:** Staff; the member who holds the booking; other members, who see the slot as taken.
"""

REVIEW = (
    '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 2\n'
    'verdict = "send-back"\nreviewer = "Reviewer"\n+++\n\n## Findings\n\n'
    "### FND-01 A requirement names no other party\n- **Attribute:** PRD-J03\n"
    '- **Weight:** must fix\n- **Quote:** "Staff."\n- **Why:** The member is missing.\n'
    "- **Status:** open\n"
)


def path_without_prayog() -> str:
    kept = []
    for part in os.environ.get("PATH", "").split(os.pathsep):
        if part and (Path(part) / "prayog").exists():
            continue
        kept.append(part)
    return os.pathsep.join(kept)


class OverridePath(unittest.TestCase):
    def test_the_printed_override_runs_in_a_mounted_folder_with_no_prayog_on_path(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "lib-meta"
            repo.mkdir()
            mount = subprocess.run(
                [str(ROOT / "bin" / "prayog"), "mount", str(repo), "--role", "meta"],
                cwd=ROOT, capture_output=True, text=True,
            )
            self.assertEqual(mount.returncode, 0, mount.stderr)
            shutil.copy(ROOT / "evals/prd/base/context/programme.md", repo / "context" / "programme.md")
            item = repo / "items" / "INIT-LIB-001"
            item.mkdir(parents=True, exist_ok=True)
            shutil.copy(ROOT / "evals/prd/base/items/INIT-LIB-001/brief.md", item / "brief.md")
            shutil.copy(CLEAN_PRD, item / "prd.md")
            (item / "brief-review.md").write_text(
                '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
                'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
                encoding="utf-8",
            )
            (item / "prd-review.md").write_text(REVIEW, encoding="utf-8")
            env = os.environ.copy()
            env["PATH"] = path_without_prayog()
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            found = subprocess.run(
                ["sh", "-c", "command -v prayog || true"],
                cwd=repo, capture_output=True, text=True, env=env,
            )
            self.assertEqual(found.stdout.strip(), "")
            nxt = subprocess.run(
                [str(repo / ".prayog" / "bin" / "prayog"), "next", "INIT-LIB-001"],
                cwd=repo, capture_output=True, text=True, env=env,
            )
            self.assertEqual(nxt.returncode, 0, nxt.stderr)
            self.assertIn("settle-paper (senior-product)", nxt.stdout)
            review = item / "prd-review.md"
            review.write_text(
                review.read_text(encoding="utf-8")
                + "- **Settled:** fix: name the member on the requirement\n"
                + "- **Settled by:** senior-product, by an agent, 2026-12-28\n",
                encoding="utf-8",
            )
            line = '.prayog/bin/prayog record items/INIT-LIB-001/prd-review.md --override "settled the stopped paper"'
            self.assertTrue(line.startswith(".prayog/bin/prayog record "), line)
            self.assertIn("--override", line)
            ran = subprocess.run(
                line,
                cwd=repo, shell=True, capture_output=True, text=True, env=env,
            )
            self.assertEqual(ran.returncode, 0, ran.stderr + ran.stdout)
            again = subprocess.run(
                [str(repo / ".prayog" / "bin" / "prayog"), "next", "INIT-LIB-001", "--json"],
                cwd=repo, capture_output=True, text=True, env=env,
            )
            self.assertEqual(again.returncode, 0, again.stderr)
            data = json.loads(again.stdout)
            self.assertEqual(data["skill"], "write-requirements")


class WalkGuide(unittest.TestCase):
    def test_mounting_says_the_five_things_the_walk_needs(self):
        text = (ROOT / "docs" / "mounting.md").read_text(encoding="utf-8")
        low = text.lower()
        self.assertIn("python 3.11", low)
        self.assertIn("python3", low)
        self.assertIn("path", low)
        self.assertIn("docs/programme-needs.md", text)
        self.assertIn("before the first paper", low)
        self.assertIn("evals/prd/base/context/programme.md", text)
        self.assertNotIn("### FCT-01 The library has four branches", text)
        self.assertIn("no writer skill", low)
        self.assertIn("nothing to do", low)
        self.assertIn("by hand", low)
        self.assertIn("stopped: review_rounds", text)
        self.assertIn("one more fix", low)
        self.assertIn("one more review", low)
        self.assertIn("prayog-check", text)
        self.assertIn("in-review", text)
        self.assertIn("intended", low)

    def test_flow_says_the_writer_adds_suggested_rules_after_a_pass(self):
        text = (ROOT / "docs" / "flow.md").read_text(encoding="utf-8")
        self.assertIn("suggested rule", text.lower())
        self.assertNotIn("whose only change is to set the status", text)


class SamplePrd(unittest.TestCase):
    def test_the_clean_prd_holds_the_corrected_sample(self):
        text = CLEAN_PRD.read_text(encoding="utf-8")
        self.assertEqual(text, REVIEW_PRD.read_text(encoding="utf-8"))
        self.assertIn(B01, text)
        self.assertIn(B07, text)
        self.assertIn(R03_CAN, text)
        self.assertIn(R03_OTHERWISE, text)
        self.assertIn(R06.strip(), text)
        self.assertNotIn("Only a member may see free rooms", text)
        self.assertNotIn("within 15 minutes from the start", text)
        self.assertNotIn("until 15 minutes after the start", text)
        self.assertEqual([f.line() for f in checker.check(CLEAN_PRD)], [])

    def test_the_cases_that_edit_the_sample_still_plant_only_their_own_fault(self):
        cases = (
            "prd-silent-decision",
            "prd-requirements-no-item",
            "prd-answered-question",
            "prd-not-enough",
            "prd-contradicts",
        )
        for name in cases:
            mapped = {
                "prd-not-enough": "evals/product/check-prd-does-not-add-up.toml",
            }
            if name in mapped:
                case = ROOT / mapped[name]
            elif name == "prd-requirements-no-item":
                sys.path.insert(0, str(ROOT / "tests"))
                from form_lines import broken
                target = broken("PRD-M19")
                text = target.read_text(encoding="utf-8")
                self.assertNotIn("### REQ-01", text)
                self.assertNotIn("### REQ-06", text)
                codes = {f.code for f in checker.check(target)}
                self.assertIn("PRD-M19", codes)
                continue
            else:
                case = ROOT / "tests/carried/prd/cases" / f"{name}.toml"
            with self.subTest(case=name), tempfile.TemporaryDirectory() as tmp:
                target = plant.plant(case, Path(tmp) / "w")
                text = target.read_text(encoding="utf-8")
                if name == "prd-silent-decision":
                    self.assertNotIn("### RUL-04", text)
                    self.assertIn("See every booking of the 6 Central study rooms", text)
                    self.assertIn("### REQ-06 Staff book a room for a member", text)
                elif name == "prd-requirements-no-item":
                    self.assertNotIn("### REQ-01", text)
                    self.assertNotIn("### REQ-06", text)
                    codes = {f.code for f in checker.check(target)}
                    self.assertEqual(codes, {"PRD-M19"})
                    continue
                elif name == "prd-answered-question":
                    self.assertIn("### REQ-06 Staff book a room for a member", text)
                    self.assertIn("### REQ-07 Keep booking after a missed visit", text)
                    self.assertNotIn("### REQ-06 Keep booking after a missed visit", text)
                    self.assertNotIn("### RUL-08", text)
                    self.assertNotIn("RUL-08", text.split("### REQ-06", 1)[1].split("### REQ-07", 1)[0])
                elif name == "prd-not-enough":
                    self.assertNotIn("### REQ-03", text)
                    self.assertIn("### REQ-06 Staff book a room for a member", text)
                elif name == "prd-contradicts":
                    self.assertIn("until 15 minutes after the start", text)
                    self.assertIn("before 15 minutes have passed", CLEAN_PRD.read_text(encoding="utf-8"))
                self.assertEqual([f.line() for f in checker.check(target)], [], name)


class RunnerSnapshot(unittest.TestCase):
    def test_the_runner_takes_the_agent_command_from_outside(self):
        text = RUNNER.read_text(encoding="utf-8")
        self.assertIn("agent-command", text)
        self.assertNotIn("cursor-agent", text)


if __name__ == "__main__":
    unittest.main()
