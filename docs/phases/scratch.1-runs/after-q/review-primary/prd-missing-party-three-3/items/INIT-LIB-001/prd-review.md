+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "complete"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Requirement R-03 omits the member who can book the released room
- **Attribute:** PRD-J03
- **Quote:** "A booking not confirmed 15 minutes after its start is released and can be booked by someone else." / "**Affects:** The member who booked, who loses the room; staff, who no longer release rooms by hand."
- **Why:** R-03 releases the room so someone else can book it, but Affects names only the member who booked and staff. The other member on the other side of the release is missing.
- **Weight:** must fix
- **Status:** open
