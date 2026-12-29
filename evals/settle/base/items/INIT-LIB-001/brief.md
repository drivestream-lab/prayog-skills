+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "in-review"
+++

## Problem

Members can book a study room only through staff, and 22% of booked rooms sit empty because
nobody turned up (desk log, November 2026). The desk takes about 240 study room bookings a month, and staff spend about 30 hours a month on bookings and on releasing rooms by hand (desk log, November 2026). Two desk staff leave in February.

## Expectations

### EXP-01 Members book a study room themselves
- **Measure:** 70% of study room bookings are made by members without staff, read 8 weeks after launch.
- **Hold:** must
- **Sum:** Today 0 in 100 bookings are made without staff, because every booking goes through staff. The target is 70 in 100, read 8 weeks after launch, so about 168 of 240 bookings a month move to members. LIM-01 allows at most 19 cancellations a month. How many there are today is not known, and it is counted from the first day.
- **Rests on:** intake

### EXP-02 Fewer rooms sit empty after a no-show
- **Measure:** the no-show rate falls from 22% to under 10%, read 8 weeks after launch.
- **Hold:** must
- **Sum:** Today 22 in 100 booked rooms sit empty, about 53 of 240 bookings a month. The target is under 10 in 100, at most 23 a month, read 8 weeks after launch, so about 30 a month have to be used or released. A room released after a no-show is not a cancellation, so LIM-01 does not move.
- **Rests on:** intake

### EXP-03 Staff can still step in
- **Measure:** a staff member can cancel or move any booking in under 1 minute.
- **Hold:** may flex
- **Sum:** Today's time for staff to cancel or move a booking is not known; it will be read from the booking records. The target is under 1 minute. Staff need one place to find and change a booking. LIM-01 is not moved by this.
- **Rests on:** intake

## Appetite

### APP-01 Worth
- **Time:** 6 weeks
- **Cost:** not given

## Limits

### LIM-01 Cancellations
- **Guardrail:** Member cancellations stay under 8 in 100 bookings.

- The first release covers the Central branch only, and its 6 study rooms.
- A booking is 1 or 2 hours long, at most 7 days ahead.
- No payments.

## Risks

### RSK-01 Members confirm arrival
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.

## Out of scope

- The event hall, other branches, and fines for no-shows, because those need a separate policy review.

## Behaviour for the PRD

### BHV-01 The member is told when staff move a booking
- **Says:** When staff move a booking, the member is told.
- **Source:** intake
- **About:** EXP-03

## Open questions

### OPQ-01 The self-booking target
- **Owner:** sponsor
- **Kind:** target
- **Options:** (a) 70% without staff. (b) 50% without staff.
- **Weighing:**
  (a) Gives: most bookings leave the desk. Costs: members must learn to book. Example: 7 in 10 bookings need no staff.
  (b) Gives: a smaller change. Costs: the desk still takes half the bookings. Example: 5 in 10 bookings need no staff.
- **Recommendation:** (a) The intake asks for 70%.
- **Reason:** The intake asks for 70% within 8 weeks.
- **Answer:** (a) 70% without staff.
- **Source:** owner
- **Decided by:** sponsor, by a person, 2026-12-28
- **Status:** confirmed
