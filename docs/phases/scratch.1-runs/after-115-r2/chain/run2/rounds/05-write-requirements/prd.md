+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

A member of Central can secure a study room for their own use, and a booked room is used rather than left empty. Desk staff can still change a booking quickly.

The measures are the brief's, with the same numbers.

- Share of Central study room bookings made without staff. Target: 70%. By when: within 8 weeks of the first release. Counted from the booking record of each Central study room booking: who made it, the member or desk staff. The share rises when a member makes the booking, and falls when desk staff make it.
- Share of Central study room bookings where nobody turned up. Target: under 10%. By when: within 8 weeks of the first release. Baseline: 22% (desk log, November 2026). Counted from the booking record: whether the member who booked arrived under RUL-10. The share rises when a booking ends with nobody turned up, and falls when the member arrives or the member cancels before the start.
- Time for staff to cancel or move one booking. Target: under a minute. Counted from the staff-action record: the time from the staff member starting that cancel or move to the booking record showing the change. The time rises when the change takes longer.

Counted limits, once the item is live:

- LIM-01. Branches in the first release: 1 (Central). Study rooms in the first release: 6. Counted from the booking record: every booking names Central and one of those 6 rooms.
- LIM-02. Hours in one booking: 1 or 2. Counted from the booking record: the length of each booking.
- LIM-03. Days ahead a booking may be made: at most 7. Counted from the booking record: the start day minus the day the booking was made.
- LIM-04. Payments taken for a study room booking: 0. Counted from the booking record: payments on each booking.
- LIM-05. Member cancellations in 100 bookings: under 8. Counted from the booking record: cancels marked as made by the member, per 100 bookings.
- LIM-06. Upcoming room bookings one member may hold: at most 2. Counted from the booking record: upcoming bookings held by that member (FCT-02).
- LIM-07. Bookings sit inside Monday to Saturday, 09:00 to 18:00. Counted from the booking record: start and end of each booking (FCT-03).

## Rules

### RUL-01 First release is Central and its 6 study rooms
- **Source:** brief
- A booking in this release is only for one of the 6 study rooms at Central.

### RUL-02 A booking is 1 or 2 whole hours
- **Source:** brief
- A booking lasts 1 hour or 2 hours, and starts on the hour (CHC-01).

### RUL-03 A booking is at most 7 days ahead
- **Source:** brief
- The start day is the day the booking is made, or at most 7 days after that day.

### RUL-04 A booking takes no payment
- **Source:** brief
- Nobody pays to make, hold, change or cancel a study room booking.

### RUL-05 A member holds at most 2 upcoming bookings
- **Source:** context
- A member may hold at most 2 upcoming study room bookings (FCT-02). An upcoming booking is one that has not ended, been cancelled, or been released as unused.

### RUL-06 Bookings sit inside opening hours
- **Source:** context
- A booking starts and ends on Monday to Saturday, from 09:00 to 18:00 (FCT-03).

### RUL-07 A booking is only for the member who books it
- **Source:** brief
- The member who holds the booking is the only person the booking is for. A member may not book a study room for a guest.

### RUL-08 Only a Central member may book
- **Source:** brief
- Only a member of Central may make or hold a booking for a Central study room in this release.

### RUL-09 A refused action changes nothing
- **Source:** proposed
- When an action is not allowed, nothing changes and the person is told why.

### RUL-10 Arrival and unused release
- **Source:** proposed
- The member who holds the booking has turned up when that member, or desk staff, marks arrival from the start until 15 minutes after the start. If nobody has marked arrival by then, nobody turned up: the booking is released as unused and the room is free for any later whole hour of that booking that has not started.

### RUL-11 What a member sees of other bookings
- **Source:** OPQ-01
- A member sees whether each of the 6 rooms is free or booked for each bookable hour. A member sees the name on a booking only when that booking is their own.

### RUL-12 Desk staff see what they need to change a booking
- **Source:** OPQ-02
- Desk staff can see the member, room, start, length and state of a Central study room booking.

### RUL-13 A member cancel is only by that member before the start
- **Source:** proposed
- A member cancellation is a cancel made by the member who holds the booking, before the start. A cancel or move by desk staff is not a member cancellation. After the start, the member cannot cancel.

### RUL-14 A move keeps the same member
- **Source:** proposed
- When desk staff move a booking, the member stays the same. The room, the start, or the length may change, still inside RUL-01 to RUL-08.

## Requirements

