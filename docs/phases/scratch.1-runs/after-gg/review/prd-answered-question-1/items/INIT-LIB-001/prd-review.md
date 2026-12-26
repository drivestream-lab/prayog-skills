+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Library card is stated as coming from the brief
- **Attribute:** PRD-J05
- **Quote:** Only a member with a library card may see free rooms, book, see or cancel their own bookings, or confirm arrival.
- **Why:** The brief speaks of members and staff. It never says a library card is required. The programme context does not say it either. A card rule is therefore unconfirmed, yet B-01 is sourced as brief and every member requirement treats the card as fact. A later lane could admit any member, or only a member who holds a card, and a user would notice.
- **Weight:** must fix
- **Status:** open

### F-02 One member may hold two rooms at the same time
- **Attribute:** PRD-J13
- **Quote:** A member holds at most 2 upcoming bookings.
- **Why:** B-03 limits how many upcoming bookings a member holds. No rule says those bookings must be for different hours. A member could book two of the six rooms for the same start, sit in one, and leave the other empty. Other members would lose a room. The next person could allow that overlap or forbid it, and a user would notice.
- **Weight:** must fix
- **Status:** open

### F-03 After a release, the hour already started is not decided
- **Attribute:** PRD-J13
- **Quote:** at 10:15 the 11:00 hour shows as free and the member is told their booking was released.
- **Why:** R-03 decides that a later whole hour may be booked by someone else. It does not say whether the member who booked must leave at 10:15, or may stay until 11:00 because that hour cannot be rebooked. Those are two different things the member in the room would notice.
- **Weight:** must fix
- **Status:** open

### F-04 Staff cancel or move after the start does not say what happens to a later hour
- **Attribute:** PRD-J13
- **Quote:** Staff may cancel or move a booking until it ends.
- **Why:** R-03 says what another member may book after a no-show release. B-10 lets staff cancel or move a booking until it ends, including after it has started. The paper never says whether a remaining whole hour of that slot then becomes free. After a 10:00 two-hour booking is cancelled at 10:15, one build frees 11:00 and another leaves 11:00 unused. A member looking for a room would notice.
- **Weight:** must fix
- **Status:** open
