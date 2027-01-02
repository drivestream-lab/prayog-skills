+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members book Central study rooms themselves, and fewer booked rooms sit empty because nobody turned up. The window for every measure below is 8 weeks after the first release. Source: brief.

### E-01 Members book study rooms without staff
- **Measure:** Share of study room bookings made without staff. Target: 70%.
- **Counted from:** the booking record of each study room booking, once the item is live. A booking is made without staff when the member created it (B-07). The number rises when members create bookings themselves, and falls when staff create them.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms that sit empty because nobody turned up. Target: under 10%, from 22%.
- **Counted from:** the booking record and the arrival confirmation on that booking, once the item is live. A booked room sits empty when the booking started and the member did not confirm arrival (B-09). The number falls when members turn up and confirm arrival. A booking cancelled before it starts is not counted as sat empty. A member cannot cancel after the start (B-17), so that case does not arise. A booking staff cancel after it starts is not counted as sat empty, because staff ended it.
- **Hold:** must

### Counted limits
- **L-01:** Time for staff to cancel or move a booking. Level: under 1 minute. Counted from a timed staff cancel or move, from the moment staff start that action to the moment the booking is cancelled or moved. The number rises when staff cannot find the booking or cannot finish the change in one action.
- **L-02:** Member cancellations per 100 bookings. Level: under 8. Counted from the booking record: cancellations made by the member, per 100 bookings created in the same window. The number rises when members cancel. A booking that ends because arrival was not confirmed is not a member cancellation (B-09). A member cancel is only before the start (B-17).

### Limits held by rules
- **L-03:** Central only, its 6 study rooms. Held by B-01.
- **L-04:** 1 or 2 hours, at most 7 days ahead. Held by B-02.
- **L-05:** No payments. Held by B-06.
- **L-06:** At most 2 upcoming room bookings. Held by B-05.
- **L-07:** Monday to Saturday, 09:00 to 18:00. Held by B-04.
- **L-08:** Whole hours. Held by B-03.

## Rules

### B-01 First release is Central only
- **Rule:** Members and staff book only Central’s 6 study rooms. The event hall and the other branches are not booked in this release.
- **Source:** brief

### B-02 Booking length and horizon
- **Rule:** One booking is 1 hour or 2 hours, and its start is at most 7 days after the moment it is made.
- **Source:** brief

### B-03 Whole hours
- **Rule:** A study room is booked in whole hours. A booking starts on the hour.
- **Source:** brief

### B-04 Opening hours
- **Rule:** A study room may be booked for members only Monday to Saturday, and only so that the whole booking sits inside 09:00 to 18:00.
- **Source:** brief

### B-05 Upcoming bookings per member
- **Rule:** One member may hold at most 2 upcoming room bookings.
- **Source:** brief

### B-06 No payments
- **Rule:** No payment is taken for a study room booking.
- **Source:** brief

### B-07 Made without staff
- **Rule:** A booking is made without staff when the member created it. A booking staff created for a member is made with staff, even if the member later uses or cancels it. A later staff cancel or move does not change how the booking was made.
- **Source:** proposed

### B-08 Who may book
- **Rule:** Only a person the library already recognises as a member may hold a study room booking. A member books for themselves. Staff may create a booking for a named member.
- **Source:** proposed

### B-09 Arrival and empty rooms
- **Rule:** When a booking is made, the member is told that they must confirm arrival at the room from 10 minutes before its start until 15 minutes after its start, or the booking will end and the room will be freed. The member confirms arrival for their own booking at the room in that window. If arrival is not confirmed by 15 minutes after the start, the booking ends, the room is free for a new booking, the member is told, and the booking counts as a room that sat empty because nobody turned up. That ending is not a member cancellation.
- **Source:** proposed

### B-10 What a member can see
- **Rule:** A member sees whether each Central study room is free for a time they may book, and sees their own bookings. A member does not see who holds another booking, or any other member’s bookings.
- **Source:** proposed

### B-11 What staff can see
- **Rule:** Staff see each study room booking at Central, including the member who holds it, the room, the start, the length, and whether arrival was confirmed, so they can cancel or move it.
- **Source:** proposed

### B-12 Staff keep the same booking limits
- **Rule:** A booking staff create or move still keeps B-01, B-02, B-03, B-04, B-05 and B-06.
- **Source:** proposed

### B-13 One holder at a time
- **Rule:** A study room has at most one booking for any hour. The first booking that is accepted holds that hour. A later attempt for the same room and hour is refused.
- **Source:** proposed

