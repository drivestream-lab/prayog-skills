+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members at Central hold a study room for the hour they will use it, without needing staff to make the booking. Measures are read within 8 weeks of the first release.

Share of study room bookings made without staff. Target: 70%. By when: within 8 weeks. Counted from the Central study-room booking record. The number moves when a booking is made by a member or by staff.

No-show rate of booked study rooms. Target: under 10%, from 22%. By when: within 8 weeks. Counted from the same record. The number moves when a booked member checks in, or when the booking is marked a no-show under RUL-12.

Time for staff to cancel or move a booking. Target: under a minute. Counted from the same record, from the moment staff start to find the booking until the change is held. The number moves when staff finish a cancel or a move.

Member cancellations stay under 8 in 100 bookings (LIM-01). Counted from the same record: member cancellations under RUL-13, divided by bookings made. A booking is 1 or 2 hours (LIM-02). A booking is at most 7 days ahead (LIM-03). No payments (LIM-04): counted from the same record as the number of bookings that take a payment, which stays 0. First release is Central only, its 6 study rooms (LIM-05). A member may hold at most 2 upcoming room bookings (LIM-06). Bookings sit inside Monday to Saturday, 09:00 to 18:00 (LIM-07). Each of those limits is held by the rules below and counted from the same record.

## Rules

### RUL-01 The first release is Central only, its 6 study rooms
- **Source:** brief

### RUL-02 A booking is 1 or 2 hours
- **Source:** brief

### RUL-03 Study rooms are booked in whole hours, and a booking starts on a whole hour
- **Source:** context

### RUL-04 A booking is at most 7 days ahead
- **Source:** brief

### RUL-05 A booking sits inside Monday to Saturday, 09:00 to 18:00, and ends by 18:00
- **Source:** context

### RUL-06 A member may hold at most 2 upcoming room bookings
- **Source:** context

### RUL-07 A booking is upcoming until it starts, unless it has been cancelled
- **Source:** proposed

### RUL-08 No booking asks a member to pay
- **Source:** brief

### RUL-09 A member may book a study room only for themselves
- **Source:** brief

### RUL-10 A member sees whether a room is free for an hour, and does not see who booked it
- **Source:** proposed

### RUL-11 Staff see the member, room, day, start and length of a Central study room booking
- **Source:** OPQ-01

### RUL-12 A member checks in from the start of the booking until 15 minutes after. If the member has not checked in by then, the booking is a no-show and the room is free for the rest of that booking
- **Source:** proposed

### RUL-13 A member cancellation is a cancel by that member before the booking starts. A cancel by staff is not a member cancellation
- **Source:** proposed

### RUL-14 Member cancellations stay under 8 in 100 bookings
- **Source:** brief

### RUL-15 Staff may book a Central study room for a named member, under the same limits as a member booking
- **Source:** proposed

### RUL-16 When a booking ends, the room is free for the next hour
- **Source:** proposed

### RUL-17 A member who wants a different room or hour cancels the booking and books again, or asks staff to move it
- **Source:** proposed

### RUL-18 When staff move a booking or book a room for a member, that member is told the room, day, start and length
- **Source:** proposed

### RUL-19 A member can see and book any remaining whole hour that still meets RUL-04 and RUL-05, including later hours on the same day
- **Source:** proposed

### RUL-20 Staff may cancel or move a booking only before it starts; after it starts the booking stays as it is and staff are told why
- **Source:** proposed

## Requirements

### REQ-01 A member sees which Central study rooms are free
- **Who:** A member at Central
- **Can:** See, for each of the 6 study rooms, which whole hours in the next 7 days are free, under RUL-01, RUL-03, RUL-04 and RUL-10
- **Example:** On Monday at 09:00, member A sees that room 2 is free at 10:00 on Tuesday, and that room 2 is not free at 11:00 on Tuesday. Member A is not shown who booked room 2 at 11:00.
- **Otherwise:** If a room is already booked for that hour, it is shown as not free. Hours outside RUL-04 or RUL-05 are not offered.
- **Expectation:** EXP-01
- **Affects:** member, other members

### REQ-02 A member books a free study room for themselves
- **Who:** A member at Central
- **Can:** Book one free study room for their own use, under RUL-01 to RUL-09, and be told the room, day, start, length, and that the room is released if they do not check in under RUL-12
- **Example:** Member A, who holds 0 upcoming bookings, books room 3 for 2 hours starting Tuesday 10:00, 3 days ahead. The booking is held for member A, room 3 is not free at 10:00 or 11:00 on Tuesday, and member A is told to check in by 10:15 on Tuesday.
- **Otherwise:** If the room is not free, a limit in RUL-01 to RUL-09 is not met, or the member tries to book for someone else, nothing is booked and the member is told why. If 2 members book the same room and hour at once, 1 booking is held and the other member is told the room is not free.
- **Expectation:** EXP-01
- **Affects:** member, other members, staff

### REQ-03 A member sees their own upcoming bookings
- **Who:** A member at Central
- **Can:** See each upcoming study room booking they hold, with room, day, start and length
- **Example:** Member A, who holds 2 upcoming bookings, sees both. Member A does not see the 1 booking held for member B.
- **Otherwise:** A member who holds 0 upcoming bookings sees none. A cancelled booking is not shown as upcoming.
- **Expectation:** EXP-01
- **Affects:** member

### REQ-04 A member cancels their own upcoming booking
- **Who:** A member at Central
- **Can:** Cancel an upcoming study room booking they hold, before it starts, under RUL-13
- **Example:** On Monday, member A cancels their booking of room 3 for Tuesday 10:00. Room 3 is free at 10:00 on Tuesday. The cancel counts as 1 member cancellation.
- **Otherwise:** If the booking has already started, it is already cancelled, or it is not that member's booking, it is not cancelled and the member is told why. A member who wants a different room or hour follows RUL-17.
- **Expectation:** EXP-02
- **Affects:** member, other members, staff

