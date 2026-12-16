---
name: close-wave
description: >-
  Close one wave in one service repo: write the closeout record that traces
  every requirement the wave implements to its merged task pull requests,
  records who coded, reviewed and verified each task (human or agent) and
  names the leftover risk, then open the closeout pull request into the
  feature branch. On a single-task shortcut it writes the closeout on the task
  branch before the task pull request opens. Use after the wave's last
  task gate (build-task → review-change → task). One skill for a person and an agent.
disable-model-invocation: true
---

# Close wave

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

The integrate lane's first step. A wave is a planning unit of the spec's
work-manifest; it is done when every task in it has merged into
`feature/{id}` through its task gate. This skill writes the record the
deciders read before code reaches the integration branch: **every
requirement → the task pull requests that delivered it**, **who did each act**
on each task, and **what risk is left**. It does not merge and does not judge
the code (`/review-change` did, per task).

Output (contract path, walk-time, dropped by the integrate gate):

- **closeout** → `docs/spec/{id}/closeout/W{wave}.md` (`records.closeout`:
  `repo`, `wave`, `reqs`, `tasks`, `risks`)

## Inputs

| Upstream (contract `steps.close-wave.consumes`) | Mandatory |
|---|---|
| `work-manifest` (`docs/spec/{id}/manifest.yaml`) | yes |

Record each upstream you read in the manifest's `sources`, pinned to the commit
you read it at, and whatever was not as it should be (not signed yet, changed
since, partly read) in `callouts` — `prayog-skills/references/sources.md`. Only
a missing mandatory upstream stops the run.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Hold.** If the item carries the `hold` label, say it is held and end the
   run (a pause, not a stop: no stop comment). Check it again before each
   forge action.
2. **Receipt.** Check the upstream gate's receipt:
   `python3 prayog-skills/bin/prayog receipt spec {id}`. A refusal stops the
   run; its `/sign-gate spec {id} --repair` is the way back (§ Stop).
3. **The wave.** Read `docs/spec/{id}/manifest.yaml`: the wave's tasks and
   the `REQ-nn` each `implements`. A kind whose path writes no work-manifest
   (a chore) has none: the wave's tasks are its task records
   (`docs/spec/{id}/tasks/`), they implement no `REQ-nn`, and `reqs` is `[]`. Read the repo's
   `.github/prayog/policy.json` (`task_gate`, `independent`, `wave_signoff`;
   the contract defaults when it is absent).
