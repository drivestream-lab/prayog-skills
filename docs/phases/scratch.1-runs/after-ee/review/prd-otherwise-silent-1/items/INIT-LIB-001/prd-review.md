+++
paper = "review"
format = 1
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Booking failure does not say what the member sees
- **Attribute:** PRD-J12
- **Quote:** The booking fails.
- **Why:** R-01's Otherwise does not say what the member sees when the booking does not go as planned. A room may already be taken, including when two members try the same slot at once; the member may not be allowed to book; the hours, start or day may break B-02; the member may already hold 2 upcoming bookings; or the same booking may be asked twice. The example says a second member is told the slot is taken, but J12 asks for that from Otherwise or the Rules, and the Rules do not say what anyone sees. The next person could reasonably show a message, show nothing, or only fail in the records, and a member would notice. Other requirements do say what the person is told, so this gap is specific to R-01.
- **Weight:** must fix
- **Status:** open
