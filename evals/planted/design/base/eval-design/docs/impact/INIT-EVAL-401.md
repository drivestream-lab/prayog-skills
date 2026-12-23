---
contract-version: 3
skill: map-impact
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
# map-impact — INIT-EVAL-401

## summary
eval-api and eval-web change; eval-worker is out.

## manifest

```json
{
  "item": "INIT-EVAL-401",
  "code_access": [
    "workspace"
  ],
  "read": [
    "../eval-meta/docs/prd/INIT-EVAL-401.md",
    "../eval-meta/.prayog/service-catalog-eval.yaml",
    "../eval-api/src/titles.py",
    "../eval-web/src/page.ts",
    "../eval-worker/src/counts.py"
  ],
  "repos": [
    {
      "repo": "eval-api",
      "verdict": "in",
      "why": "REQ-01: it refuses an empty title and must say why",
      "link": "call",
      "evidence": [
        {
          "source": "workspace",
          "at": "eval-api@{sha:eval-api}",
          "path": "src/titles.py",
          "line": 7,
          "quote": "raise ValueError(\"empty title\")"
        }
      ]
    },
    {
      "repo": "eval-web",
      "verdict": "in",
      "why": "REQ-01: it shows the refusal next to the field",
      "link": "call",
      "evidence": [
        {
          "source": "workspace",
          "at": "eval-web@{sha:eval-web}",
          "path": "src/page.ts",
          "line": 3,
          "quote": "fetch(\"/titles/echo\""
        }
      ]
    },
    {
      "repo": "eval-worker",
      "verdict": "out",
      "why": "builds the weekly report from its own topic; reads no title call or title event",
      "searched": [
        "/titles/echo",
        "eval-titles-api",
        "title.*",
        "title.refused",
        "refusal",
        "TitleReply"
      ]
    }
  ],
  "catalog": {
    "eval-api": "b7e218483f26",
    "eval-web": "8ed95980aa90",
    "eval-worker": "8a9e28580a2a"
  },
  "handoff": {
    "stage": "map-impact",
    "outcome": "pass"
  }
}
```
