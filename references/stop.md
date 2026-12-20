# Stop (every skill that stops)

Contract `stops`: a stop is a comment with the finding and a NEXT that
mentions the owning team's handle, a stop record, the board state `blocked`,
and fix-and-resume. A stop is never a refusal to work for someone because
of their persona (fluid roles): only independence and autonomy limit who
signs, reviews, verifies or accepts. Skills check the `hold` label at the
start and before each forge action; a held item is a pause, not a stop: say
it is held and end the run, with no stop comment and no stop record (the board
shows it held). `prayog check` and `prayog lint task plan` exit 3 (`HELD …`) on a held
item: treat exit 3 as held, never as a pass. Whoever set `hold` removes it, then re-runs the skill.

## The comment

Post it on the pull request the step is about (the task, closeout or gate
pull request), or on the ticket when there is none yet (the task ticket
`{id}/{repo}/{task}`, the wave ticket `{id}/{repo}/W{wave}`, or the item
ticket):

````markdown
@<org>/<team> — <one line: what stopped and why it is the team's call>

NEXT: <the fix, then the command that resumes>

```yaml
stop:
  item: <id>
  step: <the step or gate that stopped: build-task, close-wave, integrate, …>
  finding: "<code>: <the finding as the script printed it>"
  next: "<the same NEXT>"
  mention: "@<org>/<team>"
  actor: <your login>
  actor-type: human | agent
  at: "<UTC time, ISO 8601>"
  status: open
```
````

A stop ends the step's claim: release it in the same run
(`python3 prayog-skills/bin/prayog claim <step> {id} --release`) — the step is
no longer in progress, and whoever resumes it claims it again.

## Who is mentioned

| Stop | Team |
|---|---|
| a missing or stale receipt | the team of that gate's decider (the repair is `/sign-gate <gate> <id> --repair`) |
| build-task: a grown shortcut, a check you cannot fix in the task | the design decider's team (`mention:` from `prayog lint task plan`) |
| an escalation (every contract `decision_kinds` kind with `escalation: true`) | the team its decision kind names (`decision_kinds.<kind>.mention`) |
| close-wave: an unverified or unreviewed task | the verifiers team (governance `verifiers`), or the reviewers |
| build-task / review-change: `no-eligible-verifier` or `no-eligible-reviewer` (every identity that may verify or approve is an author of the task, or autonomy does not allow it) | the verifiers team (governance `verifiers`), else the design decider's team; the comment names who may act: a person who is not an author added to that team, or an agent identity autonomy allows that is not an author |
| build-task: `open-escalation` in the task record | the team its decision kind names (`decision_kinds.<kind>.mention`) |
| sign-gate: a refusal, or a signer autonomy does not allow | the gate's decider team (integrate: `kind_flows.<kind>.integrate_decider`) |
| a setup or binding stop (§ Setup and binding stops) | whoever applies the programme setup (the platform engineer's team where governance binds one) |
| **PRD rejected: re-triage** — a later lane (the impact map, grounding, spec review, solution review) finds the signed PRD wrong | the prd gate's decider team; NEXT: the PM re-triages the item as the next revision of its id (`ids.md` § Revisions) with a new intake issue, closes this item's ticket as stopped, and brings the findings to the new item themselves |

The handle comes from the bound teams governance writes into
`.github/prayog/policy.json` (`gates.<gate>.decider_team`). With no bound team,
name the decider role and say the binding is missing.

## Setup and binding stops

A step that stops because the programme's setup is missing or wrong — the board is not bound
(`unbound-board`), a repo has Issues disabled (`issues-disabled`), the harness is not mounted
(`missing-validator`) or was edited (`harness-modified`) — is fixed by the setup, never in the step. It
still leaves a trace: post the comment above on the item ticket (the intake issue) with `step:` the step
that stopped and `finding:` the code as printed, and NEXT: the setup fix, then the step again. When the
stop is the board itself, the board state `blocked` cannot be set: the stop record is the comment alone,
and the first sync after the fix projects it.

## Resume

Fix-and-resume is the default. Whoever fixes the cause (an answer, a label, a
file, a repaired receipt) re-runs the skill. The run re-reads the state, edits
the stop record to `status: resolved` (or posts a short comment with the
resolved record), runs `/sync-board`, and continues from the step that
stopped. A stop is never resolved by the actor deciding the finding away.
