---
name: build-task
description: >-
  Build one task of a work item on its task branch, from the spec's
  work-manifest and the test cases that cover it: tests first, then only the
  task's declared files. Writes the task record docs/spec/{id}/tasks/{task}.md
  (cases to tests, files, commits, deviations) and hands the task pull request
  to /open-pr, or to /close-wave on the single-task shortcut. Use after the
  spec gate (or triage for a kind with no spec). One skill for a person and
  an agent.
disable-model-invocation: true
---

# Build task

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

The assignee of one task builds it. A task is one entry in the work-manifest
(`docs/spec/{id}/manifest.yaml`): its files, the context a builder loads,
the test cases that cover it (`docs/spec/{id}/test-cases.md`) and its proof. Each case gets a test that
can fail without the behaviour; you build until the tests pass and record what
you built. prayog does not police how you work — which test framework, where
the tests live, in what order you write them; it records what was built, by
whom, and checks the record against the spec.

Output (contract paths):

- **tests** → wherever the repo keeps its tests (one test per case, named with the case id); they stay with the code
- **code-change** → `pull-request` (the task pull request, `{kind}/{id}-{task}`)
- **task-record** → `docs/spec/{id}/tasks/{task}.md`
  ([references/task-record.md](references/task-record.md); dropped at the
  integrate gate)

## Start of run

Follow `prayog-skills/references/next-step.md` § Start.

## Roles are hats

Whoever holds the task builds it: a person or an agent identity, whatever
their title. This skill never refuses because of who is acting. Only the
contract's rules can stop an act: `independence` (whoever built a task never
verifies or approves it) and `autonomy` (whether an agent may do an act for
this kind). A task is **claimed by its assignee** on the task ticket
(`{id}/{repo}/{task}`): assign yourself when it has no assignee; when another
identity holds it, say so in one line and end the run (the assignee owns the
task branch).

## Inputs

| Upstream (contract `steps.build-task.consumes`) | Mandatory |
|---|---|
| `work-manifest` (`docs/spec/{id}/manifest.yaml`) | yes |
| `test-cases` (`docs/spec/{id}/test-cases.md`) | yes |

Record each upstream you read in the manifest's `sources`, pinned to the commit
you read it at, and whatever was not as it should be (not signed yet, changed
since, partly read) in `callouts` — `prayog-skills/references/sources.md`. Only
a missing mandatory upstream stops the run.

## Sequence (every model, every runtime)

Follow these steps in order. They are not advice.

1. **Read** only § Read scope, plus `prayog-skills/references/question-message.md`
   — every question in this run uses it.
2. **Hold.** If the item ticket carries the contract's `hold` label (`hold.label`;
   "The labels on the item ticket" in `prayog-skills/references/forge-reads.md`), say the item is
   held and end the run. A hold is a pause, not a stop: no stop comment.
   `prayog lint task plan` and `prayog check` exit 3 with `HELD …` on a held item:
   that is this case, never a pass.
3. **Claim.** Check the task ticket's assignee (§ Roles are hats).
4. **Receipt.** When the task gate's upstream gate (`gates.task.upstream`,
   the spec gate) is on the item's kind path, run
   `python3 prayog-skills/bin/prayog receipt spec {id}`. A refusal is a stop
   (§ Stop) whose NEXT is the repair line it printed
   (`/sign-gate spec {id} --repair`). A kind with no spec on its path (a
   chore) has no receipt to check.
