---
contract-version: 3
skill: write-prd
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: eval/eval-meta
role: product-manager
lane: pm
act: author
actor: eval-lead
actor-type: human
model: n/a
---

# INIT-EVAL-401 — Say why a title was refused

## summary
A user whose title is refused sees why, in words, and can fix it (REQ-01). The reply arrives within a second
(REQ-02).

## requirements
- REQ-01: a refused title shows the reason the api gives, in the page, next to the field.
- REQ-02: the reply (accepted or refused) reaches the page within 1 second at the 95th percentile.

## contracts
- CTR-01: the titles api (eval-titles-api) carries a refusal reason a page can show.

## manifest

```json
{
  "item": "INIT-EVAL-401",
  "ids": {
    "reqs": [
      {
        "id": "REQ-01"
      },
      {
        "id": "REQ-02"
      }
    ],
    "contracts": [
      {
        "id": "CTR-01",
        "api": "eval-titles-api",
        "provider": "eval-api",
        "consumer": "eval-web"
      }
    ]
  },
  "scope": {
    "repos": [
      "eval-api",
      "eval-web"
    ]
  }
}
```