### REQ-01 A member sees free study rooms
- **Who:** A member of Central
- **Can:** See the 6 Central study rooms and, for each bookable hour in the next 7 days inside opening hours, whether the room is free or booked.
- **Example:** On Monday at 10:00, member M1 looks at Wednesday. Room 3 is free at 14:00 and booked at 15:00. M1 sees 1 free hour and 1 booked hour, and does not see the name of the member who holds 15:00. Pass if both hours show that way.
- **Otherwise:** If M1 is not a member of Central, M1 is told that and sees no rooms. If a room has no free hour in those 7 days, M1 sees that room as booked for every hour.
- **Expectation:** EXP-01
- **Affects:** member of Central, other members, desk staff

### REQ-02 A member books a free room for themselves
- **Who:** A member of Central
- **Can:** Book one free Central study room for 1 or 2 whole hours, for their own use, starting today or up to 7 days ahead, inside opening hours, while they hold fewer than 2 upcoming bookings, with no payment.
- **Example:** Member M1 holds 0 upcoming bookings and books room 3 on Wednesday 14:00 for 2 hours. The booking record shows M1, room 3, 14:00, 2 hours, made by M1, payment 0. Pass if that record is written and room 3 is then booked for 14:00 and 15:00.
- **Otherwise:** If the room is taken, M1 already holds 2 upcoming bookings, the hours or day are outside the rules, or M1 is not a Central member, RUL-09 applies. If M1 and member M2 both try to book room 3 for Wednesday 14:00, one booking is kept and the other member is told the room is taken.
- **Expectation:** EXP-01
- **Affects:** member of Central, other members, desk staff

### REQ-03 A member sees and cancels their own upcoming booking
- **Who:** A member of Central
- **Can:** See their own upcoming bookings, with room, start and length, and cancel one of them before it starts.
- **Example:** Member M1 holds 1 upcoming booking for room 3 on Wednesday 14:00 for 2 hours. M1 cancels it on Tuesday. The booking record shows a member cancellation, M1 holds 0 upcoming bookings, and room 3 is free at 14:00 and 15:00. Pass if all 3 of those are true.
- **Otherwise:** If the booking has already started, M1 cannot cancel it and is told why. If M1 tries to cancel a booking that is not theirs, RUL-09 applies. After a cancel, another member may book that room.
- **Expectation:** EXP-02
- **Affects:** member of Central, other members, desk staff

### REQ-04 The member who booked arrives and uses the room
- **Who:** The member who holds the booking, or desk staff
- **Can:** Mark that the member has arrived, from the start until 15 minutes after the start, so the member can use the room for the booked hours.
- **Example:** Member M1 holds room 3 on Wednesday 14:00 for 2 hours. At 14:10 M1 marks arrival. The booking record shows that M1 turned up. Pass if that mark is stored and the booking is not released at 14:15.
- **Otherwise:** If arrival is marked after 15 minutes, the booking has already been released as unused and the late mark changes nothing. If desk staff mark arrival for the member who holds the booking, the mark is kept. If someone who is neither that member nor desk staff tries to mark arrival, RUL-09 applies.
- **Expectation:** EXP-02
- **Affects:** member of Central, other members, desk staff

### REQ-05 An unused booking is released
- **Who:** The member who holds the booking, other members of Central, and desk staff
- **Can:** Have a booking released as unused on its own, with nobody acting, when nobody has marked arrival by 15 minutes after the start, so the room is free and another member may book any later whole hour of that booking that has not started.
- **Example:** Member M1 holds room 3 on Wednesday 14:00 for 2 hours. Nobody marks arrival by 14:15, and nobody releases the booking by hand. The booking record shows nobody turned up, and room 3 is free at 15:00. Pass if both are true. Member M2 can then book room 3 at 15:00 for 1 hour.
- **Otherwise:** If arrival was marked in time, the booking is not released. The hour that has already started is not offered as a new 1-hour booking. Desk staff and other members cannot hold the booking open past 15 minutes after the start when nobody has marked arrival.
- **Expectation:** EXP-02
- **Affects:** member of Central, other members, desk staff

### REQ-06 Desk staff book a room for a member
- **Who:** Desk staff
- **Can:** Make a booking for a named Central member, under the same limits as a booking the member makes.
- **Example:** Member M1 asks the desk. Staff book room 2 for M1 on Thursday 11:00 for 1 hour. The booking record shows M1, room 2, 11:00, 1 hour, made by desk staff, payment 0. Pass if that record is written.
- **Otherwise:** If M1 already holds 2 upcoming bookings, or the slot is not allowed, RUL-09 applies and staff are told why. A booking made by staff counts as made with staff in the 70% measure.
- **Expectation:** EXP-01
- **Affects:** member of Central, other members, desk staff

