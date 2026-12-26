+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "draft"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members can book a Central study room for a set time, and booked rooms are used.

E-01. Share of study room bookings made without staff, counted over the 8 weeks after the first release is available. Target: 70%. Counted from the record of each study room booking once the item is live: whether that booking was made without staff or with staff. The number moves when a booking is made.

E-02. Share of booked study rooms where nobody turned up, counted over the 8 weeks after the first release is available. Target: under 10%, down from 22%. Counted from the record of each study room booking once the item is live: whether that booking was a no-show. The number moves when a booking is marked a no-show or is not.

E-03. Time for a staff member to cancel or move a booking. Target: under a minute. Counted from the record of each staff cancel and each staff move once the item is live: the time from the staff member starting that action to the booking being cancelled or moved. The number moves when staff finish a cancel or a move.

L-05. Member cancellations stay under 8 in 100 bookings. Counted from the record of study room bookings and of member cancellations once the item is live. The number moves when a member cancels a booking, and when a booking is made. A member cancel is not refused in order to hold this rate.

L-06 is held when a booking is made or moved: a member may hold at most 2 upcoming room bookings. What counts as upcoming is Q-07.

## Rules

### B-01 First release covers Central only, its 6 study rooms
- **Source:** brief

### B-02 A booking is 1 or 2 hours
- **Source:** brief

### B-03 Study rooms are booked in whole hours
- **Source:** context

### B-04 A booking starts at most 7 days after the moment it is made or moved
- **Source:** brief

### B-05 A member may hold at most 2 upcoming room bookings
- **Source:** brief

### B-06 There are no payments
- **Source:** brief

### B-07 A study room may be booked only during the hours Central is open to the public
- **Source:** Q-04

### B-08 A member sees only whether each Central study room is free or taken for a time, with no name. Staff see the name of the member who booked it
- **Source:** Q-03

### B-09 A member may cancel their own booking any time before the start. After the start they cannot cancel
- **Source:** Q-02

### B-10 The member has 15 minutes after the start to confirm arrival. If they do not, the booking is a no-show and the rest of that booking is released so another member can take the room
- **Source:** Q-01

### B-11 A member may move their own booking to another free Central study room or another allowed time, if the new booking keeps every booking limit. A move does not count as a cancellation
- **Source:** Q-05

### B-12 If two people try to take the same room for overlapping times, the first accepted booking holds the room and the second is refused and told the room is taken
- **Source:** proposed

### B-13 A refused book, move, cancel, or confirm tells the person which condition failed. The booking stays as it was
- **Source:** proposed

### B-14 A no-show carries no fine
- **Source:** brief

## Requirements

### R-01 Member sees free or taken rooms
- **Who:** A member
- **Can:** see, for a time, whether each of Central's 6 study rooms is free or taken, with no other member's name (B-01, B-08)
- **Example:** A member asks which rooms are free at 10:00 on a day Central is open. They see free or taken for each of the 6 rooms, and 0 member names.
- **Otherwise:** If the time is outside Central's public hours, they are told rooms cannot be booked then (B-07, B-13). If they ask about another branch or the event hall, they are told this covers Central study rooms only (B-01). Whether a booking may run past closing is Q-14.
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-02 Member books a study room without staff
- **Who:** A member
- **Can:** book one of Central's 6 study rooms without staff, keeping B-01 to B-07. Who the booking is for is Q-11. When a booking may start is Q-06. Whether one member may hold two bookings that overlap is Q-13
- **Example:** A member who holds 0 upcoming bookings books study room 1 for 2 hours starting at 10:00, 3 days ahead, during hours Central is open. The booking is held, and they then hold 1 upcoming booking.
- **Otherwise:** If a booking limit fails, or the room is taken, the booking is refused (B-12, B-13). No payment is asked (B-06).
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-03 Member sees their own bookings
- **Who:** A member
- **Can:** see their own study room bookings: room, start, length of 1 or 2 hours, and whether arrival is still to be confirmed
- **Example:** A member who holds 1 upcoming booking opens their bookings and sees that 1 booking, including whether arrival is confirmed.
- **Otherwise:** They do not see another member's booking (B-08). If they hold 0 bookings, they see that they hold 0.
- **Expectation:** E-01
- **Affects:** the member, desk staff

