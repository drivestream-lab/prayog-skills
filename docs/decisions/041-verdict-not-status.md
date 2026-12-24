# 041. A review carries a verdict, not a status

Agreed: 24 December 2026, by the lead. Narrows decision 022, which spoke of every paper.

## Choice

Decision 022 holds for papers that are written, reviewed and approved: they carry `draft`, `in-review` or `approved`. A paper written about another, which is a review or a challenge, has no status and no item id. It names the paper it is about in `of`, without `.md`, and a review carries a verdict. It is checked every time it changes, merges with the paper it is about, and is outside the rule that only approved papers reach the default branch. `record` writes a run record for it and no file of the item record.

## Options tested

- Give a review the same three statuses.
- A separate status list for reviews.
- A verdict only.

## Evidence

A review is never drafted, handed over or approved on its own, so a status on it would always be a formality that some rule then has to special-case. The verdict already says the one thing a reader needs. One header shape also has to serve the review of a context file, which has no item.
