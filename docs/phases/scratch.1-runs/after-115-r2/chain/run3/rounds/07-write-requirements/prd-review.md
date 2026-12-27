+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "pass"
reviewer = "agent"
+++

## Findings

### FND-01 Staff see a member's booking identity under a proposed rule
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** RUL-11 Staff see the member, room, day, start and length of a Central study room booking. Source: proposed
- **Why:** Staff seeing which member holds a booking shows one person's data to another. A proposed rule that does that is still a gap: who can see whose information has to be decided here, or asked as a question.
- **Status:** fixed

### FND-02 A member is not told when staff move their booking
- **Attribute:** PRD-J15
- **Weight:** must fix
- **Quote:** Staff move member A's booking from room 3 Tuesday 10:00 to room 4 Tuesday 14:00. Member A holds room 4 at 14:00.
- **Why:** The member is a party to the move and must go to the new room and check in there. REQ-07 tells the member when staff cancel. REQ-08 never tells the member the new room, day, start or length, so the path from the move to using the room is missing.
- **Status:** fixed

### FND-03 A member is not told when staff book a room for them
- **Attribute:** PRD-J15
- **Weight:** must fix
- **Quote:** Staff book room 1 for member B for 1 hour starting Wednesday 09:00. The booking is held for member B, and room 1 is not free at 09:00 on Wednesday.
- **Why:** Member B must check in under RUL-12 or the booking becomes a no-show. REQ-02 tells a member who books for themselves to check in. REQ-09 never tells member B the room, day, start, length, or that they must check in, so the step from a staff booking to the no-show measure is missing.
- **Status:** fixed

### FND-04 Same-day hours are not clearly in the booking window
- **Attribute:** PRD-J13
- **Weight:** note
- **Quote:** See, for each of the 6 study rooms, which whole hours in the next 7 days are free, under RUL-01, RUL-03, RUL-04 and RUL-10
- **Why:** RUL-04 says a booking is at most 7 days ahead, which allows today. REQ-01 offers hours in the next 7 days, which a reader can take as starting tomorrow. A member who needs a room today would not know whether they can book it.
- **Rule:** A member can see and book any remaining whole hour that still meets RUL-04 and RUL-05, including later hours on the same day.
- **Status:** accepted

### FND-05 Staff cancel or move after a booking has started is undecided
- **Attribute:** PRD-J13
- **Weight:** note
- **Quote:** If the booking is already cancelled, nothing changes and staff are told why.
- **Why:** REQ-04 says a member cannot cancel after the booking starts. REQ-07 and REQ-08 do not say whether staff may still cancel or move a booking that has started, is in the check-in window, or is already a no-show. Who may change the booking after it starts is left open.
- **Rule:** Staff may cancel or move a booking only before it starts; after it starts the booking stays as it is and staff are told why.
- **Status:** accepted
