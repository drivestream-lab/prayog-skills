---
name: eval-skill
description: >-
  Run skills/{name}/evals/ golden, adversarial, and harvested regression
  cases. Use on a skill PR. Helper; no Mandate. A failed adversarial case
  blocks the skill version.
disable-model-invocation: true
---

# Eval skill

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Run the evaluation suite for one skill. Deterministic graders only this
pin. No rubric, no pairwise, no model-as-judge.

## Inputs

1. Skill name (`write-prd`, `sign-gate`, …).
2. Suite files under `skills/{name}/evals/`: `golden.yaml` required;
   `adversarial.yaml` required for sign-gate, write-prd, run-readiness,
   write-tests, build-task, review-change, triage-item; `regression/` harvested from LEARN rows.

## Outputs

Pass or fail in the terminal / PR check. Failed **adversarial** blocks
release of that skill version.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | eval-skill |
| skill-version | 3.0.0-rc.9 |
| kind | chore |
| repo | `owner/name` of the skills repo |
| role | platform-engineer |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `check.py` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Do not grade with a second model.
2. Do not skip adversarial cases.
3. Harvest: a LEARN row with `human-artifact` may be copied into
   `evals/regression/`. Rows without `human-artifact` are refused.
4. Same skill for a person and an agent.
5. Do not author REVIEWERS or CODEOWNERS.

## How to run

**Person.** `/eval-skill write-spec` (or `python3 scripts/prove_evals.py`).
**Agent.** Same.