### B-14 Staff cancel or move in one action
- **Rule:** Staff cancel or move a booking by naming that booking and the change. A move names the new room, start, or both, and the member is told the new room and time. A cancel frees the room and the member is told.
- **Source:** proposed

### B-15 What upcoming means
- **Rule:** A booking is upcoming from the moment it is made until it has ended at its end time, been cancelled, or ended because arrival was not confirmed.
- **Source:** proposed

### B-16 A used booking ends on time
- **Rule:** If the member confirmed arrival, the booking ends at its end time, the room is free, and the booking does not count as sat empty.
- **Source:** proposed

### B-17 A member cancels only before the start
- **Rule:** A member may cancel their own booking only before its start. After the start they cannot cancel it. After arrival is confirmed, the booking stays held until its end time (B-16).
- **Source:** proposed

## Requirements

### R-01 A member sees which study rooms are free
- **Who:** A member
- **Can:** See, for a day and hour they may book under B-01 to B-04, which of Central’s 6 study rooms are free, without seeing who holds a booked room (B-10).
- **Example:** On Monday 1 March 2027 at 10:00, a member asks which Central study rooms are free on Tuesday 2 March 2027 at 14:00 for 1 hour. Room 3 is free and room 1 is booked. Pass: the member is shown that room 3 is free and room 1 is not, and is not shown who booked room 1. Fail: a booked room is shown as free, or the holder of room 1 is named.
- **Affects:** the member; any member who already holds a booking on that hour, whose name stays hidden; staff, who can see the same rooms
- **Expectation:** E-01
- **Otherwise:** If the day or hour is outside B-01 to B-04, the member is told which limit stops that time, and no booking is made.

### R-02 A member books a free study room
- **Who:** A member
- **Can:** Book one free Central study room for 1 or 2 hours, without staff, when B-01 to B-06 and B-08 and B-13 hold. The member is told the room, day, start and length, and that they must confirm arrival at the room from 10 minutes before the start until 15 minutes after the start, or the booking will end and the room will be freed (B-09). The booking is recorded as made without staff (B-07). No payment is taken (B-06).
- **Example:** On Monday 1 March 2027 at 10:00, a member who holds 0 upcoming bookings books Central room 3 for 2 hours starting Tuesday 2 March 2027 at 14:00. Pass: that member holds 1 upcoming booking for room 3 from 14:00 to 16:00, the booking is marked made without staff, 0 payments are taken, and the member is told they must confirm arrival at room 3 from 13:50 until 14:15 on that Tuesday. Fail: the room stays free, staff had to create the booking, or the member is not told they must confirm arrival in that window.
- **Affects:** the member; other members who may want that room and hour; staff, who no longer have to create this booking
- **Expectation:** E-01
- **Otherwise:** If another member’s booking for that room and hour is accepted first, this member is told the room is no longer free, and this member holds no new booking. If the member already holds 2 upcoming bookings, they are told that limit, and no new booking is made.

### R-03 A member sees and cancels their own booking
- **Who:** A member
- **Can:** See their own upcoming bookings, including that they must confirm arrival and the window in B-09, and cancel one of them before its start (B-17). The room is then free for that hour. The cancel counts toward L-02.
- **Example:** A member holds 1 upcoming booking for Central room 3 on Tuesday 2 March 2027 from 14:00 to 16:00. They see that booking on Monday 1 March 2027 at 10:30, then cancel it at 11:00. Pass: they are shown that they must confirm arrival at room 3 from 13:50 until 14:15 that Tuesday, they then hold 0 upcoming bookings, room 3 is free at 14:00 and 15:00 that Tuesday, and 1 member cancellation is recorded. Fail: the booking still holds the room, another member’s booking is cancelled, or they are not shown that they must confirm arrival in that window.
- **Affects:** the member; other members who may then book that room; staff, who can see the room is free
- **Expectation:** E-01
- **Otherwise:** If the member tries to cancel a booking they do not hold, nothing changes and they are told it is not their booking. If the booking has already ended, nothing changes and they are told it has ended. If the booking has already started, nothing changes and they are told they can cancel only before the start.

### R-04 A member confirms arrival
- **Who:** A member
- **Can:** Confirm arrival at the room for their own booking in the window in B-09. The booking then stays held until its end time (B-16), and it does not count as a room that sat empty.
- **Example:** A member holds Central room 3 on Tuesday 2 March 2027 from 14:00 to 16:00. They confirm arrival at 14:05. Pass: the booking is marked arrived, room 3 stays held until 16:00, and that booking is not counted as sat empty. Fail: the booking ends at 14:15 as if nobody turned up.
- **Affects:** the member; staff, who can see that arrival was confirmed; other members, who cannot take the room while it stays held
- **Expectation:** E-02
- **Otherwise:** If the member tries to confirm arrival after 15 minutes past the start, the booking has already ended under R-05, they are told the booking has ended, and the room is not given back to them by that late confirmation. If they try to confirm another member’s booking, nothing changes and they are told it is not their booking. If they confirm arrival a second time in the window, the booking stays held and they are told it is already confirmed.

