+++
paper = "review"
format = 1
id = "INIT-LIB-001"
status = "in-review"
of = "prd"
round = 1
verdict = "send-back"
reviewer = "Reviewer"
+++

## Findings

### F-01 Deposit by card is outside the brief
- **Attribute:** PRD-J04
- **Quote:** Hold at most 2 upcoming bookings, and pay a deposit by card.
- **Why:** The brief limits say "No payments." Paying a deposit by card is a payment, so this requirement goes beyond the scope and limits the brief set. The PRD itself also lists Payments as out of scope.
- **Weight:** must fix
- **Status:** open

### F-02 Deposit payment does not name the party who receives it
- **Attribute:** PRD-J03
- **Quote:** Hold at most 2 upcoming bookings, and pay a deposit by card.
- **Why:** The requirement lets a member pay a deposit by card, so it affects the party who takes that payment. Affects names only the member and other members, and does not name the party on the other side of the payment.
- **Weight:** must fix
- **Status:** open
