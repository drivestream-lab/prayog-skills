---
name: plan-build
description: >-
  Plan lane: at the meta repo, reconcile every impacted repo's own waves into
  one cross-repo build order — which waves start on published stubs, which wait
  for a library release, and which repos are still specifying. Incremental: it
  plans what is specified and is re-run as more specs land. Writes
  docs/plan/{id}.md. Use after the first spec gates, before build. One skill for
  a person and an agent.
disable-model-invocation: true
---

# Plan build

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Each repo planned its own waves in its spec. Only across all of them can
anyone see that one repo needs a contract another ships later. **Reconcile**
them into one order — do not re-plan anyone's tasks. When an order cannot work
(a cycle, a library needed before its release), ask the two tech leads; one of
them re-waves (a spec change in that repo).

## Start

Follow `prayog-skills/references/next-step.md` § Start, then `claim.py plan-build`.

## Sequence

1. List the impacted repos (`docs/impact/{id}.md`). **Covered**: those whose
   spec gate is signed; **waiting**: the rest.
2. Read each covered repo's work-manifest from its clone beside meta
   (`../<repo>/docs/spec/{id}/manifest.yaml`): its waves with `provides` and
   `needs`. Read the contract types from the signed solution.
3. Order the waves: an **api or event** need is built against the published
   stub, so it does not order anything; a **library** need waits for the
   providing wave's release, so the provider comes first.
4. If the needs make waves wait on each other, or a need is provided by nobody,
   raise a `plan-order` question to the tech leads involved
   (`prayog-skills/references/question-message.md`) and record it in
   `docs/plan/{id}-questions.md`.
5. Write `docs/plan/{id}.md` and run `check.py plan-build {id}`.

When another spec gate is signed later, the NEXT box shows `/plan-build` again
("re-run"): run it, and the plan gate is re-signed.

## Manifest

```json
{
  "item": "INIT-XXX-001",
  "covers": ["shop-api", "shop-notify"],
  "waiting": ["shop-web"],
  "order": [{"repo": "shop-api", "wave": 1}, {"repo": "shop-notify", "wave": 1}, {"repo": "shop-api", "wave": 2}],
  "handoff": {
    "stage": "plan-build", "outcome": "pass", "next": "plan-pr-action",
    "forge": {"title": "plan: <id>", "body-from": "docs/plan/<id>.md", "includable": ["docs/plan/"],
              "head_ref": "<kind>/<id>-plan", "base_ref": "develop"}
  }
}
```

## End of run

Follow `prayog-skills/references/next-step.md` § End: one line saying what this
run produced, then the NEXT box `check.py plan-build {id}` printed, **verbatim**.

## Stamp

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | plan-build |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
| role | tech-lead |
| lane | plan (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/plan/`. Never change a repo's waves here.
2. Every wave of a covered repo is in the order; every impacted repo is covered or waiting.
3. A cycle or an unmet need is the tech leads' call: ask it.
4. Same skill for a person and an agent.
