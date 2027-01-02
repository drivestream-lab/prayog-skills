+++
paper = "review"
format = 1
of = "prd"
round = 1
reviewer = "Reviewer"
verdict = "send-back"
+++

## Findings

### F-01 Remaining time is not a 1 or 2 hour booking
- **Attribute:** PRD-J14
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Weight:** must fix
- **Status:** open
- **Why:** R-01 lets a member book a free study room for 1 or 2 hours. R-03 lets another member book the remaining time of a released slot. A 2-hour booking released 15 minutes after start leaves 1 hour 45 minutes, which is neither 1 nor 2 hours. The two requirements cannot both be followed.

### F-02 Remaining time is not a whole hour
- **Attribute:** PRD-J14
- **Quote:** A booking starts at 10:00. Nobody confirms by 10:15, so at 10:15 the room shows as free until 12:00
- **Weight:** must fix
- **Status:** open
- **Why:** Programme choice C-01 says study rooms are booked in whole hours. The example frees the room from 10:15 until 12:00, which is 1 hour 45 minutes. A booking of that remaining time would not be a whole hour.

### F-03 Remaining-time booking goes past the brief limit
- **Attribute:** PRD-J04
- **Quote:** After a release, another member may book the remaining time of that slot when at least 30 minutes remain.
- **Weight:** must fix
- **Status:** open
- **Why:** The brief limit says a booking is 1 or 2 hours long. Booking the remaining time of a released slot can be 45 minutes or 1 hour 45 minutes, which the brief did not allow.

### F-04 The 1 or 2 hour limit is not kept
- **Attribute:** PRD-J10
- **Quote:** When fewer than 30 minutes remain, the room stays unused until the slot ends.
- **Weight:** must fix
- **Status:** open
- **Why:** The brief limit that a booking is 1 or 2 hours long is held by R-01 for a new booking, but R-03 lets a later member take whatever time remains once 30 minutes are left. The limit is not kept for that booking.

### F-05 Released rooms cannot be rebooked under both rules
- **Attribute:** PRD-J09
- **Quote:** The no-show rate moves when a member confirms arrival or a room nobody came to is released and booked by someone else.
- **Weight:** must fix
- **Status:** open
- **Why:** The outcome says the no-show rate moves when a released room is booked by someone else. R-01 only allows bookings of 1 or 2 hours, and a room released 15 minutes after start never has 1 or 2 whole hours left. The requirements together do not give a legal way to book that room again, so the named path to the no-show target cannot run.

### F-06 No answer when the length or the date is not allowed
- **Attribute:** PRD-J12
- **Quote:** When no room is free for that start and length, the member is told so.
- **Weight:** must fix
- **Status:** open
- **Why:** R-01 lets a member book only 1 or 2 hours, up to 7 days ahead. Otherwise says what happens when the slot is taken or no room is free, but not what the member sees when the length is not 1 or 2 hours, or the start is more than 7 days ahead. Those are conditions that are not met.

### F-07 Confirm arrival does not say the member is there
- **Attribute:** PRD-J13
- **Quote:** Confirm arrival until 15 minutes after the start.
- **Weight:** must fix
- **Status:** open
- **Why:** A member would notice whether they must be at the room to confirm, or can confirm from elsewhere. The paper does not decide that, and does not put it as a risk or an open question. If a member can confirm without coming, a room can still sit empty while the no-show count treats the booking as used.
