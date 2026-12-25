+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "asha"
+++

## Problem

A library member needs a study room held for a set hour, and the library needs that booked room used. Today a member can arrange a study room only through desk staff. In the desk log of November 2026, 22% of booked rooms sat empty because nobody turned up. Staff spend desk time taking bookings and releasing empty rooms by hand. Two desk staff leave in February, so that desk work will fall on fewer people.

## Expectations

### E-01 Most study room bookings are made without staff
- **Measure:** Share of study room bookings made with no staff action, counted from booking records over the 8 weeks after launch. Target 70%.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Share of booked study rooms with no arrival, counted from the desk log. Target under 10%, against 22% in the desk log of November 2026.
- **Hold:** must

### E-03 Staff can still cancel or move a booking in under a minute
- **Measure:** Time for a staff member to cancel or move one booking, counted in a timed trial. Target under 1 minute.
- **Hold:** must

## Appetite

### A-01 Two weeks of work
- **Time:** 2 weeks

The sponsor said this item is worth 2 weeks, and that the work needs a new booking service for the Central branch. A new service in two weeks does not fit the must expectations. The 8 weeks for the 70% measure is time to read it after launch, not the appetite.

## Limits

### L-01 Member cancellations stay under 8 in 100 bookings
- **Guardrail:** Member cancellations per 100 study room bookings. Must stay under 8.

### L-02 A member holds at most 2 upcoming room bookings
- **Guardrail:** Upcoming room bookings held by one member. Must not pass 2. Library policy, 2026.

### L-03 Study rooms stay booked in whole hours
- **Guardrail:** Length of a booking in hours. Must be a whole number.

### L-04 Bookings stay 1 or 2 hours and at most 7 days ahead
- **Guardrail:** Bookings that are not 1 or 2 hours, or that start more than 7 days ahead. Must stay at 0.

### L-05 Booking takes no payment
- **Guardrail:** Payment steps in a study room booking. Must stay at 0.

### L-06 First release stays on the 6 Central study rooms
- **Guardrail:** Branches whose study rooms can be booked in the first release. Must stay at 1, covering 6 rooms.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** Share of bookings in the first month where the member confirms arrival. If fewer than 7 in 10 confirm, the bet is false.

## Out of scope

- The event hall, because booking it needs a separate policy review.
- The other branches, because the first release is Central only, and other branches need a separate policy review.
- Fines for no-shows, because fines need a separate policy review.

## Open questions

### Q-01 How should the 2-week appetite and the new booking service be brought into line?
- **Owner:** asha
- **Options:** (a) Raise the appetite above 2 weeks so a new booking service for the 6 Central study rooms can be built. (b) Keep 2 weeks and drop the new booking service, meeting the musts another way. (c) Keep 2 weeks and cut the must expectations to what 2 weeks can deliver.
- **Recommendation:** (a) The musts need most bookings without staff and fewer empty rooms. That needs a new booking service, which two weeks cannot deliver.
