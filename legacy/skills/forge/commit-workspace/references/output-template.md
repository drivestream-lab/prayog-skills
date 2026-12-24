# Commit workspace — result note

This skill changes the git tree only — it has **no workspace artifact**. Do
not create a report file to hold this content; present it in chat. Never
print a handoff block in chat: the step's own manifest carries the handoff.

## Result

| Field | Value |
|-------|-------|
| Step re-checked | `{step}` / `outcome: {outcome}` — `prayog check` PASS |
| `forge.commit_workspace` policy | disabled / optional / required (contract `steps.{step}.forge`) |
| Published | yes — pushed to the bound head / no — committed locally (the repo has no remote) / no — justified no-op (clean tree, policy `optional`) |
| Head ref | {branch} |
| Commit SHA | {sha or N/A} |
| Commit message | `{id}: {the paper and its state} ({step})` |
| Paths included | {list or N/A} |

## Fail-closed (when applicable)

| Field | Value |
|-------|-------|
| Reason | policy `required` and nothing includable / policy `disabled` / the step's check did not pass |

The programme continues on the step's outcome: after the commit, the step's
check (`prayog check {step} {id}`) ends with its `Next:` line, copied verbatim.