### R-04 Member moves their own booking
- **Who:** A member
- **Can:** move their own booking, keeping B-11. When they may move is Q-09
- **Example:** A member who holds 1 upcoming booking for room 1 at 10:00 for 1 hour moves it to room 2 at 14:00 for 1 hour, 2 days ahead. They still hold 1 upcoming booking, and the move counts as 0 cancellations.
- **Otherwise:** If the new time or room fails a booking limit, the move is refused and the original booking stays (B-13).
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-05 Member cancels before the start
- **Who:** A member
- **Can:** cancel their own booking any time before its start (B-09). The room is then free for that time
- **Example:** A member who holds 1 upcoming booking cancels it 2 hours before the start. They then hold 0 upcoming bookings, and that room shows as free for that time.
- **Otherwise:** After the start they cannot cancel (B-09, B-13). If they do not confirm arrival, B-10 applies. A cancel of a booking that is already cancelled or released is refused (B-13).
- **Expectation:** E-01
- **Affects:** the member, other members, desk staff

### R-06 Member confirms arrival
- **Who:** A member
- **Can:** confirm arrival for their booking, from the start until 15 minutes after the start (B-10). How arrival is confirmed is Q-08
- **Example:** A member with a booking starting at 10:00 confirms arrival at 10:10. The booking is not a no-show, and the room stays held for the rest of the 1 or 2 hours.
- **Otherwise:** A confirm before the start, or more than 15 minutes after the start, is refused (B-13). A second confirm of the same booking is refused (B-13). If they never confirm, B-10 applies.
- **Expectation:** E-02
- **Affects:** the member, other members, desk staff

### R-07 Staff see a no-show and the released room
- **Who:** Desk staff
- **Can:** see that a booking with no arrival confirm within 15 minutes of the start is a no-show, and that the rest of that booking is released, without releasing it by hand (B-10)
- **Example:** A booking starts at 10:00 for 2 hours. At 10:15 the member has not confirmed. Staff see that 1 booking as a no-show, and the room as free from 10:15 for the rest of that booking.
- **Otherwise:** If the member confirmed within 15 minutes, staff see the booking as held, not a no-show. Whether another member may take leftover time shorter than 1 hour is Q-10. There is no fine (B-14).
- **Expectation:** E-02
- **Affects:** desk staff, the member, other members

### R-08 Staff see who booked a room
- **Who:** Desk staff
- **Can:** see the name of the member who booked a Central study room, and that booking's room, start, length, and whether arrival is confirmed (B-08)
- **Example:** Staff look at study room 1 at 10:00 and see the name of the 1 member who booked it, the start, the length, and whether arrival is confirmed.
- **Otherwise:** A member asking about the same room and time sees only free or taken, with no name (B-08).
- **Expectation:** E-03
- **Affects:** desk staff, the member

### R-09 Staff cancel a booking
- **Who:** Desk staff
- **Can:** cancel a study room booking. How long they may cancel is Q-12
- **Example:** Staff cancel 1 booking that has not started. The member who held it then holds 1 fewer upcoming booking, and the room shows as free for that time.
- **Otherwise:** If the booking is already cancelled, released, or ended, the cancel is refused and staff are told it is no longer held (B-13). A staff cancel counts as 0 member cancellations.
- **Expectation:** E-03
- **Affects:** desk staff, the member, other members

### R-10 Staff move a booking
- **Who:** Desk staff
- **Can:** move a study room booking to another free Central study room or another allowed time, keeping every booking limit. How long they may move is Q-12
- **Example:** Staff move 1 booking from room 1 at 10:00 to room 3 at 11:00, both for 1 hour. The member who holds it now has room 3 at 11:00.
- **Otherwise:** If the new room is taken or the new time breaks a booking limit, the move is refused, staff are told which condition failed, and the original booking stays (B-12, B-13).
- **Expectation:** E-03
- **Affects:** desk staff, the member, other members

