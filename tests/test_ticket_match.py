"""Ticket match key is initiative + task id so two initiatives cannot collide."""

from __future__ import annotations

import unittest


def ticket_match_key(initiative: str, task_id: str) -> str:
    return f"{initiative}/{task_id}"


class TicketMatchTest(unittest.TestCase):
    def test_two_initiatives_same_task_id_are_distinct(self) -> None:
        first = ticket_match_key("INIT-1", "TASK-W1-01")
        second = ticket_match_key("INIT-2", "TASK-W1-01")
        self.assertEqual(first, "INIT-1/TASK-W1-01")
        self.assertEqual(second, "INIT-2/TASK-W1-01")
        self.assertNotEqual(first, second)

    def test_retry_same_initiative_reuses_key(self) -> None:
        self.assertEqual(
            ticket_match_key("INIT-1", "TASK-W1-01"),
            ticket_match_key("INIT-1", "TASK-W1-01"),
        )


if __name__ == "__main__":
    unittest.main()