5. **Plan.** Run `python3 prayog-skills/bin/prayog lint task plan . {id} {task}`.
   It prints the task branch, its base, the flow, the cases, the declared
   files and the team handle a stop mentions. Use them verbatim.
   - **Flow.** The kind flow (`kind_flows`) decides the base. `feature`: the
     task pull request goes into `feature/{id}`; the first task of the item
     cuts `feature/{id}` from the integration branch when it does not exist.
     `shortcut` (a single-task item of a `shortcut-if-single-task` kind, or
     a `shortcut` kind): the pull request goes straight into the integration
     branch and carries the task and integrate gates; `/close-wave` writes the
     closeout on this branch before the pull request opens.
   - **Grown shortcut.** `grown-shortcut` means the item took the shortcut
     with one task and now has more. Stop (§ Stop) with the four commands the
     finding prints, verbatim: (1) cut `feature/{id}` from the integration
     branch and push it; (2) on the first task's branch run
     `prayog lint task to-feature . {id}` (it rewrites that record's flow, base,
     handoff and forge `base_ref` onto `feature/{id}` and removes the
     shortcut closeout), commit and push; (3) retarget its pull request to
     `feature/{id}`; (4) cut this task's branch from `feature/{id}` and re-run
     `/build-task`. Once `feature/{id}` exists the item is on the feature flow,
     so the re-run passes.
6. **Branch.** Create the task branch from its base and work only there.
7. **A test for each case.** For each case that covers the task, write its
   test where the repo keeps its tests, named with the case id, asserting the
   case's `then` at its boundary. Show it can fail without the behaviour —
   seeing it fail before the code is one way. A test you could not see fail
   (an earlier task already meets the case; it runs on a rig or a schedule
   you do not have) is recorded honestly: `"failed-first": false` and a `why`
   saying how it is known it can fail, in its `cases[]` entry. Never change a case to fit
   the code: a case that looks wrong is an `acceptance-change` question to its
   owner (contract `decision_kinds`).
8. **Build** until the tests pass, touching only the task's declared files
   (the case tests are always in scope). Load only the task's `context`.
   - A file outside the declared files is a `task-scope` question (you may
     propose it; record the answer as a deviation with its `files`).
   - A change the spec does not allow is a `spec-change` escalation, a
     dependency you cannot build past is `blocked`, a different kind of work
     is `reclassify`: stop (§ Stop). Escalations are never deviations.
   - Questions follow `prayog-skills/references/question-message.md` § Asking.
     Record each answer in the record's `deviations` (`q`,
     `kind`, `decision`, and `answered_by` for an owner's decision).
9. **Proof.** Run the task's `exit.proof` (its `command`; a proof that runs
   elsewhere or later names `where`, and its result is in by the gate it
   names) and every test of the task you can run.
10. **Commit** the code and tests (`/commit-workspace`).
11. **Write** the task record ([references/task-record.md](references/task-record.md)):
    cases → tests, files touched, the commits from step 10, deviations, the
    flow, branch and base, and the handoff (`pass` → the forge baton for the
    task pull request; `shortcut` on the single-task path). Stamp it (§ Stamp).
12. **Validate.** Run `python3 prayog-skills/bin/prayog check build-task {id}`
    and fix every finding. Commit the record. An `open-escalation` (a
    `spec-change`, `blocked` or `reclassify` question in the record with no
    answer) is never fixed by you: stop (§ Stop) mentioning the team the
    finding names; the owner answers in person, then re-run.
13. **Hold again**, then end the run with what `prayog check` printed: its next steps
    names what comes next, including the forge step for the record's
    `handoff.forge` (§ End of run).

## task/verified

`task/verified` is a source label on the task pull request: the identity that
verified the change says so, attributably, on the current head. prayog does
not check how they verified.

- **Who may verify:** an identity `autonomy.verify` allows for the kind (by
  default a person; a listed agent when governance says `agent`), in the
  governance `verifiers` team when one is named, and never an author of the
  task pull request (the opener or any commit author) while
  `verify_independent` is on (the default). The builder never verifies the
  task it built.
- **Removed on push:** the generated policy evaluator removes it on every
  push to the pull request (`cleared_by: policy`), for people, agents and
  plain git alike. A fix after review therefore needs a new verify. Never
  re-add a label a push removed without verifying again, and never remove a
  label someone else set.
- **On the task ticket:** `/sync-board` shows the task's `verified`
  attribute from the label event: who (human or agent) and when; a removed
  label shows as unverified.
- **At the gate:** the repo's task gate level (`task_gates`) decides whether
  it is needed: `verified` and `reviewed` need it, `open` does not. `prayog gate task` and the `policy-review` check refuse without it.

