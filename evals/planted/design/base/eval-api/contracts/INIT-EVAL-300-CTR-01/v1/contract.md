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
# CTR-01 v1 — eval-titles-api

## summary
Echo a book title.

## operations
POST /titles/echo.

## fields
See the manifest.

## errors
422 empty_title.

## examples
See the manifest.

## compatibility
The first version.

## stub
The spec, served (`prayog stub`); tools/replay.py replays its examples.

## callouts
None.

## manifest

```json
{
  "item": "INIT-EVAL-300",
  "contract": "CTR-01",
  "api": "eval-titles-api",
  "version": 1,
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
    }
  ],
  "errors": [
    "422 empty_title: the title is empty \u2014 ask for one"
  ],
  "examples": [
    "POST /titles/echo {\"title\": \"Dune\"} \u2192 200 {\"text\": \"Dune\"}",
    "POST /titles/echo {\"title\": \"\"} \u2192 422 {\"error\": \"empty_title\"}"
  ],
  "spec": "contracts/INIT-EVAL-300-CTR-01/v1/openapi.json",
  "stub_run": {
    "command": "python3 tools/replay.py {url} contracts/INIT-EVAL-300-CTR-01/v1/openapi.json"
  },
  "breaking": false,
  "handoff": {
    "stage": "write-contract",
    "outcome": "pass"
  }
}
```