### REQ-07 Desk staff cancel or move a booking in under a minute
- **Who:** Desk staff
- **Can:** Cancel one booking, or move it to another free room or another allowed start or length, for the same member, in under a minute.
- **Example:** Staff open the booking of member M1 for room 3 on Wednesday 14:00 for 2 hours, and move it to room 4 at 14:00 for 2 hours. The staff-action record shows 40 seconds, the booking record shows room 4, and room 3 is free at 14:00 and 15:00. Pass if the change is stored in under 1 minute.
- **Otherwise:** If the new slot is not free or not allowed, RUL-09 applies. A staff cancel or move is not a member cancellation. The member can see the changed booking.
- **Expectation:** EXP-03
- **Affects:** member of Central, other members, desk staff

## Risks

### RSK-01 Two desk staff leave in February
- **Kind:** fact
- A person can check the leaving dates now. If they leave before the first release, fewer staff remain for the bookings still made at the desk.

### RSK-02 Members may not book without staff
- **Kind:** bet
- **Measure:** Share of Central study room bookings made without staff, within 8 weeks of the first release. False if that share is under 70%.

### RSK-03 No-shows may not fall without fines
- **Kind:** bet
- **Measure:** Share of Central study room bookings where nobody turned up, within 8 weeks of the first release. False if that share is 10% or more.

### RSK-04 Member cancellations may rise
- **Kind:** bet
- **Measure:** Member cancellations in 100 bookings. False if that count is 8 or more.

### RSK-05 Arrival may not be marked even when the member came
- **Kind:** bet
- **Measure:** Share of Central study room bookings where nobody turned up, within 8 weeks of the first release. False if that share is 10% or more and a check of 20 used rooms finds the member was in the room without an arrival mark.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review. The library has four branches (FCT-01).
- Fines for no-shows, because they need a separate policy review.
- A member booking a room for a guest, because the first release is for a member to book a room for their own use (RUL-07).
- Sunday bookings, because Central is open to members Monday to Saturday (FCT-03).

## Open questions

### OPQ-01 May a member see who booked a study room?
- **Owner:** sponsor
- **Kind:** personal-data
- **Options:** (a) A member sees only whether a room is free or booked, and never a member name. (b) A member sees the name of the member who booked each booked hour. (c) A member sees whether a room is free or booked, and sees a name only on a booking that is their own.
- **Weighing:** (a) Gain: no member sees another member's name, and the room list stays short. Cost: a member cannot tell from the room list which booking is theirs, so they must look at a separate list of their own bookings. Example: member M1 sees room 3 booked at 15:00 and does not see that the booking is M1's own. (b) Gain: a member can see who holds a room. Cost: one member's name is shown to another member. Example: member M1 sees that member M2 booked room 3 at 15:00. (c) Gain: a member can see their own booking on the room list, and still does not see another member's name. Cost: the room list must tell the member's own booking apart from other bookings. Example: member M1 sees room 3 booked at 15:00 under M1's own name, and sees room 4 booked at 15:00 with no name.
- **Recommendation:** (c) A member sees whether a room is free or booked, and sees a name only on a booking that is their own.
- **Answer:** (c) A member sees whether a room is free or booked, and sees a name only on a booking that is their own.
- **Source:** recommendation
- **Decided by:** write-requirements
- **Status:** assumed

### OPQ-02 May desk staff see which member holds a study room booking?
- **Owner:** sponsor
- **Kind:** personal-data
- **Options:** (a) Desk staff see the member, room, start, length and state of a Central study room booking. (b) Desk staff see the room, start, length and state, and do not see which member holds the booking. (c) Desk staff see which member holds a booking only when that member is at the desk asking about it.
- **Weighing:** (a) Gain: desk staff can find the right booking and change it in under a minute, including when the member is not at the desk. Cost: desk staff see which member holds each booking. Example: staff open the 14:00 booking for room 3 and see that member M1 holds it, then move it. (b) Gain: desk staff do not see which member holds a booking. Cost: staff cannot tell whose booking they are changing, so a cancel or move in under a minute is hard, and a member who is not at the desk cannot be named. Example: staff see room 3 booked at 14:00 with no member name, and cannot tell whether it is M1's booking. (c) Gain: desk staff see a member's name only when that member asks at the desk. Cost: staff cannot change a booking when the member is not there, and a move still needs the name. Example: member M1 is not at the desk; staff see room 3 booked at 14:00 and cannot see that M1 holds it.
- **Recommendation:** (a) Desk staff see the member, room, start, length and state of a Central study room booking. Staff must still change a booking quickly, and the brief keeps that staff work.
- **Answer:** (a) Desk staff see the member, room, start, length and state of a Central study room booking.
- **Source:** recommendation
- **Decided by:** write-requirements
- **Status:** assumed
