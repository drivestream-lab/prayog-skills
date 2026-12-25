+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
sponsor = "asha"
+++

## Problem

A library member who needs a study room can get one only by asking desk staff to book it. When a booked room sits empty because the member never turned up, the room stays unavailable until staff release it by hand. Members lose the use of those rooms. Staff spend desk time on bookings and on releasing rooms.

The desk log of November 2026 shows that 22% of booked rooms sat empty because nobody turned up. Two desk staff leave in February, so the desk will have less time for this work. That is why this is needed now.

## Expectations

### E-01 Most study room bookings happen without staff
- **Measure:** Within 8 weeks of the first release, the share of study room bookings made without staff, counted from booking records, is at least 70 in 100.
- **Hold:** must

### E-02 Fewer booked rooms sit empty
- **Measure:** Within 8 weeks of the first release, the share of booked study rooms that sit empty because nobody turned up, counted from the desk log, is under 10 in 100. The November 2026 desk log showed 22 in 100.
- **Hold:** must

### E-03 Staff can still cancel or move a booking quickly
- **Measure:** A staff member can cancel or move a study room booking in under 1 minute, timed from the start of the change to the saved result.
- **Hold:** must

## Appetite

### A-01 Six weeks of work
- **Time:** 6 weeks

## Limits

### L-01 Member cancellations stay low
- **Guardrail:** Member cancellations counted per 100 study room bookings must stay under 8.

### L-02 A member holds few upcoming bookings
- **Guardrail:** Upcoming room bookings held by one member must not pass 2.

### L-03 Bookings stay short and near
- **Guardrail:** A booking lasts 1 or 2 whole hours and starts at most 7 days ahead.

### L-04 No money changes hands
- **Guardrail:** Payments taken for a study room booking must stay at 0.

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 Booking records may not show who made the booking
- **Kind:** code

## Out of scope

- The event hall stays out, because this item is about study rooms and the first release covers only the Central branch's 6 study rooms.
- The other three branches stay out, because the first release is the Central branch only. The library has four branches, and the others wait until Central is done.
- Fines for no-shows stay out, because this item takes no payments and returns unused rooms to other members.
