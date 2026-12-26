+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 Members are not told they must confirm arrival
- **Attribute:** PRD-J15
- **Weight:** must fix
- **Status:** fixed
- **Quote:** "The member is told the room, day, start and length." / "If arrival is not confirmed by 15 minutes after the start, the booking ends, the room is free for a new booking, the member is told"
- **Why:** R-02 and R-06 tell the member the room, day, start and length, and B-09 tells them only after the booking has already ended for no arrival. No step tells the member that they must confirm arrival, or in which window. A member who turns up and does not confirm loses the room at 15 minutes, and the booking counts toward E-02 as sat empty. The path from booking to E-02 is missing that step.

### F-02 A cancel after the start is not classified for E-02
- **Attribute:** PRD-J09
- **Weight:** must fix
- **Status:** fixed
- **Quote:** "A booking cancelled before it starts is not counted as sat empty." / "See their own upcoming bookings, and cancel one of them. The room is then free for that hour. The cancel counts toward L-02." / "A booking is upcoming from the moment it is made until it has ended at its end time, been cancelled, or ended because arrival was not confirmed."
- **Why:** B-15 keeps a booking upcoming after it has started, so R-03 lets the member cancel then. E-02 says only that a cancel before the start is not sat empty. B-09 counts a room as sat empty when the booking started and arrival was not confirmed. A tester cannot say whether a cancel at 14:10, with no arrival confirmed, counts toward E-02, toward L-02, or both. That leaves the E-02 target uncountable in that case.

### F-03 Member cancel after arrival contradicts the used-booking end
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Status:** fixed
- **Quote:** "See their own upcoming bookings, and cancel one of them." / "If the member confirmed arrival, the booking ends at its end time, the room is free, and the booking does not count as sat empty." / "A booking is upcoming from the moment it is made until it has ended at its end time, been cancelled, or ended because arrival was not confirmed."
- **Why:** After arrival is confirmed, B-15 still calls the booking upcoming until its end time, so R-03 lets the member cancel it and free the room. B-16 says that same booking ends at its end time and the room is free then. A builder cannot tell whether the member may end a used booking early.