## Stop

When this skill stops (a missing receipt, a grown shortcut, an escalation, a
proof or check finding you cannot fix inside the task, or `prayog gate task`'s
`no-eligible-verifier` / `no-eligible-reviewer`: nobody who is not an author
of the task may still verify or approve it), it does three things
(`prayog-skills/references/stop.md`):

1. **A comment** on the task pull request (or the task ticket when there is
   no pull request yet) with the finding, a `NEXT` line naming the fix and the
   command that resumes, and the owning team's handle (`mention:` from
   `prayog lint task plan`: the decider team governance binds; escalations
   mention the team their decision kind names).
2. **A stop record** in that comment (`records.stop`), `status: open`; the
   board shows the task `blocked` after `/sync-board`.
3. **The NEXT** as the last line of your reply.

For `no-eligible-verifier` / `no-eligible-reviewer` the comment names who may
act, as the finding prints it: a person who is not an author, added to the
team (the verifiers team, or the decider team), or an agent identity that is
not an author where autonomy allows it. It mentions that team. Never remove
someone's commit from the task to get past independence.

Fix-and-resume is the default: someone fixes the cause (an answer, a label, a
file), anyone re-runs `/build-task {id} {task}`, the run re-reads the state,
marks the stop record `resolved` and continues where it stopped.

### Read scope

Read only: this task's entry in `docs/spec/{id}/manifest.yaml`, the spec
sections and ADRs its `context` names (`docs/spec/{id}/spec.md`), the cases
that cover it in `docs/spec/{id}/test-cases.md`, its declared files and
`code-paths`, the files the item's earlier tasks create (every task of an
earlier wave and every task it `depends_on`, transitively: they are merged
on `feature/{id}`, and the conventions they set are yours to follow), `tests/`, `.harness/profile.yaml`, `.github/prayog/policy.json`,
`AGENTS.md` and `README.md`. A kind with no spec (a chore) also reads the
files its record lists, the source roots, the repo's root files (build
manifests such as `package.json`, tool config) and `.github/workflows/`.
Learn the test harness from the grounding report's `harness` and the tests the repo already has
only: a source module outside the task's files and `code-paths` is out of
scope even to build a test client; when a case needs one, ask a task-scope
question so the spec's `context.code-paths` names it. Never another task's
record, other items' specs, chat or agent transcripts, or the skills repo's
`tests/` (`borrowed-answer`). Run the validators; do not read their source. Declare
every file read in the record's `read` list.

### Question message

Every question is asked as `prayog-skills/references/question-message.md`
§ Asking defines, its example built from this task and repo. Do not ask
what the files decide.

## End of run

Follow `prayog-skills/references/next-step.md` § End.

## Stamp

Write these fields in the task record's frontmatter. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | build-task |
| skill-version | 3.0.0-rc.9.2 |
| kind | the item's kind |
| repo | `owner/name` of this service repo |
| role | software-engineer |
| lane | build (from `delivery-contract.yaml` lanes) |
| act | code |
| actor | from `prayog stamp` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `prayog stamp`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `prayog stamp`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| contributors | everyone else who wrote part of this paper (a person who edited an agent's work), as logins; `prayog check` warns on one git shows and the stamp leaves out; none of them signs it |
| model | from `prayog stamp --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Tests first, one per case, named with its case id; never weaken a case
   (`untested-case`, `unnamed-case-test`).
2. Only the task's declared files, plus tests and answered `task-scope`
   deviations (`out-of-scope-file`).
3. Check the upstream receipt and `hold` before starting, and `hold` before
   each forge action.
4. Never verify, approve or sign your own task. Never set or remove
   `task/verified` on a task you built.
5. Do not edit the work-manifest or the test cases: changing them reopens the
   spec (`spec-change`).
6. Every stop comments the finding with a NEXT and the owning team's handle,
   and writes a stop record.
7. Same skill for a person and an agent.

## How to run

**Person.** Open this `SKILL.md` in the service repo. Follow § Sequence.

**Agent.** Same steps, same paths, same stamp; `actor-type: agent` and your model.