### R-11 Staff book for a member
- **Who:** Desk staff
- **Can:** make a study room booking for a member, keeping B-01 to B-07. Whether a member may book only for themselves is Q-11
- **Example:** Staff book study room 4 for 1 member for 1 hour starting at 15:00, 1 day ahead. That member then holds 1 more upcoming booking. The booking counts as made with staff.
- **Otherwise:** If a booking limit fails, or the room is taken, the booking is refused (B-12, B-13).
- **Expectation:** E-01
- **Affects:** desk staff, the member, other members

### R-12 Staff confirm arrival for a member
- **Who:** Desk staff
- **Can:** confirm arrival for the member who holds the booking, during the 15 minutes after the start, if Q-08 allows staff to confirm
- **Example:** A booking starts at 10:00. At 10:05 staff confirm arrival for that 1 member. The booking is not a no-show.
- **Otherwise:** A confirm before the start, or more than 15 minutes after the start, is refused (B-13). A second confirm of the same booking is refused (B-13). If nobody confirms, B-10 applies.
- **Expectation:** E-02
- **Affects:** desk staff, the member, other members

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, the bet is false.

### K-02 Central public opening hours are not a programme fact
- **Kind:** fact
- **Measure:** The hours Central is open to the public are not yet in the programme context. Q-04 needs those hours confirmed as a programme fact before this paper can be approved.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 Arrival confirmation and unused rooms
- **Owner:** asha
- **Options:** (a) The member has 15 minutes after the start to confirm arrival. If they do not, the booking is a no-show and the rest of that booking is released so another member can take the room. (b) The member has 30 minutes after the start to confirm arrival. If they do not, the booking is a no-show and the rest of that booking is released so another member can take the room. (c) The member may confirm at any time during the booking. If they never confirm, the booking is a no-show, and the room stays held until the booking ends. (d) The member has 15 minutes after the start to confirm arrival. If they do not, the booking is a no-show, and desk staff decide whether to release the room.
- **Recommendation:** (a)
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-02 Member cancellation
- **Owner:** asha
- **Options:** (a) A member may cancel any time before the start. After the start they cannot cancel; if they do not confirm arrival, Q-01 applies. (b) A member may cancel until 1 hour before the start. After that they cannot cancel; if they do not confirm arrival, Q-01 applies. (c) A member may cancel any time, including after the start. A cancel after the start counts as a cancellation, not a no-show, and the rest of the booking is released. (d) A member may cancel any time before the start, and until the arrival-confirmation window in Q-01 ends. A cancel in that window counts as a cancellation, not a no-show, and the room is released.
- **Recommendation:** (a)
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-03 What a member sees about another member's booking
- **Owner:** asha
- **Options:** (a) A member sees only whether each Central study room is free or taken for a time. They do not see another member's name or any other detail of that booking. (b) A member sees that a room is taken and the name of the member who booked it. (c) A member sees only their own bookings. Free and taken times are not shown; they try a time and are told if it is taken. (d) Only staff see who booked a room. Members see free or taken, with no name, and staff see the member's name.
- **Recommendation:** (d)
- **Answer:** (d). Answered by asha on 2026-12-26.

### Q-04 Hours a study room may be booked
- **Owner:** asha
- **Options:** (a) A study room may be booked only during the hours Central is open to the public. Those hours must be confirmed as a programme fact before this paper can be approved. (b) A study room may be booked from 09:00 to 17:00, every day. (c) A study room may be booked from 08:00 to 20:00, every day. (d) A study room may be booked at any hour of the day.
- **Recommendation:** (a)
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-05 Changing a booking a member already holds
- **Owner:** asha
- **Options:** (a) A member cannot move a booking. To change time or room they must cancel, if Q-02 still allows it, and book again. That cancel counts toward the cancellation limit. (b) A member may move their own booking to another free Central study room or another allowed time, as long as the new booking still keeps every booking limit. A move does not count as a cancellation. (c) A member may move their own booking only by asking staff. Staff move it. That move does not count as a member cancellation. (d) A member may move their own booking, and each move counts as a cancellation toward the 8 in 100 limit.
- **Recommendation:** (b)
- **Answer:** (b). Answered by asha on 2026-12-26.

