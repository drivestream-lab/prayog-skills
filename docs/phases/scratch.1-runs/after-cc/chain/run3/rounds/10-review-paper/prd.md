+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "in-review"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members reserve a study room at the Central branch for a chosen hour without asking staff.

The share of study room bookings in a calendar month that were made without staff is counted from the booking record, which names whether the member or staff made the booking. The number moves when a member makes a booking without staff. Target: 70% within 8 weeks of the first release.

The share of booked study rooms that sit empty because nobody turned up, counted as in the desk log. Target: under 10%, from 22% in November 2026. Once the item is live, this share is counted from the arrival confirmation record. The number moves when a member confirms arrival, or when a booking with no arrival confirmation ends.

The time for a staff member to cancel or move one booking is counted from the staff action record. The number moves when staff cancel or move a booking. Target: under a minute.

Member cancellations stay under 8 in 100 bookings, counted from the cancellation record.

A member holds at most 2 study room bookings that have not ended, been cancelled, or been released. This is counted from the booking record.

A member holds at most 1 study room for any one hour. This is counted from the booking record.

## Requirements

### R-01 A member sees free study rooms for a chosen hour
- **Who:** A member
- **Can:** See which whole hours the Central branch is open to members, and which of the 6 study rooms are free for a chosen whole hour that has not started, for 1 or 2 hours, at most 7 days ahead. Other members see that a room is booked. They do not see who booked it.
- **Example:** On 4 January 2027 a member asks which study rooms are free at the Central branch at 10:00 on 5 January 2027 for 1 hour. The member sees, without asking staff, which of the 6 rooms are free, and sees that 10:00 is an hour the branch is open. Pass if the list names only free rooms and does not name who booked a taken room.
- **Otherwise:** If the hour has already started, is not a whole hour the branch is open, is more than 7 days ahead, or is not 1 or 2 hours, the member sees that the hour cannot be booked. If the member asks about the event hall or another branch, the member sees that those rooms are not in this booking. If a person who is not a member asks to see free study rooms, they see that only a member may look. If 2 members look at the same hour at once, each sees which rooms are still free at that moment.
- **Expectation:** E-01
- **Affects:** the member, other members, staff at the Central branch

### R-02 A member books a free study room
- **Who:** A member
- **Can:** Book 1 of the 6 study rooms at the Central branch for 1 or 2 whole hours, on a whole hour the branch is open to members that has not started, at most 7 days ahead, when the member holds fewer than 2 study room bookings that have not ended, been cancelled, or been released, and does not already hold a study room for any hour of that booking. The booking takes no payment. The booking record names that the member made it.
- **Example:** A member who holds 0 such bookings books room 1 at the Central branch for 1 hour starting at 10:00 on 5 January 2027, 1 day ahead. Pass if the member then holds 1 booking, room 1 is not free at 10:00, no payment is taken, and the booking record names that the member made it.
- **Otherwise:** If the member already holds 2 such bookings, the member sees that a third cannot be held. If the member already holds a study room for any hour of that booking, the member sees that they may hold only 1 study room for any one hour. If the room is already booked for that hour, the member sees that it is not free. If 2 members book the same room and hour at once, 1 holds the booking and the other sees that the room is not free. If the member asks for 3 hours, a half hour, an hour that is not a whole hour, an hour the branch is closed, an hour that has already started, an hour more than 7 days ahead, the event hall, or another branch, the member sees that the booking is not made. If a person who is not a member tries to book, they see that only a member may book. If the member tries to book for another member, the member sees that they may book only for themselves. If the member tries to change a booking already made, the member sees that they may cancel it before the start hour and make a new booking. If the booking is made twice, the member still holds 1 booking for that room and hour.
- **Expectation:** E-01
- **Affects:** the member, other members, staff at the Central branch

