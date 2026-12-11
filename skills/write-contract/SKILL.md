---
name: write-contract
description: >-
  Contract lane: in the provider repo, write one contract version the signed
  solution names — the operations or messages, their fields, errors and
  examples — and publish the stub consumers test against. Breaking is computed
  from the previous version, never chosen. Writes contracts/{id}-{contract}/v{version}/.
  Use after the solution gate, one run per contract this repo provides. One
  skill for a person and an agent.
disable-model-invocation: true
---

# Write contract

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Turn one **contract envelope** from the signed solution (id, type, provider,
consumers, version, breaking) into the **promise consumers build against**:
what they call or receive, the fields, the errors, examples, and a **stub**
they test with. Consumers never write their own fake of this repo.

Write what consumers need, not how this repo builds it.

## Start

Follow `prayog-skills/references/next-step.md` § Start (the contract comes from
where you are: this repo provides it; several → choose), then
`claim.py write-contract --contract CTR-nn`.

## Sequence

1. Read the signed solution in the meta clone beside this repo
   (`../<meta>/docs/solution/{id}.md`): this contract's envelope, its consumers
   and the requirements behind it. Read the previous version of the same `api`
   if there is one (`contracts/*/v{version-1}/contract.md` in this repo, whichever
   item wrote it).
2. Write the detail: each operation or message, its `fields` (named
   `<operation>.<field>`), `errors`, `examples`. A spec file (OpenAPI,
   AsyncAPI, a schema) when the type has one: name it in `spec`.
3. **Publish the stub** in this repo (generated from the spec when there is
   one — the programme's chosen tool; else a small server or fixture that
   serves the examples) and name it in `stub`.
4. **Breaking.** Set `breaking` to what the previous version shows: a field of
   v{n-1} gone (or, for OpenAPI with `oasdiff` installed, its breaking report).
   The check computes it and refuses a mismatch (`mislabelled-breaking`). If it
   differs from the solution's envelope, the solution is wrong: raise it with
   `/correct-course`.
5. Write `contracts/{id}-{contract}/v{version}/contract.md` and run
   `check.py write-contract {id} --contract <CTR-n> --version <n>`.

## Manifest

```json
{
  "item": "INIT-XXX-001", "contract": "CTR-01", "api": "shop-items-api", "version": 2, "type": "api",
  "provider": "shop-api", "consumers": ["shop-web"],
  "fields": ["mark_bought.id", "mark_bought.bought_by", "mark_bought.bought_at"],
  "errors": ["404 item not found"], "examples": ["POST /items/42/bought → {id: 42, bought_by: asha}"],
  "spec": "contracts/<id>-CTR-01/v2/openapi.yaml", "stub": "contracts/<id>-CTR-01/v2/stub.json",
  "breaking": false,
  "handoff": {"stage": "write-contract", "outcome": "pass", "next": "review-contract"}
}
```

## End of run

Follow `prayog-skills/references/next-step.md` § End: one line saying what this
run produced, then the NEXT box `check.py write-contract {id}` printed, **verbatim**.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | write-contract |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of this provider repo |
| role | tech-lead |
| lane | contract (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `contracts/{id}-{contract}/v{version}/` in this repo.
2. The envelope matches the signed solution (version, consumers, breaking).
3. Publish the stub; consumers test against it, never a fake of their own.
4. Breaking is computed, never chosen.
5. Same skill for a person and an agent.
