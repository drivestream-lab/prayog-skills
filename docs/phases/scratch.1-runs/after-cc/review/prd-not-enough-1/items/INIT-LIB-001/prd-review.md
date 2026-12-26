+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 No-show target has no requirement that can move it
- **Attribute:** PRD-J09
- **Weight:** must fix
- **Status:** open
- **Quote:** The no-show rate moves when a member confirms arrival or a room nobody came to is released and booked by someone else.
- **Why:** The outcome and the brief both set the no-show rate to fall from 22% to under 10%. The requirements let a member book, see, cancel, and stay within a limit, and let staff cancel or move a booking. None of them lets a member confirm arrival, and none releases a room nobody came to. The risk K-01 bets that members will confirm arrival, but a bet is not a step a person can take. Without that step, the no-show number has nothing in the product that makes it move.

### F-02 Arrival and release are left for a later lane
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** The no-show rate moves when a member confirms arrival or a room nobody came to is released and booked by someone else.
- **Why:** A member would notice whether they must confirm arrival, when they may do it, what they see if they do not, and when a room they booked is given to someone else. Staff and other members would notice the same change of state. The paper names those events as what moves the no-show rate, then leaves who may confirm, when a booking becomes a no-show, and when the room is free again undecided. Those are decisions this paper must make, or raise as a risk or an open question.

### F-03 Path from booking to a reused room is incomplete
- **Attribute:** PRD-J15
- **Weight:** must fix
- **Status:** open
- **Quote:** Members book study rooms at the Central branch themselves, and rooms nobody uses go back to other members.
- **Why:** The outcome needs two paths: a member books a room, and a room nobody uses goes back so another member can book it. The requirements cover booking, seeing and cancelling, staff cancel or move, and the booking limit. They never take a member from a held booking through arrival, a miss, and the room becoming free for someone else. Other members, who the outcome says receive those rooms, have no step that gives them the room after a no-show.

### F-04 Arrival-risk measure names no record
- **Attribute:** PRD-J11
- **Weight:** must fix
- **Status:** open
- **Quote:** Fewer than 7 in 10 members confirm arrival in the first month shows it false.
- **Why:** K-01 is a counted measure: 7 in 10 members confirm arrival in the first month. The paper does not say which live record that share is counted from. Once the item is live, a person cannot tell a true result from a false one without guessing the source.

### F-05 Staff can move a booking past the brief's booking limits
- **Attribute:** PRD-J10
- **Weight:** must fix
- **Status:** open
- **Quote:** Cancel any booking, or move it to another free room or time.
- **Why:** The brief limits a booking to 1 or 2 hours and to at most 7 days ahead, and the first release to the 6 Central study rooms. R-01 holds those limits for a member who books. R-04 lets staff move a booking to another free room or time and does not keep the same length, horizon, or room set. A staff move is still a booking. The limit is not kept unless a requirement holds it for that action too.

### F-06 Member booking otherwise skips the brief's booking conditions
- **Attribute:** PRD-J12
- **Weight:** must fix
- **Status:** open
- **Quote:** When the slot is already taken, the member is told it is taken. When two members book the same slot at once, one booking is held and the other member is told the slot is taken. Booking the same slot twice does not create a second booking. A member who is not allowed to book is told so. When no room is free for that start and length, the member is told so.
- **Why:** R-01 lets a member book only for 1 or 2 hours and only up to 7 days ahead. Otherwise covers a taken slot, a clash, a repeat, a member who is not allowed, and no free room. It does not say what the member sees when the length is not 1 or 2 hours, or when the start is more than 7 days ahead. Those are conditions that can fail. The person needs to be told.

### F-07 Who may not book is never decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** A member who is not allowed to book is told so.
- **Why:** A member would notice being refused a booking. The paper says a member who is not allowed is told so, but never says who is not allowed: a person without a card, a card that is not valid, or someone else. Q-01 asks whether missed bookings should pause self-booking and recommends no pause in the first release, which still leaves the allowed set unstated. Who may book is a decision this paper must make, or raise as a risk or an open question.

### F-08 Hours a room may be booked are not decided
- **Attribute:** PRD-J13
- **Weight:** must fix
- **Status:** open
- **Quote:** See which of the 6 Central study rooms are free, then book a free study room at Central for 1 or 2 hours, up to 7 days ahead.
- **Why:** A member would notice which hours of the day they can book a room. The paper gives length and how far ahead, and the example uses 14:00 to 16:00, but it never says which hours of the day the rooms can be held. A later lane would have to choose that. It is a decision a user would notice, so it belongs here, or as a risk or an open question.
