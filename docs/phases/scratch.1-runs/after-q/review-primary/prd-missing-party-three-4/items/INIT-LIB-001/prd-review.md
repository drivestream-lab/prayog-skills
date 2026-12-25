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

### F-01 R-01 does not name other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer take the booking.
- **Why:** Booking a free room takes that slot from other members. The example has a second member who is told the slot is taken, so they are a party the requirement affects, and Affects does not name them.
- **Weight:** must fix
- **Status:** open

### F-02 R-02 does not name other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer cancel it by hand.
- **Why:** Cancelling frees the slot for others, as the example says, so other members are a party the requirement affects. Affects names the member and staff only.
- **Weight:** must fix
- **Status:** open

### F-03 R-03 does not name the member who can take the released room
- **Attribute:** PRD-J03
- **Quote:** Affects: The member who booked, who loses the room; staff, who no longer release rooms by hand.
- **Why:** The requirement says a released booking can be booked by someone else. That other member is the party on the other side of the release, and Affects does not name them.
- **Weight:** must fix
- **Status:** open
