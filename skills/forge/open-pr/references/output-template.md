# Open PR — result note

This skill mutates GitHub only — it has **no workspace artifact**. Do not
create a report file to hold this content; present it in chat as the table below. Never print a handoff block in chat. `artifact.path` is `null` on every outcome.

## Result

| Field | Value |
|-------|-------|
| Content stage handoff consumed | `{stage}` / `outcome: {outcome}` |
| Action | created / updated |
| PR URL | {url} |
| PR number | {number} |
| Draft | false |
| Upstream | `upstream: owner/name#N@head`, or the intake issue, or none |
| Drop commit | {sha}, or none (nothing to drop) |
| Reviewer requested | {org/team} |
| Head ref | {branch} |
| Base ref | {branch} |

## Blocked / incomplete (when applicable)

| Field | Value |
|-------|-------|
| Reason | missing `handoff.forge` required slot / the gate's check refused / the upstream gate has not merged / tooling unavailable / user declined confirm |
| Missing slots | {list} |


Forge skills are not workflow graph nodes — do not invent `next_candidates`
beyond what the **prior content stage**'s handoff + pinned `workflow.yaml`
already resolved. Re-read that content-stage handoff to continue the
programme after this mutation.
