+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "reviewer"
+++

## Findings

### F-01 Desk-log count stated as the same as confirmation
- **Attribute:** PRD-J05
- **Quote:** The share of booked study rooms that sit empty because nobody turned up is counted from the arrival confirmation record, in the same way as the desk log.
- **Why:** Nobody has confirmed that a missing arrival confirmation is counted in the same way the November desk log counted empty rooms. That sameness is stated as fact.
- **Weight:** must fix
- **Status:** fixed

### F-02 Staff-see example has no booking setup
- **Attribute:** PRD-J01
- **Quote:** Staff ask to see study room bookings at 09:00 on 5 January 2027. Pass if staff see a booking held for room 1 at 10:00 that day, with the member named, and whether arrival is confirmed.
- **Why:** The example never sets up that booking. A person cannot run it and say pass or fail from the example alone.
- **Weight:** must fix
- **Status:** fixed

### F-03 Looking up a past hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the hour is not a whole hour the branch is open, or is more than 7 days ahead, or is not 1 or 2 hours, the member sees that the hour cannot be booked.
- **Why:** R-01 allows a look-up at most 7 days ahead. A past hour is a condition not met, and Otherwise does not say what the member sees.
- **Weight:** must fix
- **Status:** fixed

### F-04 Booking a closed hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the member asks for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, the member sees that the booking is not made.
- **Why:** R-02 allows a booking only on a whole hour the branch is open. Otherwise does not say what the member sees when that hour is closed or is not a whole hour.
- **Weight:** must fix
- **Status:** fixed

### F-05 Booking a past hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If the member asks for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, the member sees that the booking is not made.
- **Why:** R-02 allows a booking at most 7 days ahead. A past hour is a condition not met, and Otherwise does not say what the member sees.
- **Weight:** must fix
- **Status:** fixed

### F-06 Staff booking a closed hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If staff ask for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, staff see that the booking is not made.
- **Why:** R-03 uses the same limits as R-02, including a whole hour the branch is open. Otherwise does not say what staff see when that hour is closed or is not a whole hour.
- **Weight:** must fix
- **Status:** fixed

### F-07 Staff booking a past hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If staff ask for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, staff see that the booking is not made.
- **Why:** R-03 keeps the 7-day limit. A past hour is a condition not met, and Otherwise does not say what staff see.
- **Weight:** must fix
- **Status:** fixed

### F-08 Staff booking twice has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If staff name no member, staff see that the booking is not made. If staff ask for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, staff see that the booking is not made.
- **Why:** R-02 says what happens if the booking is made twice. R-03 does not say what staff see if they make the same booking twice.
- **Weight:** must fix
- **Status:** fixed

### F-09 Staff move to a closed hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If staff ask for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, staff see that the move is not made.
- **Why:** R-11 allows a move only to a whole hour the branch is open. Otherwise does not say what staff see when the new hour is closed or is not a whole hour.
- **Weight:** must fix
- **Status:** fixed

### F-10 Staff move to a past hour has no Otherwise
- **Attribute:** PRD-J12
- **Quote:** If staff ask for 3 hours, a half hour, an hour more than 7 days ahead, the event hall, or another branch, staff see that the move is not made.
- **Why:** R-11 keeps the 7-day limit. A past hour is a condition not met, and Otherwise does not say what staff see.
- **Weight:** must fix
- **Status:** fixed

### F-11 Hour already started is not decided
- **Attribute:** PRD-J13
- **Quote:** See which whole hours the Central branch is open to members, and which of the 6 study rooms are free for a chosen whole hour, for 1 or 2 hours, at most 7 days ahead.
- **Why:** A member at 10:15 would notice whether 10:00 can still be booked. R-07 bars that hour only after a no-show release. The paper does not decide the general case.
- **Weight:** must fix
- **Status:** fixed

### F-12 Two rooms in the same hour is not decided
- **Attribute:** PRD-J13
- **Quote:** when the member holds fewer than 2 study room bookings that have not ended, been cancelled, or been released.
- **Why:** The 2-booking limit does not say whether one member may hold two rooms for the same hour. Other members would notice those rooms blocked.
- **Weight:** must fix
- **Status:** fixed

### F-13 Move and arrival confirmation is not decided
- **Attribute:** PRD-J13
- **Quote:** Move a study room booking in under a minute, until the booked hours end, by changing the room, the start hour, or the length
- **Why:** After staff change the start hour, a member would notice whether they must confirm arrival again, and when that window opens. The paper does not decide it.
- **Weight:** must fix
- **Status:** fixed

### F-14 Ten-minute boundary contradicts itself
- **Attribute:** PRD-J14
- **Quote:** Confirm arrival for their own booking in person at the Central branch, from the booked start hour until 10 minutes after that start hour.
- **Why:** R-06 lets the member confirm until 10 minutes after the start, and refuses only more than 10 minutes. R-07 ends the booking as soon as 10 minutes have passed. At exactly 10 minutes both cannot hold.
- **Weight:** must fix
- **Status:** fixed
