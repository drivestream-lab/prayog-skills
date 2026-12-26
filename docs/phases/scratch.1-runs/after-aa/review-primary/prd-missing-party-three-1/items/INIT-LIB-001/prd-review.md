+++
paper = "review"
format = 1
of = "prd"
round = 1
reviewer = "Reviewer"
verdict = "send-back"
+++

## Findings

### F-01 R-01 omits other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer take the booking.
- **Why:** Booking a room takes that slot from other members. The example itself has a second member who is told the slot is taken. Other members lose the room, so they are a party the requirement must name.
- **Weight:** must fix
- **Status:** open

### F-02 R-02 omits other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer cancel it by hand.
- **Why:** Cancelling frees the slot. The example says the slot is free for others within 1 minute. Those other members gain the room, so they are a party the requirement must name.
- **Weight:** must fix
- **Status:** open

### F-03 R-03 omits the member who can take the released room
- **Attribute:** PRD-J03
- **Quote:** Affects: The member who booked, who loses the room; staff, who no longer release rooms by hand.
- **Why:** A released booking can be booked by someone else. That other member gains the room, so they are a party the requirement must name.
- **Weight:** must fix
- **Status:** open
