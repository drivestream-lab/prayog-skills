---
contract-version: 3
skill: write-contract
skill-version: 3.0.0-rc.9.2
kind: initiative
repo: eval/eval-api
role: tech-lead
lane: contract
act: author
actor: eval-lead
actor-type: human
model: n/a
---
# CTR-01 v2 — eval-titles-api

## summary
A refusal says why: the 422 body gains an optional `reason`, a sentence a page can show as is (REQ-01).

## operations
POST /titles/echo — unchanged; only the refusal body grows.

## fields
`echo.title` (string, required, 1-200 characters), `reply.text` (string, required), `reply.reason` (string,
optional: present on a refusal).

## errors
422 empty_title: the title is empty — show `reason` next to the field.

## examples
See the manifest; each runs against the stub.

## compatibility
An extension of v1: one optional field added; nothing removed or tightened.

## stub
openapi.json, served as the stub (`prayog stub`, or the programme's tool); tools/replay.py replays every example.

## callouts
None.

## manifest

```json
{
  "item": "INIT-EVAL-401",
  "contract": "CTR-01",
  "api": "eval-titles-api",
  "version": 2,
  "type": "api",
  "provider": "eval-api",
  "consumers": [
    "eval-web"
  ],
  "code_access": [
    "workspace"
  ],
  "read": [
    "src/titles.py",
    "../eval-web/src/page.ts"
  ],
  "fields": [
    {
      "name": "echo.title",
      "type": "string",
      "required": true,
      "example": "Dune",
      "constraint": "1-200 characters"
    },
    {
      "name": "reply.text",
      "type": "string",
      "required": true,
      "example": "Dune"
    },
    {
      "name": "reply.reason",
      "type": "string",
      "required": false,
      "example": "Type a title first",
      "constraint": "a sentence a page can show as is"
    }
  ],
  "errors": [
    "422 empty_title: the title is empty \u2014 show reason next to the field"
  ],
  "examples": [
    "POST /titles/echo {\"title\": \"Dune\"} \u2192 200 {\"text\": \"Dune\"}",
    "POST /titles/echo {\"title\": \"\"} \u2192 422 {\"error\": \"empty_title\", \"reason\": \"Type a title first\"}"
  ],
  "spec": "contracts/INIT-EVAL-401-CTR-01/v2/openapi.json",
  "stub_run": {
    "command": "python3 tools/replay.py {url} contracts/INIT-EVAL-401-CTR-01/v2/openapi.json"
  },
  "breaking": false,
  "handoff": {
    "stage": "write-contract",
    "outcome": "pass"
  }
}
```
