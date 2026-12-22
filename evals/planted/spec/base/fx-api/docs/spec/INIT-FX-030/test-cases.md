---
contract-version: 3
skill: write-tests
skill-version: 3.0.0-rc.7
profile: github
kind: initiative
repo: drivestream-lab/fx-api
role: quality-engineer
lane: spec
model: fixture
---

# Test cases — INIT-FX-030

## cases
TCS-001 (CTR-01, happy): a submitted name comes back. TCS-002 (CTR-01, negative): an empty name is refused with reason "empty". TCS-003 (BEH-03, negative): a refusal is counted.

## coverage
ACT-01..ACT-03 and TSK-W1-01, TSK-W1-02 are covered by TCS-001..TCS-003.

## manifest
```json
{
  "sources": [{"artifact": "spec", "repo": "fx-api", "path": "docs/spec/INIT-FX-030/spec.md", "commit": "HEAD", "status": "signed"}],
  "spec": "docs/spec/INIT-FX-030/spec.md",
  "read": [
    "docs/spec/INIT-FX-030/spec.md",
    "docs/spec/INIT-FX-030/manifest.yaml"
  ],
  "cases": [
    {
      "id": "TCS-001",
      "covers": [
        "ACT-01",
        "TSK-W1-01"
      ],
      "boundary": "CTR-01",
      "path": "happy",
      "given": "no name has been submitted",
      "when": "a caller submits the name \"a\" through CTR-01",
      "then": "the reply carries the name \"a\" and no error"
    },
    {
      "id": "TCS-002",
      "covers": [
        "ACT-02",
        "TSK-W1-01"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "the empty name is refused",
      "when": "a caller submits an empty name through CTR-01",
      "then": "the reply carries the typed error body with reason \"empty\""
    },
    {
      "id": "TCS-003",
      "covers": [
        "ACT-03",
        "TSK-W1-02"
      ],
      "boundary": "BEH-03",
      "path": "negative",
      "given": "no refusal has been recorded",
      "when": "a caller submits an empty name and then reads the refusal count",
      "then": "the refusal count is 1"
    }
  ],
  "not_covered": [],
  "handoff": {
    "stage": "write-tests",
    "outcome": "pass"
  },
  "round": 1
}
```
