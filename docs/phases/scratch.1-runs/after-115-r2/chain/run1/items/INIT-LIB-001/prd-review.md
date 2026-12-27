+++
paper = "review"
format = 1
of = "prd"
round = 2
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### FND-01 Confirming arrival does not require the member to be in the room
- **Attribute:** PRD-J09
- **Quote:** "The member who holds a booking confirms arrival from 15 minutes before start until 15 minutes after start"
- **Why:** EXP-02 counts a booked room as sitting empty because nobody turned up when start passed, the member did not cancel, and no arrival was confirmed. REQ-05 and RUL-13 let the member confirm arrival in that window and do not say the member is in the room. Staff confirm under RUL-14 and REQ-06 only when that member is in the room. A member could confirm without turning up, the room could still sit empty, and the share would still move. The requirements are then not enough to reach the EXP-02 target of under 10%.
- **Status:** accepted
- **Weight:** must fix

### FND-02 Staff cancel and move do not say whether the booking may already have started
- **Attribute:** PRD-J13
- **Quote:** "Cancel a Central study room booking so the room is free for that time."
- **Why:** REQ-10 and REQ-11 let staff cancel or move a booking and do not say whether that booking may already have started. A member who confirmed arrival would notice if staff could still cancel or move them out. That is left undecided.
- **Rule:** Staff may cancel or move a booking only until it starts.
- **Status:** open
- **Weight:** note

### FND-03 EXP-02 counts a no-show at start, while arrival may still be confirmed after start
- **Attribute:** PRD-J14
- **Quote:** "a booked room sits empty because nobody turned up when the start time passed, the member did not cancel before start, and no arrival was confirmed."
- **Why:** RUL-13 lets the member confirm arrival until 15 minutes after start. REQ-05's example confirms at 10:10 for a 10:00 booking and keeps the room held. RUL-15 ends the booking only if arrival is not confirmed by 15 minutes after start. If EXP-02 is counted when start has passed and no arrival is yet confirmed, a member who turns up and confirms at 10:10 is still a no-show. The Outcome also says the share moves when a member confirms arrival, with no cutoff at start. The count and the arrival rules cannot both be followed, and the EXP-02 target of under 10% would be read against the wrong set of bookings.
- **Status:** open
- **Weight:** must fix
