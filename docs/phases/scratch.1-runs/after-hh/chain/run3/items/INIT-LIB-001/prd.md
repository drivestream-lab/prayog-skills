+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members reserve a study room at Central and then use it, without asking staff to make the booking.

Measures other than the time for one staff action are counted within 8 weeks of the first day a member can book a study room with no staff involved.

- **E-01** Share of study room bookings made with no staff involved. Target: 70%. Counted from the booking record: each booking marked made by the member, or made by desk staff. The number rises when a member makes a booking, and falls when desk staff make a booking.
- **E-02** Share of booked study rooms that sit empty because nobody turned up. Target: under 10%. Counted from the booking record: each booking that started, was not cancelled before its start, and has no arrival confirmation. The number falls when the holder confirms arrival or cancels before the start, and rises when the holder does neither.
- **E-03** Time for staff to cancel or move one booking. Target: under a minute. Counted from the staff-action record: the time from when a desk staff member starts to cancel or move one booking until that action is done. The number falls when that action takes less time.

Counted limits, once the item is live:

- **L-01** Branches in the first release: Central only. Study rooms in the first release: 6. Counted from the booking record: every booking names Central and one of those 6 rooms.
- **L-02** Hours in one booking: 1 or 2. Counted from the booking record: the length of each booking.
- **L-03** Days ahead a booking may be made: at most 7. Counted from the booking record: the start day of each booking against the day it was made.
- **L-04** Payments taken for a study room booking: none. Counted from the booking record: no booking carries a payment.
- **L-05** Member cancellations in 100 bookings: under 8. Counted from the booking record: bookings the member cancelled, in each 100 bookings made. The number rises when a member cancels, and does not rise when desk staff cancel or when a room is released after no arrival.
- **L-06** Upcoming room bookings held by one member: at most 2. Counted from the booking record: upcoming bookings held by that member.
- **L-07** Study rooms are booked in whole hours. Counted from the booking record: the start and length of each booking.
- **L-08** Bookings stay inside Monday to Saturday, 09:00 to 18:00. Counted from the booking record: the start and end of each booking.

## Rules

### B-01 First release is Central and its 6 study rooms
A study room booking in this release is for one of the 6 study rooms at Central, and for no other branch and no other room.
- **Source:** brief

### B-02 A booking is 1 or 2 whole hours
A study room booking lasts 1 hour or 2 hours, starts on the hour, and ends on the hour.
- **Source:** brief

### B-03 A booking may be made at most 7 days ahead
A booking may be made only when its start is on the day it is made or on one of the next 7 days.
- **Source:** brief

### B-04 No payment is taken
No payment is asked for or taken for a study room booking.
- **Source:** brief

### B-05 One member holds at most 2 upcoming bookings
A member may hold at most 2 upcoming study room bookings.
- **Source:** brief

### B-06 Bookings stay inside Central opening hours
Central is open to members Monday to Saturday, 09:00 to 18:00. A booking starts and ends inside those hours. No booking is made for Sunday.
- **Source:** brief

### B-07 A booking holds one room for one member
One booking holds one study room for one member for its hours. While it is held, that room is not free for those hours.
- **Source:** proposed

### B-08 Only a member holds a booking
Only a member of the library may hold a study room booking. A member books for themselves.
- **Source:** proposed

### B-09 A member sees only their own bookings
A member sees the room, day, start and length of their own bookings. A person who is not that member and is not desk staff sees whether a room is free or held, and does not see who holds it.
- **Source:** proposed

### B-10 Desk staff act on a booking named by room and start
Desk staff find a booking by its room and start time. They see the room, day, start and length. The member who holds it is told when staff cancel or move it.
- **Source:** proposed

### B-11 A booking with no staff involved is one the member made
A booking is made with no staff involved when the member makes it. A booking is made with staff involved when desk staff make it for a member.
- **Source:** proposed

### B-12 Arrival is confirmed by the holder
The member who holds a booking confirms arrival for that booking, from 15 minutes before its start until 15 minutes after its start.
- **Source:** proposed

### B-13 No arrival releases the room
If the holder has not confirmed arrival and has not cancelled, then 15 minutes after the start the booking is a no-show, the room is released, and the booking no longer counts as upcoming.
- **Source:** proposed

### B-14 A member may cancel until the start
The member who holds an upcoming booking may cancel it until its start. After the start they may not cancel it.
- **Source:** proposed