### Q-06 When a booking may start
- **Owner:** asha
- **Options:** (a) A booking starts on the hour. (b) A booking starts on the hour or the half hour. (c) A booking may start at any minute. (d) A booking starts only at the times the desk already uses; those times must be confirmed before this paper can be approved.
- **Recommendation:** (a)

### Q-07 What counts as an upcoming booking
- **Owner:** asha
- **Options:** (a) A booking is upcoming until it ends, is cancelled, or is released as a no-show. (b) A booking is upcoming only until it starts. After the start it no longer counts toward the limit of 2. (c) A booking is upcoming until it ends or is cancelled. A no-show still counts until the original end. (d) A booking is upcoming from the moment it is made until it is cancelled, including after it has ended.
- **Recommendation:** (a)

### Q-08 How arrival is confirmed
- **Owner:** asha
- **Options:** (a) The member who holds the booking confirms at Central. Desk staff may confirm arrival for that member during the same 15 minutes. (b) The member who holds the booking confirms at Central. Staff may not confirm for the member. (c) The member may confirm from anywhere. Desk staff may also confirm for that member during the 15 minutes. (d) Only desk staff may confirm arrival, at Central, during the 15 minutes.
- **Recommendation:** (a)

### Q-09 When a member may move their booking
- **Owner:** asha
- **Options:** (a) A member may move their own booking only before its start. (b) A member may move their own booking until the 15 minute confirmation window ends, if they have not confirmed arrival. (c) A member may move their own booking any time before it ends, is cancelled, or is released. (d) A member may move their own booking only before its start, and only once.
- **Recommendation:** (a)

### Q-10 Leftover time after a no-show
- **Owner:** asha
- **Options:** (a) After a no-show release, a new booking still keeps every booking limit, including 1 or 2 hours. If less than 1 hour of the released booking remains, that remaining time stays free. (b) After a no-show release, another member may book the remaining time even if it is less than 1 hour, for that leftover length only. (c) After a no-show release, the room stays free until the next whole hour, then may be booked for 1 or 2 hours if that still fits before the original end. (d) After a no-show release, desk staff decide whether another member may take the leftover time.
- **Recommendation:** (b)

### Q-11 Who a booking may be made for
- **Owner:** asha
- **Options:** (a) A member books only for themselves. Desk staff may make a booking for a member. (b) A member may book for themselves or for another member. The booking counts toward the limit of the member whose name is on it. (c) A member books only for themselves. Desk staff may not make a booking for a member. (d) A member may book for another member only if desk staff confirm that booking.
- **Recommendation:** (a)

### Q-12 How long staff may cancel or move a booking
- **Owner:** asha
- **Options:** (a) Desk staff may cancel or move a booking until it ends, is cancelled, or is released. (b) Desk staff may cancel or move a booking only before its start. (c) Desk staff may cancel or move a booking until the start, and after the start only if the member has not confirmed arrival. (d) Desk staff may cancel a booking until it ends, but may move it only before the start.
- **Recommendation:** (c)

### Q-13 Overlapping bookings by one member
- **Owner:** asha
- **Options:** (a) A member may not hold two bookings whose times overlap. (b) A member may hold two bookings at the same time, in two different rooms, as long as they hold at most 2 upcoming. (c) A member may hold two overlapping bookings only if staff make the second. (d) A member may hold two overlapping bookings only if one of them has already been released as a no-show.
- **Recommendation:** (a)

### Q-14 A booking that runs past closing
- **Owner:** asha
- **Options:** (a) A booking must end at or before Central closes to the public. (b) A booking may start during open hours and run past closing. (c) A 1 hour booking may start in the last open hour; a 2 hour booking must end by closing. (d) A booking may start up to 1 hour after closing.
- **Recommendation:** (a)
