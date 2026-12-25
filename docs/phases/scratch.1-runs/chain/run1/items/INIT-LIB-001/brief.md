+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "approved"
sponsor = "asha"
+++

## Problem

Members need a study room for focused work, and other members need a room that was booked and then left empty. Today a member can get a study room only by asking staff. Every study-room booking currently goes through the desk. Staff spend desk time taking those bookings and releasing unused rooms by hand. In November 2026 the desk log showed that 22% of booked rooms sat empty because nobody turned up. Two desk staff leave in February, so the desk will have less time for this work.

## Expectations

### E-01 Most study-room bookings are made without staff
- **Measure:** Share of Central branch study-room bookings made with no staff action, counted from booking records over the 8 weeks after the first release. Target: at least 70 in 100.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** No-show rate for Central branch study rooms, counted the same way as the November 2026 desk log. Target: under 10 in 100, down from 22 in 100.
- **Hold:** must

### E-03 Staff can still cancel or move a booking quickly
- **Measure:** Minutes for a desk staff member to cancel or move a study-room booking, from starting the change until the booking record shows the new state. Target: under 1 minute.
- **Hold:** must

### E-04 Member cancellations stay low
- **Measure:** Member cancellations per 100 Central branch study-room bookings. Target: under 8 in 100.
- **Hold:** must

## Appetite

### A-01 Six weeks of work
- **Time:** 6 weeks

## Limits

### L-01 First release covers Central only
- **Guardrail:** Only the Central branch and its 6 study rooms are in the first release. Count of other-branch study rooms opened for member booking must stay 0.

### L-02 Bookings stay 1 or 2 whole hours
- **Guardrail:** A study-room booking is 1 hour or 2 hours. Count of bookings of any other length must stay 0.

### L-03 Bookings stay at most 7 days ahead
- **Guardrail:** A study room may be booked at most 7 days ahead. Count of bookings that start more than 7 days after they are made must stay 0.

### L-04 A member holds at most 2 upcoming bookings
- **Guardrail:** A member may hold at most 2 upcoming room bookings. Count of members with 3 or more upcoming room bookings must stay 0.

### L-05 No payments are taken
- **Guardrail:** Count of payments taken for a study-room booking must stay 0.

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

## Out of scope

- The event hall stays out, because it needs a separate policy review.
- Other branches stay out of the first release, because they need a separate policy review.
- Fines for no-shows stay out, because they need a separate policy review.
