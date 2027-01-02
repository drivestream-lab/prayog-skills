+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "approved"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members book Central study rooms without staff, fewer booked rooms sit empty, and staff can still cancel or move a booking quickly. Measures other than the staff time limit are read within 8 weeks of the first release.

- **E-01** Share of study room bookings made without staff; target 70%. Counted from the Central study-room booking record: bookings a member made, divided by all study-room bookings. The number moves when a member books or staff book for a member.
- **E-02** No-show rate of booked study rooms; target under 10%, from 22%. Counted from the Central study-room booking record: bookings marked no-show, divided by bookings that were still held when their start time arrived. A booking cancelled before its start is not counted. The number moves when a held booking becomes a no-show, or when its holder confirms arrival.
- **E-03** Time for staff to cancel or move a booking; target under a minute. Counted from the moment staff start the cancel or the move until the booking record shows the change.
- **L-05** Member cancellations stay under 8 in 100 bookings. Counted from the same booking record: cancellations a member made, divided by all study-room bookings at Central, at that level.

## Rules

### B-01 First release is Central's 6 study rooms
- **Source:** brief

### B-02 A booking lasts 1 or 2 hours
- **Source:** brief

### B-03 A booking starts at most 7 days ahead
- **Source:** brief

### B-04 There are no payments
- **Source:** brief

### B-05 A member holds at most 2 upcoming room bookings
- **Source:** brief

### B-06 Bookings are in whole hours
- **Source:** brief

### B-07 Bookings stay inside Monday to Saturday, 09:00 to 18:00
- **Source:** brief

### B-08 Upcoming means not yet ended, cancelled, or a no-show
- **Source:** proposed

### B-09 One room holds one booking for a given hour
- **Source:** proposed

### B-10 A 2-hour booking starts no later than 16:00; a 1-hour booking starts no later than 17:00
- **Source:** proposed

### B-11 A member sees free rooms and their own bookings, and does not see who holds another booking
- **Source:** proposed

### B-12 Desk staff at Central see every booking of the 6 rooms, including the member who holds it
- **Source:** Q-01

### B-13 A booking a member makes is without staff; a booking staff make for a member is with staff
- **Source:** proposed

### B-14 A member confirms arrival from the start until 15 minutes after the start; otherwise the booking is a no-show and the room is free from 15 minutes after the start
- **Source:** proposed

### B-15 A member may cancel their own booking until it starts
- **Source:** proposed

### B-16 Staff may still book a free room for a named member, under the same limits
- **Source:** proposed

### B-17 Staff move a booking by changing the room, the start, or both, and keep the same length
- **Source:** proposed

### B-18 If two people try to take the same room for the same hour, the first booking stands
- **Source:** proposed

### B-19 An action that is not allowed changes nothing, and the person is told why
- **Source:** proposed

### B-20 A member cannot hold two bookings whose hours overlap
- **Source:** proposed

### B-21 A booking starts on the hour
- **Source:** proposed

### B-22 A booking may be made only for a start that has not yet passed
- **Source:** proposed

### B-23 Any library member may book a Central study room in the first release
- **Source:** proposed

## Requirements

### R-01 A member sees which study rooms are free
- **Who:** A member
- **Can:** See which of Central's 6 study rooms are free for each whole hour from now through 7 days ahead, inside opening hours, without seeing who holds a taken room.
- **Example:** On Monday at 10:00, a member sees that room 2 is free at 14:00 that day and that room 2 is taken at 11:00, with no other member's name shown.
- **Otherwise:** If the chosen day is a Sunday, the member is told Central is closed and sees no bookable hours that day.
- **Expectation:** E-01
- **Affects:** the member, other members who hold bookings

### R-02 A member books a free study room without staff
- **Who:** A member
- **Can:** Book one free study room at Central for 1 or 2 hours, without staff, when B-01 to B-10, B-20 and B-21 hold.
- **Example:** A member with 0 upcoming bookings books room 3 on Wednesday from 10:00 to 12:00, 2 days ahead. The booking record shows the booking was made without staff.
- **Otherwise:** If the member already holds 2 upcoming bookings, the hours overlap another of their bookings, the room is taken, the start is more than 7 days ahead, or the hours fall outside opening hours, nothing is booked and the member is told why. If another person takes the same room first, this member is told the room is taken.
- **Expectation:** E-01
- **Affects:** the member, other members who might want that room, desk staff

### R-03 A member sees their own upcoming bookings
- **Who:** A member
- **Can:** See their own upcoming study-room bookings at Central, with room, date, start and length.
- **Example:** A member with 2 upcoming bookings sees both bookings and no one else's.
- **Otherwise:** A member with 0 upcoming bookings is told they have none.
- **Expectation:** E-01
- **Affects:** the member

