---
contract-version: 3
skill: run-delphi
skill-version: 3.0.0-rc.10
role: product-manager
lane: pm
act: author
---

# Delphi round 1 report — demo-item-a1b2

## Score

2 of 2 accepted.

## manifest

```json
{
  "id": "demo-item-a1b2",
  "round": 1,
  "panel": [
    "domain",
    "technology",
    "business"
  ],
  "key_blockers": [
    "OPQ-01",
    "ASM-01"
  ],
  "advisory": [],
  "items": [
    {
      "id": "OPQ-01",
      "status": "consensus",
      "needs_pm": false
    },
    {
      "id": "ASM-01",
      "status": "pm-answered",
      "needs_pm": true
    }
  ],
  "solved": 2,
  "solved_pct": 100.0,
  "verdict": "accepted",
  "pm_questions": [
    "ASM-01"
  ],
  "read": [
    "docs/prd/demo-item-a1b2/1.md"
  ],
  "sources": [
    {
      "artifact": "prd-candidate",
      "repo": "fx-meta",
      "path": "docs/prd/demo-item-a1b2/1.md",
      "commit": "HEAD",
      "status": "unsigned"
    }
  ],
  "callouts": [
    {
      "source": "prd-candidate",
      "what": "candidate 1 is unsigned until the prd gate"
    }
  ],
  "handoff": {
    "stage": "run-delphi",
    "outcome": "pass"
  }
}
```
