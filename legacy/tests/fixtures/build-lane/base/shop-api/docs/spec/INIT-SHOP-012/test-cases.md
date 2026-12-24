---
contract-version: 3
skill: write-tests
skill-version: 3.0.0-rc.8
kind: initiative
repo: example-org/shop-api
role: quality-engineer
lane: spec
---

# Test cases — INIT-SHOP-012

## cases
TCS-001 (CTR-01, happy): a prefix returns matching names. TCS-002 (CTR-01, negative): an empty prefix returns an empty list. TCS-003 (BEH-03, happy): a repeated prefix is served from the cache.

## manifest
```json
{
  "sources": [{"artifact": "spec", "repo": "shop-api", "path": "docs/spec/INIT-SHOP-012/spec.md", "commit": "HEAD", "status": "signed"}],
  "cases": [
    {"id": "TCS-001", "covers": ["ACT-01", "TSK-W1-01"], "boundary": "CTR-01", "path": "happy",
     "given": "names ab, ac and b exist", "when": "a caller asks for prefix a", "then": "the reply is ab and ac"},
    {"id": "TCS-002", "covers": ["ACT-02", "TSK-W1-01"], "boundary": "CTR-01", "path": "negative",
     "given": "names exist", "when": "a caller asks for an empty prefix", "then": "the reply is an empty list"},
    {"id": "TCS-003", "covers": ["ACT-03", "TSK-W1-02"], "boundary": "BEH-03", "path": "happy",
     "given": "prefix a was asked once", "when": "a caller asks for prefix a again", "then": "the store is not read again"}
  ],
  "not_covered": [],
  "handoff": {"stage": "write-tests", "outcome": "pass"},
  "round": 1
}
```
