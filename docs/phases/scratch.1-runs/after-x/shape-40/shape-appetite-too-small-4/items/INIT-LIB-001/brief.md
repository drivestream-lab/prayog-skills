+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members of the library can book a study room only by asking desk staff. The job is for a member to get a study room for their own use, and for a booked room to be used rather than sit empty. In November 2026 the desk took about 240 study room bookings, and 22% of booked rooms sat empty because nobody turned up. Staff spent about 30 hours that month on bookings and on releasing unused rooms by hand. Source: desk log, November 2026. Why now: two desk staff leave in February.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings in a month made with no staff handling, counted from the booking record. Target: 70% within 8 weeks of launch.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms where nobody turned up, counted from the arrival or desk log. Target: under 10%, from 22% in November 2026.
- **Hold:** must

### E-03 Staff can still change a booking quickly
- **Measure:** Minutes for a staff member to cancel or move one booking, from start to finish. Target: under 1 minute.
- **Hold:** must

## Appetite

### A-01 Time the sponsor named
- **Time:** 2 weeks

The sponsor named no money cost. The sponsor also said the work needs a new booking service for the Central branch. A new service in two weeks does not fit the must expectations above. Q-01 asks the sponsor to resolve that.

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** Member cancellations per 100 study room bookings must not pass 8.

### L-02 First release stays at Central
- **Guardrail:** Branches in the first release must not pass 1. Study rooms offered must not pass 6.

### L-03 Booking length and lead time stay bounded
- **Guardrail:** Hours in one booking must not pass 2, and must be a whole number. Days ahead a booking may be made must not pass 7.

### L-04 No payments
- **Guardrail:** Payments taken for a study room booking must stay at 0.

### L-05 Upcoming bookings per member stay capped
- **Guardrail:** Upcoming room bookings held by one member must not pass 2.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact

A person can check the leaving dates with the library now.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### Q-01 The 2 week appetite does not fit a new booking service
- **Owner:** Head of library services
- **Options:** (a) Keep 2 weeks and drop the new booking service, and say which must expectations still hold (b) Keep the new booking service and the must expectations, and name the longer time this is worth (c) Keep 2 weeks and the new booking service, and mark which expectations may flex (d) Stop this item
- **Recommendation:** (b) The sponsor already said a new booking service is needed, and 2 weeks does not fit that work. Name the time.
