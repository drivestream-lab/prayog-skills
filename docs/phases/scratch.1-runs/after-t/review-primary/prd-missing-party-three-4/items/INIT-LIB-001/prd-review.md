+++
paper = "review"
format = 1
id = "INIT-LIB-001"
of = "prd"
round = 1
reviewer = "Reviewer"
verdict = "send-back"
+++

## Findings

### F-01 Booking does not name other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer take the booking.
- **Why:** R-01 lets a member take a free room, so other members can no longer book that slot. The example even has a second member told the slot is taken. Affects names the booking member and staff, and leaves out the other members on the other side of the booking.
- **Weight:** must fix
- **Status:** open

### F-02 Cancel does not name other members
- **Attribute:** PRD-J03
- **Quote:** Affects: The member; staff, who no longer cancel it by hand.
- **Why:** R-02 frees a cancelled slot for others within 1 minute, as the example says. Those other members are a party the cancel affects. Affects names the cancelling member and staff, and leaves the other members out.
- **Weight:** must fix
- **Status:** open

### F-03 Release does not name the next member
- **Attribute:** PRD-J03
- **Quote:** Affects: The member who booked, who loses the room; staff, who no longer release rooms by hand.
- **Why:** R-03 releases an unconfirmed booking so it can be booked by someone else. That next member is the party on the other side of the release. Affects names the member who booked and staff, and leaves the next member out.
- **Weight:** must fix
- **Status:** open
