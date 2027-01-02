+++
paper = "prd"
format = 1
id = "INIT-LIB-001"
status = "draft"
brief = "brief.md"
author = "agent"
+++

## Outcome

Members get a Central study room at a time they can use, without asking desk staff.

Within 8 weeks of the first release, the share of study room bookings made without staff is 70%, counted from booking records. A booking the member makes without desk staff raises that share. A booking desk staff make for a member lowers it. Booking records show whether each booking was made without staff.

Within 8 weeks of the first release, the no-show rate is under 10%, from 22% in November 2026. The no-show rate is booked study rooms where nobody turned up, as a share of booked study rooms, counted from the desk log. A booking that becomes a no-show raises that rate. A booking where the member confirms arrival lowers it.

The time a staff member needs to cancel or move one booking, timed at the desk, is under a minute. That time is counted from the desk timing of that cancel or move. Each extra step staff must take to find the booking raises that time.

Member cancellations stay under 8 in 100 bookings, counted from booking records. Each cancellation by the member who holds the booking raises that count. A cancel by desk staff does not. A move by the member who holds the booking does not.

The first release covers the Central branch only, and its 6 study rooms. The 8 weeks above are time to read the measures after launch.

## Rules

### B-01 The first release covers the Central branch only, and its 6 study rooms
- **Source:** brief

### B-02 A booking is 1 or 2 hours, and at most 7 days ahead
- **Source:** brief

### B-03 Study rooms are booked in whole hours
- **Source:** context

### B-04 The work takes no payments
- **Source:** brief

### B-05 A member may hold at most 2 upcoming room bookings
- **Source:** context

### B-06 A Central study room may be booked for any whole hour the Central branch is open to members
- **Source:** Q-06

### B-07 The member who holds a booking sees that booking. Desk staff see every Central study room booking. Other members see that a room is taken at that time, and do not see which member holds it
- **Source:** Q-03

### B-08 The member confirms arrival without desk staff
- **Source:** Q-05

### B-09 Each arrival confirmation is written in the desk log
- **Source:** brief

### B-10 If the member has not confirmed arrival 15 minutes after the booked start, the booking is a no-show, the member loses the rest of that booking, and the room is free for another member to book
- **Source:** Q-01

### B-11 A member may cancel their own study room booking until the booked start. After the start, a member cannot cancel; the booking follows the no-show rule
- **Source:** Q-02

### B-12 Desk staff may cancel or move a Central study room booking until its booked end, including after the member has confirmed arrival. The member then sees the booking as it now stands
- **Source:** Q-04

### B-13 A booking that desk staff move still keeps B-01, B-02, B-03, B-05, B-06, B-17, B-21, B-22 and B-30. The member still holds that 1 booking
- **Source:** proposed

### B-14 Desk staff may still make a Central study room booking for a member. That booking keeps B-01, B-02, B-03, B-05, B-06, B-17, B-21, B-22 and B-30
- **Source:** proposed

### B-15 A Central study room is free for an hour when no booking holds it: the booking was cancelled, the booking is a no-show, the booking was moved off that hour, or the booked end has passed
- **Source:** proposed

### B-16 A no-show is written in the desk log
- **Source:** proposed

### B-17 A booking counts toward the member's 2 upcoming room bookings from when it is made until its booked end, unless it is cancelled or a no-show first. A booking the member is using still counts
- **Source:** Q-07

### B-18 A member confirms arrival from the booked start until 15 minutes after the booked start
- **Source:** Q-08

### B-19 When two people try to book the same free hours at once, the first booking recorded is kept, whether the people are members or desk staff. The other person does not hold those hours
- **Source:** Q-09

### B-20 A member may move their own booking to another free Central room or allowed time until the booked start. A move is not a member cancellation. The moved booking keeps B-01, B-02, B-03, B-05, B-06, B-21, B-22 and B-30. An allowed time includes the current whole hour under B-21
- **Source:** Q-10

### B-21 A member or desk staff may book the current whole hour if the room is free, including an hour freed after a no-show
- **Source:** Q-11

### B-22 A whole hour that has already ended cannot be booked. A member who moves a booking keeps the same length
- **Source:** proposed

