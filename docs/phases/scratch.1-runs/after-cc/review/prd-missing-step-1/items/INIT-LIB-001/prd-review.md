+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Remaining-time booking leaves the brief's booking length
- **Attribute:** PRD-J04
- **Quote:** "After a release, another member may book the remaining time of that slot when at least 30 minutes remain."
- **Why:** The brief limits a booking to 1 or 2 hours. Remaining time after a 15-minute release is 45 minutes or 1 hour 45 minutes, so this requirement goes beyond that limit.
- **Weight:** must fix
- **Status:** open

### F-02 No-show target depends on a booking the other rules do not allow
- **Attribute:** PRD-J09
- **Quote:** "The no-show rate moves when a member confirms arrival or a room nobody came to is released and booked by someone else."
- **Why:** The outcome says the no-show rate moves only if the released room is booked by someone else. R-01 lets a member book only 1 or 2 hours, and R-03 asks the next member to book leftover time that is not 1 or 2 hours. The requirements together do not give a booking that can make this number move.
- **Weight:** must fix
- **Status:** open

### F-03 The 1-or-2-hour limit is not kept
- **Attribute:** PRD-J10
- **Quote:** "another member may book the remaining time of that slot when at least 30 minutes remain"
- **Why:** The brief says a booking is 1 or 2 hours long. R-01 holds that limit. R-03 does not: leftover time of 45 minutes or 1 hour 45 minutes is a booking of another length, and the Outcome does not say that this limit is counted some other way.
- **Weight:** must fix
- **Status:** open

### F-04 Booking more than 7 days ahead has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** "Book a free study room at Central for 1 or 2 hours, up to 7 days ahead."
- **Why:** A start more than 7 days ahead is a condition not met. Otherwise for R-01 does not say what the member sees.
- **Weight:** must fix
- **Status:** open

### F-05 A length other than 1 or 2 hours has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** "When no room is free for that start and length, the member is told so."
- **Why:** R-01 allows only 1 or 2 hours. Otherwise covers no free room for a start and length, not a length the member is not allowed to book. The member is not told what they see.
- **Weight:** must fix
- **Status:** open

### F-06 Seeing another member's booking has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** "A member sees only their own bookings."
- **Why:** A member who asks for someone else's booking is not allowed. Otherwise for R-02 covers cancel, not this look-up, so it does not say what that member sees.
- **Weight:** must fix
- **Status:** open

### F-07 Confirming before the start has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** "Confirm arrival from the start until 15 minutes after the start."
- **Why:** Confirming before the start is a condition not met. Otherwise for R-03 covers a late confirm, a second confirm, and the wrong member, not an early confirm.
- **Weight:** must fix
- **Status:** open

### F-08 The next member is not told when too little time remains
- **Attribute:** PRD-J12
- **Quote:** "When fewer than 30 minutes remain, the room stays unused until the slot ends."
- **Why:** Another member may try to book that leftover time. Otherwise says the room stays unused, not what that member sees.
- **Weight:** must fix
- **Status:** open

### F-09 Two members booking leftover time at once has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** "After a release, another member may book the remaining time of that slot when at least 30 minutes remain."
- **Why:** Two members can try that leftover slot at once. R-01 Otherwise covers two members booking a normal slot. R-03 Otherwise does not say what the second member sees.
- **Weight:** must fix
- **Status:** open

### F-10 Leftover length and start are left undecided
- **Attribute:** PRD-J13
- **Quote:** "at 10:15 the room shows as free until 12:00"
- **Why:** A member booking that room would notice a 10:15 start and a length that is not 1 or 2 hours. The paper does not decide the start, the length, or whether this booking follows the same rules as R-01. That is left for a later lane, and it is not a risk or an open question.
- **Weight:** must fix
- **Status:** open

### F-11 The 15-minute confirm window is not one clear moment
- **Attribute:** PRD-J13
- **Quote:** "Confirm arrival from the start until 15 minutes after the start."
- **Why:** The same requirement also says a booking is released "when 15 minutes have passed", and the example says nobody confirms "by 10:15" so "at 10:15" the room is free. A member confirming at 10:15 would notice whether that confirm still holds the room. The paper does not decide that moment.
- **Weight:** must fix
- **Status:** open

### F-12 R-03 leftover booking contradicts R-01
- **Attribute:** PRD-J14
- **Quote:** "Book a free study room at Central for 1 or 2 hours, up to 7 days ahead."
- **Why:** R-01 allows only 1 or 2 hours. R-03 lets another member book remaining time, which the example shows as 10:15 to 12:00. The two requirements cannot both be followed for that booking.
- **Weight:** must fix
- **Status:** open

### F-13 Leftover booking contradicts whole-hour booking
- **Attribute:** PRD-J14
- **Quote:** "the room shows as free until 12:00 and the member is told their booking was released."
- **Why:** Programme context C-01 says study rooms are booked in whole hours. A booking from 10:15 until 12:00 is not a whole-hour booking, and 45 minutes left on a 1-hour slot is not a whole hour either.
- **Weight:** must fix
- **Status:** open

### F-14 The next member's booking of a released room is not a full step
- **Attribute:** PRD-J15
- **Quote:** "After a release, another member may book the remaining time of that slot when at least 30 minutes remain."
- **Why:** For unused rooms to go back to other members, the next member must book the freed room. That action sits inside R-03 with no example of its own, and R-01 still requires 1 or 2 hours. The step from release to a new booking is not there in a form a member can take.
- **Weight:** must fix
- **Status:** open
