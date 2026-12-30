+++
paper = "prd"
format = 1
id = "INIT-LIB-002"
status = "in-review"
brief = "brief.md"
author = "Product manager"
+++

## Outcome

Members renew book loans themselves, and fewer loans become overdue. Within 8 weeks of launch,
60% of renewals are made by members without staff and the overdue rate is under 10%, down from 18%.

## Requirements

### REQ-01 Renew a book loan
- **Who:** A member with a library card and a current book loan.
- **Can:** Renew that loan for 21 more days, when it has not already been renewed twice.
- **Example:** A member renews a book due on 10 March. The due day becomes 31 March, and the
  loan shows 1 of 2 renewals used.
- **Otherwise:** When the loan has already been renewed twice, the member is told it cannot be renewed again. Renewing the same loan twice at once does not add a second 21 days. A member who is not allowed to renew is told so.
- **Expectation:** EXP-01
- **Affects:** The member; other members waiting for that book, who cannot borrow it until it is returned; staff, who no longer renew it at the desk.

### REQ-02 See loans and refuse a third renewal
- **Who:** A member with a library card.
- **Can:** See each current book loan, its due day and how many renewals it has used. A third
  renewal of the same loan is refused.
- **Example:** A loan already renewed twice is due in 3 days. The member asks to renew it and is
  told the loan has used 2 renewals and cannot be renewed again.
- **Otherwise:** When the member has no current loan, the list is empty. A member who is not allowed to see loans is told so. Asking twice to renew a loan that has used 2 renewals is refused both times.
- **Expectation:** EXP-01, EXP-02
- **Affects:** The member; other members waiting for that book.

### REQ-03 Staff renew or refuse a loan
- **Who:** A staff member at the desk.
- **Can:** Renew any book loan, or refuse a renewal, in under 1 minute.
- **Example:** A member asks at the desk. Staff renew the loan in under 1 minute, and the member
  sees the new due day.
- **Otherwise:** When the loan cannot be renewed, staff are told why and the loan stays as it was. A person who is not staff is told they cannot renew or refuse another member's loan. Renewing the same loan twice at the desk does not add a second 21 days.
- **Expectation:** EXP-03
- **Affects:** Staff; the member whose loan is renewed or refused; other members waiting for that book.

## Risks

### RSK-01 Members renew before the due day
- **Kind:** bet
- **Measure:** Fewer than 6 in 10 members renew before the due day in the first month shows it false.

## Out of scope

### OUT-01

### OUT-02 Payments
- **Why:** Payments.
- **Leaves:** nothing
- **Before go-live:** not said
