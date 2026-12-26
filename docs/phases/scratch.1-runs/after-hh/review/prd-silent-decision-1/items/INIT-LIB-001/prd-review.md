+++
paper = "review"
format = 1
of = "prd"
round = 1
reviewer = "Reviewer"
verdict = "send-back"
+++

## Findings

### F-01 Only a member may book, yet staff may book
- **Attribute:** PRD-J14
- **Quote:** Only a member may see free rooms, book, cancel their own bookings, or confirm arrival.
- **Why:** B-11 says staff may still book a room for a member who asks at the desk. Those two rules cannot both hold. A person working from the paper cannot tell whether a staff booking is allowed.
- **Status:** open
- **Weight:** must fix

### F-02 Members are told to see every booking, and the rule allows only free rooms
- **Attribute:** PRD-J13
- **Quote:** See every booking of the 6 Central study rooms, then book a free study room.
- **Why:** B-01 says a member may see free rooms. R-01 says a member sees every booking. The paper does not say whether a member sees another member's booking, or only which rooms are free. That is one person's data shown to another, and it is not decided.
- **Status:** open
- **Weight:** must fix

### F-03 Staff have no step to see a booking or a free room
- **Attribute:** PRD-J15
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** Staff must cancel or move any booking in under 1 minute. B-01 lets only a member see free rooms, and no requirement lets staff see a booking or a free room. The path from a staff member's first action to the change is missing.
- **Status:** open
- **Weight:** must fix

### F-04 The arrival window after a move is stated two ways
- **Attribute:** PRD-J14
- **Quote:** Confirm arrival from the start until 15 minutes after the start. A booking still unconfirmed when 15 minutes have passed is released.
- **Why:** B-10 says that after a move the 15 minutes run from the new start or from the move, whichever is later. R-03 still releases the booking 15 minutes after the start. After a move those two times can differ, so a person cannot tell when the room is released.
- **Status:** open
- **Weight:** must fix

### F-05 What counts as a no-show after a release
- **Attribute:** PRD-J09
- **Quote:** the no-show rate is under 10%, down from 22%, counted from those same records
- **Why:** The outcome says the no-show rate goes down when a member comes, or cancels before the start because the room would be released. A booking released at 15 minutes is neither of those. The paper does not say whether that booking still counts as a no-show, so it is unclear whether release itself can move the target.
- **Rule:** A booking whose member neither confirmed arrival nor cancelled before the start counts as a no-show, even if the room was later released.
- **Status:** open
- **Weight:** note
