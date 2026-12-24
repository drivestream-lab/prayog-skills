---
contract-version: 3
skill: write-prd
role: product-manager
lane: pm
---

# INIT-EVAL-001 — Echo a book title

## job
A user confirms the book title they typed by seeing the service send it back.

## requirements
1. When the user submits a title, the page shows the characters the API returned.
2. Spaces and case are shown unchanged.
3. When the user has not submitted a title, the page shows no previous user's title and no failure notice.
4. When the API fails or does not answer, the page shows a failure notice and no title.

## constraints
- One title per submit. No list, search results, or suggestions.
- The page shows the API reply. It does not trim, change case, or invent a title the API did not return.

## non-goals
- Storing queries or showing history across visits.
- Checking the title against a catalogue, fixing spelling, or offering other titles.
- Accounts, payments, and any client other than the public page.