4. **Each task** (`TSK-W{wave}-nn`): its task pull request (number, merged
   or not), and the actor of each act, read from the forge:
   - `coded`: the pull request's author (and commit authors);
   - `reviewed`: the approving review on the merged head;
   - `verified`: who applied `task/verified` after the last push (the label
     event's actor).

   - `learnings`: the LEARN rows under `learnings:` in the `review-change`
     blocks of the task's reviews, copied as they are (`records.learning`).
     Reviewers never commit them (a commit would make the reviewer an
     author); the closeout is where they land on the tree.

   `actor-type` is `agent` for an identity governance lists under `agents`,
   `human` for any other. A task the level needs verified or reviewed that
   has no such actor is a finding, not a gap to paper over
   (`unverified-task`, `unreviewed-task`).
5. **Questions.** Read the question blocks in the wave's task records
   (`docs/spec/{id}/tasks/{task}.md`). An unanswered escalation
   (`spec-change`, `blocked`, `reclassify`, …) or blocking question holds the
   wave (`open-escalation`): stop and mention the owning team (§ Stop). An
   escalation is answered by its owner in person, never by a policy
   (the question message reference, § Who answers).
6. **Write** `docs/spec/{id}/closeout/W{wave}.md` (§ Closeout).
7. **Validate.** Run `python3 prayog-skills/bin/prayog check close-wave {id}`
   and fix every finding. Then end the run (§ End of run).

### Shortcut (one task, kind flow `shortcut` or `shortcut-if-single-task`)

`/build-task` hands over with outcome `shortcut` before any pull request
exists. Write the closeout **on the task branch** `{kind}/{id}-{task}`,
commit it, and only then open the task pull request into the integration
branch, so a later push cannot clear `task/verified`. The task's
`pull-request` is `null` and `merged` is `false`; the trace cites the pull
request as "to be opened", and the integrate gate re-reads it against the
open pull request. Handoff outcome `shortcut` → `task-pr-action`.

### The closeout pull request and the wave sign-off

Outcome `pass` → `closeout-pr-action`: the closeout goes on
`{kind}/{id}-W{wave}` into `feature/{id}`. It **never follows task rules**;
it merges, and the wave closes, by the repo's `wave_signoff`:

| `wave_signoff` | The closeout pull request merges on |
|---|---|
| `none` (default) | the required checks only |
| `label` | `wave/accepted` on the wave ticket `{id}/{repo}/W{wave}`, applied by the wave gate's decider team (contract `gates.wave.decider`) or an agent `autonomy.accept` allows |
| `gate` | the wave gate: `/sign-gate wave {id}` on the closeout pull request |

After the last wave, cut the integrate branch `{kind}/{id}-integrate` from
the tip of `feature/{id}`; its pull request into the integration branch
carries every closeout to `/sign-gate integrate {id}`. `feature/{id}` never
merges into the integration branch itself, and after the integrate merge it
is deleted. `prayog check close-wave` prints the right chain.

### Read scope

Read only: `docs/spec/{id}/` (work-manifest, task records), this repo's
`.github/prayog/policy.json`, and the wave's pull requests and the item's
tickets on the forge. Never other items' papers or agent transcripts
(`borrowed-answer`).

## Closeout

`docs/spec/{id}/closeout/W{wave}.md` has the sections `requirements-met`
(the trace as a table a person reads), `leftover-risk` (one line each;
`none: <why>` when there is none) and `manifest`:

```json
{
  "repo": "<service-repo>",
  "wave": 1,
  "reqs": [
    {"req": "REQ-01", "tasks": ["TSK-W1-01"], "pull-requests": [31]},
    {"req": "REQ-02", "tasks": ["TSK-W1-02"], "pull-requests": [32]}
  ],
  "tasks": [
    {"task": "TSK-W1-01", "pull-request": 31, "merged": true,
     "coded": {"actor": "<agent>[bot]", "actor-type": "agent"},
     "reviewed": {"actor": "reviewer-a", "actor-type": "human"},
     "verified": {"actor": "qa-b", "actor-type": "human"}}
  ],
  "risks": ["cache cold start: the first suggest call after a deploy is slow"],
  "learnings": [],
  "handoff": {
    "stage": "close-wave", "outcome": "pass",
    "forge": {
      "title": "closeout W1: INIT-XXX-012",
      "body-from": "docs/spec/INIT-XXX-012/closeout/W1.md",
      "head_ref": "initiative/INIT-XXX-012-W1",
      "base_ref": "feature/INIT-XXX-012",
      "includable": ["docs/spec/INIT-XXX-012/closeout/W1.md"]
    }
  }
}
```

| Key | Rule |
|---|---|
| `repo` | the repository name without the owner; the stamp's repo (`wrong-repo`) |
| `wave` | the wave number; the file is `W{wave}.md` and the wave is in the work-manifest (`unknown-wave`) |
| `reqs[]` | every `REQ-nn` the wave's tasks implement, with tasks that implement it and their pull requests (`untraced-req`, `bad-trace`) |
| `tasks[]` | every wave task (`missing-task`), with a task record (`missing-task-record`); merged on the feature flow (`unmerged-task`); `coded`, `reviewed`, `verified` as `{actor, actor-type: human or agent}` (`bad-actor`); reviewed and verified where the repo's task gate level needs them (`unreviewed-task`, `unverified-task`); the reviewer and the verifier are not the coder (`not-independent`) |
| `risks` | at least one line (`missing-risk`) |
| `learnings` | the LEARN rows (`records.learning`) from the wave's `review-change` review blocks, `[]` when none had a blocking finding; `skill` is the producer that missed, never `review-change` (`bad-learning`) |
| `handoff` | `pass` → `closeout-pr-action` (`head_ref` `{kind}/{id}-W{wave}`, `base_ref` `feature/{id}`), or `shortcut` → `task-pr-action` (`head_ref` `{kind}/{id}-{task}`, `base_ref` the integration branch); the outcome follows the kind's flow (`wrong-flow`) |

## Stop

Follow `prayog-skills/references/stop.md`. A stop is never silent, and never
a refusal to work for someone because of their persona (fluid roles: anyone may run this skill; only independence and
autonomy limit who signs, reviews or verifies). When a finding needs someone
else — an open escalation, a broken receipt, an unverified task:

1. Post a comment on the item's ticket (or the pull request it is about) with
   the finding, mentioning the owning team's handle from governance (the
   escalation kind's `mention` decider; the verifiers for `task/verified`;
   the gate's decider for a receipt).
2. Write the stop record in that comment as a fenced `yaml` block with the
   `records.stop` fields: `item`, `step: close-wave`, `finding`, `next`,
   `mention`, `actor`, `actor-type`, `at`, `status: open`. The board shows the
   item `blocked`.
3. End with what `prayog check` printed: the open question and who answers it;
   the run resumes once it is answered.

Fix-and-resume: the owner fixes it directly (an answer recorded in the task
record, a label, a merge, a repair pull request); the next run
re-reads the state, sets the stop record's `status: resolved` and continues.

## End of run

Follow `prayog-skills/references/next-step.md`: **one line** (never a
paragraph) saying what this run produced, then the next steps `prayog check`
printed after `PASS` (the lines from `Next for …`), **verbatim**. Never
improvise the next step.

## Stamp

Write these fields on the closeout. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | close-wave |
| skill-version | 3.0.0-rc.9.1 |
| kind | the item's kind (initiative, bug, …) |
| repo | `owner/name` of this service repo |
| role | tech-lead |
| lane | integrate (from `delivery-contract.yaml` lanes) |
| act | close |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/spec/{id}/closeout/W{wave}.md`. Do not merge: the
   closeout pull request merges by `wave_signoff`, the integrate branch
   (cut from the feature branch) by the integrate gate.
2. Trace every requirement the wave implements to its task pull requests;
   record the actor of each act; name the leftover risk. Never fill in a
   missing verifier or reviewer: stop instead.
3. An open escalation holds the wave. An escalation is answered by its owner
   in person, never by a policy or by whoever is acting.
4. The closeout pull request never follows task rules (no `task/verified`, no
   task review); it follows `wave_signoff`.
5. Labels: `wave/revised` on an update, `wave/accepted` by the accept act,
   `kind/*`, `attr/*`, `hold`.
6. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md` in the service repo. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.
