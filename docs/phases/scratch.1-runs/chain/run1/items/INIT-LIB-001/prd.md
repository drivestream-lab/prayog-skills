+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "approved"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members at the Central branch book study rooms themselves, and a room that was booked and then left empty can go to another member. Desk staff still cancel or move a booking quickly. Measures, counted as the brief states:

- Share of Central branch study-room bookings made with no staff action, counted from booking records over the 8 weeks after the first release. Target: at least 70 in 100.
- No-show rate for Central branch study rooms, counted the same way as the November 2026 desk log. Target: under 10 in 100, down from 22 in 100.
- Minutes for a desk staff member to cancel or move a study-room booking, from starting the change until the booking record shows the new state. Target: under 1 minute.
- Member cancellations per 100 Central branch study-room bookings. Target: under 8 in 100.

## Requirements

### R-01 A member books a free Central study room without staff
- **Who:** A member
- **Can:** Book 1 of the 6 Central branch study rooms that is free, for 1 whole hour or 2 whole hours, starting at most 7 days ahead, while holding fewer than 2 upcoming room bookings, with no staff action and with no payment.
- **Example:** Member A holds 0 upcoming room bookings. Central study room 3 is free on Wednesday from 10:00 to 11:00. On Monday, Member A books room 3 for that 1 hour, with 0 staff actions and 0 payments. Pass if the booking is held for Member A. Fail if any staff action or any payment is needed, or if the booking is not held.
- **Expectation:** E-01
- **Affects:** The member; other members who may want the same room; desk staff who no longer take that booking

### R-02 A member sees which Central study rooms are free
- **Who:** A member
- **Can:** See, for the Central branch, which of the 6 study rooms are free for a 1-hour or 2-hour start at most 7 days ahead.
- **Example:** On Monday, Central study room 1 is free on Tuesday from 14:00 to 16:00, and rooms 2 to 6 are booked then. Member A checks which rooms are free for 2 hours from 14:00 on Tuesday, with 0 staff actions. Pass if room 1 is shown as free and rooms 2 to 6 are not shown as free. Fail if room 1 is missing or a booked room is shown as free.
- **Expectation:** E-01
- **Affects:** The member; other members whose bookings make a room not free

### R-03 A booking that would break a stated limit is not held
- **Who:** A member
- **Can:** Hold a new study-room booking only when it is 1 or 2 whole hours, starts at most 7 days ahead, is not a 3rd upcoming room booking, is for 1 of the 6 Central study rooms, and takes no payment.
- **Example:** Member A already holds 2 upcoming room bookings. Member A tries to book a 3rd Central study room for 1 hour starting in 2 days. Pass if that 3rd booking is not held and Member A still holds 2 upcoming room bookings. Fail if a 3rd upcoming booking is held.
- **Expectation:** E-01
- **Affects:** The member; other members waiting for a room; desk staff who would otherwise unwind a booking that broke a limit

### R-04 Desk staff can still book a Central study room for a member
- **Who:** A desk staff member
- **Can:** Book 1 of the 6 Central study rooms for a member, under the same limits of 1 or 2 whole hours, at most 7 days ahead, at most 2 upcoming room bookings, and no payment.
- **Example:** Member A holds 1 upcoming room booking and asks the desk. Desk staff member S books Central study room 4 for Member A for 2 hours starting in 3 days, with 0 payments. Pass if Member A then holds 2 upcoming room bookings, including that booking. Fail if the booking is not held, or if a payment is taken.
- **Expectation:** E-01
- **Affects:** The member; desk staff; other members who may want the same room

### R-05 A member confirms arrival for a study-room booking
- **Who:** A member
- **Can:** Confirm arrival for a Central study-room booking they hold.
- **Example:** Member A holds a 1-hour booking of Central study room 2 starting at 10:00. At 10:00, Member A confirms arrival. Pass if that booking shows arrival confirmed. Fail if Member A cannot confirm, or if the booking still shows no confirmation.
- **Expectation:** E-02
- **Affects:** The member; other members who need a room that was left empty; desk staff who now release unused rooms by hand

