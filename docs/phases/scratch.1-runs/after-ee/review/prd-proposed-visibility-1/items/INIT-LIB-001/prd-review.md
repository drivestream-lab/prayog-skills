+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Proposed rule decides who sees who booked
- **Attribute:** PRD-J13
- **Quote:** Every member sees who booked a room.
- **Why:** This rule is marked proposed, and the options differ in who sees personal data. Q-02 already asked who may see who booked a room, and the owner answered (a): a member sees only their own bookings, staff see who booked each room, and the free-room list names no member. A proposed rule that should have been a question is a gap, and here the question was answered the other way while this rule still stands.
- **Weight:** must fix
- **Status:** open

### F-02 See and cancel still follows the proposed visibility rule
- **Attribute:** PRD-J13
- **Quote:** See their upcoming bookings and cancel any of them before it starts. B-04 holds.
- **Why:** Who can see whose bookings is a decision a member would notice. R-02 makes B-04 hold, so every member would see who booked a room. The answered Q-02 says a member sees only their own bookings. The next person could build either, and privacy would differ.
- **Weight:** must fix
- **Status:** open

### F-03 Staff cancel or move still follows the proposed visibility rule
- **Attribute:** PRD-J13
- **Quote:** Cancel any booking, or move it to another free room or time. B-04 holds.
- **Why:** R-04 also makes B-04 hold. The answered Q-02 says staff see who booked each room, while a member sees only their own bookings. Pointing this requirement at B-04 leaves who sees whose information open to two builds a user would notice.
- **Weight:** must fix
- **Status:** open

### F-04 Rejected visibility is still required
- **Attribute:** PRD-J05
- **Quote:** Every member sees who booked a room.
- **Why:** The Answer on Q-02 is the owner's decision, so (a) is confirmed: a member sees only their own bookings. B-04 states the opposite, and R-02 and R-04 say B-04 holds. That states as a requirement something the owner did not confirm.
- **Weight:** must fix
- **Status:** open

### F-05 Booking failures for length and lead time are not said
- **Attribute:** PRD-J12
- **Quote:** When the start is not on the hour, the member is told a booking starts on the hour.
- **Why:** B-02 also says a booking is 1 or 2 whole hours and at most 7 days ahead. R-01 Otherwise says what the member sees when the start is not on the hour, but not what they see when the length is not 1 or 2 hours, or when the start is more than 7 days ahead. Those are conditions that can fail, and the person building this would have to guess whether the member is told.
- **Weight:** must fix
- **Status:** open