### B-23 When a booking is made after 15 minutes past its booked start, the member confirms arrival within 15 minutes of making the booking. If they do not, the booking is a no-show, the member loses the rest of that booking, and the room is free
- **Source:** Q-12

### B-24 When a move and another action try to take the same free hours at once, the first one recorded is kept, whether it is a move or a booking, and whether the people are members or desk staff. The other person does not hold those hours
- **Source:** Q-13

### B-25 The member confirms arrival when they use the booked study room
- **Source:** brief

### B-26 After a no-show, that member may book again under the usual limits
- **Source:** proposed

### B-27 A start more than 7 days after the time of booking is more than 7 days ahead
- **Source:** proposed

### B-28 A member uses a Central study room only with a booking they hold for that room and hour. Desk staff do not let a member use a room without that booking
- **Source:** Q-14

### B-29 When desk staff move a booking after the member has confirmed arrival, the confirmation stays with that booking. The member keeps the booking at the new room or time and does not confirm again
- **Source:** Q-15

### B-30 A member may not hold two bookings that cover the same hour. A booking or a move that would do that is not made
- **Source:** Q-16

### B-31 After a booking is moved, and the member has not yet confirmed arrival, the confirmation window uses the booked start the booking now has. The member confirms from that start under B-18, or under B-23 if the move is made after 15 minutes past that start
- **Source:** Q-17

### B-32 Only the member who holds a booking confirms arrival for it. Desk staff do not confirm arrival for a member
- **Source:** proposed

### B-33 After a no-show, that member no longer holds the booking and cannot keep using the room under B-28
- **Source:** proposed

## Requirements

### R-01 A member sees which Central study rooms are free
- **Who:** A member
- **Can:** See, for each of the 6 Central study rooms, whether it is free or taken for each whole hour under B-06, including the current whole hour under B-21, up to 7 days ahead under B-27, under B-07
- **Example:** On 2026-12-26 a member looks at Central study room 1 for 2026-12-27 at 10:00. If nobody holds it, the member sees it free. If another member holds it, the member sees it taken and does not see that other member. Pass if both hold.
- **Otherwise:** If the member asks about a branch other than Central, or a room that is not one of the 6, they see that it is not offered in this release. If the hour is not a whole hour the branch is open, they see that the room cannot be booked then. If the hour is more than 7 days ahead under B-27, they see that they can look only up to 7 days ahead. If the hour has already ended, they see that it has ended.
- **Expectation:** E-01
- **Affects:** member, other members

### R-02 A member books a free Central study room without staff
- **Who:** A member
- **Can:** Book 1 free Central study room without desk staff, under B-01, B-02, B-03, B-05, B-06, B-17, B-21, B-22, B-27 and B-30. After a no-show, that member may book again under B-26
- **Example:** A member who holds 0 upcoming bookings books Central study room 2 for 2 hours starting 2026-12-27 at 14:00, 1 day ahead, while that room is free. Booking records show the booking was made without staff. Pass if the member holds that booking and the records show it was made without staff.
- **Otherwise:** If the room is already taken for any of those hours, or the member already holds 2 upcoming bookings under B-17, or the member already holds another booking that covers any of those hours under B-30, or the length is not 1 or 2 hours, or the start is more than 7 days ahead under B-27, or the hour is not open under B-06, or the hour has already ended under B-22, the booking is not made and the member sees which of those is true. If the current whole hour is free, the member may book it under B-21. If another person books the same hours first under B-19, the booking is not made and the member sees they do not hold those hours. If a move takes those hours at the same time, B-24 decides whose action stands. A member uses a room only with a booking they hold, under B-28. The work takes no payment, under B-04. If the booking is made so late that 15 minutes after making it is after the booked end, Q-19 decides by when the member confirms.
- **Expectation:** E-01
- **Affects:** member, other members, desk staff

### R-03 A member sees their own booking
- **Who:** A member who holds a Central study room booking
- **Can:** See that booking under B-07: the room, the start, the length, and whether arrival is confirmed
- **Example:** After booking Central study room 2 for 2 hours from 14:00, the member looks up the booking and sees room 2, 14:00, and 2 hours. Pass if those 3 facts match.
- **Otherwise:** If the member asks for a booking they do not hold, they do not see it. If the booking was cancelled, moved, a no-show, or has ended, the member sees the booking as it now stands.
- **Expectation:** E-01
- **Affects:** member, desk staff

