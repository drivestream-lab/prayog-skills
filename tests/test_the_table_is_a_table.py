"""M3: every place and every event is a row, and next says what waits."""
import subprocess
import unittest
from pathlib import Path

from tests.test_course_through_commands import (
    ASSUMED, CourseCase, LIMIT, confirmed, finding, row,
)
from tests.test_place import PROGRAMME

ROOT = Path(__file__).resolve().parent.parent


class TableWalk(CourseCase):
    def paper_place(self, paper="brief"):
        from prayog import place
        return place.of_paper(self.root, "INIT-LIB-001", paper)

    def arrive(self, place):
        if place == "make":
            self.set_status("draft")
            return
        if place == "check":
            self.took()
            return
        if place == "settle":
            self.to_settling()
            return
        if place == "approve":
            self.took()
            self.look()
            return
        if place == "done":
            self.took()
            self.look()
            self.sign()
            return
        self.fail(place)

    def act(self, place, event):
        if (place, event) == ("make", "handover"):
            self.set_status("in-review")
            self.took()
            return
        if (place, event) == ("make", "no-answer"):
            self.add_questions(ASSUMED.split("- **Answer:**")[0])
            return
        if (place, event) == ("check", "no-must-fix"):
            self.look()
            return
        if (place, event) == ("check", "must-fix-review-left"):
            self.look(finding(1, "must fix"))
            return
        if (place, event) == ("check", "must-fix-last-review"):
            self.look(finding(1, "must fix"))
            self.took()
            self.look(finding(1, "must fix"), rnd=2)
            return
        if (place, event) == ("settle", "orders"):
            self.settle_with("fix: name the other members")
            return
        if (place, event) == ("settle", "all-stand"):
            self.settle_with("stands: the paper already names staff")
            return
        if (place, event) == ("settle", "must-fix-again"):
            self.settle_with("fix: name the other members")
            self.took(tried=[row("OUT-01", "FND-01")])
            self.look(finding(1, "must fix"), rnd=1)
            return
        if (place, event) == ("settle", "must-fix-second"):
            self.settle_with("fix: name the other members")
            self.took(tried=[row("OUT-01", "FND-01")])
            self.look(finding(1, "must fix"), rnd=1)
            self.took(tried=[row("OUT-01", "FND-01")])
            self.look(finding(1, "must fix"), rnd=2)
            return
        if (place, event) == ("approve", "signed"):
            self.sign()
            return
        if (place, event) == ("approve", "owner-confirms"):
            self.add_questions(confirmed())
            return
        if (place, event) == ("approve", "owner-answers-differently"):
            self.add_questions(confirmed().replace("(a). Under 1 minute.", "(b). Under 5 minutes."))
            return
        if (place, event) == ("approve", "small-asks"):
            self.look(finding(1, "ask", rule="Owner product Kind choice"))
            return
        if (place, event) == ("done", "text-changed"):
            self.set_status("in-review")
            self.change(LIMIT, LIMIT.replace("8", "7"))
            return
        if (place, event) == ("done", "earlier-changed"):
            self.set_status("in-review")
            self.change("Two desk staff leave in February.", "Three desk staff leave in February.")
            self.took()
            self.look(rnd=2)
            self.sign()
            return
        self.fail(f"no act for {place} {event}")

    def test_every_row_of_the_table_is_walked_through_record_and_next(self):
        from prayog import place
        table = getattr(place, "TABLE", None)
        self.assertTrue(table, "place.TABLE is missing")
        seen = set()
        for item in table:
            self.assertEqual(len(item), 4, item)
            place_name, event, nxt, who = item
            seen.add((place_name, event))
            with self.subTest(place=place_name, event=event, who=who):
                self.tearDown()
                self.setUp()
                if (place_name, event) in (
                    ("approve", "owner-confirms"),
                    ("approve", "owner-answers-differently"),
                ):
                    self.add_questions(ASSUMED)
                    self.took()
                    self.look()
                    seen_place = self.paper_place()
                    self.assertEqual(seen_place.get("place"), place_name, (place_name, event, seen_place))
                    looked = place.event(self.root, "INIT-LIB-001", "brief", event)
                    self.assertFalse(looked.get("refused"), looked)
                    self.act(place_name, event)
                elif (place_name, event) == ("done", "earlier-changed"):
                    self.took()
                    self.look()
                    self.sign()
                    prd = self.item / "prd.md"
                    text = (ROOT / "evals/prd/base/items/INIT-LIB-001/prd.md").read_text(encoding="utf-8")
                    text = text.replace('status = "draft"', 'status = "in-review"')
                    text = text.replace("- **Affects:**", "- **Carries:** BHV-01\n- **Affects:**", 1)
                    prd.write_text(text, encoding="utf-8")
                    from prayog import formats
                    moments = formats.load("prd")["journey"]["moments"]
                    table_j = {"member": {moment: "REQ-01" for moment in moments}}
                    for line in table_j.values():
                        line.update({f"{moment} alone": "nothing" for moment in moments})
                    code, said = self.put("write-requirements", path=prd, journey=table_j)
                    self.assertEqual(code, 0, said)
                    about = self.item / "prd-review.md"
                    about.write_text(
                        '+++\npaper = "review"\nformat = 1\nof = "prd"\nround = 1\n'
                        'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
                        encoding="utf-8",
                    )
                    for line in table_j.values():
                        line.update({f"{moment} alone": "nothing" for moment in moments})
                    code, said = self.put("review-paper", path=about, journey=table_j)
                    self.assertEqual(code, 0, said)
                    self.assertIn(self.paper_place("prd").get("place"), ("approve", "done"))
                    self.act(place_name, event)
                    got = self.next_json()
                    self.assertEqual(got.get("place"), nxt, (place_name, event, got))
                    self.assertEqual((got.get("step") or {}).get("paper"), "prd", got)
                    continue
                else:
                    self.arrive(place_name)
                    seen_place = self.paper_place()
                    self.assertEqual(seen_place.get("place"), place_name, (place_name, event, seen_place))
                    looked = place.event(self.root, "INIT-LIB-001", "brief", event)
                    self.assertFalse(looked.get("refused"), looked)
                    self.act(place_name, event)
                paper = "brief"
                got = self.paper_place(paper)
                self.assertEqual(got.get("place"), nxt, (place_name, event, got))
        named = {(item[0], item[1]) for item in table}
        self.assertEqual(seen, named)
        self.assertEqual(len(table), len(named))

    def test_a_pair_with_no_row_is_refused(self):
        from prayog import place
        self.set_status("draft")
        refused = place.event(self.root, "INIT-LIB-001", "brief", "settle-now")
        self.assertTrue(refused.get("refused"))
        self.assertIn("make", str(refused.get("refused")))
        self.assertIn("handover", str(refused.get("refused")))


