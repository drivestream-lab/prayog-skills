+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "send-back"
reviewer = "reviewer"
+++

## Findings

### F-01 Free-room example has no room setup
- **Attribute:** PRD-J01
- **Quote:** Pass if the list names only free rooms and does not name who booked a taken room.
- **Why:** The example never sets up which rooms are free or taken. A person cannot say whether the list names only free rooms.
- **Weight:** must fix
- **Status:** open

### F-02 Second hour of a 2-hour booking is not decided
- **Attribute:** PRD-J13
- **Quote:** Book 1 of the 6 study rooms at the Central branch for 1 or 2 whole hours, on a whole hour the branch is open to members that has not started
- **Why:** A member would notice whether 2 hours may run into an hour the branch is closed. The paper decides only that the start hour is open.
- **Weight:** must fix
- **Status:** open

### F-03 Booking when the second hour is taken has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the room is already booked for that hour, the member sees that it is not free.
- **Why:** R-02 lets a member book 2 hours. Otherwise does not say what the member sees when the room is free at the start hour and booked for the next hour.
- **Weight:** must fix
- **Status:** open

### F-04 Staff booking when the second hour is taken has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the room is already booked, staff see that it is not free.
- **Why:** R-03 uses the same 1 or 2 hour limit as R-02. Otherwise does not say what staff see when the room is free at the start hour and booked for the next hour.
- **Weight:** must fix
- **Status:** open

### F-05 Staff move when the second hour is taken has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the new room and hour are already booked, staff see that the move is not made and the old booking still stands.
- **Why:** R-11 lets staff change the length to 2 hours. Otherwise does not say what staff see when the new room is free at the start hour and booked for the next hour.
- **Weight:** must fix
- **Status:** open

### F-06 Staff cancel of a no-show booking has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the booked hours have ended, staff see that there is nothing to cancel. If the booking was already cancelled or released, staff see that there is nothing to cancel.
- **Why:** R-07 ends an unconfirmed booking more than 10 minutes after the start, before the booked hours end. Otherwise does not say what staff see if they then try to cancel.
- **Weight:** must fix
- **Status:** open

### F-07 Staff move of a booking that is no longer held has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the booked hours of the old booking have ended, staff see that there is nothing to move.
- **Why:** R-11 lets staff move a booking until the hours end. Otherwise does not say what staff see if the booking was already cancelled, or ended because arrival was not confirmed.
- **Weight:** must fix
- **Status:** open