### R-03 Staff book a study room for a member
- **Who:** Staff at the Central branch
- **Can:** Make a study room booking for a named member, under the same limits as R-02. The booking record names that staff made it. The member then holds that booking.
- **Example:** Staff book room 2 for a named member for 2 hours starting at 14:00 on 6 January 2027. Pass if the member holds that booking, room 2 is not free at 14:00 and 15:00, no payment is taken, and the booking record names that staff made it.
- **Otherwise:** If the named member already holds 2 such bookings, staff see that a third cannot be held. If the named member already holds a study room for any hour of that booking, staff see that the member may hold only 1 study room for any one hour. If the room is already booked, staff see that it is not free. If a member and staff book the same room and hour at once, 1 booking is held and the other person sees that the room is not free. If staff name no member, staff see that the booking is not made. If staff ask for 3 hours, a half hour, an hour that is not a whole hour, an hour the branch is closed, an hour that has already started, an hour more than 7 days ahead, the event hall, or another branch, staff see that the booking is not made. If a person who is not staff tries to book for another member, they see that they may not. If staff make the same booking twice, the member still holds 1 booking for that room and hour.
- **Expectation:** E-01
- **Affects:** staff at the Central branch, the member, other members

### R-04 A member sees their own study room bookings
- **Who:** A member
- **Can:** See each of their own study room bookings that have not ended, been cancelled, or been released, including the room, the start hour, the length, and whether arrival is still to be confirmed. After staff cancel or move a booking, the member sees that change when they look at their bookings.
- **Example:** A member who holds 1 booking for room 1 at 10:00 on 5 January 2027 for 1 hour asks to see their bookings. Pass if they see that 1 booking, with room 1, 10:00, 1 hour, and that arrival is still to be confirmed.
- **Otherwise:** If the member holds 0 such bookings, the member sees that they hold none. If the member asks to see another member's bookings, the member sees that they may see only their own. If a booking has been cancelled, released, or has ended, it is not shown as still held. If staff have moved the booking, the member sees the room, start hour and length as they now are.
- **Expectation:** E-01
- **Affects:** the member, staff at the Central branch

### R-05 A member cancels their own booking until the start hour
- **Who:** A member
- **Can:** Cancel their own study room booking until the booked start hour. After the cancel, the member no longer holds it, and the room is free for that hour. The cancellation record counts the cancel.
- **Example:** A member who holds a booking for room 1 at 10:00 on 5 January 2027 cancels it at 09:00 on 5 January 2027. Pass if the member no longer holds that booking, room 1 is free at 10:00, and the cancellation record counts 1 cancel.
- **Otherwise:** If the start hour has begun, the member sees that they can no longer cancel. If the booking was already cancelled, released, or has ended, the member sees that there is nothing to cancel. If the member tries to cancel another member's booking, the member sees that they may cancel only their own. If 2 cancels of the same booking are made at once, the booking is cancelled once and the room is free once.
- **Expectation:** E-01
- **Affects:** the member, other members, staff at the Central branch

### R-06 A member confirms arrival in person at the Central branch
- **Who:** A member
- **Can:** Confirm arrival for their own booking in person at the Central branch, from the booked start hour until 10 minutes after that start hour. If staff moved the booking to a new start hour, the member confirms from that new start hour. After confirmation, the arrival confirmation record names that the member turned up.
- **Example:** A member who holds a booking for room 1 at 10:00 on 5 January 2027 confirms arrival in person at the Central branch at 10:05 on 5 January 2027. Pass if the arrival confirmation record names that the member turned up for that booking.
- **Otherwise:** If the member is not at the Central branch, the member sees that arrival is not confirmed. If the member tries to confirm before the start hour, the member sees that confirmation is not yet open. If the member tries to confirm more than 10 minutes after the start hour, the member sees that the booking has ended. If the booking was cancelled, the member sees that there is nothing to confirm. If the member tries to confirm another member's booking, the member sees that they may confirm only their own. If staff moved only the room, and the member already confirmed arrival, the member sees that arrival is still confirmed. If confirmation is made twice, the arrival confirmation record still names 1 arrival.
- **Expectation:** E-02
- **Affects:** the member, other members, staff at the Central branch

### R-07 An unconfirmed booking ends and the room is free
- **Who:** The member who holds the booking
- **Can:** See the booking end, and the room become free, as soon as more than 10 minutes after the start hour have passed with no arrival confirmation. Staff do not need to release the room by hand. Another member may then book any remaining whole hour of that booking that has not started.
- **Example:** A member holds a booking for room 1 from 10:00 to 12:00 on 5 January 2027 and does not confirm arrival. At 10:11 on 5 January 2027, pass if the member no longer holds the booking, room 1 is free from 10:11, and another member can book room 1 at 11:00 for 1 hour.
- **Otherwise:** If the member confirmed arrival within 10 minutes, including at 10 minutes after the start hour, the booking does not end at that moment. If the booking was already cancelled, there is nothing to release. If 2 members wait on that room, each sees that it is free only after the unconfirmed booking has ended. The hour that has already started is not offered as a new whole-hour booking.
- **Expectation:** E-02
- **Affects:** the member, other members, staff at the Central branch

