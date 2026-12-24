---
skill: evaluate-prd
kind: initiative
lane: pm
act: judge
---

# Evaluation — demo-item-a1b2

## comparison
One candidate: the red team found no stronger shape (candidate 2 is its no-rival record).

## recommendation
Candidate 1, handover yes.

## manifest
```json
{
  "id": "demo-item-a1b2",
  "read": [
    "docs/prd/demo-item-a1b2/1.md",
    "docs/readiness/demo-item-a1b2/report.md"
  ],
  "candidates": [
    1
  ],
  "rows": [],
  "recommend": {
    "n": 1,
    "why": "the only candidate, handover yes"
  },
  "promote_decision": {
    "q": "Q2",
    "chosen_n": 1,
    "why": "candidate 1, because the shared screen must stay clean"
  },
  "handoff": {
    "stage": "evaluate-prd",
    "outcome": "pass"
  },
  "sources": [
    {
      "artifact": "prd-candidate",
      "repo": "fx-meta",
      "path": "docs/prd/demo-item-a1b2/1.md",
      "commit": "HEAD",
      "status": "unsigned"
    },
    {
      "artifact": "readiness-report",
      "repo": "fx-meta",
      "path": "docs/readiness/demo-item-a1b2/report.md",
      "commit": "HEAD",
      "status": "unsigned"
    }
  ]
}
```
