---
contract-version: 3
skill: build-task
skill-version: 3.0.0-rc.8
kind: initiative
repo: example-org/shop-api
role: software-engineer
lane: build
act: code
actor: dev-c
actor-type: human
model: n/a
---

# Task record — INIT-SHOP-012 TSK-W1-01

## built
`GET /suggest` routes to a new suggest module that returns up to five names
starting with the prefix (BEH-01); an empty prefix returns nothing (BEH-02).

## cases
TCS-001 → tests/acceptance/INIT-SHOP-012/test_suggest.py::test_tcs_001_prefix_returns_matches.
TCS-002 → tests/acceptance/INIT-SHOP-012/test_suggest.py::test_tcs_002_empty_prefix_returns_nothing.
Each test failed before the code and passes now.

## deviations
None.

## manifest
```json
{
  "sources": [{"artifact": "work-manifest", "repo": "shop-api", "path": "docs/spec/INIT-SHOP-012/manifest.yaml", "commit": "HEAD", "status": "signed"}, {"artifact": "test-cases", "repo": "shop-api", "path": "docs/spec/INIT-SHOP-012/test-cases.md", "commit": "HEAD", "status": "signed"}],
  "task": "TSK-W1-01",
  "wave": 1,
  "flow": "feature",
  "branch": "initiative/INIT-SHOP-012-TSK-W1-01",
  "base": "feature/INIT-SHOP-012",
  "cases": [
    {"case": "TCS-001", "test": "tests/acceptance/INIT-SHOP-012/test_suggest.py::test_tcs_001_prefix_returns_matches"},
    {"case": "TCS-002", "test": "tests/acceptance/INIT-SHOP-012/test_suggest.py::test_tcs_002_empty_prefix_returns_nothing"}
  ],
  "files": ["src/api/routes.py", "src/api/suggest.py", "tests/acceptance/INIT-SHOP-012/test_suggest.py"],
  "commits": ["1111111111111111111111111111111111111111", "2222222222222222222222222222222222222222"],
  "deviations": [],
  "read": [
    "prayog-skills/skills/build-task/SKILL.md",
    "prayog-skills/skills/build-task/references/task-record.md",
    "docs/spec/INIT-SHOP-012/spec.md",
    "docs/spec/INIT-SHOP-012/manifest.yaml",
    "docs/spec/INIT-SHOP-012/test-cases.md",
    "src/api/routes.py",
    "tests/acceptance/INIT-SHOP-012/test_suggest.py"
  ],
  "handoff": {
    "stage": "build-task",
    "outcome": "pass",
    "forge": {
      "title": "TSK-W1-01 suggest endpoint: INIT-SHOP-012",
      "head_ref": "initiative/INIT-SHOP-012-TSK-W1-01",
      "base_ref": "feature/INIT-SHOP-012",
      "body-from": "docs/spec/INIT-SHOP-012/tasks/TSK-W1-01.md",
      "includable": [
        "docs/spec/INIT-SHOP-012/tasks/TSK-W1-01.md",
        "src/api/routes.py",
        "src/api/suggest.py",
        "tests/acceptance/INIT-SHOP-012/"
      ]
    }
  }
}
```