### R-08 After confirmation the member holds the room for the booked hours
- **Who:** A member who has confirmed arrival
- **Can:** Hold the booked study room for the 1 or 2 hours of the booking. Other members see that the room is booked for those hours.
- **Example:** A member confirms arrival at 10:05 for a booking of room 1 from 10:00 to 12:00 on 5 January 2027. Pass if the member still holds room 1 until 12:00 and another member sees that room 1 is not free at 11:00.
- **Otherwise:** If arrival was not confirmed, the member does not hold the room after more than 10 minutes past the start hour. If staff cancel the booking, the member sees that they no longer hold the room. If staff move the booking to a new start hour, the earlier confirmation does not stand, and the member holds the room for the new hours only after they confirm arrival from the new start hour. If staff move only the room, the member still holds the new room for the booked hours. If the booked hours have ended, the member no longer holds the room.
- **Expectation:** E-02
- **Affects:** the member, other members, staff at the Central branch

### R-09 Staff see study room bookings
- **Who:** Staff at the Central branch
- **Can:** See each study room booking at the Central branch that has not ended, been cancelled, or been released, including the member, the room, the start hour, the length, and whether arrival is confirmed.
- **Example:** A booking is held for room 1 at 10:00 on 5 January 2027 for a named member, and arrival is not yet confirmed. Staff ask to see study room bookings at 09:00 on 5 January 2027. Pass if staff see that booking, with the member named, and that arrival is not confirmed.
- **Otherwise:** If no such booking is held, staff see that none is held. If a booking has been cancelled, released, or has ended, staff do not see it as still held. A member who is not staff sees that they may not see every booking.
- **Expectation:** E-03
- **Affects:** staff at the Central branch, the member, other members

### R-10 Staff cancel a study room booking
- **Who:** Staff at the Central branch
- **Can:** Cancel a study room booking in under a minute, until the booked hours end, including after the member has confirmed arrival. After the cancel, the member no longer holds it, and the room is free for the remaining hours. The staff action record names the cancel. The member sees the cancel when they look at their bookings.
- **Example:** Staff cancel a booking for room 1 from 10:00 to 11:00 on 5 January 2027 at 09:30 that day. Pass if the cancel takes under 1 minute, the member no longer holds the booking, room 1 is free at 10:00, and the staff action record names 1 cancel.
- **Otherwise:** If the booked hours have ended, staff see that there is nothing to cancel. If the booking was already cancelled or released, staff see that there is nothing to cancel. If a member who is not staff tries to cancel another member's booking, they see that they may not. If staff and the member cancel the same booking at once, the booking is cancelled once and the room is free once.
- **Expectation:** E-03
- **Affects:** staff at the Central branch, the member, other members

### R-11 Staff move a study room booking
- **Who:** Staff at the Central branch
- **Can:** Move a study room booking in under a minute, until the booked hours end, by changing the room, the start hour, or the length, within the same limits as a new booking: 1 of the 6 Central branch study rooms, 1 or 2 whole hours, a whole hour the branch is open that has not started, at most 7 days ahead, and the member holds at most 1 study room for any one hour. The member still holds 1 booking. If the start hour changed, arrival is unconfirmed and the member confirms from the new start hour. If only the room changed, a confirmation already made still stands. The staff action record names the move. The member sees the move when they look at their bookings.
- **Example:** Staff move a member's booking from room 1 at 10:00 on 5 January 2027 for 1 hour to room 3 at 11:00 on 5 January 2027 for 1 hour. Pass if the move takes under 1 minute, the member holds the booking for room 3 at 11:00, room 1 is free at 10:00, room 3 is not free at 11:00, arrival is unconfirmed, and the staff action record names 1 move.
- **Otherwise:** If the new room and hour are already booked, staff see that the move is not made and the old booking still stands. If the member already holds another study room for any hour of the new booking, staff see that the move is not made and the old booking still stands. If the booked hours of the old booking have ended, staff see that there is nothing to move. If staff ask for 3 hours, a half hour, an hour that is not a whole hour, an hour the branch is closed, an hour that has already started, an hour more than 7 days ahead, the event hall, or another branch, staff see that the move is not made. If 2 staff move the same booking at once, 1 move stands and the other staff member sees the booking as it then is. If a member who is not staff tries to move a booking, they see that they may cancel before the start hour and make a new booking.
- **Expectation:** E-03
- **Affects:** staff at the Central branch, the member, other members