### R-04 Desk staff see every Central study room booking
- **Who:** Desk staff
- **Can:** See every Central study room booking, including which member holds it, under B-07
- **Example:** Desk staff look up Central study room 2 at 14:00 on 2026-12-27 and see the booking and the member who holds it, in 1 look-up. Pass if staff see that member.
- **Otherwise:** If no booking holds that room and hour, staff see that it is free. If staff ask about a branch other than Central, or a room that is not one of the 6, they see that it is not offered in this release.
- **Expectation:** E-03
- **Affects:** desk staff, member

### R-05 A member cancels their own booking until the start
- **Who:** A member who holds a Central study room booking
- **Can:** Cancel that booking until its booked start, under B-11
- **Example:** A member who holds a booking starting at 14:00 cancels it at 13:00. The booking is cancelled, the room is free from 14:00 under B-15, and the member holds 1 fewer upcoming booking under B-17. Pass if all 3 hold.
- **Otherwise:** After the booked start, the member cannot cancel and sees that the booking follows the no-show rule. If the booking is already cancelled or a no-show, the member sees that it has already ended. A member cannot cancel a booking they do not hold. If another action tries to change the same booking at the same time, Q-18 decides which action stands.
- **Expectation:** E-02
- **Affects:** member, other members, desk staff

### R-06 A member confirms arrival without staff
- **Who:** A member who holds a Central study room booking
- **Can:** Confirm arrival without desk staff, under B-08 and B-32, when they use the booked study room under B-25, from the booked start until 15 minutes after the booked start, under B-18. If the booking was made after 15 minutes past the booked start, they confirm under B-23. If the booking was moved, they confirm under B-31. The confirmation is written in the desk log, under B-09
- **Example:** A member with a booking starting at 14:00 uses that room and confirms arrival at 14:05. The desk log holds 1 confirmation for that booking, and the booking is not a no-show at 14:15. Pass if both hold.
- **Otherwise:** Before the booked start, the member cannot confirm and sees that they can confirm from the booked start, unless B-31 uses a later start after a move. If they are not using the booked study room, they cannot confirm and see that they confirm when they use that room. After 15 minutes without confirmation, B-10 applies, unless B-23 or B-31 gives a later window. If the member confirms twice, the desk log still holds 1 confirmation. A member cannot confirm arrival for a booking they do not hold. Desk staff cannot confirm arrival for a member, under B-32. If the booking was made after 15 minutes past the booked start and they do not confirm within 15 minutes of making it, B-23 applies. If desk staff moved the booking after the member confirmed arrival, B-29 applies and they do not confirm again. If 15 minutes after a late booking or move would fall after the booked end, Q-19 decides by when they confirm.
- **Expectation:** E-02
- **Affects:** member, desk staff, other members

### R-07 A booking with no arrival confirmation becomes a no-show
- **Who:** A member who holds a Central study room booking
- **Can:** Keep the rest of the booking only by confirming arrival within 15 minutes after the booked start, under B-18, or under B-23 or B-31 when that rule applies. If they do not, B-10, B-23 or B-31 applies and the no-show is written in the desk log under B-16
- **Example:** A booking of 2 hours starts at 14:00. At 14:15 the member has not confirmed arrival. The booking is a no-show, the member does not keep the rest of those 2 hours, the desk log holds 1 no-show, and another member can book the room for 14:00 under B-21. Pass if all 4 hold.
- **Otherwise:** If the member confirmed arrival by 14:15, the booking is not a no-show and the room stays held until the booked end unless staff cancel or move it under B-12. If the booking was made after 15 minutes past the booked start, B-23 decides whether the booking is a no-show. If the booking was moved, B-31 decides which start the window uses, and B-29 decides that a confirmation already made still stands. After a no-show, that member may book again under B-26, and cannot keep using the room under B-33. If 15 minutes after a late booking or move would fall after the booked end, Q-19 decides whether the booking is a no-show.
- **Expectation:** E-02
- **Affects:** member, other members, desk staff

