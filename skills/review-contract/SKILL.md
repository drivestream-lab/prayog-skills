---
name: review-contract
description: >-
  Contract lane judge: in a fresh chat (or a sub-agent given only the files),
  score one contract version on five rows — consumers' needs met, fields /
  errors / examples agree, the stub serves the promise, breaking is right,
  nothing internal leaks — and derive the next step. Writes
  docs/contracts/{id}/{contract}-review.md in the provider repo. One skill for
  a person and an agent.
disable-model-invocation: true
---

# Review contract

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Judge whether consumers can build against this contract version without
asking the provider anything. Run **in a new chat or a sub-agent given only
the files**.

## Start

Follow `prayog-skills/references/next-step.md` § Start, then
`claim.py review-contract --contract CTR-nn`.

## Rows

| Row | Pass when |
|---|---|
| C1 consumers | every consumer's need in the signed solution is met by an operation or message here |
| C2 agreement | fields, errors and examples say the same thing |
| C3 stub | the stub serves every example the contract promises |
| C4 breaking | `breaking` matches the previous version (the check computes it) |
| C5 boundary | nothing internal to the provider (tables, classes) is part of the promise |

Quote the contract for each verdict. Any FAIL → `findings` (`/write-contract`
revise); otherwise `pass` → the contract pull request, then `/sign-gate
contract` — signed by the provider's design decider **and every consumer
repo's**. At the loop's cap (5 rounds) the owner decides the way out (kind
`contract-escalation`).

## Manifest

```json
{
  "item": "INIT-XXX-001", "contract": "CTR-01", "api": "shop-items-api", "version": 2, "round": 1,
  "rows": [{"id": "C1", "verdict": "PASS", "quote": "…"}, {"id": "C2", "verdict": "PASS", "quote": "…"},
           {"id": "C3", "verdict": "PASS", "quote": "…"}, {"id": "C4", "verdict": "PASS", "quote": "…"},
           {"id": "C5", "verdict": "PASS", "quote": "…"}],
  "recommend": {"action": "pass"},
  "handoff": {
    "stage": "review-contract", "outcome": "pass", "next": "contract-pr-action",
    "forge": {"title": "contract: CTR-01 v2 for <id>", "body-from": "contracts/<id>-CTR-01/v2/contract.md",
              "head_ref": "<kind>/<id>-contract-CTR-01", "base_ref": "develop",
              "comment-from": "docs/contracts/<id>/CTR-01-review.md", "includable": ["contracts/<id>-CTR-01/v2/"]}
  }
}
```

## End of run

Follow `prayog-skills/references/next-step.md` § End: one line saying what this
run produced, then the NEXT box `check.py review-contract {id}` printed, **verbatim**.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-contract |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of the provider repo |
| role | tech-lead |
| lane | contract (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/contracts/{id}/{contract}-review.md`.
2. Every row has a verdict and a quote; the next step follows the rows.
3. Fresh context only.
