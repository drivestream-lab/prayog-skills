+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 No-show target has no requirement that can move it
- **Attribute:** PRD-J09
- **Quote:** The no-show rate moves when a member confirms arrival, or a released whole hour that has not started is booked by someone else.
- **Why:** The Outcome says the no-show rate falls only if a member confirms arrival or an unused hour is released and booked again. No requirement lets a member confirm arrival, and no requirement releases a room nobody uses. K-01 is a bet that members will confirm; it does not give them the action, and it does not release the room. Without those steps the requirements cannot reach a no-show rate under 10%.
- **Weight:** must fix
- **Status:** open

### F-02 Path from booking to fewer empty rooms is incomplete
- **Attribute:** PRD-J15
- **Quote:** Members book study rooms at the Central branch themselves, and rooms nobody uses go back to other members.
- **Why:** A member can book, see and cancel, and staff can cancel or move. Nothing then lets the member confirm arrival, and nothing puts an unused hour back on the free list. Those are the steps the Outcome itself names for rooms going back to other members and for the no-show rate moving.
- **Weight:** must fix
- **Status:** open

### F-03 Arrival and release are left for a later lane
- **Attribute:** PRD-J13
- **Quote:** Only a member with a library card may see free rooms, book, see or cancel their own bookings, or confirm arrival.
- **Why:** B-01 allows a member to confirm arrival, but the paper never says when they confirm, what counts as arrival, or when a room nobody uses changes back to free. A member and the next booker would notice a different confirm window or a different release time. Those state changes are not decided here, and they are not a risk or an open question.
- **Weight:** must fix
- **Status:** open

### F-04 Booking Otherwise leaves length and lead time unsaid
- **Attribute:** PRD-J12
- **Quote:** When the start is not on the hour, the member is told a booking starts on the hour.
- **Why:** B-02 also requires a booking of 1 or 2 whole hours and at most 7 days ahead. R-01 Otherwise says what the member sees when the start is not on the hour, when the slot is taken, and when no room is free, but not what they see when the length is not 1 or 2 hours or the start is more than 7 days ahead. One builder could refuse those bookings and another could hold them.
- **Weight:** must fix
- **Status:** open

### F-05 Staff move Otherwise leaves the booking limits unsaid
- **Attribute:** PRD-J12
- **Quote:** When the new room or time is already taken, the staff member is told it is taken and the booking stays as it was.
- **Why:** R-04 lets staff move a booking to another free room or time. Otherwise covers a taken slot, a person who is not staff, and a second try, but not a new time that is not on the hour, not 1 or 2 whole hours, or more than 7 days ahead. B-02 still binds those bookings, and the staff member is not told what they see when that condition is not met.
- **Weight:** must fix
- **Status:** open
