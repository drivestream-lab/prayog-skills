+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Remaining time is not a 1 or 2 hour booking
- **Attribute:** PRD-J14
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** R-01 says a member books a free study room for 1 or 2 hours. The example in R-03 frees the room from 10:15 until 12:00, which is 1 hour 45 minutes. A 1-hour booking that is released at 15 minutes leaves 45 minutes. Those lengths are not 1 or 2 hours, so the two requirements cannot both be followed.
- **Weight:** must fix
- **Status:** open

### F-02 Remaining time is not a whole hour
- **Attribute:** PRD-J14
- **Quote:** at 10:15 the room shows as free until 12:00
- **Why:** Programme context C-01 says study rooms are booked in whole hours. The released remainder in this example is 1 hour 45 minutes, and a 1-hour booking released after 15 minutes leaves 45 minutes. Booking that remainder contradicts the standing choice.
- **Weight:** must fix
- **Status:** open

### F-03 Length of a booking after a release is not decided
- **Attribute:** PRD-J13
- **Quote:** another member may book the remaining time of that slot when at least 30 minutes remain
- **Why:** A member would notice whether they may take the whole leftover stretch, only 1 or 2 hours, or any length of at least 30 minutes. The paper does not decide this, and it is not a risk or an open question.
- **Weight:** must fix
- **Status:** open

### F-04 Booking Otherwise leaves out length and how far ahead
- **Attribute:** PRD-J12
- **Quote:** When the slot is already taken, the member is told it is taken.
- **Why:** R-01 lets a member book only for 1 or 2 hours and only up to 7 days ahead. Otherwise says what happens when the slot is taken, when two members book at once, when the same slot is booked twice, when the member is not allowed, and when no room is free. It does not say what the member sees when the length is not 1 or 2 hours, or when the start is more than 7 days ahead. Those are conditions that can fail.
- **Weight:** must fix
- **Status:** open

### F-05 Confirm Otherwise leaves out a confirm before the start
- **Attribute:** PRD-J12
- **Quote:** Confirm arrival from the start until 15 minutes after the start.
- **Why:** Arrival may be confirmed only from the start until 15 minutes after. Otherwise covers a confirm after 15 minutes, a second confirm, a member who did not hold the booking, and a remainder under 30 minutes. It does not say what the member sees when they try to confirm before the start.
- **Weight:** must fix
- **Status:** open