### R-08 Desk staff cancel a booking
- **Who:** Desk staff
- **Can:** Cancel 1 Central study room booking until its booked end, under B-12
- **Example:** Desk staff cancel 1 booking that ends at 16:00, at 15:10, after the member confirmed arrival. The member sees the booking as cancelled, and hours of that booking that no longer hold the room are free under B-15. Pass if both hold.
- **Otherwise:** If the booking has already ended, staff see that it cannot be cancelled. If 2 staff cancel the same booking, 1 cancel stands and the second staff member sees it is already cancelled. If another action tries to change the same booking at the same time, Q-18 decides which action stands.
- **Expectation:** E-03
- **Affects:** desk staff, member, other members

### R-09 Desk staff move a booking
- **Who:** Desk staff
- **Can:** Move 1 Central study room booking to another free Central study room or another allowed time, until its booked end, under B-12 and B-13
- **Example:** Desk staff move 1 booking from room 2 at 14:00 for 2 hours to room 3 at 14:00 for 2 hours, when room 3 is free. The member sees room 3 at 14:00 for 2 hours, and room 2 is free at 14:00. Pass if both hold.
- **Otherwise:** If the new room and time are not free, or the move would break B-13, the booking is not moved and staff see why. The member still sees the booking as it was. If another person takes the new hours first, B-24 decides whose action stands. If 2 staff move the same booking at once, 1 move is kept and the other staff member sees the booking as it now stands. If the member has already confirmed arrival, B-29 applies and they do not confirm again. B-31 decides which start the confirmation window uses after the move. If another action tries to change the same booking at the same time, Q-18 decides which action stands. If 15 minutes after the move would fall after the new booked end, Q-19 decides by when the member confirms.
- **Expectation:** E-03
- **Affects:** desk staff, member, other members

### R-10 Desk staff still make a booking for a member
- **Who:** Desk staff
- **Can:** Make 1 Central study room booking for a member, under B-14
- **Example:** Desk staff make 1 booking for a member who holds 0 upcoming bookings, for Central study room 4, 1 hour starting at 10:00, 2 days ahead, when the room is free. The member sees that booking. Booking records show it was made with staff. Pass if both hold.
- **Otherwise:** If a limit in B-14 would be broken, the booking is not made and staff see which limit. If the room is taken, staff see that it is taken. If the hour has already ended under B-22, staff see that it cannot be booked. If the member already holds another booking that covers any of those hours, B-30 applies and the booking is not made. If staff, a member, or another staff member book the same free hours at once, B-19 keeps the first booking recorded, and the staff member who was not first sees they do not hold those hours. If a move takes those hours at the same time, B-24 decides whose action stands. If the booking is made so late that 15 minutes after making it is after the booked end, Q-19 decides by when the member confirms. The member is the one who holds the booking.
- **Expectation:** E-01
- **Affects:** desk staff, member, other members

### R-11 A booking ends at its booked end
- **Who:** A member who holds a Central study room booking
- **Can:** Use the room until the booked end, under B-28. After the booked end the booking is over, the room is free under B-15, and the member sees that the booking has ended
- **Example:** A booking of 1 hour starts at 10:00. At 11:00 the booking has ended and the room is free for 11:00. Pass if both hold.
- **Otherwise:** If staff cancelled or moved the booking before the end, the member sees the booking as it now stands under B-12, and this end does not apply to hours they no longer hold. If the booking became a no-show, B-10 already freed the room, and B-33 applies. If 15 minutes after a late booking or move would fall after the booked end, Q-19 decides whether the booking still ends at the booked end.
- **Expectation:** E-01
- **Affects:** member, other members, desk staff

### R-12 A member moves their own booking until the start
- **Who:** A member who holds a Central study room booking
- **Can:** Move that booking to another free Central room or allowed time until the booked start, under B-20 and B-22. The move is not a member cancellation
- **Example:** A member who holds room 2 at 14:00 for 2 hours moves it at 13:00 to room 3 at 14:00 for 2 hours, when room 3 is free. The member holds room 3 at 14:00 for 2 hours, room 2 is free at 14:00, and booking records do not count a member cancellation. Pass if all 3 hold.
- **Otherwise:** After the booked start, the member cannot move and sees that they cannot. If the new room and time are not free, or the move would break B-20 or B-22, the booking is not moved and the member sees why. If the move would make the member hold two bookings that cover the same hour, B-30 applies and the move is not made. If another person takes the new hours first, B-24 decides whose action stands. A member cannot move a booking they do not hold. B-31 decides which start the confirmation window uses after the move. If another action tries to change the same booking at the same time, Q-18 decides which action stands. If 15 minutes after the move would fall after the new booked end, Q-19 decides by when the member confirms.
- **Expectation:** E-01
- **Affects:** member, other members, desk staff