### R-04 A member cancels their own booking before it starts
- **Who:** A member
- **Can:** Cancel their own upcoming booking until it starts, so the room is free for those hours.
- **Example:** A member cancels a booking that starts in 3 hours. The room is free, and the member then holds 1 fewer upcoming booking.
- **Otherwise:** If the booking has already started, it is not cancelled and the member is told why. If the booking is already cancelled or a no-show, nothing changes and the member is told why.
- **Expectation:** E-01
- **Affects:** the member, other members who might want that room, desk staff

### R-05 A member confirms arrival
- **Who:** A member
- **Can:** Confirm arrival for their booking from the start until 15 minutes after the start.
- **Example:** A member with a booking starting at 14:00 confirms at 14:05. The booking is kept and is not a no-show.
- **Otherwise:** If they try to confirm before the start, or more than 15 minutes after the start, nothing changes and they are told why. If the booking was cancelled, they are told it is no longer held.
- **Expectation:** E-02
- **Affects:** the member, other members who might want that room, desk staff

### R-06 A booking with no confirmation becomes a no-show and the room is freed
- **Who:** The member who holds the booking
- **Can:** Be told the booking is a no-show if they have not confirmed within 15 minutes of the start; the room is then free for the rest of those hours without staff releasing it.
- **Example:** Room 1 is booked from 14:00 to 16:00. The holder does not confirm by 14:15. At 14:16 the booking is a no-show, the holder is told, and another member can book room 1 from 15:00 to 16:00.
- **Otherwise:** If the holder confirmed in time, the booking stays and the room is not freed. If staff already cancelled the booking, it is not marked a no-show.
- **Expectation:** E-02
- **Affects:** the member who held the booking, other members who might want that room, desk staff

### R-07 Desk staff book a free room for a named member
- **Who:** Desk staff at Central
- **Can:** Book one free study room for a named member, under the same limits as a member booking.
- **Example:** Staff book room 4 for a member from 11:00 to 12:00. The booking record shows the booking was made with staff, and the member sees it among their 1 or 2 upcoming bookings.
- **Otherwise:** If that member already holds 2 upcoming bookings, or the room is taken, or a limit in B-01 to B-10, B-20 or B-21 fails, nothing is booked and staff are told why.
- **Expectation:** E-01
- **Affects:** desk staff, the member, other members who might want that room

### R-08 Desk staff find a study-room booking
- **Who:** Desk staff at Central
- **Can:** Find a study-room booking by member, by room, or by time, including the member who holds it.
- **Example:** Staff find the booking for room 2 on Thursday at 15:00 in 1 look-up.
- **Otherwise:** If no booking matches, staff are told none was found and nothing changes.
- **Expectation:** E-03
- **Affects:** desk staff, the member who holds the booking

### R-09 Desk staff cancel a booking
- **Who:** Desk staff at Central
- **Can:** Cancel a study-room booking so the room is free, in under a minute from starting the cancel.
- **Example:** Staff cancel a booking that starts in 1 hour. The room is free, the member sees the booking is cancelled, and the change is done in under 1 minute.
- **Otherwise:** If the booking is already cancelled or a no-show, nothing changes and staff are told why.
- **Expectation:** E-03
- **Affects:** desk staff, the member who held the booking, other members who might want that room

### R-10 Desk staff move a booking
- **Who:** Desk staff at Central
- **Can:** Move a booking to another free room, another allowed start, or both, keeping the same length of 1 or 2 hours, in under a minute from starting the move.
- **Example:** Staff move a 1-hour booking from room 1 at 10:00 to room 5 at 11:00. The member sees room 5 at 11:00, and the change is done in under 1 minute.
- **Otherwise:** If the new room or time is taken or breaks a limit in B-01 to B-10, B-20 or B-21, the booking stays as it was and staff are told why.
- **Expectation:** E-03
- **Affects:** desk staff, the member who holds the booking, other members who might want that room

## Open questions

### Q-01 Can desk staff see which member holds a study-room booking?
- **Owner:** asha
- **Options:** (a) Desk staff at Central see every booking of the 6 rooms, including which member holds it, so they can find a booking by member and cancel or move it. (b) Desk staff at Central see the room, date, start and length of every booking, and see which member holds it only when that member asks staff to book, cancel or move that booking. (c) Desk staff at Central see the room, date, start and length of every booking, and do not see which member holds it.
- **Recommendation:** (a)
- **Answer:** (a). Answered by asha on 2026-12-26.

## Risks

### K-01 Two desk staff leave in February
- **Kind:** fact

### K-02 Members will confirm arrival
- **Kind:** bet
- **Measure:** fewer than 7 in 10 confirm in the first month

### K-03 A 15-minute arrival window may be too short or too long
- **Kind:** bet
- **Measure:** no-show rate still at or above 10% after 8 weeks, or member complaints that the window closed before they reached the room

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because the first release is Central only and the other branches need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Payments, because the brief allows none.
- Sunday opening, because Central is closed to members on Sunday.
