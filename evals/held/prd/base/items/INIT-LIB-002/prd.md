+++
paper = "prd"
format = 1
id = "INIT-LIB-002"
status = "in-review"
brief = "brief.md"
author = "Product manager"
+++

## Outcome

Members renew book loans themselves. Within 8 weeks of launch, 60% of renewals are made without staff and the overdue rate is under 10%, down from 18%.

## Requirements

### REQ-01 Renew a loan
- **Who:** A member with a library card.
- **Can:** Renew a book loan that has not been renewed twice, for 21 more days.
- **Example:** On Monday a member renews loan 441 and sees the new due day 21 days later. A second renew of the same loan after two renewals is refused.
- **Otherwise:** When the loan has already been renewed twice, the member is told it cannot be renewed again. Renewing the same loan twice at once does not add a second 21 days. A member who is not allowed to renew is told so.
- **Expectation:** EXP-01
- **Affects:** The member; other members, who wait for the book.

### REQ-02 See own loans
- **Who:** A member with a library card.
- **Can:** See their current loans and the due day of each.
- **Example:** A member with 2 loans opens the list and sees 2 due days.
- **Otherwise:** When the member has no current loan, the list is empty. A member who is not allowed to see loans is told so. Opening the list twice shows the same loans.
- **Expectation:** EXP-01, EXP-02
- **Affects:** The member.

### REQ-03 Staff renew or refuse a loan
- **Who:** A staff member at the desk.
- **Can:** Renew any loan, or refuse a renewal.
- **Example:** A staff member refuses a renewal of loan 441 in under 1 minute, and the member is told.
- **Otherwise:** When the loan cannot be renewed, the staff member is told why and the loan stays as it was. A person who is not staff is told they cannot renew or refuse another member's loan. Refusing the same renewal twice changes nothing the second time.
- **Expectation:** EXP-03
- **Affects:** Staff; the member whose renewal is refused.

### REQ-04 Loan limit
- **Who:** A member with a library card.
- **Can:** Hold at most 8 loans, as library policy says.
- **Example:** A member with 8 loans tries to borrow a ninth and is told the limit is 8.
- **Otherwise:** When the member already holds 8 loans, they are told the limit is 8. A ninth loan is not held. Asking twice does not create a ninth loan.
- **Expectation:** EXP-01
- **Affects:** The member; other members, who get a fairer share of books.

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

## Open questions

### OPQ-01 Should a member who returns 3 loans late in a month lose self-renewal for a while?
- **Owner:** sponsor
- **Kind:** choice
- **Weighing:**
  (a) Gives: the first option. Costs: the second. Example: one case.
  (b) Gives: the second option. Costs: the first. Example: another case.
- **Options:** (a) No limit in the first release. (b) A 2-week pause after 3 late returns.
- **Recommendation:** (a). Decide again with 8 weeks of data.
- **Reason:** Nobody has counted how many members return 3 loans late in a month, and a pause sends their renewals back to the desk.
