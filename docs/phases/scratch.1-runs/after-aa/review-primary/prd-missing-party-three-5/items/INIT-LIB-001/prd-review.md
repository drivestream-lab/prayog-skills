+++
paper = "review"
format = 1
of = "prd"
round = 1
reviewer = "Reviewer"
verdict = "send-back"
+++

## Findings

### F-01 Other members are missing from booking
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer take the booking.
- **Why:** Booking a free room takes that slot from other members. The example shows a second member who tries the same slot and is told it is taken, so that member loses the room. The requirement names the booking member and staff, and leaves other members unnamed.
- **Weight:** must fix
- **Status:** open

### F-02 Other members are missing from cancel
- **Attribute:** PRD-J03
- **Quote:** the slot is free for others within 1 minute.
- **Why:** Cancelling a booking frees the slot for other members, who gain a room they can book. The Affects line names the member and staff, and does not name those other members.
- **Weight:** must fix
- **Status:** open

### F-03 Other members are missing from release
- **Attribute:** PRD-J03
- **Quote:** A booking not confirmed 15 minutes after its start is released and can be booked by someone else.
- **Why:** Releasing a room lets someone else book it, so that other member gains the room. The Affects line names the member who booked and staff, and does not name the member who can take the released room.
- **Weight:** must fix
- **Status:** open
