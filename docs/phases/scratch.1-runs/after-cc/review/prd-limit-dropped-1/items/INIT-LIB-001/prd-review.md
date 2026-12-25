+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Cancellation guardrail dropped
- **Attribute:** PRD-J10
- **Quote:** Within 8 weeks of launch, 70% of study room bookings are made without staff, counted from the booking records, and the no-show rate is under 10%, down from 22%, counted from those same records.
- **Why:** The brief limit L-01 says member cancellations stay under 8 in 100 bookings. No requirement holds that guardrail, and the Outcome does not say how it is counted or at what level.
- **Weight:** must fix
- **Status:** open

### F-02 Remaining time is not a 1 or 2 hour booking
- **Attribute:** PRD-J04
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** The brief limits a booking to 1 or 2 hours. Remaining time after a 15-minute release can be 45 minutes or 1 hour 45 minutes, which goes beyond that limit.
- **Weight:** must fix
- **Status:** open

### F-03 Remaining time is not whole hours
- **Attribute:** PRD-J14
- **Quote:** Nobody confirms by 10:15, so at 10:15 the room shows as free until 12:00 and the member is told their booking was released.
- **Why:** Programme choice C-01 says study rooms are booked in whole hours. A room free from 10:15 until 12:00 is 1 hour 45 minutes, which contradicts that choice.
- **Weight:** must fix
- **Status:** open

### F-04 Booking Otherwise misses unmet booking rules
- **Attribute:** PRD-J12
- **Quote:** When the slot is already taken, the member is told it is taken. When two members book the same slot at once, one booking is held and the other member is told the slot is taken. Booking the same slot twice does not create a second booking. A member who is not allowed to book is told so. When no room is free for that start and length, the member is told so.
- **Why:** R-01 lets a member book only at Central, for 1 or 2 hours, and up to 7 days ahead. Otherwise does not say what the member sees when the branch, length, or horizon is not met.
- **Weight:** must fix
- **Status:** open

### F-05 Confirm Otherwise misses an early confirm
- **Attribute:** PRD-J12
- **Quote:** When the member confirms after 15 minutes have passed, they are told the booking was released. Confirming twice changes nothing. A member who did not hold the booking is told they cannot confirm it. When fewer than 30 minutes remain, the room stays unused until the slot ends.
- **Why:** R-03 lets the member confirm only from the start until 15 minutes after the start. Otherwise does not say what the member sees if they try to confirm before the start.
- **Weight:** must fix
- **Status:** open

### F-06 Staff move does not say which times are allowed
- **Attribute:** PRD-J13
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** A member would notice whether staff may move a booking past 7 days ahead or to a length other than 1 or 2 hours. R-04 does not decide that, and it is not a risk or an open question.
- **Weight:** must fix
- **Status:** open
