---
name: review-change
description: >-
  Review one task pull request against the task's spec sections, the
  requirements it implements, the test cases that cover it and its task
  record, and post the findings as a GitHub comment review. Findings only:
  it never approves, never sets task/verified, never signs a gate. Use after
  the task pull request opens, before the task gate. One skill for a person
  and an agent; never on a change you authored.
disable-model-invocation: true
---

# Review change

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

A reviewer (a person or an agent identity) reads one task pull request against
what the task was asked to do, and writes findings. Each finding is tied to
a requirement (`REQ-nn`), a test case (`TCS-nn`) or a field of the task
record, so the builder knows what to fix and why. The GitHub review is the
record. This skill is a helper for the review act: it never approves, never
labels and never signs a gate. The approval the task gate counts is the
reviewer's own GitHub Approve, given or not after reading these findings,
by an identity `autonomy.review` allows.

Output (evidence off-tree):

- **findings** → a comment review on the task pull request (event `COMMENT`),
  with the review block below. Nothing is written on the branch.

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Roles are hats

Anyone may review — a person or an agent. This skill never refuses because of who is acting. It
refuses only what the contract refuses: an identity that is an author of the
task pull request (the opener or any commit author, `independence.reviewer:
not-an-author`) does not review it (`not-independent`). Then run
`python3 prayog-skills/bin/prayog gate task . {id} --pr <n>`: when it prints
`no-eligible-reviewer` or `no-eligible-verifier`, nobody who may review or
verify remains, so post a stop (§ Stop, `prayog-skills/references/stop.md`)
whose comment names who may act, as the finding prints it (a person who is
not an author, added to the team, or an agent identity autonomy allows that
is not an author) and mentions that team. Otherwise say it in one line, with
`Next: /review-change {id} {task} — by an identity that is not an author`,
and end the run. GitHub also refuses self-approval.

## Inputs

| Upstream (contract `steps.review-change.consumes`) | Mandatory |
|---|---|
| `task-record` (`docs/spec/{id}/tasks/{task}.md`) | yes |

Record each upstream you read in the manifest's `sources`, pinned to the commit
you read it at, and whatever was not as it should be (not signed yet, changed
since, partly read) in `callouts` — `prayog-skills/references/sources.md`. Only
a missing mandatory upstream stops the run.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only § Read scope.
2. **Hold.** If the item ticket carries the contract's `hold` label ("The
   labels on the item ticket" in `prayog-skills/references/forge-reads.md`),
   say the item is held and end the run.
3. **Independence.** Read the pull request's opener and commit authors,
   merge commits included (a conflict resolution makes its author an author;
   only a merge GitHub committed and signed, by its merge or "Update
   branch" button, does not). If you are one of them,
   refuse `not-independent` (§ Roles are hats).
4. **Receipt.** When the spec gate is on the item's kind path, run
   `python3 prayog-skills/bin/prayog receipt spec {id}`. A refusal is a stop
   (§ Stop).
5. **Load only the task's context:** the task record
   `docs/spec/{id}/tasks/{task}.md` on the pull request's head; the task's
   entry in `docs/spec/{id}/manifest.yaml` (`implements`, `files`,
   `context`); the spec sections and ADRs that `context` names; the cases in
   `docs/spec/{id}/test-cases.md` that cover the task; the diff against the
   pull request's base (`feature/{id}`, or the integration branch on the
   single-task shortcut).
6. **Review.** For each requirement the task implements and each case that
   covers it, check the diff and the tests:
   - every covered case has a test named with its id that asserts the case's
     `then` at its boundary; a missing or weakened test is a blocking finding;
   - the change does what the spec's behaviour and interfaces say for each
     requirement, including the negative paths;
   - the record is true: its files are the diff's files, its cases point at
     real tests, its deviations name answered questions;
   - each case recorded `"failed-first": false`: its `why` holds (the case
     really is met by earlier code) and the test still asserts the case's
     `then`; a test that could never fail is a blocking finding;
   - nothing outside the task's declared files (an answered `task-scope`
     deviation aside); anything else is a finding against the record.
   The curated `two-axis-review` skill (`skills/community/two-axis-review/`),
   when the programme mounts it, may run the Standards and Spec axes; use its
   report as input, keep its findings-only rule, and tie each finding you
   post to a requirement, a case or a record field.
