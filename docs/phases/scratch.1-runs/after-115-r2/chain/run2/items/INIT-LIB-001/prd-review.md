+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "send-back"
reviewer = "reviewer"
+++

## Findings

### FND-01 Desk staff may mark arrival, then Otherwise refuses them
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Status:** fixed
- **Quote:** If someone who does not hold the booking tries to mark arrival, RUL-09 applies.
- **Why:** REQ-04 Who and RUL-10 both allow desk staff to mark that the member has arrived. Desk staff do not hold the booking. This Otherwise line refuses that same mark. A person working from the paper cannot tell whether a staff arrival mark is kept or refused.

### FND-02 Unused release is automatic in the rule and a staff or member action in the requirement
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Status:** fixed
- **Quote:** Treat a booking as unused when nobody has marked arrival by 15 minutes after the start, free the room, and let another member book any later whole hour of that booking that has not started.
- **Why:** RUL-10 says that if nobody has marked arrival by 15 minutes after the start, the booking is released as unused. REQ-05 Who is desk staff and any member who wants the room, and Can makes release something those people do. The paper does not say whether release happens on its own at 15 minutes, or only when staff or another member act. That is a contradiction about when the booking changes state and who may change it.

### FND-03 Desk staff seeing the member is a proposed rule that shows one person's data to another
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** fixed
- **Quote:** Desk staff can see the member, room, start, length and state of a Central study room booking.
- **Why:** RUL-12 is marked proposed, and it lets desk staff see which member holds a booking. That shows one person's data to another. A proposed rule is not enough for that. It needs an answer from the owner, or another confirmed source. OPQ-01 decides what a member sees, and does not decide what desk staff see.

### FND-04 A booking may start in an hour that has already begun or passed today
- **Attribute:** PRD-J13
- **Weight:** note
- **Status:** open
- **Quote:** starting today or up to 7 days ahead
- **Why:** REQ-02 and RUL-03 allow a start on the day the booking is made. Nothing says the start must still be in the future. A member at 10:00 could try to book 09:00 the same day, and the paper does not say whether that is allowed.
- **Rule:** A booking may start only at a whole hour that has not yet started.

### FND-05 Staff cancel or move is not limited to a booking that has not ended
- **Attribute:** PRD-J13
- **Weight:** note
- **Status:** open
- **Quote:** Cancel one booking, or move it to another free room or another allowed start or length, for the same member, in under a minute.
- **Why:** RUL-13 stops a member cancel after the start. REQ-07 does not say whether desk staff may cancel or move a booking after it has started, or after it has ended. Staff who must change a booking would have to guess.
- **Rule:** Desk staff may cancel or move a booking only until that booking has ended, and a move still keeps RUL-01 to RUL-08.

### FND-06 Only a Central member may make a booking, and desk staff also make bookings
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Status:** open
- **Quote:** Only a member of Central may make or hold a booking for a Central study room in this release.
- **Why:** RUL-08 says only a Central member may make a booking. REQ-06 lets desk staff make a booking for a named Central member, and the 70% measure counts bookings that desk staff make. A person working from the paper cannot tell whether a staff booking is allowed.

### FND-07 The room list window and the booking window are not the same
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Status:** open
- **Quote:** for each bookable hour in the next 7 days inside opening hours
- **Why:** REQ-01 lets a member see rooms for the next 7 days. REQ-02 lets a member book starting today or up to 7 days ahead, and RUL-03 lets the start day be the day the booking is made or at most 7 days after that day. A person cannot tell whether today is on the room list, or whether the seventh day ahead is on it.
