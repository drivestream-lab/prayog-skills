"""The owner's decision packet (contract decision_packet): what an agent answered for the owner waits there; the
owner resolves it in person; the judge routes the answers; the frontier names the owner's turn; the gate refuses
until it is resolved."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from prayog import manifest as pm

FX = ROOT / "tests" / "fixtures" / "readiness"
ID = "INIT-FX-030"
RD = Path("docs") / "readiness" / ID
ENTRY = (FX / "good-owner-decides" / RD / "decisions.md").read_text(encoding="utf-8")
BODY = """## Q1 — Waiting bound · round 1, 1 of 1

When does waiting become failure?

**When:** The visitor submits and no reply arrives.

| | Choice | Pros | Cons |
|---|---|---|---|
| **A** | No bound | simple | spec invents the end |
| **B** | 10 seconds then failure | one shared bound | a slow success shows as failure |

**Example to paste:** After 10 seconds the page shows the failure notice.

**Recommendation:** B
**Why:** a bound the visitor can see beats an undefined end
**Rests on:** the item's papers this question cites [observed: the papers named in the scenario]
**Decision:** scope — the owner's
"""


def ask(log: Path, meta: str, *flags: str) -> subprocess.CompletedProcess:
    """A person's session (git user.name owner-a, gh unreachable): no agent runtime, no model."""
    env = {k: v for k, v in os.environ.items() if k not in ("AI_AGENT", "CLAUDECODE", "CURSOR_AGENT",
                                                             "GH_TOKEN", "GITHUB_TOKEN")}
    env.update(GH_CONFIG_DIR=str(log.parents[3] / ".no-gh"), GIT_CONFIG_COUNT="1",
               GIT_CONFIG_KEY_0="user.name", GIT_CONFIG_VALUE_0="owner-a")
    return subprocess.run([sys.executable, str(ROOT / "bin" / "prayog"), "ask", "record", str(log), *flags],
                          input=BODY + f"\n<!-- meta\nraiser: product-manager\nblocks: false\nround: 1\n"
                                       f"applies-to: 1\n{meta}-->\n", capture_output=True, text=True, env=env)


def item_repo(d: str) -> Path:
    """The readiness fixture as the meta repo on the item's branch (the kind the log's stamp names)."""
    base = Path(d) / "base"
    shutil.copytree(FX / "good-owner-decides", base)
    for args in (("init", "-q", "-b", "develop"), ("switch", "-q", "-c", f"initiative/{ID}")):
        subprocess.run(["git", "-C", str(base), *args], check=True, capture_output=True)
    (base / RD / "decisions.md").unlink()
    return base


