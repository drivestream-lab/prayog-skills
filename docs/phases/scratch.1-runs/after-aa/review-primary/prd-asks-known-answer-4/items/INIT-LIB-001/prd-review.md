+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Staff cancel or move names the wrong other members
- **Attribute:** PRD-J03
- **Quote:** Staff; the member whose booking changes, who is told by email; other members, who lose that room.
- **Why:** R-04 lets staff cancel a booking or move it to another free room or time. On a cancel, other members gain the freed slot; they do not lose a room. On a move, other members lose the destination room or time, and other members also gain the slot that was left. The Affects line names only other members who lose a room, so it misses the party on the other side of a cancel and the party who gains the vacated slot on a move.
- **Weight:** must fix
- **Status:** open

### F-02 Booking-limit question is already answered
- **Attribute:** PRD-J07
- **Quote:** How many upcoming bookings may one member hold?
- **Why:** Programme context F-02 already states that a member may hold at most 2 upcoming room bookings, from library policy. Q-02 asks that same question again.
- **Weight:** note
- **Status:** open
