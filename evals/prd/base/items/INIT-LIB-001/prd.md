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
other members. Within 8 weeks of launch, 70% of study room bookings are made without staff,
counted from the booking records, and the no-show rate is under 10%, down from 22%, counted
from those same records. Member cancellations stay under 8 in 100 bookings, counted from the
booking records. Staff cancel or move any booking in under 1 minute, counted from the times in
the booking records. The share made without staff goes up when a member books a room without
asking staff. The no-show rate goes down when a member who booked comes, or cancels before the
start because the room would be released. The cancellation share goes up when a member cancels a
booking. The staff time goes down when staff can find and change a booking in one place.

## Rules

### B-01 Every booking is held by one member, who may see it and cancel it. Staff at the Central desk may cancel or move any booking.
- **Source:** brief

### B-02 A booking is 1 or 2 whole hours, starts on the hour, and is at most 7 days ahead, in the 6 Central study rooms.
- **Source:** brief

### B-03 A member holds at most 2 upcoming bookings.
- **Source:** context

### B-04 A member sees only their own bookings. Staff see who booked each room. The free-room list does not name who booked a taken room.
- **Source:** Q-02

### B-05 A moved booking keeps its length and still meets every rule for a booking.
- **Source:** proposed

### B-06 A booking is upcoming until it ends, is cancelled or is released.
- **Source:** proposed

### B-07 Only the member who booked confirms arrival, at the branch, from the start and before 15 minutes have passed.
- **Source:** proposed

### B-08 Every booking falls within the hours Central is open: Monday to Saturday, 09:00 to 18:00.
- **Source:** context

### B-09 A booking is made only for hours that have not started.
- **Source:** proposed

### B-10 Staff may cancel or move a booking until it ends. After a move, arrival already confirmed stays confirmed. Otherwise the 15 minutes run from the new start or from the move, whichever is later.
- **Source:** proposed

### B-11 Staff may still book a room for a member who asks at the desk, under the same rules.
- **Source:** proposed

## Requirements

### R-01 Book a room
- **Who:** A member.
- **Can:** See which of the 6 Central study rooms are free, then book a free study room. B-01, B-02 and B-03 hold.
- **Example:** On Monday a member books Room 3 for Thursday 14:00 to 16:00 and sees it listed
  under their bookings. A second member who tries the same slot is told it is taken.
- **Otherwise:** When the slot is already taken, the member is told it is taken. When two members book the same slot at once, one booking is held and the other member is told the slot is taken. Booking the same slot twice does not create a second booking. A member who is not allowed to book is told so. When no room is free for that start and length, the member is told so. When the start is not on the hour, the member is told a booking starts on the hour.
- **Expectation:** E-01
- **Affects:** The member; other members, who see the slot as taken; staff, who no longer take the booking.

### R-02 See and cancel own bookings
- **Who:** A member.
- **Can:** See their upcoming bookings and cancel any of them before it starts. B-04 holds.
- **Example:** A member with 2 upcoming bookings cancels one. The list shows 1 booking, and the
  slot is free for others within 1 minute.
- **Otherwise:** When the booking has already started, the member is told it can no longer be cancelled. Cancelling twice changes nothing. A member who did not hold the booking is told they cannot cancel it.
- **Expectation:** E-01, E-02
- **Affects:** The member; other members, who can now book the slot; staff, who no longer cancel it by hand.

### R-03 Release a room nobody came to
- **Who:** A member who booked a room.
- **Can:** Confirm arrival from the start and before 15 minutes have passed. A booking still unconfirmed when 15 minutes have passed is released. After staff move a booking, B-10 says from when the 15 minutes run. After a release, another member may book only a whole hour of that slot that has not started. Bookings start on the hour.
- **Example:** A booking starts at 10:00 for 2 hours. Nobody confirms by 10:15, so at 10:15 the
  11:00 hour shows as free and the member is told their booking was released.
- **Otherwise:** When the member confirms before the start, they are told it is too early. When the member confirms once 15 minutes have passed, they are told the booking was released. Confirming twice changes nothing. A member who did not hold the booking is told they cannot confirm it. When no whole hour of that slot has yet to start, the rest of the slot stays unused until it ends.
- **Expectation:** E-02
- **Affects:** The member who booked, who loses the room; other members, who can book a whole hour that has not started; staff, who no longer release rooms by hand.

### R-04 Staff cancel or move a booking
- **Who:** A staff member at the Central desk.
- **Can:** Cancel any booking, or move it to another free room or time. B-04 holds.
- **Example:** Room 2 has a broken light. A staff member moves its 15:00 booking to Room 5 in
  under 1 minute, and the member is told of the new room.
- **Otherwise:** When the new room or time is already taken, the staff member is told it is taken and the booking stays as it was. A person who is not staff is told they cannot cancel or move another member's booking. Moving or cancelling the same booking twice changes nothing the second time.
- **Expectation:** E-03
- **Affects:** Staff; the member whose booking changes, who is told by email; other members, who lose that room.

### R-05 Booking limit
- **Who:** A member.
- **Can:** Hold upcoming bookings only up to the limit in B-03.
- **Example:** A member with 2 upcoming bookings tries to book a third and is told the limit is 2.
- **Otherwise:** When the member already holds 2 upcoming bookings, they are told the limit is 2. A third booking is not held. Asking twice does not create a third booking.
- **Expectation:** E-01
- **Affects:** The member; other members, who get a fairer share of rooms.

### R-06 Staff book a room for a member
- **Who:** A staff member at the Central desk.
- **Can:** Book a free study room for a member who asks at the desk. The booking is held by that member. B-02, B-03, B-08, B-09 and B-11 hold.
- **Example:** A member with 0 upcoming bookings asks at the desk. A staff member books Room 4 for them on Friday 11:00 to 12:00. The member sees it under their bookings, and the booking record shows staff made it.
- **Otherwise:** When the room is taken or the member already holds 2 upcoming bookings, nothing is booked and the staff member is told why.
- **Expectation:** E-01
- **Affects:** Staff; the member who holds the booking; other members, who see the slot as taken.

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** Fewer than 7 in 10 members confirm arrival in the first month, counted from the booking records, shows it false.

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

### Q-02 Who may see who booked a room?
- **Owner:** Head of library services
- **Options:** (a) A member sees only their own bookings. Staff see who booked each room. The free-room list names no member. (b) Every member sees who booked a room.
- **Recommendation:** (a). A member does not need to know who holds a taken room in order to book a free one.
- **Answer:** (a). Answered by the Head of library services on 2026-12-25.