class PacketRecordTest(unittest.TestCase):
    """The judge records each entry open; the owner's answer fills it in place and keeps where it came from."""

    def test_the_packet_is_written_then_resolved_by_its_owner(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = item_repo(d) / RD / "decisions.md"
            r = ask(log, "from: question-log Q1\nprovisional: B — 10 seconds then failure\n", "--open")
            self.assertEqual(r.returncode, 0, r.stdout)
            head = pm.packet_header(log.read_text(encoding="utf-8"))
            self.assertEqual((head["status"], head["cycle"]), ("awaiting-owner", "1"))
            self.assertIn("checked-at", head)
            r = ask(log, "answer: A — no bound: the spec sets it\nanswered-by: owner\n")
            self.assertEqual(r.returncode, 0, r.stdout)
            text = log.read_text(encoding="utf-8")
            self.assertEqual(text.count("## Q"), 1)
            self.assertIn("- from: question-log Q1", text)  # kept from the open entry
            self.assertIn("- provisional: B — 10 seconds then failure", text)
            self.assertEqual(pm.packet_header(text)["status"], "resolved")
            self.assertTrue(pm.packet_changed(pm.question_blocks(text)[0]))  # A is not the provisional B

    def test_a_send_back_is_the_owners_note_and_no_answer(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = item_repo(d) / RD / "decisions.md"
            ask(log, "from: question-log Q1\nprovisional: B — 10 seconds then failure\n", "--open")
            r = ask(log, "send-back: the bound depends on the slowest store; check it first\nanswered-by: owner\n")
            self.assertEqual(r.returncode, 0, r.stdout)
            self.assertEqual(pm.packet_header(log.read_text(encoding="utf-8"))["status"], "sent-back")


class BroughtAnswerTest(unittest.TestCase):
    """walk 216 (L2): the owner's own "I'll bring it" answers never reached the packet — only acting and policy did,
    and only at owner-decides."""

    def lint(self, brought: bool) -> list[str]:
        from prayog.rules.papers import readiness as readiness_lint
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(FX / "bad-owner-decisions-unpacked", repo)
            log = repo / RD / "questions.md"
            text = log.read_text(encoding="utf-8").replace("- answered-by: acting\n",
                                                           "- answered-by: owner\n", 1)
            if brought:
                text = text.replace("- answered-by: owner\n", "- answered-by: owner\n- brought-by: operations, "
                                    "before the prd gate\n", 1)
            log.write_text(text, encoding="utf-8")
            (repo / RD / "decisions.md").unlink()
            report = repo / RD / "report.md"
            report.write_text(report.read_text(encoding="utf-8").replace('"action": "owner-decides"',
                                                                         '"action": "revise"'), encoding="utf-8")
            return [e for e in readiness_lint.lint(report) if e.startswith("owner-decisions-unpacked")]

    def test_a_brought_answer_waits_in_the_packet_whatever_the_outcome(self) -> None:
        errs = self.lint(brought=True)
        self.assertTrue(any("question-log Q1" in e and "outside party" in e for e in errs), errs)

    def test_an_owner_answer_given_in_person_owes_nothing(self) -> None:
        self.assertEqual(self.lint(brought=False), [])

    def test_ask_record_refuses_a_meta_key_nothing_reads(self) -> None:
        with tempfile.TemporaryDirectory() as d:
            log = Path(d) / "q" / "questions.md"
            log.parent.mkdir()
            r = ask(log, "answer: B\nanswered-by: owner\nclosed-as: confirmed\n")
            self.assertEqual(r.returncode, 1, r.stdout)
            self.assertIn("unknown-meta: closed-as", r.stdout)
            self.assertFalse(log.exists())


class PacketGateTest(unittest.TestCase):
    """The prd gate refuses an unresolved packet, and an owner decision answered for the owner with no owner's
    answer in the packet; nothing answered for the owner and no packet owes nothing."""

    def refusals(self, name: str) -> list[str]:
        with tempfile.TemporaryDirectory() as d:
            repo = Path(d) / "repo"
            shutil.copytree(FX / name, repo)
            return pm.owner_unresolved(ID, repo, "prd")

    def test_awaiting_and_unpacked_are_refused(self) -> None:
        self.assertTrue(any("decision packet is awaiting-owner" in r for r in self.refusals("good-owner-decides")))
        self.assertTrue(any("question-log Q1" in r for r in self.refusals("bad-owner-decisions-unpacked")))

    def test_resolved_by_the_owner_or_nothing_owed_passes(self) -> None:
        self.assertEqual(self.refusals("good-owner-resolved"), [])
        self.assertEqual(self.refusals("good-promote"), [])  # every answer the owner's, no packet


class PacketFrontierTest(unittest.TestCase):
    """While the packet waits for its owner the judge waits, and /resolve-decisions is the owner's runnable step."""

    def test_the_owner_is_up(self) -> None:
        from prayog.commands import frontier

        def git(r, *a):
            subprocess.run(["git", "-C", str(r), *a], check=True, capture_output=True)
        fx = FX / "good-owner-decides"
        with tempfile.TemporaryDirectory() as d:
            meta = Path(d) / "fx-meta"
            meta.mkdir()
            git(meta, "init", "-q", "-b", "develop")
            (meta / ".prayog").mkdir()
            (meta / ".prayog" / "programme.json").write_text("{}\n")
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "seed")
            git(meta, "switch", "-q", "-c", f"initiative/{ID}")
            for f in fx.rglob("*.md"):
                (meta / f.relative_to(fx)).parent.mkdir(parents=True, exist_ok=True)
                (meta / f.relative_to(fx)).write_text(f.read_text())
            git(meta, "add", "-A")
            git(meta, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "readiness hands the owner the packet")
            f = frontier.Frontier(meta, ID, "initiative")
            real = f.step_state
            f.step_state = lambda node, *a: ("done", "") if node in ("write-outline", "run-readiness") else real(node, *a)
            by = {(e.get("step") or e.get("gate")): e for e in f.run()["entries"]}
            self.assertEqual(by["run-readiness"]["state"], "waiting", by["run-readiness"])
            owner = by["resolve-decisions"]
            self.assertEqual((owner["state"], owner["command"], owner["owner"]),
                             ("runnable", "/resolve-decisions", "product-manager"))
            self.assertIn("Q2 (promote)", owner["reason"])
            self.assertNotEqual(by.get("prd", {}).get("state"), "runnable")


if __name__ == "__main__":
    unittest.main()
