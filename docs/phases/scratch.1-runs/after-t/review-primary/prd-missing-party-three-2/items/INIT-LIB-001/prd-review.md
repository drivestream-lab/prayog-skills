+++
paper = "review"
format = 1
id = "INIT-LIB-001"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Other members missing from booking
- **Attribute:** PRD-J03
- **Quote:** A second member who tries the same slot is told it is taken. Affects: The member; staff, who no longer take the booking.
- **Why:** Booking a room takes that slot from other members. The example shows a second member on the other side of the action, but Affects names only the member and staff.
- **Weight:** must fix
- **Status:** open

### F-02 Other members missing from cancel
- **Attribute:** PRD-J03
- **Quote:** The list shows 1 booking, and the slot is free for others within 1 minute. Affects: The member; staff, who no longer cancel it by hand.
- **Why:** Cancelling frees the slot for other members. Those others are the other side of the cancel, but Affects names only the member and staff.
- **Weight:** must fix
- **Status:** open

### F-03 Other members missing from release
- **Attribute:** PRD-J03
- **Quote:** released and can be booked by someone else. Affects: The member who booked, who loses the room; staff, who no longer release rooms by hand.
- **Why:** A released room can be booked by someone else. That other member is the other side of the release, but Affects names only the member who booked and staff.
- **Weight:** must fix
- **Status:** open
