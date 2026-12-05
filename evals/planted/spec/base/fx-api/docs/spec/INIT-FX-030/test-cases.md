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
TC-01 (CTR-01, happy): a submitted name comes back. TC-02 (CTR-01, negative): an empty name is refused with reason "empty". TC-03 (B-03, negative): a refusal is counted.

## coverage
AT-01..AT-03 and TASK-W1-01, TASK-W1-02 are covered by TC-01..TC-03.

## manifest
```json
{
  "spec": "docs/spec/INIT-FX-030/spec.md",
  "read": [
    "docs/spec/INIT-FX-030/spec.md",
    "docs/spec/INIT-FX-030/manifest.yaml"
  ],
  "cases": [
    {
      "id": "TC-01",
      "covers": [
        "AT-01",
        "TASK-W1-01"
      ],
      "boundary": "CTR-01",
      "path": "happy",
      "given": "no name has been submitted",
      "when": "a caller submits the name \"a\" through CTR-01",
      "then": "the reply carries the name \"a\" and no error"
    },
    {
      "id": "TC-02",
      "covers": [
        "AT-02",
        "TASK-W1-01"
      ],
      "boundary": "CTR-01",
      "path": "negative",
      "given": "the empty name is refused",
      "when": "a caller submits an empty name through CTR-01",
      "then": "the reply carries the typed error body with reason \"empty\""
    },
    {
      "id": "TC-03",
      "covers": [
        "AT-03",
        "TASK-W1-02"
      ],
      "boundary": "B-03",
      "path": "negative",
      "given": "no refusal has been recorded",
      "when": "a caller submits an empty name and then reads the refusal count",
      "then": "the refusal count is 1"
    }
  ],
  "not_covered": [],
  "handoff": {
    "stage": "write-tests",
    "outcome": "pass",
    "next": "review-spec"
  },
  "round": 1
}
```
