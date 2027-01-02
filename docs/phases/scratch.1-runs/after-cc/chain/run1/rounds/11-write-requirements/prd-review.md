+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 The staff-time target does not say what moves it
- **Attribute:** PRD-J09
- **Weight:** must fix
- **Quote:** Time for a staff member to cancel or move a booking, counted from the staff time record. Target: under 1 minute.
- **Why:** Each target must name what makes its number move. The first two Outcome measures do. This third target names the record and the number, and stops. A reader cannot tell which behaviour is meant to bring staff time under 1 minute.
- **Status:** fixed

### F-02 When a booking stops counting as upcoming is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** A member holds at most 2 upcoming room bookings, counted from the booking record.
- **Why:** The cap depends on which bookings are upcoming. Cancel is shown to drop the count. The paper never says whether a booking that has started, been confirmed, ended, or become a no-show still counts. A member would notice being blocked, or not, from the next booking.
- **Status:** fixed

### F-03 Whether a member may move their own booking is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** Move a study room booking that has not started by changing the room, the date, the start time, or the length of 1 or 2 hours, within the same limits as a new booking.
- **Why:** Who may change a booking is a decision a user would notice. Staff move is granted here. The paper never says whether the member who holds the booking may move it, or must cancel and book again.
- **Status:** fixed

### F-04 Whether a booking must start on the hour is not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** choosing the room, the date, the start time and a length of 1 or 2 whole hours
- **Why:** Length is limited to whole hours. Start time is not limited to the hour. A member would notice whether 10:30 is allowed. Whole-hour length, hour-long examples, and a rebooking at 14:00 after a 13:10 no-show do not decide the start.
- **Status:** fixed

### F-05 Booking Otherwise does not cover a person who is not a member
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the member tries to book a room at another branch, or the event hall, the member sees that this booking is not offered.
- **Why:** Otherwise must say what the person sees when they are not allowed. Viewing already tells a non-member they cannot look. Booking never says what a non-member sees if they try to book.
- **Status:** fixed

### F-06 Booking Otherwise does not cover a start that is not ahead
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the length is not 1 or 2 hours, or the start is more than 7 days ahead, or the hours fall outside opening hours, or the branch is closed that day, the member sees that the booking cannot be made and why.
- **Why:** The action is allowed when the start is at most 7 days ahead. Otherwise covers a start too far ahead, and not a start that is not ahead, such as a time that has already passed today. The member is not told what they see in that case.
- **Status:** fixed

### F-07 Staff booking Otherwise does not cover a booking the member did not ask for
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the room is not free, or a limit is not met, staff see that the booking cannot be made and why, and the member is told the same.
- **Why:** Staff may make the booking when the member asks. Otherwise never says what staff or the member see if staff try to book when the member did not ask. The same Otherwise also never says what a person who is not staff sees if they try this action.
- **Status:** fixed

### F-08 Staff cancel Otherwise does not cover a person who is not staff
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the member tries to cancel after the start time, the member still cannot; only staff can cancel then.
- **Why:** After finding a not-allowed gap, the same line was tested on every requirement. Staff cancel says the member cannot cancel after the start. It does not say what a person who is not staff sees if they try the staff cancel of a booking that has not ended.
- **Status:** fixed

### F-09 Move Otherwise does not cover a booking that is cancelled or a no-show
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Quote:** If the booking has already started, staff see that it cannot be moved.
- **Why:** A cancelled booking, and a no-show booking, may still have a start time in the future. Something the move depends on is then missing. Otherwise says what staff see if the booking has started, and not what they see if it is cancelled or already a no-show. It also does not say what a person who is not staff sees if they try to move a booking.
- **Status:** fixed
