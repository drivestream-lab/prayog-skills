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

# Coverage — INIT-FX-030

## coverage
AT-01..AT-03 and TASK-W1-01, TASK-W1-02 are covered by T-01..T-03.

## red-run
`pytest tests/acceptance/INIT-FX-030`: T-02 and T-03 fail (not built); T-01 passes (REQ-01 exists).

## manifest
```json
{
  "spec": "docs/spec/INIT-FX-030/spec.md",
  "read": [
    "docs/spec/INIT-FX-030/spec.md",
    "docs/spec/INIT-FX-030/manifest.yaml",
    "src/app/routes.py"
  ],
  "tests": [
    {
      "id": "T-01",
      "file": "tests/acceptance/INIT-FX-030/test_names.py",
      "name": "test_accepts_a_name",
      "covers": [
        "AT-01",
        "TASK-W1-01",
        "AT-99"
      ]
    },
    {
      "id": "T-02",
      "file": "tests/acceptance/INIT-FX-030/test_names.py",
      "name": "test_refuses_a_name_with_its_reason",
      "covers": [
        "AT-02",
        "TASK-W1-01"
      ]
    },
    {
      "id": "T-03",
      "file": "tests/acceptance/INIT-FX-030/test_names.py",
      "name": "test_records_the_refusal",
      "covers": [
        "AT-03",
        "TASK-W1-02"
      ]
    }
  ],
  "not_covered": [],
  "red_run": {
    "command": "pytest tests/acceptance/INIT-FX-030",
    "result": "failed",
    "failing": [
      "T-02",
      "T-03"
    ],
    "passes_already": [
      {
        "id": "T-01",
        "why": "REQ-01 is built today (grounding)"
      }
    ]
  },
  "handoff": {
    "stage": "write-tests",
    "outcome": "pass",
    "next": "review-spec"
  }
}
```
