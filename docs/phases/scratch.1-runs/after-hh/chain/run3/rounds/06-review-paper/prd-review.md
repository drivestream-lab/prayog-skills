+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 No-show booking still counts as upcoming
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Quote:** "A booking is upcoming when it has not been cancelled and its end time has not passed." / "then 15 minutes after the start the booking is a no-show, the room is released, and the booking no longer counts as upcoming."
- **Why:** B-05 counts a booking as upcoming until it is cancelled or its end time has passed. B-13 says a no-show booking is not cancelled, yet no longer counts as upcoming while its end time is still ahead. L-06 and R-02 use that count, so a writer cannot tell whether the member who did not turn up still holds one of their 2 upcoming bookings.
- **Status:** fixed

### F-02 Upcoming is defined as if the brief had decided it
- **Attribute:** PRD-J05
- **Weight:** must fix
- **Quote:** "A booking is upcoming when it has not been cancelled and its end time has not passed." Source: brief
- **Why:** The brief and the programme context both use "upcoming" and neither says when a booking stops being upcoming. B-05 states that definition as coming from the brief, so an unconfirmed choice is written as confirmed.
- **Status:** fixed

### F-03 The no-show example can pass without a release
- **Attribute:** PRD-J01
- **Weight:** must fix
- **Quote:** "At 13:15 the room is released. At 13:16 a member who holds 0 upcoming bookings books room 5 from 14:00 for 1 hour, and that booking is held."
- **Why:** The first booking was 13:00 for 1 hour, so it ends at 14:00. Room 5 from 14:00 is free even if the no-show room was never released. A person can run the example and see the later booking held without learning whether R-06 passed or failed.
- **Status:** fixed

### F-04 A start that has already passed can still be booked
- **Attribute:** PRD-J13
- **Weight:** note
- **Quote:** "A booking may be made only when its start is on the day it is made or on one of the next 7 days."
- **Why:** B-03 allows a start on the day the booking is made, and no rule says that start must still be ahead. At 15:00 a member could try to book 11:00 the same day. R-02, R-08 and R-10 use the same limits, so the same guess sits on a staff booking and a staff move.
- **Rule:** A booking may be made or moved only when its start is still ahead.
- **Status:** open

### F-05 Member cancel and staff cancel or move at once
- **Attribute:** PRD-J12
- **Weight:** note
- **Quote:** "The member who holds an upcoming booking may cancel it until its start." / "If two staff try to move or cancel the same booking at once, the first action stands and the second is told the booking has already changed."
- **Why:** R-10 says what happens when two staff act at once. Nothing says what the member and staff each see when the member cancels and staff cancel or move the same booking at the same time. Both actions are allowed, so the default refusal rule does not settle it.
- **Rule:** If a member and desk staff act on the same booking at once, the first action stands and the later person is told the booking has already changed.
- **Status:** open

### F-06 Arrival window and no-show meet at the same minute
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Quote:** "from 15 minutes before its start until 15 minutes after its start." / "If the member tries to confirm more than 15 minutes before the start, or more than 15 minutes after the start, arrival is not confirmed" / "then 15 minutes after the start the booking is a no-show, the room is released"
- **Why:** R-05 refuses a confirm only when it is more than 15 minutes after the start, so a confirm at exactly 15 minutes after is still allowed. B-13 and R-06 say that at that same minute a booking with no arrival confirmation is a no-show and the room is released. A writer cannot tell whether a confirm at that minute holds the room or finds it already released.
- **Status:** open