### B-15 Staff may still make a booking for a member
Desk staff may make a study room booking for a member. The same limits apply as when the member books.
- **Source:** proposed

### B-16 A refused action changes nothing
Unless a requirement says otherwise, an action that is not allowed changes nothing, and the person is told why.
- **Source:** proposed

### B-17 The first hold stands
If two people try to hold the same room for the same hours, the first hold stands. The later action changes nothing, and that person is told the room is not free.
- **Source:** proposed

### B-18 When a booking is upcoming
A booking is upcoming when it has not been cancelled, has not become a no-show, and its end time has not passed.
- **Source:** proposed

## Requirements

### R-01 A member can see which study rooms are free
- **Who:** A member
- **Can:** See, for a day at most 7 days ahead, which of the 6 study rooms at Central are free for a 1 hour or 2 hour booking inside opening hours.
- **Example:** On Monday at 10:00 a member looks at Tuesday. Room 1 is free from 11:00 to 13:00. The member sees room 1 as free for a 2 hour booking starting at 11:00, and does not see who holds any other room.
- **Otherwise:** If the day is more than 7 days ahead, or is a Sunday, the member is told that day cannot be booked, and sees no rooms as free for it.
- **Expectation:** E-01
- **Affects:** The member; other members, whose rooms show as held without their names

### R-02 A member can book a free study room with no staff involved
- **Who:** A member
- **Can:** Book one free study room at Central for themselves, for 1 or 2 whole hours, with no staff involved, when they hold fewer than 2 upcoming bookings.
- **Example:** On Monday at 10:00 a member who holds 0 upcoming bookings books room 1 at Central for 2 hours starting Tuesday at 11:00. The booking is held for that member, and desk staff take no part.
- **Otherwise:** If the member already holds 2 upcoming bookings, the booking is not made and the member is told they already hold 2. If the hours asked for are not 1 or 2, or fall outside opening hours, or start more than 7 days ahead, the booking is not made and the member is told which limit was not met.
- **Expectation:** E-01
- **Affects:** The member; other members, who can no longer book that room for those hours; desk staff, who no longer take that booking

### R-03 A member can see their own upcoming bookings
- **Who:** A member
- **Can:** See the room, day, start and length of each upcoming booking they hold.
- **Example:** A member who holds 1 upcoming booking, room 2 on Wednesday from 14:00 for 1 hour, sees that 1 booking and sees 0 bookings that belong to anyone else.
- **Otherwise:** If the member holds 0 upcoming bookings, they are shown that they hold none.
- **Expectation:** E-01
- **Affects:** The member

### R-04 A member can cancel their own upcoming booking
- **Who:** A member
- **Can:** Cancel an upcoming booking they hold, until its start. The room is then free for those hours.
- **Example:** A member who holds 1 upcoming booking for room 3 on Thursday from 09:00 for 1 hour cancels it on Wednesday. The member then holds 0 upcoming bookings, and room 3 is free on Thursday from 09:00 to 10:00.
- **Otherwise:** If the start has passed, the booking is not cancelled and the member is told it has already started. If the booking is already cancelled, nothing further changes and the member is told it is already cancelled.
- **Expectation:** E-02
- **Affects:** The member; other members, who can then book that room for those hours; desk staff, who no longer release that room by hand

### R-05 A member can confirm arrival at the room they booked
- **Who:** A member
- **Can:** Confirm arrival for a booking they hold, from 15 minutes before its start until 15 minutes after its start.
- **Example:** A member who holds a booking for room 4 starting at 11:00 confirms arrival at 11:05. The booking is marked as arrived, and at 11:15 room 4 is still held for that member.
- **Otherwise:** If the member tries to confirm more than 15 minutes before the start, or more than 15 minutes after the start, arrival is not confirmed and the member is told the confirmation window. If the booking was cancelled, arrival is not confirmed and the member is told it was cancelled.
- **Expectation:** E-02
- **Affects:** The member; other members, who cannot take that room while it stays held; desk staff, who no longer record that arrival by hand

