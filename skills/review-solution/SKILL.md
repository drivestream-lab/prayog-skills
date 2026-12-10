---
name: review-solution
description: >-
  Solution lane judge: in a fresh chat (or a sub-agent given only the files),
  score the impact map and the solution on five rows — every requirement lands
  in an impacted repo, one provider per contract, no cycle, evidence holds,
  every out challenged — and derive the next step. Writes
  docs/solution/{id}-review.md in the meta repo. Use after /write-solution,
  before the solution gate. One skill for a person and an agent.
disable-model-invocation: true
---

# Review solution

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Judge whether the solution can be signed: is every requirement covered by an
impacted repo, is each contract owned by exactly one provider, can the order be
followed, does the evidence hold, and is every **out** truly out. A wrong out is
the costliest miss in a programme of many repos; challenge each one.

Run **in a new chat or a sub-agent given only the files**: the author's
reasoning must not reach the judge.

## Start

Follow `prayog-skills/references/next-step.md` § Start, then
`claim.py review-solution`.

## Rows

| Row | Pass when |
|---|---|
| R1 coverage | every PRD requirement lands in at least one impacted repo |
| R2 providers | each contract version has exactly one provider, and it is impacted |
| R3 order | the order has no cycle and puts providers before their consumers |
| R4 evidence | a sample of in / maybe citations reads as the code it quotes |
| R5 outs | every out row is challenged: its searches were the right ones, and the catalog does not declare it a consumer of a contract this item changes |

Quote the files for each verdict. For every out row write `{repo, verdict:
agree | disagree, note}`; search for what the author did not (wildcards,
patterns, the catalog's consumers).

## Next step (derived, never chosen)

| Facts | `recommend.action` → next |
|---|---|
| an out is disagreed | `impact` → `/map-impact` again |
| a row FAILs | `findings` → `/write-solution` revise |
| otherwise | `pass` → the solution pull request, then `/sign-gate solution` |

At the loop's cap (5 rounds) the owner decides the way out
(`prayog-skills/references/escalation.md`, kind `solution-escalation`).

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "round": 1,
  "rows": [{"id": "R1", "verdict": "PASS", "quote": "…"}, {"id": "R2", "verdict": "PASS", "quote": "…"},
           {"id": "R3", "verdict": "PASS", "quote": "…"}, {"id": "R4", "verdict": "PASS", "quote": "…"},
           {"id": "R5", "verdict": "PASS", "quote": "…"}],
  "outs": [{"repo": "shop-billing", "verdict": "agree", "note": "invoices only; no item events"}],
  "recommend": {"action": "pass"},
  "handoff": {
    "stage": "review-solution", "outcome": "pass", "next": "solution-pr-action",
    "forge": {"title": "solution: <id>", "body-from": "docs/solution/<id>.md",
              "head_ref": "<kind>/<id>-solution", "base_ref": "develop",
              "comment-from": "docs/solution/<id>-review.md",
              "includable": ["docs/impact/", "docs/solution/", "docs/contracts/ledger.yaml"]}
  }
}
```

On `pass` the handoff carries the baton for `/open-pr` (every placeholder
filled); the review is the pull request's first comment.

## End of run

Follow `prayog-skills/references/next-step.md` § End: one line saying what this
run produced, then the NEXT box `check.py review-solution {id}` printed, **verbatim**.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | review-solution |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
| role | tech-lead |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/solution/{id}-review.md`.
2. Every row has a verdict and a quote; every out is challenged.
3. The next step follows the table; never choose it.
4. Fresh context only.