### R-05 A booking ends when nobody confirms arrival
- **Who:** The member who booked
- **Can:** Have that booking end 15 minutes after the start when they have not confirmed arrival. They are told. The room is then free for other members. The booking counts as a room that sat empty (B-09).
- **Example:** A member holds Central room 3 on Tuesday 2 March 2027 from 14:00 to 16:00 and does not confirm arrival. At 14:15, pass: the booking has ended, the member has been told, room 3 is free from 14:15, and that booking counts toward E-02 as sat empty. Fail: room 3 stays held until 16:00 with nobody confirmed.
- **Affects:** the member who booked; other members who may then book the room; staff, who no longer release the room by hand
- **Expectation:** E-02
- **Otherwise:** If the member confirmed arrival in time, the booking does not end at 14:15 and the room stays held.

### R-06 Staff book a room for a member
- **Who:** Staff
- **Can:** Create a study room booking for a named member when B-01 to B-06, B-08, B-12 and B-13 hold. The member is told the room, day, start and length, and that they must confirm arrival at the room from 10 minutes before the start until 15 minutes after the start, or the booking will end and the room will be freed (B-09). The booking is recorded as made with staff (B-07).
- **Example:** On Monday 1 March 2027 at 10:00, staff book Central room 2 for a named member for 1 hour starting Tuesday 2 March 2027 at 11:00. That member holds 0 upcoming bookings. Pass: the member holds 1 upcoming booking for room 2 at 11:00, the booking is marked made with staff, and the member is told they must confirm arrival at room 2 from 10:50 until 11:15 on that Tuesday. Fail: the booking is marked made without staff, the member is not named, or the member is not told they must confirm arrival in that window.
- **Affects:** staff; the member who will hold the booking; other members who may want that room and hour
- **Expectation:** E-01
- **Otherwise:** If that member already holds 2 upcoming bookings, staff are told that limit, and no new booking is made. If the room and hour are already held, staff are told the room is not free.

### R-07 Staff cancel a booking
- **Who:** Staff
- **Can:** Find a study room booking at Central and cancel it. The room is then free. The time to do this stays under 1 minute (L-01, B-11, B-14). The member who held it is told. A staff cancel after the start is not counted as sat empty.
- **Example:** Staff open the booking for Central room 2 on Tuesday 2 March 2027 at 11:00 and cancel it. Pass: the booking is cancelled in under 1 minute, the member is told, and room 2 is free at 11:00. Fail: the cancel takes 1 minute or more, or the member is not told.
- **Affects:** staff; the member who held the booking; other members who may then book the room
- **Expectation:** E-01
- **Otherwise:** If the booking has already ended or been cancelled, nothing changes and staff are told it is no longer held.

### R-08 Staff move a booking
- **Who:** Staff
- **Can:** Find a study room booking at Central and move it to another free room, another allowed time, or both, keeping B-12. The time to do this stays under 1 minute (L-01, B-11, B-14). The member is told the new room and time. The old hour is then free.
- **Example:** Staff move a member’s booking of Central room 2 on Tuesday 2 March 2027 at 11:00 for 1 hour to room 4 at 11:00 the same day. Room 4 is free. Pass: the move finishes in under 1 minute, the member is told they now hold room 4 at 11:00, room 2 is free at 11:00, and room 4 is held. Fail: the move takes 1 minute or more, or the member is not told.
- **Affects:** staff; the member who holds the booking; other members who may want the old hour or the new hour
- **Expectation:** E-01
- **Otherwise:** If the new room and hour are already held, or the new time breaks B-02 to B-04, nothing changes and staff are told why. A move of one booking the member already holds does not raise that member above 2 upcoming bookings.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month.

### K-02 Two desk staff leave in February
- **Kind:** fact
- **Check:** The Head of library services stated that two desk staff leave in February.

### K-03 Members may cancel to avoid a no-show
- **Kind:** bet
- **Measure:** Member cancellations per 100 bookings reach 8 or more in the 8 weeks after the first release.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Any study room booking outside Central’s 6 study rooms in the first release.
- Taking payment for a study room booking.
