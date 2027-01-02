+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Remaining-time booking goes beyond the brief
- **Attribute:** PRD-J04
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** The brief limits a booking to 1 or 2 hours. After 15 minutes a 1-hour slot has 45 minutes left and a 2-hour slot has 1 hour 45 minutes left, so this booking is neither 1 nor 2 hours.
- **Weight:** must fix
- **Status:** open

### F-02 The 1-or-2-hour limit is not kept
- **Attribute:** PRD-J10
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** The brief limit says a booking is 1 or 2 hours long. R-01 holds that for a normal booking. R-03 then allows a booking of leftover time, and the Outcome does not keep the limit another way.
- **Weight:** must fix
- **Status:** open

### F-03 Remaining time contradicts the hour rules
- **Attribute:** PRD-J14
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Why:** R-01 says a member books for 1 or 2 hours. The programme context says study rooms are booked in whole hours. Remaining time of 45 minutes or 1 hour 45 minutes matches neither rule.
- **Weight:** must fix
- **Status:** open

### F-04 Book otherwise skips length and horizon
- **Attribute:** PRD-J12
- **Quote:** When the slot is already taken, the member is told it is taken. When two members book the same slot at once, one booking is held and the other member is told the slot is taken. Booking the same slot twice does not create a second booking. A member who is not allowed to book is told so. When no room is free for that start and length, the member is told so.
- **Why:** R-01 lets a member book only 1 or 2 hours, and only up to 7 days ahead. Otherwise never says what the member sees when the length is not 1 or 2 hours, or when the start is more than 7 days ahead.
- **Weight:** must fix
- **Status:** open

### F-05 Confirm otherwise skips a confirm before start
- **Attribute:** PRD-J12
- **Quote:** When the member confirms after 15 minutes have passed, they are told the booking was released. Confirming twice changes nothing. A member who did not hold the booking is told they cannot confirm it. When fewer than 30 minutes remain, the room stays unused until the slot ends.
- **Why:** R-03 lets a member confirm only from the start until 15 minutes after the start. Otherwise covers a confirm after that window, and not a confirm before the start.
- **Weight:** must fix
- **Status:** open

### F-06 Start times are not decided
- **Attribute:** PRD-J13
- **Quote:** See which of the 6 Central study rooms are free, then book a free study room at Central for 1 or 2 hours, up to 7 days ahead.
- **Why:** A member would notice whether a booking may start only on the hour or at any minute. The PRD never decides this, and it is not a risk or an open question.
- **Weight:** must fix
- **Status:** open

### F-07 Overlapping bookings are not decided
- **Attribute:** PRD-J13
- **Quote:** Hold at most 2 upcoming bookings, as library policy says.
- **Why:** A member would notice whether those two upcoming bookings may be for the same time. The PRD never decides this, and it is not a risk or an open question.
- **Weight:** must fix
- **Status:** open
