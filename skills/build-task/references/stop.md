# Stop (build lane)

Contract `stops`: a stop is a comment with the finding and a NEXT that
mentions the owning team's handle, a stop record, the board state `blocked`,
and fix-and-resume.

## The comment

Post it on the task pull request, or on the task ticket
(`{id}/{repo}/{task}`) when there is no pull request yet:

````markdown
@<org>/<team> — <one line: what stopped and why it is the team's call>

NEXT: <the fix, then the command that resumes>

```yaml
stop:
  item: <id>
  step: build-task
  finding: "<code>: <the finding as the script printed it>"
  next: "<the same NEXT>"
  mention: "@<org>/<team>"
  actor: <your login>
  actor-type: human | agent
  at: "<UTC time, ISO 8601>"
  status: open
```
````

## Who is mentioned

| Stop | Team |
|---|---|
| missing or stale receipt, grown shortcut, a check you cannot fix in the task | the design decider's team (`mention:` from `task_lint.py plan`) |
| an escalation (`spec-change`, `blocked`, `reclassify`) | the team its decision kind names (`decision_kinds.<kind>.mention`) |

The handle comes from the bound teams governance writes into
`.github/prayog/policy.json` (`gates.<gate>.decider_team`). With no bound team,
name the decider role and say the binding is missing.

## Resume

Fix-and-resume is the default. Whoever fixes the cause (an answer, a label, a
file, a repaired receipt) re-runs the skill. The run re-reads the state, edits
the stop record to `status: resolved` (or posts a short comment with the
resolved record), runs `/sync-board`, and continues from the step that
stopped. A stop is never resolved by the actor deciding the finding away.
