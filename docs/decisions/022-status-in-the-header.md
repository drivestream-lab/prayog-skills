# 022. The writer sets a paper's status, and only approved papers reach the default branch

Agreed: 24 December 2026, as part of the document reviews of that day.

## Choice

A paper's header carries `draft`, `in-review` or `approved`, set by its writer. `approved` is the writer's proposal inside the PR, and becomes true when the PR is approved and merged. The check fails a PR that would merge a paper with another status. The item record copies the status and does not hold the commit or the approver.

## Options tested

- A command writes the status after the merge.
- The status is read from GitHub each time.
- The writer proposes, the merge decides.

## Evidence

A command that wrote after the merge would need to push to a protected branch, and reading GitHub needs the network, which no command may use. With this rule the header on the default branch and GitHub cannot disagree, and the commit and approver stay where they already are, in git and GitHub.
