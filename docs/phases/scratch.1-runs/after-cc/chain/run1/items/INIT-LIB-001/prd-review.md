+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 The staff-time target does not say what moves it
- **Attribute:** PRD-J09
- **Weight:** must fix
- **Quote:** Time for a staff member to cancel or move a booking, counted from the staff time record. Target: under 1 minute.
- **Why:** Confirmed fixed. The Outcome now says staff cancel or move in one action, without remaking the booking.
- **Status:** fixed

### F-02 When a booking stops counting as upcoming is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** A member holds at most 2 upcoming room bookings, counted from the booking record.
- **Why:** Confirmed fixed. A booking now counts as upcoming until its start time, and Q-10 is answered.
- **Status:** fixed

### F-03 Whether a member may move their own booking is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** Move a study room booking that has not started by changing the room, the date, the start time, or the length of 1 or 2 hours, within the same limits as a new booking.
- **Why:** Confirmed fixed. R-10 lets the member move their own booking, and Q-11 is answered.
- **Status:** fixed

### F-04 Whether a booking must start on the hour is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** choosing the room, the date, the start time and a length of 1 or 2 whole hours
- **Why:** Confirmed fixed. Booking and both moves now require a start on the hour, and Q-12 is answered.
- **Status:** fixed

### F-05 Booking Otherwise does not cover a person who is not a member
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the member tries to book a room at another branch, or the event hall, the member sees that this booking is not offered.
- **Why:** Confirmed fixed. R-02 Otherwise now says a person who is not a member cannot book.
- **Status:** fixed

### F-06 Booking Otherwise does not cover a start that is not ahead
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the length is not 1 or 2 hours, or the start is more than 7 days ahead, or the hours fall outside opening hours, or the branch is closed that day, the member sees that the booking cannot be made and why.
- **Why:** Confirmed fixed. R-02 Otherwise now includes a start that is not still ahead.
- **Status:** fixed

### F-07 Staff booking Otherwise does not cover a booking the member did not ask for
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the room is not free, or a limit is not met, staff see that the booking cannot be made and why, and the member is told the same.
- **Why:** Confirmed fixed. R-03 Otherwise now covers a booking the member did not ask for.
- **Status:** fixed

### F-08 Staff cancel Otherwise does not cover a person who is not staff
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the member tries to cancel after the start time, the member still cannot; only staff can cancel then.
- **Why:** Confirmed fixed. R-08 Otherwise now says a person who is not staff cannot cancel as staff.
- **Status:** fixed

### F-09 Move Otherwise does not cover a booking that is cancelled or a no-show
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the booking has already started, staff see that it cannot be moved.
- **Why:** Confirmed fixed. R-09 Otherwise now covers a cancelled booking and a no-show.
- **Status:** fixed

### F-10 The end-of-hours example cannot pass
- **Attribute:** PRD-J01
- **Weight:** must fix
- **Quote:** another member who holds 0 upcoming room bookings books study room 2 for 1 hour starting at 12:00. That booking is made.
- **Why:** A person running this example would say fail. R-02 allows a booking only when the start is still ahead. At 12:00 a start of 12:00 is not still ahead.
- **Status:** open

### F-11 The end-of-hours example contradicts the booking start rule
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Quote:** another member who holds 0 upcoming room bookings books study room 2 for 1 hour starting at 12:00. That booking is made.
- **Why:** R-11 says the booking is made. R-02 refuses a start that is not still ahead, and R-11 says the later booking uses the same limits. Both cannot be true.
- **Status:** open

### F-12 End-of-hours Otherwise misses a start that is not still ahead
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If fewer than 1 hour remains in the day after the booking ends, another member sees that a 1 hour booking cannot be made.
- **Why:** After the hours end, a start at that hour is not still ahead. Otherwise does not say what the member sees then, or that the next hour is the one that can still be booked.
- **Status:** open

### F-13 Cancel Otherwise does not cover a person who is not a member
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the member tries to cancel another member's booking, they see that they cannot.
- **Why:** Otherwise covers a member cancelling someone else's booking. It does not say what a person who is not a member sees if they try to cancel.
- **Status:** open

### F-14 Arrival Otherwise does not cover a person who is not a member
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If another member tries to confirm this booking, they see that they cannot.
- **Why:** Otherwise covers another member and staff. It does not say what a person who is not a member sees if they try to confirm arrival.
- **Status:** open

### F-15 Member-move Otherwise does not cover a person who is not a member
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the member tries to move another member's booking, they see that they cannot.
- **Why:** Otherwise covers a member moving someone else's booking. It does not say what a person who is not a member sees if they try to move a booking.
- **Status:** open

### F-16 Arrival Otherwise does not cover a cancelled booking
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If another member tries to confirm this booking, they see that they cannot.
- **Why:** Confirm depends on a booking the member still holds. Otherwise does not say what the former holder sees if they try to confirm a cancelled booking.
- **Status:** open

### F-17 Whether staff may cancel a no-show is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** Cancel a study room booking at the Central branch that is not already cancelled and has not ended.
- **Why:** After a no-show the hours may not have ended. A user would notice whether staff can still cancel it, and whether it then counts as cancelled or stays a no-show. This is not decided, and it is not a risk or an open question.
- **Status:** open