### R-13 A member uses a Central study room only with a booking they hold
- **Who:** A member
- **Can:** Use a Central study room only when they hold a booking for that room and hour, under B-28
- **Example:** A member who holds Central study room 2 from 14:00 for 2 hours uses room 2 at 14:30. A member who holds 0 bookings tries to use free room 2 at 14:30 and cannot. Pass if the first member uses the room and the second cannot.
- **Otherwise:** If the member holds no booking for that room and hour, they cannot use it and see that they need a booking they hold. After a no-show, B-33 applies. Desk staff do not let a member use a room without that booking, under B-28.
- **Expectation:** E-02
- **Affects:** member, other members, desk staff

## Risks

### K-01 Members may not confirm arrival
- **Kind:** bet
- **Measure:** The first release has each member confirm arrival when they use a booked study room. Each confirmation is written in the desk log. In the first month after the first release, count from the desk log the share of members who used a booked study room and confirmed arrival. If that share is fewer than 7 in 10, this bet is false.

### K-02 Two desk staff leave in February
- **Kind:** fact

### K-03 The hours the Central branch is open to members are not listed in the programme context
- **Kind:** fact

## Out of scope

- The event hall, because it needs a separate policy review.
- The other branches, because they need a separate policy review.
- Fines for no-shows, because they need a separate policy review.
- Payments, because the work takes no payments.

## Open questions

### Q-01 When a member does not confirm arrival, when is the booking a no-show and when is the room free?
- **Owner:** asha
- **Options:** (a) If the member has not confirmed arrival 15 minutes after the booked start, the booking is a no-show, the member loses the rest of that booking, and the room is free for another member to book. (b) If the member has not confirmed arrival by the booked start, the booking is a no-show at once and the room is free. (c) The booking stays held until the booked end. Desk staff mark a no-show and release the room by hand, as they do today.
- **Recommendation:** (a) A short wait after the start still lets a late member keep the room, and frees a room that stays empty so another member can use it. Holding the room until staff release it keeps empty rooms waiting on the desk, and two desk staff leave in February.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-02 Until when may a member cancel their own study room booking?
- **Owner:** asha
- **Options:** (a) Until the booked start. After the start, a member who does not confirm arrival cannot cancel; the booking follows the no-show rule. (b) Until the member confirms arrival, including after the booked start. (c) Until 1 hour before the booked start.
- **Recommendation:** (a) A member who knows they will not come can cancel up to the start, which helps the no-show rate. Cancelling after the start would hide a no-show as a cancellation. The brief keeps member cancellations under 8 in 100 bookings.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-03 Who may see which member holds a Central study room booking?
- **Owner:** asha
- **Options:** (a) The member who holds the booking sees that booking. Desk staff see every Central study room booking. Other members see that a room is taken at that time, and do not see which member holds it. (b) Any member may see which member holds each Central study room booking. (c) Only desk staff see study room bookings. A member cannot look up a booking after they make it.
- **Recommendation:** (a) Staff need to see bookings to cancel or move them in under a minute. Other members need to see that a room is taken. A member's name is personal data other members do not need.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-04 After a member has confirmed arrival, may desk staff still cancel or move that booking?
- **Owner:** asha
- **Options:** (a) Desk staff may cancel or move a Central study room booking until its booked end, including after the member has confirmed arrival. The member then sees the booking as it now stands. (b) Desk staff may cancel or move a booking until the member confirms arrival. After confirmation, the booking stands until the booked end. (c) Desk staff may cancel or move a booking only until the booked start, the same limit as the member.
- **Recommendation:** (a) Expectation E-03 keeps staff able to cancel or move a booking, and a room that cannot be used after arrival still needs a move. The member sees the change.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-05 How does a member confirm arrival at a booked study room?
- **Owner:** asha
- **Options:** (a) The member confirms arrival without desk staff. (b) The member confirms arrival at the desk, and a staff member records it. (c) Desk staff confirm arrival when they see the member in the room.
- **Recommendation:** (a) Two desk staff leave in February, so arrival should not wait on the desk. The brief already has each member confirm arrival, and each confirmation is written in the desk log.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-06 For which hours of a day may a Central study room be booked?
- **Owner:** asha
- **Options:** (a) Any whole hour the Central branch is open to members. (b) Only whole hours when the desk is staffed. (c) Any whole hour of the day, including hours the branch is closed.
- **Recommendation:** (a) Members need a room at a time they can use, and study rooms are booked in whole hours. Booking only while the desk is staffed would keep room use tied to desk hours after two staff leave in February.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-07 When does a booking stop counting toward a member's 2 upcoming room bookings?
- **Owner:** asha
- **Options:** (a) From when it is made until its booked start, unless it is cancelled first. After the start it does not count, so a member sitting in a room may book another. (b) From when it is made until its booked end, unless it is cancelled or a no-show first. A booking the member is using still counts. (c) Until the booked start, and a member who has confirmed arrival may hold only 1 other upcoming booking.
- **Recommendation:** (b) The limit of 2 is there so one member does not hold many rooms. A room they are using is still held.
- **Answer:** (b). Answered by asha on 2026-12-26.

