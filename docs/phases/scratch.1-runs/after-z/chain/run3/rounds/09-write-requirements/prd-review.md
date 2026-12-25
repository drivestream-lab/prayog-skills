+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "agent"
+++

## Findings

### F-01 R-01 example does not test free rooms
- **Attribute:** PRD-J01
- **Quote:** Pass if every listed room is one of Central's 6 study rooms and the stay is 2 hours; fail if a room outside those 6 appears, or if a stay of 3 hours is offered.
- **Why:** A person can run the ask and still not say whether the requirement passed. The pass rule never checks that listed rooms are free at the chosen time, so a list of booked Central rooms would pass. A stay of 1 hour is neither pass (stay is not 2 hours) nor fail (fail names only a 3-hour stay).
- **Weight:** must fix
- **Status:** fixed

### F-02 Outcome puts the staff-time measure under 8 weeks
- **Attribute:** PRD-J06
- **Quote:** Within 8 weeks of launch:
- **Why:** The brief's third measure is that every staff cancel or move finishes in under 1 minute, with no 8-week window. The Outcome header applies that window to all three bullets, so the third measure is not the brief's.
- **Weight:** must fix
- **Status:** fixed
