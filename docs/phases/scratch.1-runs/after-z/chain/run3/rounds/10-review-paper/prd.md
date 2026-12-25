+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members need a study room at a chosen time.

- Within 8 weeks of launch, the share of study room bookings made without staff, counted from the booking record, is at least 70%.
- Within 8 weeks of launch, the share of booked study rooms that sit empty because nobody turned up, counted from the desk log, is under 10%.
- Every staff cancel or move of a study room booking finishes in under 1 minute, timed by a person from when staff start until the booking record shows the result.

## Requirements

### R-01 Member sees free Central study rooms
- **Who:** member
- **Can:** see which of Central's 6 study rooms are free at a chosen time, for a stay of 1 or 2 whole hours starting at most 7 days ahead
- **Example:** A member asks which rooms are free for 2 hours starting in 3 days. The result lists between 0 and 6 rooms. Pass if every listed room is one of Central's 6 study rooms, each listed room is free for those 2 hours at that start, and the stay shown is 2 hours; fail if a listed room is booked at that time, if a room outside those 6 appears, or if the stay shown is not 2 hours.
- **Affects:** member, other members, desk staff
- **Expectation:** E-01

### R-02 Member books a study room without staff
- **Who:** member
- **Can:** book 1 of Central's 6 study rooms for 1 or 2 whole hours, starting at most 7 days ahead, without desk staff, when that member holds fewer than 2 upcoming room bookings, with no payment taken
- **Example:** A member who holds 0 upcoming room bookings books 1 free Central study room for 2 hours starting in 3 days, with 0 staff actions and 0 payments. Pass if the booking record shows that 1 booking made without staff; fail if staff had to make it, if a payment was taken, or if the stay is not 2 hours.
- **Affects:** member, other members, desk staff
- **Expectation:** E-01

### R-03 Booking stays inside the limits
- **Who:** member
- **Can:** book a study room only inside Central's 6 study rooms, only for 1 or 2 whole hours, only at most 7 days ahead, only while holding fewer than 2 upcoming room bookings, and with 0 payments taken
- **Example:** A member who already holds 2 upcoming room bookings tries to book 1 more Central study room for 1 hour starting in 1 day. Pass if the booking record still shows 2 upcoming room bookings for that member and 0 new bookings; fail if a 3rd upcoming booking is held. A second run: a member tries to book 1 room for 1 hour starting in 8 days. Pass if 0 such bookings are recorded.
- **Affects:** member, other members, desk staff
- **Expectation:** E-01

### R-04 Member cancels their own booking
- **Who:** member
- **Can:** cancel 1 of their own upcoming study room bookings, so the room is free for other members, while member cancellations stay at most 8 per 100 study room bookings
- **Example:** A member who holds 1 upcoming booking cancels that 1 booking. Pass if the booking record shows 0 upcoming bookings for that member and the room is free for another member at that time; fail if the booking remains. After 100 study room bookings, pass if member cancellations are at most 8; fail if they are 9 or more.
- **Affects:** member, other members, desk staff
- **Expectation:** E-01

### R-05 Member checks in at the desk
- **Who:** member
- **Can:** check in at the desk for a study room booking, so desk staff can record that check-in in the desk log
- **Example:** A member with 1 study room booking for 2 hours checks in at the desk. Pass if the desk log shows 1 check-in for that booking; fail if the member cannot check in, or if the desk log shows 0 check-ins for that booking.
- **Affects:** member, desk staff
- **Expectation:** E-02

### R-06 Desk staff record a no-show
- **Who:** desk staff
- **Can:** record in the desk log that a booked study room sat empty because the member did not turn up, when that member has not checked in at the desk after the booking start
- **Example:** A member with 1 booking for 1 hour does not check in at the desk after the start. Desk staff record 1 no-show. Pass if the desk log shows that 1 booked room sat empty because nobody turned up; fail if the log shows a check-in, or if staff cannot record the no-show.
- **Affects:** member, desk staff
- **Expectation:** E-02

### R-07 Staff cancel a study room booking
- **Who:** desk staff
- **Can:** cancel 1 study room booking in under 1 minute, timed by a person from when staff start until the booking record shows the result, so the member loses that booking and the room is free for other members
- **Example:** Desk staff start to cancel 1 study room booking. Pass if the booking record shows that booking cancelled in under 1 minute, timed by a person from the start of the cancel; fail if the record still shows the booking, or if the timed finish is 1 minute or more.
- **Affects:** member, other members, desk staff
- **Expectation:** E-03

### R-08 Staff move a study room booking
- **Who:** desk staff
- **Can:** move 1 study room booking to another free time or another of Central's 6 study rooms, still for 1 or 2 whole hours and still at most 7 days ahead, in under 1 minute, timed by a person from when staff start until the booking record shows the result
- **Example:** Desk staff start to move 1 booking of 2 hours to another free Central study room at a time 1 day ahead. Pass if the booking record shows the new room and time in under 1 minute, timed by a person from the start of the move, and the member still holds 1 booking; fail if the old booking remains, if the new stay is not 2 hours, or if the timed finish is 1 minute or more.
- **Affects:** member, other members, desk staff
- **Expectation:** E-03

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members with a first-month study room booking check in at the desk, counted from the desk log, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact
- **Measure:** The sponsor can confirm whether two desk staff leave in February.

## Out of scope

- The event hall, the other branches, and fines for no-shows, because those need a separate policy review.
- Bookings outside Central's 6 study rooms.
- Payments for a study room booking.
