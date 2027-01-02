+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Book otherwise misses booking length and how far ahead
- **Attribute:** PRD-J12
- **Quote:** When the start is not on the hour, the member is told a booking starts on the hour.
- **Why:** R-01 says B-02 holds, and B-02 also says a booking is 1 or 2 whole hours and at most 7 days ahead. Otherwise says what the member sees when the start is not on the hour, but not when the length is not 1 or 2 hours or the start is more than 7 days ahead. A builder could refuse those tries, clamp them, or accept them, and a member would notice.
- **Weight:** must fix
- **Status:** open

### F-02 Staff move does not say the booking rules still hold
- **Attribute:** PRD-J13
- **Quote:** Cancel any booking, or move it to another free room or time. B-04 holds.
- **Why:** R-01 says B-02 holds for a member booking. R-04 lets staff move a booking to another room or time and names only B-04. It does not say the moved booking must still be 1 or 2 whole hours, start on the hour, stay at most 7 days ahead, and stay in the 6 Central rooms. A member would notice a move to 14:30 or to a day more than 7 days ahead.
- **Weight:** must fix
- **Status:** open

### F-03 Confirm arrival does not say the member must be at the room
- **Attribute:** PRD-J13
- **Quote:** Confirm arrival until 15 minutes after the start.
- **Why:** R-03 never says whether confirm arrival can be done only at the room or from anywhere. If a member can confirm without being there, a no-show can keep the room, and the no-show target can be missed. A member would notice having to be in the room, or being able to confirm from home.
- **Weight:** must fix
- **Status:** open

### F-04 Upcoming is not defined for the booking limit
- **Attribute:** PRD-J13
- **Quote:** A member holds at most 2 upcoming bookings.
- **Why:** B-03 and R-05 count upcoming bookings, but the paper never says whether a booking that has started still counts. A member with a booking in progress who tries to book another would notice if one build allows it and another refuses it.
- **Weight:** must fix
- **Status:** open

### F-05 A 1-hour no-show still leaves the room unused
- **Attribute:** PRD-J09
- **Quote:** When no whole hour of that slot has yet to start, the rest of the slot stays unused until it ends.
- **Why:** The Outcome asks for a no-show rate under 10%, down from 22%, and says rooms nobody uses go back to other members. B-02 allows 1-hour bookings. R-03 releases a no-show, but a 1-hour slot then has no whole hour left to book, so that room still sits unused. The requirements do not say what else happens so that target can be reached for 1-hour bookings.
- **Weight:** must fix
- **Status:** open