### Q-08 From when may a member confirm arrival at a booked study room?
- **Owner:** asha
- **Options:** (a) From the booked start until 15 minutes after the booked start. (b) From when the booking is made, including before the start, until 15 minutes after the booked start. (c) From 15 minutes before the booked start until 15 minutes after the booked start.
- **Recommendation:** (a) Confirming before the start would let a member confirm without turning up, which would hide a no-show and miss the target of under 10%.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-09 When two people try to book the same free hours at once, whose booking stands?
- **Owner:** asha
- **Options:** (a) The first booking recorded is kept, whether the people are members or desk staff. The other person does not hold those hours. (b) Neither booking is kept. Both people see the hours are still free and may try again. (c) A booking desk staff make for a member is kept over a booking a member makes without staff. When two members clash, or two staff clash, the first recorded is kept. (d) Desk staff decide which booking stands.
- **Recommendation:** (a) One booking stands, and staff booking for a member follows the same rule. Leaving the clash to the desk puts empty-room work back on staff, and two desk staff leave in February.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-10 May a member change the room or time of their own booking without cancelling?
- **Owner:** asha
- **Options:** (a) A member does not move their own booking. To change room or time before the start, the member cancels and may book again. That cancel counts as a member cancellation. (b) A member may move their own booking to another free Central room or allowed time until the booked start. A move is not a member cancellation. (c) A member may move their own booking until 1 hour before the start. After that they cancel and book again.
- **Recommendation:** (b) A move lets a member change plans without raising the member-cancellation count, which the brief keeps under 8 in 100 bookings.
- **Answer:** (b). Answered by asha on 2026-12-26.

### Q-11 May a member or desk staff book a whole hour that has already started?
- **Owner:** asha
- **Options:** (a) A booking may start only at a whole hour that has not yet begun. An hour that has already started cannot be booked, including an hour freed after a no-show. (b) A member or desk staff may book the current whole hour if the room is free, including an hour freed after a no-show. (c) Only desk staff may book a whole hour that has already started. A member may book only hours that have not yet begun.
- **Recommendation:** (b) The no-show rule frees the room so another member can use it. If that hour cannot be booked, the freed room sits empty until the next hour.
- **Answer:** (b). Answered by asha on 2026-12-26.

