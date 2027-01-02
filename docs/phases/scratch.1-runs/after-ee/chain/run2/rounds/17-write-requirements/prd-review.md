+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 Upcoming is defined without a question
- **Attribute:** PRD-J13
- **Quote:** A booking is upcoming from when it is made until its booked start, unless it is cancelled first. A booking that is cancelled, a no-show, or past its booked start is not upcoming
- **Why:** This rule is marked proposed. The brief limits a member to at most 2 upcoming room bookings and does not say whether a booking still counts after its start. Counting only until the start, or counting until the booked end, changes that limit and what a member can still book while they sit in a room. That should have been a question.
- **Weight:** must fix
- **Status:** fixed

### F-02 The arrival confirmation window opens without a question
- **Attribute:** PRD-J13
- **Quote:** A member confirms arrival from the booked start until 15 minutes after the booked start
- **Why:** This rule is marked proposed. Q-01 decided when a missing confirmation becomes a no-show. It did not decide whether a member may confirm before the booked start. Allowing confirmation at booking time, or only from the start, changes whether a person can confirm without turning up, and so changes the no-show target. That should have been a question.
- **Weight:** must fix
- **Status:** fixed

### F-03 The winner of a booking race is chosen without a question
- **Attribute:** PRD-J13
- **Quote:** If two members try to book the same Central study room for any of the same hours, 1 booking is kept: the first one recorded. The other member does not hold those hours
- **Why:** This rule is marked proposed. Keeping the first booking, keeping neither, or leaving the pair to desk staff each leave a different member without the room. The options differ in what a person loses. That should have been a question.
- **Weight:** must fix
- **Status:** fixed

### F-04 A member cannot move a booking, and that was not asked
- **Attribute:** PRD-J13
- **Quote:** A member does not move their own booking. To change room or time before the start, the member cancels under B-11 and may book again under B-05
- **Why:** This rule is marked proposed. Letting a member move a booking, or forcing cancel and book again, changes how many member cancellations are counted. The brief keeps member cancellations under 8 in 100 bookings. The options differ in that limit, and in the time a member spends. That should have been a question.
- **Weight:** must fix
- **Status:** fixed

### F-05 A start that has already begun is not decided
- **Attribute:** PRD-J13
- **Quote:** A booking is 1 or 2 hours, and at most 7 days ahead
- **Why:** The rules say how far ahead a booking may be. They do not say whether a member or desk staff may book a whole hour that has already started, including the hour freed after a no-show. One build would offer that hour; another would refuse it. A user would notice. This is not a risk or an open question.
- **Weight:** must fix
- **Status:** fixed

### F-06 A clash between desk staff and a member is not decided
- **Attribute:** PRD-J13
- **Quote:** If two members try to book the same Central study room for any of the same hours, 1 booking is kept: the first one recorded.
- **Why:** B-15 covers two members. R-10 lets desk staff make a booking for a member, and R-02 lets a member book without staff. If staff and a member, or two staff, take the same free hours at once, the paper does not say whose booking stands. A user would notice which booking is kept.
- **Weight:** must fix
- **Status:** fixed

### F-07 Looking more than 7 days ahead has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** See, for each of the 6 Central study rooms, whether it is free or taken for each whole hour under B-06, up to 7 days ahead, under B-07
- **Why:** The Can limits the look-up to 7 days ahead. The Otherwise says what the member sees for another branch, a room that is not offered, or an hour that is not open. It does not say what the member sees when the hour is more than 7 days ahead. One build could show those hours; another could refuse them.
- **Weight:** must fix
- **Status:** fixed

### F-08 Booking a start that has already begun has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the room is already taken for any of those hours, or the member already holds 2 upcoming bookings, or the length is not 1 or 2 hours, or the start is more than 7 days ahead, or the hour is not open under B-06, the booking is not made and the member sees which of those is true.
- **Why:** R-02 lists the failed conditions the member is told about. A start that has already passed, or an hour that has already begun, is not among them, and no rule decides that case. The member cannot tell whether that booking is refused.
- **Weight:** must fix
- **Status:** fixed

### F-09 Staff looking up a room outside this release has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If no booking holds that room and hour, staff see that it is free.
- **Why:** R-04 lets desk staff see every Central study room booking. The Otherwise covers a free Central room and hour. It does not say what staff see if they ask about another branch or a room that is not one of the 6. R-01 tells a member that such a room is not offered. Staff are not told the same thing, so one build could show the room as free.
- **Weight:** must fix
- **Status:** fixed

### F-10 Staff booking the same hours at once has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If a limit in B-17 would be broken, the booking is not made and staff see which limit. If the room is taken, staff see that it is taken.
- **Why:** R-10 says what staff see when a limit would break or the room is already taken. It does not say what staff see when they, a member, or another staff member take the same free hours at the same time. R-02 covers that race only for two members. Staff cannot tell which booking stands.
- **Weight:** must fix
- **Status:** fixed
