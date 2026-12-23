---
contract-version: 3
skill: write-solution
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: eval/eval-design
role: tech-lead
lane: solution
act: author
actor: eval-lead
actor-type: human
model: n/a
---
# write-solution — INIT-EVAL-401

## summary
The api says why it refuses a title (CTR-01 v2 adds an optional `reason`); the page shows it next to the field.
REQ-01 lands in eval-api (the reason) and eval-web (showing it). REQ-02 lands in eval-api (the reason is a constant
chosen in the same call, no extra lookup) and eval-web (no extra round trip).

## context
eval-api refuses an empty title with a bare 422 today; eval-web shows a fixed sentence.

## contracts
CTR-01 v2 (eval-titles-api, provider eval-api, consumer eval-web): an **extension** — the refusal body gains an
optional `reason` (string); nothing existing is removed or tightened. Rollout: consumers build on the published
stub; the api ships first.

## decisions
- SLD-01 where the reason comes from: a constant per refusal rule inside eval-api (chosen) — no lookup, so REQ-02
  is untouched. Non-risk.

## order
eval-api, then eval-web.

## callouts
None.

## manifest

```json
{
  "item": "INIT-EVAL-401",
  "code_access": [
    "workspace"
  ],
  "read": [
    "../eval-meta/docs/prd/INIT-EVAL-401.md",
    "docs/impact/INIT-EVAL-401.md",
    "../eval-api/src/titles.py",
    "../eval-web/src/page.ts"
  ],
  "contracts": [
    {
      "id": "CTR-01",
      "api": "eval-titles-api",
      "type": "api",
      "provider": "eval-api",
      "consumers": [
        "eval-web"
      ],
      "version": 2,
      "breaking": false,
      "compatibility": "extension",
      "rollout": "stub",
      "asked": {
        "rollout": "Q1"
      }
    }
  ],
  "decisions": [
    {
      "id": "SLD-01",
      "question": "Where does the reason come from?",
      "drivers": [
        "REQ-02"
      ],
      "options": [
        {
          "name": "constant"
        },
        {
          "name": "rules service"
        }
      ],
      "chosen": "constant",
      "consequences": "no lookup on the refusal path"
    }
  ],
  "order": [
    "eval-api",
    "eval-web"
  ],
  "spikes": [],
  "handoff": {
    "stage": "write-solution",
    "outcome": "folded",
    "forge": {
      "title": "solution: INIT-EVAL-401",
      "body-from": "docs/solution/INIT-EVAL-401.md",
      "comment-from": "docs/solution/INIT-EVAL-401-review.md",
      "includable": [
        "docs/impact/",
        "docs/solution/"
      ]
    }
  },
  "promote": {
    "q": "Q2",
    "chosen_n": 1,
    "why": "the red team found no design that keeps REQ-02 with less"
  },
  "review": {
    "cycle": 1,
    "status": "resolved",
    "entries": [],
    "comments": [
      "nothing found: the owner confirmed in one line"
    ]
  }
}
```
