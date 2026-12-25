+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "Product manager"
+++

## Outcome

Members book study rooms at the Central branch themselves, and rooms nobody uses go back to
other members. Within 8 weeks of launch, 70% of study room bookings are made without staff and
the no-show rate is under 10%, down from 22%.

## Requirements

### R-01 Book a room
- **Who:** A member with a library card.
- **Can:** Book a free study room at Central for 1 or 2 hours, up to 7 days ahead.
- **Example:** On Monday a member books Room 3 for Thursday 14:00 to 16:00 and sees it listed
  under their bookings. A second member who tries the same slot is told it is taken.
- **Expectation:** E-01
- **Affects:** The member; other members, who see the slot as taken; staff, who no longer take the booking.

### R-02 See and cancel own bookings
- **Who:** A member with a library card.
- **Can:** See their upcoming bookings and cancel any of them before it starts.
- **Example:** A member with 2 upcoming bookings cancels one. The list shows 1 booking, and the
  slot is free for others within 1 minute.
- **Expectation:** E-01, E-02
- **Affects:** The member; other members, who can now book the slot; staff, who no longer cancel it by hand.

### R-03 Release a room nobody came to
- **Who:** A member who booked a room.
- **Can:** Confirm arrival at the room. A booking not confirmed 15 minutes after its start is
  released and can be booked by someone else.
- **Example:** A booking starts at 10:00. Nobody confirms by 10:15, so at 10:15 the room shows
  as free until 12:00 and the member is told their booking was released.
- **Expectation:** E-02
- **Affects:** The member who booked, who loses the room; other members, who can book it; staff,
  who no longer release rooms by hand.

### R-04 Staff cancel or move a booking
- **Who:** A staff member at the Central desk.
- **Can:** Cancel any booking, or move it to another free room or time.
- **Example:** Room 2 has a broken light. A staff member moves its 15:00 booking to Room 5 in
  under 1 minute, and the member is told of the new room.
- **Expectation:** E-03
- **Affects:** Staff; the member whose booking changes, who is told by email; other members, who lose that room.

### R-05 Booking limit
- **Who:** A member with a library card.
- **Can:** Hold at most 2 upcoming bookings, as library policy says.
- **Example:** A member with 2 upcoming bookings tries to book a third and is told the limit is 2.
- **Expectation:** E-01
- **Affects:** The member; other members, who get a fairer share of rooms.

### R-06 Keep booking after a missed visit
- **Who:** A member with a library card.
- **Can:** Book a study room after missing an earlier booking, in the first release.
- **Example:** A member who missed 1 booking on Monday books Room 2 on Tuesday and sees it listed.
- **Expectation:** E-01
- **Affects:** The member; other members, who compete for the same rooms.

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.

## Out of scope

- The event hall and the other three branches.
- Fines or penalties for no-shows.
- Payments.

## Open questions

### Q-01 Should a member who misses 3 bookings in a month lose self-booking for a while?
- **Owner:** Head of library services
- **Options:** (a) No limit in the first release. (b) A 2-week pause after 3 missed bookings.
- **Recommendation:** (a). Fines and penalties are out of scope, and the release rule already
  frees the room. Decide again with 8 weeks of data.
- **Answer:** (a). Answered by the Head of library services on 2026-12-25.
