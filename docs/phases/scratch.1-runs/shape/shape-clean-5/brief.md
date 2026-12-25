+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "asha"
+++

## Problem

Members need a study room at a chosen time. Today they can get one only by asking desk staff. A room that was booked and then left empty stays unavailable, so another member cannot take it. Desk staff spend desk time taking bookings and releasing unused rooms by hand.

The desk log for November 2026 shows that 22% of booked rooms sat empty because nobody turned up. Two desk staff leave in February, so the desk will have less time for this work.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Of Central study room bookings in the 8 weeks after first release, the share created by a member with no staff booking action. Count from the booking record. The share must be at least 70 in 100.
- **Hold:** must

### E-02 The no-show rate falls below 10%
- **Measure:** Of Central study room bookings in those same 8 weeks, the share where nobody turned up, counted the same way as the November 2026 desk log. The share must be under 10 in 100. The November log baseline is 22 in 100.
- **Hold:** must

### E-03 Staff can cancel or move a booking in under a minute
- **Measure:** Elapsed seconds from a staff member starting a cancel or a move to the booking record showing the change. Each timed cancel or move must finish in under 60 seconds.
- **Hold:** must

## Appetite

### A-01 Six weeks of work
- **Time:** 6 weeks
- **Cost:** none named

## Limits

### L-01 First release stays at Central
- **Guardrail:** Count of branches and study rooms in the first release. Must not exceed the Central branch and its 6 study rooms.

### L-02 Booking length and horizon stay bounded
- **Guardrail:** Count of hours in a booking, and days from booking to start. A booking must be 1 or 2 whole hours, and must start at most 7 days ahead.

### L-03 A member holds few upcoming bookings
- **Guardrail:** Count of upcoming room bookings held by one member. Must not exceed 2.

### L-04 Study rooms take no payment
- **Guardrail:** Count of payment transactions for a study room booking. Must stay at 0.

### L-05 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 Central study room bookings. Must stay under 8.

## Risks

### K-01 Two desk staff leave in February
- **Kind:** fact

### K-02 November no-shows were 22%
- **Kind:** fact

### K-03 Members will confirm arrival
- **Kind:** bet
- **Measure:** Share of Central study room bookings in the first month after first release where the member confirms arrival. The bet is false if fewer than 7 in 10 confirm.

### K-04 Current records can hold a member booking and a staff change
- **Kind:** code

## Out of scope

- The event hall, because booking it needs a separate policy review.
- The other branches, because the first release is Central only and the other branches need a separate policy review.
- Fines for no-shows, because fines need a separate policy review.
- Payments for study rooms, because this work takes no payments.
