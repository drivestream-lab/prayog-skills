+++
paper = "review"
format = 1
of = "prd"
round = 2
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

### F-04 Cancel before the start after an early arrival confirm
- **Attribute:** PRD-J14
- **Weight:** must fix
- **Status:** open
- **Quote:** "A member may cancel their own booking only before its start. After the start they cannot cancel it. After arrival is confirmed, the booking stays held until its end time (B-16)." / "See their own upcoming bookings, including that they must confirm arrival and the window in B-09, and cancel one of them before its start (B-17)." / "Confirm arrival at the room for their own booking in the window in B-09. The booking then stays held until its end time (B-16)" / "from 10 minutes before its start until 15 minutes after its start"
- **Why:** The arrival window opens 10 minutes before the start, so a member can confirm arrival while the booking has not yet started. R-03 and the first sentence of B-17 then still let that member cancel, because the start has not come. R-04, B-16 and the last sentence of B-17 say that once arrival is confirmed the booking stays held until its end time. A builder cannot tell whether a cancel at 13:57, after arrival was confirmed at 13:55 for a 14:00 start, frees the room or is refused.

### F-05 A move does not restate the arrival window
- **Attribute:** PRD-J15
- **Weight:** note
- **Status:** open
- **Quote:** "A move names the new room, start, or both, and the member is told the new room and time." / "When a booking is made, the member is told that they must confirm arrival at the room from 10 minutes before its start until 15 minutes after its start"
- **Why:** B-09 ties the arrival window to the start. After a move the start or the room can change, so the window the member was told at booking can be wrong. R-08 and B-14 tell the member the new room and time, and do not tell them the new arrival window. A member who follows the old window can miss the new one, lose the room, and count toward E-02 as sat empty.
- **Rule:** When staff move a booking, the member is told the new room, the new time, and the arrival window for that new start.

### F-06 E-02 does not name the bookings in the share
- **Attribute:** PRD-J09
- **Weight:** note
- **Status:** open
- **Quote:** "Share of booked study rooms that sit empty because nobody turned up." / "A booking cancelled before it starts is not counted as sat empty." / "A booking staff cancel after it starts is not counted as sat empty, because staff ended it."
- **Why:** E-02 says which bookings are not sat empty, and does not say which bookings sit in the share. A booking cancelled before the start, or cancelled by staff after the start, could be left out of the share or kept in it as not empty. Those two counts can give different numbers against the same 10% target.
- **Rule:** E-02 is the share of study room bookings that started, and a booking cancelled before it starts is left out of that share.