7. **Post** one comment review on the pull request with the findings and the
   review block (§ Review block). Hold check first. Never submit `APPROVE`,
   never set or remove a label (`task/verified` included), never run
   `/sign-gate`, never merge.
8. **LEARN clerk.** When there are blocking findings, put one LEARN row
   (`records.learning`) under `learnings:` in the review block: `skill` is
   the producer that missed (`build-task`), never this skill;
   `human-artifact` is the review's URL. Never commit it (no
   `docs/records/{id}/learnings.yaml` on the task branch): a commit makes you
   an author of the task, and an author cannot review or verify it
   (independence). `/close-wave` copies the wave's rows into the closeout's
   `learnings`, where `/review-learnings` harvests them.
9. End the run (§ End of run).

## Findings

Each finding is one line: the id it is about, `blocking` or `advisory`, what
is wrong, and the fix. `REQ-04 blocking: the cache call has no timeout;
BEH-04 says a slow store returns an empty list within 300 ms — add the
timeout and a test for TCS-07.` A finding with no id is not posted.

## Review block

The review body ends with one fenced `yaml` block:

```yaml
review-change:
  item: <id>
  task: <task>
  head: <the pull request's head sha>
  outcome: pass | findings
  findings:
    - { ref: REQ-04, severity: blocking, finding: "<what and the fix>" }
  learnings:   # [] when no finding is blocking
    - { id: LEARN-1, source-event: review-findings, artifact: docs/spec/<id>/tasks/<task>.md, skill: build-task,
        skill-version: <the record's skill-version>, category: skill, evidence: "<the blocking finding>",
        human-artifact: <this review's URL> }
  stamp:
    contract-version: 3
    skill: review-change
    skill-version: 3.0.0-rc.9
    kind: <the item's kind>
    repo: <owner/name>
    role: code-reviewer
    lane: build
    act: review
    actor: <your login>
    actor-type: human | agent
    model: <the agent's model; n/a for a person>
```

`outcome: findings` when any finding is blocking, `pass` otherwise. A push
after the review makes it stale: review the new head again.

**Keep the block in the repo too.** Write the same block as the manifest of
`docs/spec/{id}/reviews/{task}.md` on the task branch (`## manifest`, one
json block, with `handoff: {stage: review-change, outcome}`), commit it, and
run `prayog check review-change {id} --task {task}`. The comment is the review on
the pull request; the file is the outcome the item's progress reads — a review
with blocking findings sends the task back.

## task/verified

Verifying is a separate act from this review. Who may add `task/verified`:
an identity `autonomy.verify` allows for the kind (a person by default), in
the governance `verifiers` team when one is named, and never an author of the
pull request while `verify_independent` is on. The policy evaluator removes
the label on every push, so a fix after review needs a new verify. The task
ticket shows who verified (human or agent) and when, from the label event
(`/sync-board`). The repo's task gate level decides whether the label and an
approval are needed (`task_gates`); `prayog gate task` checks both.

## Stop

A stop (a missing receipt, nobody left who may review or verify, or a
finding that is not the builder's to fix, such as a spec that contradicts
itself) is a comment on the pull request with
the finding, a `NEXT` line and the owning team's handle (the spec gate's
decider team, from `.github/prayog/policy.json` `gates.spec.decider_team`), with a
stop record in a fenced yaml block (`records.stop`: item, step, finding,
next, mention, actor, actor-type, at, status `open`). Fix-and-resume is the
default: once the cause is fixed, anyone re-runs `/review-change {id} {task}`,
which marks the record `resolved` and continues.

### Read scope

Read only what step 5 names, `.github/prayog/policy.json`, `AGENTS.md` and
`README.md`. Never another task's record, other items' specs, chat or agent
transcripts, or the builder's reasoning (`borrowed-answer`).

## End of run

Follow `prayog-skills/references/next-step.md` § End. The check is `prayog check review-change {id} --task {task}`: on `pass` its next steps say what the task gate level needs; on `findings` it sends the task back.

## NON-NEGOTIABLE

1. Never review a change you authored (`not-independent`).
2. Findings only: never approve, never label, never sign a gate, never merge.
3. Every finding names a REQ, a case or a record field.
4. Load only the task's context.
5. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md`. Follow § Sequence.

**Agent.** Same steps; stamp `actor-type: agent` and your model. A sub-agent
given only the files is a good reviewer: it has not seen the build.