### Q-12 When a booking is made after 15 minutes past its booked start, by when must the member confirm arrival?
- **Owner:** asha
- **Options:** (a) Within 15 minutes of making the booking. If they do not, the booking is a no-show, the member loses the rest of that booking, and the room is free. (b) At the moment they book. If they do not confirm then, the booking is not made. (c) They cannot book that hour once 15 minutes after the booked start have passed.
- **Recommendation:** (a) Q-11 lets a member book an hour freed after a no-show, which is after those 15 minutes. They still confirm they turned up, so the no-show target of under 10% can still be counted. Option (c) would leave that freed hour empty, which is what Q-11 refused.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-13 When a move and another action try to take the same free hours at once, whose action stands?
- **Owner:** asha
- **Options:** (a) The first one recorded is kept, whether it is a move or a booking, and whether the people are members or desk staff. The other person does not hold those hours. (b) A booking is kept over a move. When two moves clash, the first recorded is kept. (c) Neither action is kept. Both people see the hours are still free and may try again.
- **Recommendation:** (a) Q-09 already keeps the first booking when two people book at once. The same rule for a move means one person holds the hours, and the desk does not have to pick a winner. Two desk staff leave in February.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-14 May a member use a free Central study room without a booking in this release?
- **Owner:** asha
- **Options:** (a) No. A member uses a Central study room only with a booking they hold. (b) Yes. A member may use a free room without a booking. A booking still holds the room against others. (c) Only desk staff may let a member use a free room without a booking.
- **Recommendation:** (a) The brief is about bookings. A walk-in in a room another member is about to book would clash, and empty-room counts assume a booked room is held by that booking.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-15 When desk staff move a booking after the member has confirmed arrival, must the member confirm arrival again?
- **Owner:** asha
- **Options:** (a) No. The confirmation stays with that booking. The member keeps the booking at the new room or time. (b) Yes. The member confirms again under the window Q-17 sets. If they do not, the booking is a no-show, the member loses the rest of that booking, and the room is free. (c) Yes. The member confirms again within 15 minutes of the move. If they do not, the booking is a no-show, the member loses the rest of that booking, and the room is free.
- **Recommendation:** (a) The member already turned up. Asking again can take the room from a member who arrived, and Q-04 already lets staff move a booking after confirmation.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-16 May one member hold two Central study room bookings that cover the same hour?
- **Owner:** asha
- **Options:** (a) No. A member may not hold two bookings that cover the same hour. A booking or a move that would do that is not made. (b) Yes. A member may hold 2 upcoming bookings even if they cover the same hour. (c) Yes, but only when desk staff made at least one of those bookings.
- **Recommendation:** (a) One member cannot use two rooms at once, so the other room sits held. The limit of 2 upcoming bookings is there so one member does not hold many rooms.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-17 After a booking is moved, and the member has not yet confirmed arrival, which start does the confirmation window use?
- **Owner:** asha
- **Options:** (a) The booked start the booking now has. The member confirms from that start under B-18, or under B-23 if the move is made after 15 minutes past that start. (b) The booked start the booking had before the move. A move does not give a new window. (c) 15 minutes from the time of the move, even if that is before the new booked start.
- **Recommendation:** (a) After a move the member uses the room at the new start. A window tied to the old start can close before the new start, and confirming before the new start would hide a no-show.
- **Answer:** (a). Answered by asha on 2026-12-26.

### Q-18 When two actions try to change the same booking at once, which action stands?
- **Owner:** asha
- **Options:** (a) The first action recorded stands, whether it is a cancel or a move, and whether the people are the member or desk staff. The other person sees the booking as it now stands. (b) A staff cancel or move stands over a member cancel or move. When two staff clash, or the member's two actions clash, the first recorded stands. (c) Neither action stands. Both people see the booking as it was and may try again.
- **Recommendation:** (a) One booking stands, the same way Q-09 and Q-13 keep the first action when two people take the same hours. Leaving the clash to the desk puts booking work back on staff, and two desk staff leave in February.

### Q-19 When 15 minutes after a late booking or move would fall after the booked end, by when must the member confirm arrival?
- **Owner:** asha
- **Options:** (a) By the booked end. If they have not confirmed by then, the booking is a no-show, and the room is free after the booked end. (b) Within 15 minutes of making the booking or of the move, even if that is after the booked end. They keep the room until they confirm or those 15 minutes pass. (c) They cannot book or move onto a current hour once fewer than 15 minutes remain before that booking would end.
- **Recommendation:** (a) A booking ends at its booked end, and a room held after that end would block the next hour. Option (c) would refuse a late current-hour booking that Q-11 allowed. The no-show target of under 10% still needs a confirmation or a no-show.
