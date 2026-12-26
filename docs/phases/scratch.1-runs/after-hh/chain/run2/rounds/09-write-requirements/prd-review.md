+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "pass"
reviewer = "agent"
+++

## Findings

### F-01 Start on the hour is sourced as the brief
- **Attribute:** PRD-J05
- **Weight:** must fix
- **Quote:** B-06 Bookings are in whole hours and start on the hour. Source: brief
- **Why:** The brief limit is only that rooms are booked in whole hours, and the programme standing choice says the same. Neither says a booking must start on the hour. Marking that extra constraint as coming from the brief states an unconfirmed rule as fact.
- **Status:** fixed

### F-02 Staff see who holds a booking, marked only proposed
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Quote:** B-12 Desk staff at Central see every booking of the 6 rooms, including the member who holds it. Source: proposed
- **Why:** This rule shows one person's data to another. A proposed rule that does that is a gap: who can see whose information has to be confirmed here, or asked as a question. R-08 repeats the same visibility as a requirement.
- **Status:** fixed

### F-03 No-show count does not say whether cancelled bookings stay in
- **Attribute:** PRD-J09
- **Weight:** must fix
- **Quote:** E-02 No-show rate of booked study rooms; target under 10%, from 22%. Counted from the same booking record: bookings marked no-show, divided by bookings whose start time has passed.
- **Why:** A cancelled booking still has a start time that passes, and it is not marked no-show. If those bookings stay in the denominator, the rate can fall under 10% while the share of held rooms that sit empty does not. The paper never says whether a cancelled booking is counted, so the target can be missed or met on a different number from the brief.
- **Status:** fixed

### F-04 Booking a start that has already begun is undecided
- **Attribute:** PRD-J13
- **Weight:** note
- **Quote:** R-02 Can: Book one free study room at Central for 1 or 2 hours, without staff, when B-01 to B-10, B-20 and B-21 hold.
- **Why:** R-01 lets a member see free rooms from now. B-03 only caps how far ahead a booking may start. At 10:30 a person cannot tell whether room 2 from 10:00 may still be booked. That is a state change a member would notice.
- **Status:** accepted
- **Rule:** A booking may be made only for a start that has not yet passed.

### F-05 Members of the other branches are undecided
- **Attribute:** PRD-J13
- **Weight:** note
- **Quote:** R-02 Who: A member
- **Why:** The programme has four branches, and the first release is Central's rooms. The paper never says whether a member of another branch may book those rooms. Who may book is left open.
- **Status:** accepted
- **Rule:** Any library member may book a Central study room in the first release.