### R-12 A booking ends when its hours end
- **Who:** The member who holds the booking
- **Can:** See the booking end when the booked 1 or 2 hours end, after which the room is free and the member no longer holds that booking.
- **Example:** A member holds room 1 from 10:00 to 11:00 on 5 January 2027 and confirmed arrival. At 11:00, pass if the member no longer holds that booking and room 1 is free at 11:00.
- **Otherwise:** If the booking was cancelled or released earlier, it has already ended. If the hours have not ended, the member still holds the room unless staff have cancelled or moved it. Other members see the room as free only after the hours end, or after a cancel or release.
- **Expectation:** E-02
- **Affects:** the member, other members, staff at the Central branch

## Risks

### K-01 Members confirm arrival
- **Kind:** bet
- **Measure:** If fewer than 7 in 10 members confirm arrival in the first month, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact

### K-03 No-show count matches the desk log
- **Kind:** bet
- **Measure:** If a missing arrival confirmation does not count a no-show in the same way the November 2026 desk log counted an empty room, this bet is false.

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Payments, because the first release takes none.
- A member changing a booking in place. A member cancels until the start hour and makes a new booking.

## Open questions

### Q-01 How does a member confirm arrival
- **Owner:** Head of library services
- **Options:** (a) The member confirms in person at the Central branch. (b) The member confirms from wherever they are, without first coming to the branch. (c) Staff record the confirmation when the member tells the desk they have arrived.
- **Recommendation:** (a) The brief bets that members confirm arrival, and confirming at the branch shows the room is in use.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-02 How long after the start hour a member may still confirm arrival
- **Owner:** Head of library services
- **Options:** (a) 10 minutes. (b) 15 minutes. (c) Until the booked hours end.
- **Recommendation:** (a) A short wait finds an empty room while another member can still use the hour.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-03 What happens to the room if the member does not confirm arrival
- **Owner:** Head of library services
- **Options:** (a) The booking ends and the room is free for others as soon as the confirmation window closes. (b) The booking stays until the booked hours end; staff may release the room by hand. (c) The booking ends at the start hour if there is no confirmation.
- **Recommendation:** (a) Staff now release empty rooms by hand, and two desk staff leave in February.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-04 May a member cancel their own upcoming booking, and until when
- **Owner:** Head of library services
- **Options:** (a) Yes, until the booked start hour. (b) Yes, until they confirm arrival. (c) No. Only staff may cancel.
- **Recommendation:** (a) A member who cannot come can free the room before the hour, which keeps empty rooms down.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-05 Which hours of the day a study room may be booked
- **Owner:** Head of library services
- **Options:** (a) Any whole hour the Central branch is open to members. (b) A fixed set of hours named by the library, even if the branch is open longer. (c) Any whole hour of the day.
- **Recommendation:** (a) A member can then reserve a room for a chosen hour without asking staff which hours exist.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-06 May a study room be booked for a whole hour that has already started
- **Owner:** Head of library services
- **Options:** (a) No. A whole hour may be booked only if it has not started. (b) Yes, until 10 minutes after that hour starts, if the room is free. (c) Yes, until that hour ends, if the room is free.
- **Recommendation:** (a) A booking is for a whole hour, and an hour that has started is no longer a whole hour the member can use.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-07 May one member hold two study rooms for the same hour
- **Owner:** Head of library services
- **Options:** (a) No. A member holds at most 1 study room for any one hour. (b) Yes, up to the limit of 2 upcoming bookings. (c) Yes, but only if staff make the second booking.
- **Recommendation:** (a) Other members would otherwise see two rooms held by one member for the same hour.
- **Answer:** (a). Answered by Head of library services on 2026-12-25.

### Q-08 After staff move a booking, must the member confirm arrival again
- **Owner:** Head of library services
- **Options:** (a) Yes. Arrival is unconfirmed, and the member confirms from the new start hour. (b) No. A confirmation already made still stands. (c) Yes, but only if the start hour changed.
- **Recommendation:** (c) A new start hour needs a new arrival window. A room change at the same hour does not.
- **Answer:** (c). Answered by Head of library services on 2026-12-25.
