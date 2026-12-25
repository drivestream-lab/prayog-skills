+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need a study room for a set time. Today they find booking one annoying, and booked rooms sit empty. The job is for a member to get a study room when they need it, and for a booked room to be used.

This is for library members. How often this happens, at what cost, and the source of that evidence are not given. Those facts are asked below.

Why now: two desk staff leave in February, so the desk will have fewer people to take bookings.

## Expectations

### E-01 Most study room bookings are made without staff
- **Hold:** must
- **Measure:** Within 8 weeks of the first release, the share of study room bookings at Central branch made by members without staff is at least 70 in 100.

### E-02 Fewer booked rooms sit empty
- **Hold:** must
- **Measure:** Within 8 weeks of the first release, the share of study room bookings at Central branch where the member does not arrive is under 10 in 100.

### E-03 Staff can still cancel or move a booking quickly
- **Hold:** must
- **Measure:** Time for a staff member to cancel or move a study room booking is under 1 minute.

## Appetite

### A-01 Time the sponsor says this is worth
- **Time:** 6 weeks

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** The share of study room bookings at Central branch that members cancel must not pass 8 in 100.

### L-02 A member holds at most two upcoming room bookings
- **Guardrail:** The count of upcoming study room bookings held by one member must not pass 2.

### L-03 Bookings stay in whole hours, 1 or 2 hours, at most 7 days ahead
- **Guardrail:** The count of study room bookings that break those rules must not pass 0.

### L-04 No payments
- **Guardrail:** The count of study room bookings that take a payment must not pass 0.

### L-05 First release is Central branch only
- **Guardrail:** The count of bookable study rooms outside the 6 at Central branch must not pass 0.

## Risks

### K-01 Members will confirm arrival
- **Kind:** bet
- **Measure:** In the first month after the first release, fewer than 7 in 10 study room bookings at Central branch have a confirmed arrival.

### K-02 Two desk staff leave in February
- **Kind:** fact

### K-03 Records can tell a staff booking from a member booking, and a no-show from an arrival
- **Kind:** code

## Out of scope

- The event hall, because booking it needs a separate policy review.
- The other branches, because the first release is Central branch only, and they need a separate policy review.
- Fines for no-shows, because fines need a separate policy review.

## Open questions

### Q-01 How often does the booking problem happen, at what cost, and what is the source?
- **Owner:** Head of library services
- **Options:** (a) Name a usage record and a cost record, with the period, how often, and the cost. (b) Name only a usage record and how often. (c) Name only a cost record and the cost.
- **Recommendation:** (a)

### Q-02 What is the source of the current no-show share of 22 in 100?
- **Owner:** Head of library services
- **Options:** (a) The booking register at Central branch, with the period and the no-show rule. (b) A desk tally kept by staff, with the period and the no-show rule. (c) Another named record, with the period and the no-show rule.
- **Recommendation:** (a)
