+++
paper = "brief"
format = 1
id = "INIT-LIB-001"
status = "draft"
sponsor = "Head of library services"
+++

## Problem

Members need to reserve a study room and then use it, without asking desk staff to make or release each booking. Today a member can book a study room only through staff. The desk takes about 240 study room bookings a month, and 22% of booked rooms sit empty because nobody turned up. Staff spend about 30 hours a month on bookings and on releasing rooms by hand. Source: desk log, November 2026. This is needed now because two desk staff leave in February.

## Expectations

### EXP-01 Members make study room bookings without staff
- **Measure:** Count study room bookings made without staff, as a share of all study room bookings. Target: 70%. By when: within 8 weeks.
- **Hold:** must

### EXP-02 Booked study rooms are used
- **Measure:** Count booked study rooms that sit empty because nobody turned up, as a share of booked study rooms. Target: under 10%. By when: within 8 weeks.
- **Hold:** must

## Appetite

### APP-01 First release for Central study rooms
- **Time:** 6 weeks

## Limits

### LIM-01 Member cancellations
- **Guardrail:** Member cancellations stay under 8 in 100 bookings.

### LIM-02 Staff can still change a booking
- **Guardrail:** Staff can cancel or move a booking in under a minute.

### LIM-03 Booking length
- **Guardrail:** A booking is 1 or 2 hours.

### LIM-04 How far ahead
- **Guardrail:** A booking is at most 7 days ahead.

### LIM-05 No payments
- **Guardrail:** No payments.

### LIM-06 Opening hours
- **Guardrail:** Bookings sit inside Central opening hours, Monday to Saturday, 09:00 to 18:00.

### LIM-07 Upcoming bookings per member
- **Guardrail:** A member may hold at most 2 upcoming room bookings.

### LIM-08 First release
- **Guardrail:** The first release is the Central branch only, its 6 study rooms.

## Risks

### RSK-01 Two desk staff leave in February
- **Kind:** fact

### RSK-02 Members book without staff
- **Kind:** bet
- **Measure:** Shown false if, within 8 weeks, fewer than 70% of study room bookings are made without staff.

### RSK-03 No-shows fall without fines
- **Kind:** bet
- **Measure:** Shown false if, within 8 weeks, the no-show rate is not under 10%.

### RSK-04 Guest booking is not on record
- **Kind:** fact

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.

## Open questions

### OPQ-01 May a member book a study room for a guest
- **Owner:** sponsor
- **Kind:** choice
- **Record:** not on record
- **Options:** (a) A member may book a room only for their own use. (b) A member may book a room for a guest. (c) A member may book a room for a guest only if the member is present.
- **Weighing:** (a) Gain: each booking stays with a named member the library can reach. Cost: a member cannot reserve a room for a visitor who is not a member. Example: a member cannot book a room for a colleague to use alone. (b) Gain: members can reserve space for visitors. Cost: a guest is not on the membership record, so a no-show is harder to tie to the person who used the room. Example: a member books for a guest who never arrives, and the room sits empty. (c) Gain: a visitor can use a room while a named member remains accountable. Cost: the member must attend. Example: a member books a room and sits with a guest for the hour.
- **Recommendation:** (a) A member may book a room only for their own use.
