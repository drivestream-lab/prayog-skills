+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "in-review"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 R-01 omits other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer take the booking.
- **Why:** Booking a room takes that slot from other members. The example has a second member who tries the same slot and is told it is taken, so other members are a party this requirement affects. They are not named.
- **Weight:** must fix
- **Status:** open

### F-02 R-02 omits other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer cancel it by hand.
- **Why:** Cancelling frees the slot. The example says the slot is free for others within 1 minute, so other members are a party this requirement affects. They are not named.
- **Weight:** must fix
- **Status:** open

### F-03 R-03 omits the member who can take the released room
- **Attribute:** PRD-J03
- **Quote:** Affects: The member who booked, who loses the room; staff, who no longer release rooms by hand.
- **Why:** The requirement says a released booking can be booked by someone else. That other member is a party on the other side of the release. They are not named.
- **Weight:** must fix
- **Status:** open
