# 029. A ticket is known by a marker, and the board is always computed whole

Agreed: 24 December 2026, as part of the document reviews of that day.

## Choice

`board` ends every ticket body with a hidden marker naming the item, paper, repo and task. Matching is by the marker only. `board` computes the full set from the approved papers each time and remembers nothing, so papers approved before the board existed get their tickets on its first run.

## Options tested

- Match by title.
- Store ticket numbers in the item record.
- A marker in the body.

## Evidence

A title is the field people edit most. Stored numbers are a second copy of GitHub's state that only `record` could write, and they break when a ticket is recreated. The brief and design of INIT-PEL-002 are approved in scratch.1 and scratch.2, before `board` exists in scratch.3, so a board that only reacted to approvals would never seed them.