### R-06 A member can book a room released after no arrival
- **Who:** A member
- **Can:** Book a study room whose previous booking became a no-show and was released, when that room is free and the other booking limits are met.
- **Example:** Room 5 was booked from 13:00 for 2 hours. The holder does not confirm arrival and does not cancel. At 13:15 the room is released. At 13:16 a member who holds 0 upcoming bookings books room 5 from 14:00 for 1 hour, and that booking is held.
- **Otherwise:** If 15 minutes after the start have not yet passed, the room stays held and the later member is told it is not free.
- **Expectation:** E-02
- **Affects:** The member who books the released room; the member whose booking became a no-show; other members; desk staff, who no longer release that room by hand

### R-07 A member can use the room for the hours they booked
- **Who:** A member
- **Can:** Use the study room they booked for the hours of that booking, once they have confirmed arrival.
- **Example:** A member who confirmed arrival for room 6 from 15:00 for 2 hours uses room 6 from 15:00 until 17:00. At 17:00 the booking ends and room 6 is free.
- **Otherwise:** If the member has not confirmed arrival, they are not treated as the holder in the room, and 15 minutes after the start the room is released under the no-show rule.
- **Expectation:** E-02
- **Affects:** The member; other members, who cannot use that room for those hours

### R-08 Desk staff can make a booking for a member
- **Who:** Desk staff
- **Can:** Make a study room booking for a member, under the same limits as a booking the member makes.
- **Example:** A member asks desk staff to book room 1 for 1 hour starting Friday at 16:00. The member holds 0 upcoming bookings and room 1 is free. Staff make the booking. The member then holds 1 upcoming booking, and the booking record marks it as made by desk staff.
- **Otherwise:** If a limit is not met, the booking is not made, the member is told why, and staff see the same reason.
- **Expectation:** E-01
- **Affects:** Desk staff; the member; other members, who can no longer book that room for those hours

### R-09 Desk staff can cancel one booking
- **Who:** Desk staff
- **Can:** Cancel one study room booking, named by room and start, in under a minute. The member who holds it is told.
- **Example:** Desk staff cancel the booking for room 2 starting Saturday at 10:00. The action takes under 1 minute. The room is free from 10:00, and the member who held it is told the booking was cancelled.
- **Otherwise:** If no booking is held for that room and start, nothing is cancelled and staff are told there is no such booking. If it is already cancelled, nothing further changes and staff are told it is already cancelled.
- **Expectation:** E-03
- **Affects:** Desk staff; the member who held the booking; other members, who can then book that room for those hours

### R-10 Desk staff can move one booking
- **Who:** Desk staff
- **Can:** Move one study room booking, named by room and start, to another free room or another start that still meets the booking limits, in under a minute. The member who holds it is told the new room, day, start and length.
- **Example:** Desk staff move the booking for room 3 starting Tuesday at 11:00 for 2 hours to room 4 starting Tuesday at 14:00 for 2 hours. The action takes under 1 minute. Room 3 is free from 11:00 to 13:00, room 4 is held from 14:00 to 16:00, and the member is told the new room and start.
- **Otherwise:** If the new room and hours are not free, or a booking limit is not met, the booking stays as it was and staff are told why. If two staff try to move or cancel the same booking at once, the first action stands and the second is told the booking has already changed.
- **Expectation:** E-03
- **Affects:** Desk staff; the member who holds the booking; other members, who lose the old hours and gain the new ones on those rooms

### R-11 A member books without paying
- **Who:** A member
- **Can:** Complete a study room booking with no payment asked for and none taken.
- **Example:** A member books room 1 for 1 hour. The booking is held, and the member is asked for 0 payments.
- **Otherwise:** A booking is never held back for payment, because no payment is part of the booking.
- **Expectation:** E-01
- **Affects:** The member; desk staff, who take no payment for the booking

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, the bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact

### K-03 Members may book without staff and still not turn up
- **Kind:** bet
- **Measure:** If the share of booked study rooms that sit empty because nobody turned up is 10% or more after 8 weeks, this bet is false.

### K-04 Member cancellations may reach 8 in 100 bookings
- **Kind:** bet
- **Measure:** If member cancellations are 8 or more in 100 bookings after 8 weeks, this bet is false.

### K-05 Members may still ask staff to make the booking
- **Kind:** bet
- **Measure:** If fewer than 70% of study room bookings are made with no staff involved after 8 weeks, this bet is false.

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- The other branches stay out, because they need a separate policy review.
- Fines for no-shows stay out, because they need a separate policy review.
- Payments stay out: none are taken for a study room booking.
- Sunday stays out: Central is not open to members that day.
