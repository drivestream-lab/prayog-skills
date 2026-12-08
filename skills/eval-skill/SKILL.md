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
| skill-version | 3.0.0-rc.8 |
| kind | chore |
| repo | `owner/name` of the skills repo |
| role | platform-engineer |
| lane | ops (from `delivery-contract.yaml` lanes) |
| act | judge |
| actor | the GitHub login that ran this skill |
| actor-type | human or agent (agent: an identity governance lists under `agents`) |
| model | recorded at run time for an agent; n/a for a person |

## NON-NEGOTIABLE

1. Do not grade with a second model.
2. Do not skip adversarial cases.
3. Harvest: a LEARN row with `human-artifact` may be copied into
   `evals/regression/`. Rows without `human-artifact` are refused.
4. Same skill for a person and an agent.
5. Do not apply v2 labels. Do not author REVIEWERS or CODEOWNERS.

## How to run

**Person.** `/eval-skill write-spec` (or `python3 scripts/prove_evals.py`).
**Agent.** Same.
