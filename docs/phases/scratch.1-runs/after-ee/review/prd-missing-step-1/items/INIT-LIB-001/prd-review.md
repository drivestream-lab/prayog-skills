+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 A member cannot see free rooms
- **Attribute:** PRD-J15
- **Quote:** Book a free study room.
- **Why:** A member's first action is to see which rooms are free. No requirement lets a member see free rooms. B-01 only says who may see them, and B-04 only says the free-room list does not name who booked a taken room. Without that step, a member cannot start booking a room themselves, and another member cannot take a released hour.
- **Weight:** must fix
- **Status:** open

### F-02 Self-booking target cannot be reached
- **Attribute:** PRD-J09
- **Quote:** 70% of study room bookings are made without staff
- **Why:** The 70% target moves when a member books a room without asking staff. That needs a step where the member sees free rooms. That step is not a requirement, a risk, or a question, so the requirements together are not enough to reach the target.
- **Weight:** must fix
- **Status:** open

### F-03 Booking outside the brief limits has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** When the start is not on the hour, the member is told a booking starts on the hour.
- **Why:** R-01 says B-02 holds, and Otherwise says what the member sees when the start is not on the hour. It does not say what the member sees when the booking is not 1 or 2 whole hours, is more than 7 days ahead, or is not in one of the 6 Central study rooms. Those are conditions of B-02 that a member can try.
- **Weight:** must fix
- **Status:** open

### F-04 Confirm before the start has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** Confirm arrival from the start until 15 minutes after the start.
- **Why:** R-03 lets a member confirm only from the start until 15 minutes after. Otherwise says what they see when they confirm after 15 minutes, but not what they see when they try to confirm before the start.
- **Weight:** must fix
- **Status:** open

### F-05 Staff move is not bound to the booking limits
- **Attribute:** PRD-J13
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** R-01 says B-02 holds when a member books. R-04 does not say whether a staff move must start on the hour, last 1 or 2 whole hours, be at most 7 days ahead, or stay in the 6 Central study rooms. A member would notice if staff could move a booking outside those limits.
- **Weight:** must fix
- **Status:** open
