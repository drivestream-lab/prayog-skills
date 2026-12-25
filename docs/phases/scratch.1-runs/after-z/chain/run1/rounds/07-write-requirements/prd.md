+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "product"
+++

## Outcome

Over the eight weeks from the day members can book a study room without staff, counted from the desk log:

- Share of study room bookings made without staff, with a target of 70%.
- Share of booked study rooms that sit empty because nobody turned up, with a target under 10%.
- Time for staff to cancel or move a booking, counted in seconds, with a target under 60 seconds.

## Requirements

### R-01 A member books a Central study room without staff
- **Who:** A member
- **Can:** Book 1 of the 6 study rooms at Central without asking staff, for 1 or 2 whole hours, starting at most 7 days ahead, when the booking would leave them holding at most 2 upcoming room bookings, and with no payment
- **Example:** A member who holds 1 upcoming room booking books 1 Central study room for 2 whole hours starting 7 days ahead, and is asked for 0 payments. Pass: the member holds that booking, holds 2 upcoming room bookings, and no staff member made it. Fail: a staff member had to make the booking, or the booking was refused.
- **Expectation:** E-01
- **Affects:** the member; desk staff; other members

### R-02 A member is refused a booking that breaks a limit
- **Who:** A member
- **Can:** Be refused a study room booking that is not 1 or 2 whole hours, starts more than 7 days ahead, is not at Central, or would leave the member holding more than 2 upcoming room bookings
- **Example:** A member who holds 2 upcoming room bookings asks for a 3rd Central study room booking of 2 whole hours starting 3 days ahead. Pass: the 3rd booking is not made. Fail: the member holds 3 upcoming room bookings.
- **Expectation:** E-01
- **Affects:** the member; desk staff; other members

### R-03 A member cancels their own booking
- **Who:** A member
- **Can:** Cancel a study room booking they hold, without asking staff
- **Example:** A member who holds 2 upcoming room bookings cancels 1 of them. Pass: the member holds 1 upcoming room booking, and the cancelled room is free for those hours. Fail: the booking still stands, or a staff member had to cancel it.
- **Expectation:** E-02
- **Affects:** the member; desk staff; other members

### R-04 A member confirms arrival
- **Who:** A member
- **Can:** Confirm arrival for a study room they booked at Central
- **Example:** A member with a 2-hour study room booking confirms arrival at the start of those 2 hours. Pass: the booked room is counted as used. Fail: the booked room is counted as empty because nobody turned up.
- **Expectation:** E-02
- **Affects:** the member; desk staff; other members

### R-05 Desk staff cancel or move a booking
- **Who:** Desk staff
- **Can:** Cancel or move a member's study room booking
- **Example:** Desk staff move 1 member's 1-hour booking from 10:00 to 14:00 on the same day. Pass: the move is finished in under 60 seconds, the member holds the 14:00 booking, and the 10:00 room is free. Fail: the move takes 60 seconds or more, or the member does not hold the 14:00 booking.
- **Expectation:** E-03
- **Affects:** desk staff; the member; other members

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** fewer than 7 in 10 members confirm arrival in the first month

### K-02 Two desk staff leave in February
- **Kind:** fact

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Taking payments.