class RecordedPass(CourseCase):
    def test_a_pass_typed_in_the_review_file_passes_nothing(self):
        self.took()
        self.review.write_text(
            '+++\npaper = "review"\nformat = 1\nof = "brief"\nround = 1\n'
            'verdict = "pass"\nreviewer = "Reviewer"\n+++\n\n## Findings\n',
            encoding="utf-8",
        )
        self.assertEqual(self.next_json()["place"], "check")

    def test_a_missing_review_file_after_a_pass_says_to_put_it_back(self):
        self.took()
        self.look()
        self.review.unlink()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        said = out + err
        self.assertIn("put", said.lower())
        self.assertIn("back", said.lower())


class PersonThenAgent(CourseCase):
    def test_a_settlement_by_a_person_does_not_use_the_agents_one_time(self):
        subprocess.run(["git", "init"], cwd=self.root, check=True, capture_output=True)
        subprocess.run(["git", "config", "user.name", "ravi"], cwd=self.root, check=True, capture_output=True)
        self.to_settling()
        text = self.review.read_text(encoding="utf-8")
        if "- **Settled:**" not in text:
            text = text.replace(
                "- **Status:** open\n",
                "- **Status:** open\n- **Settled:** fix: name the other members\n"
                "- **Settled by:** senior-product, by a person, 2026-12-28\n",
            )
            self.review.write_text(text, encoding="utf-8")
        code, out, err = self.run_cmd(["record", str(self.review), "--override", "the last review"])
        self.assertEqual(code, 0, out + err)
        self.took(tried=[row("OUT-01", "FND-01")])
        self.look(finding(1, "must fix"), rnd=1)
        self.took(tried=[row("OUT-01", "FND-01")])
        self.look(finding(1, "must fix"), rnd=2)
        got = self.is_at("settle", "settle-paper")
        self.assertEqual(got["step"]["by"], "any")


class NextText(CourseCase):
    def test_next_prints_the_title_of_each_waiting_question(self):
        self.set_status("draft")
        self.add_questions(ASSUMED.split("- **Answer:**")[0])
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("How soon staff can step in", out)

    def test_the_stop_line_is_printed_for_a_writer_only(self):
        self.set_status("draft")
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("To stop after the understanding", out)
        self.set_status("in-review")
        self.took()
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertNotIn("To stop after the understanding", out)

    def test_a_role_missing_from_the_settings_is_named(self):
        text = PROGRAMME.replace('sponsor = ["asha"]\n', "")
        (self.root / "prayog.toml").write_text(text, encoding="utf-8")
        self.set_status("draft")
        self.add_questions(ASSUMED.split("- **Answer:**")[0])
        code, out, err = self.run_cmd(["next", "INIT-LIB-001"])
        self.assertEqual(code, 0, err)
        self.assertIn("sponsor", out)
        self.assertIn("role-not-held", out)


if __name__ == "__main__":
    unittest.main()