### REQ-05 A member checks in to the room they booked
- **Who:** A member at Central
- **Can:** Check in to a study room they booked, under RUL-12, and use it until the booking ends
- **Example:** Member A booked room 3 for Tuesday 10:00 to 12:00. At 10:05 on Tuesday they check in. The booking is marked as used, and room 3 stays held until 12:00.
- **Otherwise:** If the member has not checked in by 10:15, the booking is a no-show, room 3 is free from 10:15, and the member is told the room was released. A check-in before 10:00, a second check-in, or a check-in for a room the member did not book, changes nothing and the member is told why.
- **Expectation:** EXP-02
- **Affects:** member, other members, staff

### REQ-06 Staff find a Central study room booking
- **Who:** Staff
- **Can:** Find a Central study room booking by member, room or day, and see the detail in RUL-11
- **Example:** Staff find member A's 1 booking of room 3 on Tuesday 10:00, and see member A, room 3, Tuesday, 10:00 and 2 hours.
- **Otherwise:** If no booking matches, staff are told none was found. Staff do not see bookings at another branch, under RUL-01.
- **Expectation:** EXP-03
- **Affects:** staff, member

### REQ-07 Staff cancel a booking in under a minute
- **Who:** Staff
- **Can:** Cancel a Central study room booking they have found, under RUL-13
- **Example:** Staff cancel member A's booking of room 3 on Tuesday 10:00. Room 3 is free at 10:00. The time from starting to find the booking until room 3 is free is under 1 minute. The cancel is not a member cancellation.
- **Otherwise:** If the booking is already cancelled, nothing changes and staff are told why. The member whose booking was cancelled is told the booking is cancelled.
- **Expectation:** EXP-03
- **Affects:** staff, member, other members

### REQ-08 Staff move a booking in under a minute
- **Who:** Staff
- **Can:** Move a Central study room booking to another free room or hour that still meets RUL-01 to RUL-06 and RUL-09, and tell the member under RUL-18
- **Example:** Staff move member A's booking from room 3 Tuesday 10:00 to room 4 Tuesday 14:00. Member A holds room 4 at 14:00 and is told room 4, Tuesday, 14:00 and 2 hours. Room 3 is free at 10:00. The move takes under 1 minute.
- **Otherwise:** If the new slot is not free or a limit is not met, the booking stays where it was and staff are told why. If 2 staff move or book the same free slot at once, 1 change is held and the other is told the slot is not free.
- **Expectation:** EXP-03
- **Affects:** staff, member, other members

### REQ-09 Staff book a room for a member
- **Who:** Staff
- **Can:** Book a free Central study room for a named member, under RUL-15, tell that member under RUL-18, and tell them that the room is released if they do not check in under RUL-12
- **Example:** Staff book room 1 for member B for 1 hour starting Wednesday 09:00. The booking is held for member B, room 1 is not free at 09:00 on Wednesday, and member B is told room 1, Wednesday, 09:00, 1 hour, and to check in by 09:15.
- **Otherwise:** If a limit in RUL-01 to RUL-09 is not met, nothing is booked and staff are told why. The booking counts as made by staff, not as made without staff.
- **Expectation:** EXP-01
- **Affects:** staff, member, other members

## Risks

### RSK-01 Two desk staff leave in February
- **Kind:** fact

### RSK-02 Members may keep booking through staff
- **Kind:** bet
- **Measure:** Within 8 weeks, the share of study room bookings made without staff is under 70%.

### RSK-03 No-shows may stay high
- **Kind:** bet
- **Measure:** Within 8 weeks, the no-show rate of booked study rooms is 10% or higher.

### RSK-04 Remaining staff may not cover the desk after February
- **Kind:** bet
- **Measure:** After the February leavers, staff hours on bookings and room release exceed the hours remaining staff can give.

### RSK-05 Member cancellations may reach the guardrail once members can cancel themselves
- **Kind:** bet
- **Measure:** Member cancellations are 8 or more in 100 bookings.

### RSK-06 Members who use a room may fail to check in, so a used room is counted as a no-show
- **Kind:** bet
- **Measure:** Within 8 weeks, the no-show rate of booked study rooms is 10% or higher.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review. The library has four branches (FCT-01).
- Fines for no-shows, because they need a separate policy review.
- A member booking a room for a guest, because the brief assumes members book only for themselves in this release (OPQ-01).
- Paying for a second desk through launch, because that money choice sits on the brief (OPQ-02) and is not a member action.

## Open questions

### OPQ-01 May staff see which member holds a Central study room booking?
- **Owner:** sponsor
- **Kind:** personal-data
- **Options:** (a) Staff see the member who holds the booking (b) Staff see the room, day, start and length, and not the member
- **Weighing:** (a) Gain: staff can find a booking by member and cancel or move it in under a minute. Cost: staff see which member holds a room. Example: staff look up member A's booking of room 3 on Tuesday 10:00. (b) Gain: staff do not see which member holds a room. Cost: staff cannot find a booking by member, and a cancel or move may take a minute or more. Example: staff search Tuesday 10:00 and cannot tell whether the booking is member A's.
- **Recommendation:** (a) Staff see the member who holds the booking. Staff must still cancel or move a booking in under a minute.
- **Answer:** (a) Staff see the member who holds the booking
- **Source:** recommendation
- **Decided by:** agent
- **Status:** assumed
