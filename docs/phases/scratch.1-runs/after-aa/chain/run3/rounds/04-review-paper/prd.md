+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "write-requirements"
+++

## Outcome

Most study room bookings are made without staff. Share of study room bookings made without staff, counted over the 8 weeks after the first release: 70%.

Fewer booked rooms sit empty. No-show rate: booked rooms that sit empty because nobody turned up, as a share of booked rooms. The rate falls from 22% to under 10% within 8 weeks of the first release.

Staff can still cancel or move a booking quickly. Time from a staff member starting a cancel or a move to that change being done: under a minute.

The first release covers the Central branch and its 6 study rooms only.

## Requirements

### R-01 A member books a free Central study room without staff
- **Who:** A member
- **Can:** Book one of the 6 free study rooms at the Central branch for 1 or 2 whole hours, starting at most 7 days ahead, without asking staff and without paying.
- **Example:** Member M holds 0 upcoming room bookings. Central study room 1 is free on 2026-12-29 from 10:00 to 11:00. On 2026-12-26 M books room 1 for that 1 hour without asking staff and without paying. Pass if M holds that 1 booking and no payment was taken. Fail otherwise.
- **Expectation:** E-01
- **Affects:** the member, staff, other members

### R-02 A member cannot hold a third upcoming booking
- **Who:** A member
- **Can:** Hold at most 2 upcoming room bookings, and cannot take another while those 2 are still upcoming.
- **Example:** Member M holds 2 upcoming room bookings. M tries to book a free Central study room for 1 hour, 2 days ahead, without asking staff. Pass if M still holds 2 upcoming bookings and the third booking is not made. Fail otherwise.
- **Expectation:** E-01
- **Affects:** the member, staff, other members

### R-03 A member cannot book outside the length or the 7-day horizon
- **Who:** A member
- **Can:** Be refused a study room booking that is not 1 or 2 whole hours, or that starts more than 7 days ahead.
- **Example:** Member M holds 0 upcoming room bookings. M tries to book a free Central study room for 3 hours, and on another try M tries to book a free Central study room for 1 hour starting 8 days ahead. Pass if neither booking is made. Fail otherwise.
- **Expectation:** E-01
- **Affects:** the member, staff, other members

### R-04 Staff can still book a Central study room for a member
- **Who:** A staff member
- **Can:** Book one of the 6 free study rooms at the Central branch for a member, for 1 or 2 whole hours, starting at most 7 days ahead, without taking payment, when that member holds fewer than 2 upcoming room bookings.
- **Example:** Member M holds 1 upcoming room booking. Central study room 2 is free for 2 hours starting 4 days ahead. Staff member S books room 2 for M for those 2 hours, without taking payment. Pass if M holds 2 upcoming bookings, including this one, and no payment was taken. Fail otherwise.
- **Expectation:** E-01
- **Affects:** staff, the member, other members

### R-05 A member confirms arrival for a booking
- **Who:** A member
- **Can:** Confirm arrival for a Central study room booking they hold.
- **Example:** Member M holds a booking for Central study room 4 that starts at 14:00. At 14:00 M confirms arrival. Pass if that booking shows that M confirmed arrival. Fail otherwise.
- **Expectation:** E-02
- **Affects:** the member, staff

### R-06 A member cancels their own upcoming booking without staff
- **Who:** A member
- **Can:** Cancel an upcoming Central study room booking they hold, without asking staff.
- **Example:** Member M holds 1 upcoming booking for Central study room 5 starting in 2 days. M cancels that booking without asking staff. Pass if M holds 0 upcoming bookings and room 5 is free at that time. Fail otherwise.
- **Expectation:** E-02
- **Affects:** the member, staff, other members

### R-07 Staff cancel a booking in under a minute
- **Who:** A staff member
- **Can:** Cancel a Central study room booking, with the change done in under 1 minute from the moment the staff member starts the cancel.
- **Example:** Staff member S starts cancelling member M's booking for Central study room 3 at 09:00:00. Pass if that booking is cancelled by 09:00:59 and room 3 is free at the booked time. Fail otherwise.
- **Expectation:** E-03
- **Affects:** staff, the member, other members

### R-08 Staff move a booking in under a minute
- **Who:** A staff member
- **Can:** Move a Central study room booking to another free room or time that still meets the 1 or 2 hour length and the 7-day horizon, with the change done in under 1 minute from the moment the staff member starts the move.
- **Example:** Member M holds a 1-hour booking for Central study room 1 on 2026-12-29 from 10:00 to 11:00. Room 6 is free that day from 15:00 to 16:00. Staff member S starts moving M's booking to room 6 at 15:00-16:00 at 11:00:00. Pass if by 11:00:59 M holds the room 6 booking, room 1 is free from 10:00 to 11:00, and M still holds 1 upcoming booking. Fail otherwise.
- **Expectation:** E-03
- **Affects:** staff, the member, other members

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Share of members who confirm arrival in the first month. If fewer than 7 in 10 confirm in the first month, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact
A person can check now whether two desk staff are due to leave in February.

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- The other branches stay out, because they need a separate policy review. The first release is the Central branch only.
- Fines for no-shows stay out, because they need a separate policy review.
- Payments for a study room booking stay out. The level is none.