### R-06 A member books a Central study room that was left empty
- **Who:** A member
- **Can:** Book a Central study room whose earlier booking was left empty because nobody turned up, for a remaining 1-hour or 2-hour slot that still fits the booking limits, with no staff action.
- **Example:** On Wednesday, Member A holds a booking of Central study room 5 from 14:00 to 16:00. Member A does not turn up. That booking is counted as a no-show the same way as the November 2026 desk log. When that count is made, 1 whole hour from 15:00 to 16:00 remains. After the no-show is counted, Member B holds 0 upcoming room bookings and books room 5 from 15:00 to 16:00 with 0 staff actions. Pass if Member B holds the 15:00 to 16:00 booking. Fail if room 5 from 15:00 to 16:00 stays held only for Member A, or if a staff action is needed to release it.
- **Expectation:** E-02
- **Affects:** The member who wants the room; the member who did not turn up; desk staff who no longer release that room by hand

### R-07 Desk staff cancel a study-room booking in under 1 minute
- **Who:** A desk staff member
- **Can:** Cancel a Central study-room booking so that, from starting the change, the booking record shows the cancelled state in under 1 minute.
- **Example:** Member A holds a 1-hour booking of Central study room 1 starting tomorrow at 11:00. Desk staff member S starts cancelling that booking. Pass if the booking record shows cancelled in under 1 minute from the start of the change. Fail if the record still shows the booking as held at 1 minute.
- **Expectation:** E-03
- **Affects:** Desk staff; the member whose booking is cancelled; other members who may then book the freed room

### R-08 Desk staff move a study-room booking in under 1 minute
- **Who:** A desk staff member
- **Can:** Move a Central study-room booking to another free 1-hour or 2-hour slot that still fits the booking limits, so that the booking record shows the new state in under 1 minute.
- **Example:** Member A holds a 1-hour booking of Central study room 6 tomorrow from 09:00 to 10:00. Room 6 is free tomorrow from 15:00 to 16:00. Desk staff member S starts moving the booking to 15:00 to 16:00. Pass if the booking record shows the new time in under 1 minute. Fail if the record still shows 09:00 to 10:00 at 1 minute.
- **Expectation:** E-03
- **Affects:** Desk staff; the member whose booking is moved; other members who may want the old or the new slot

### R-09 A member cancels their own upcoming study-room booking
- **Who:** A member
- **Can:** Cancel an upcoming Central study-room booking they hold, with no staff action.
- **Example:** Member A holds 1 upcoming booking of Central study room 2 starting in 2 days. Member A cancels that booking with 0 staff actions. Pass if Member A then holds 0 upcoming room bookings and room 2 is free for that slot. Fail if the booking stays held, or if a staff action is needed.
- **Expectation:** E-04
- **Affects:** The member; other members who may then book the freed room; desk staff who no longer cancel that booking

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Share of Central study-room bookings in the first month after release where the member confirms arrival. The bet is false if fewer than 7 in 10 confirm.

### K-02 Desk capacity falls in February
- **Kind:** fact
Two desk staff leave in February. A person can check the staffing roster now.

### K-03 The current no-show rate is 22%
- **Kind:** fact
The November 2026 desk log records that 22% of booked rooms sat empty because nobody turned up.

### K-04 The no-show rule for E-02 is not confirmed
- **Kind:** fact
E-02 counts the no-show rate the same way as the November 2026 desk log. The brief does not state the minutes after start, or any other rule, used for that count. That rule is unconfirmed in the brief and in the programme context.

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- Other branches stay out of the first release, because they need a separate policy review. Count of other-branch study rooms opened for member booking must stay 0.
- Fines for no-shows stay out, because they need a separate policy review.
- Payments for a study-room booking stay out. Count of payments taken must stay 0.
