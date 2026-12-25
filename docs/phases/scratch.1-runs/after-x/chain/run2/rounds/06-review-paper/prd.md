+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Within 8 weeks of the first release, at least 70 in 100 study room bookings are made without staff, and fewer than 10 in 100 booked study rooms sit empty because nobody turned up. The desk log of November 2026 recorded 22 in 100. A staff member can cancel or move a study room booking in under 1 minute.

The first release covers only the Central branch and its 6 study rooms. A booking is 1 or 2 whole hours, is made at most 7 days ahead, takes no payment, and a member holds at most 2 upcoming room bookings.

## Requirements

### R-01 A member books a Central study room without staff
- **Who:** A library member
- **Can:** Book one of the 6 study rooms at the Central branch for 1 or 2 whole hours, starting at most 7 days ahead, without asking desk staff, and with no payment.
- **Example:** A member who holds 0 upcoming room bookings books Central study room 1 for 2 hours starting 3 days ahead. Pass: the booking is held for that member, desk staff took 0 booking steps, and 0 payment was taken. Fail: the member must ask desk staff, a payment is taken, or the booking is refused while that room is free and the member is within the limits.
- **Expectation:** E-01
- **Affects:** The library member, desk staff, other members who want that room at that time

### R-02 A member is refused a booking that breaks a first-release limit
- **Who:** A library member
- **Can:** Be refused a study room booking that is not 1 or 2 whole hours, starts more than 7 days ahead, is not at the Central branch, or would give that member more than 2 upcoming room bookings.
- **Example:** A member who already holds 2 upcoming room bookings tries to book a third Central study room for 1 hour starting 2 days ahead. Pass: the third booking is refused and the member still holds 2 upcoming room bookings. Fail: the third booking is held.
- **Expectation:** E-01
- **Affects:** The library member, desk staff, other members who want that room at that time

### R-03 A member confirms arrival within 15 minutes of the start
- **Who:** A library member who holds a study room booking
- **Can:** Confirm arrival for that booking from the start time until 15 minutes after the booking starts, and keep the room for the booked 1 or 2 hours.
- **Example:** A member whose booking starts at 10:00 confirms arrival at 10:12. Pass: the booking stays held for that member for the booked hours. Fail: the booking is released even though the member confirmed at 10:12.
- **Expectation:** E-02
- **Affects:** The library member, desk staff, other members who want that room at that time

### R-04 An unconfirmed booking is released 15 minutes after it starts
- **Who:** A library member who holds a study room booking
- **Can:** Lose that booking when nobody has confirmed arrival by 15 minutes after the booking starts, so the room is free without desk staff releasing it by hand.
- **Example:** A booking starts at 14:00. At 14:16 nobody has confirmed arrival. Pass: the room is free for another member, and desk staff took 0 release steps. Fail: the room stays held for the absent member, or desk staff must release it by hand.
- **Expectation:** E-02
- **Affects:** The library member, desk staff, other members who want that room at that time

### R-05 A member cancels their own upcoming booking without staff
- **Who:** A library member who holds an upcoming study room booking
- **Can:** Cancel that booking without asking desk staff, so the room is free for another member.
- **Example:** A member who holds 1 upcoming room booking cancels it 2 days before it starts. Pass: the member holds 0 upcoming room bookings, the room is free, and desk staff took 0 cancel steps. Fail: the booking stays held, or the member must ask desk staff to cancel it.
- **Expectation:** E-01
- **Affects:** The library member, desk staff, other members who want that room at that time

### R-06 Desk staff cancel a study room booking in under 1 minute
- **Who:** A desk staff member
- **Can:** Cancel a study room booking in under 1 minute, so the room is free for another member.
- **Example:** A staff member starts cancelling a held booking at 09:00:00. Pass: the booking is cancelled by 09:00:59, the member who held it no longer holds it, and the room is free. Fail: the cancel takes 1 minute or more, or the booking stays held.
- **Expectation:** E-03
- **Affects:** Desk staff, the library member who held the booking, other members who want that room at that time

### R-07 Desk staff move a study room booking in under 1 minute
- **Who:** A desk staff member
- **Can:** Move a study room booking to another free Central study room, or to another start within 7 days, still for 1 or 2 whole hours, in under 1 minute.
- **Example:** A staff member starts moving a 1 hour booking from Central study room 2 at 11:00 to Central study room 4 at 15:00 on the same day, and starts at 09:10:00. Pass: the move is done by 09:10:59, the member holds the new slot, and room 2 at 11:00 is free. Fail: the move takes 1 minute or more, the member still holds the old slot, or the new slot breaks the 1 or 2 hour, 7 day, Central branch, or 2 upcoming booking limits.
- **Expectation:** E-03
- **Affects:** Desk staff, the library member who held the booking, other members who want that room at that time

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month.

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- The other branches stay out, because they need a separate policy review.
- Fines for no-shows stay out, because they need a separate policy review.

## Open questions

### Q-01 How long after a study room booking starts may the member confirm arrival before the room is released
- **Owner:** Head of library services
- **Options:** (a) 10 minutes after the booking starts (b) 15 minutes after the booking starts (c) 20 minutes after the booking starts (d) 30 minutes after the booking starts
- **Recommendation:** (b) 15 minutes after the booking starts, so a member who is a little late can still confirm, and most of a 1 hour booking can be used by someone else if nobody confirms.
- **Answer:** (b) 15 minutes after the booking starts, so a member who is a little late can still confirm, and most of a 1 hour booking can be used by someone else if nobody confirms.
