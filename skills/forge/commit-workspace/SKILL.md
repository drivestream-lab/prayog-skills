---
name: commit-workspace
description: >-
  Commit (and push, where there is a remote) the papers a step just produced,
  and nothing else. Use after a content skill whose step's forge policy
  commit_workspace is optional or required. Do not auto-invoke this skill.
disable-model-invocation: true
---

# Commit workspace

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

Commits the workspace papers a step produced (the step's forge policy
`commit_workspace`). It is not a graph node and takes no claim: it carries
out the policy of the step that just passed, whose check released that
step's claim.

## NON-NEGOTIABLE

1. The policy is the contract's: `steps.<step>.forge.commit_workspace` in
   `prayog-skills/delivery-contract.yaml` (the lock,
   `delivery-contract.lock.json`, carries it as `nodes.<step>.forge`) for
   the step that just completed — `disabled`, `optional` or `required`. Do
   not invent policy.
2. **Re-check first.** Run `python3 prayog-skills/bin/prayog check <step> {id}`;
   commit only on `PASS`. The step's manifest is then *validated*: the
   manifest block of the step's handoff paper that this check passed.
3. If policy is `disabled`, stop and explain; do not publish.
4. If policy is `required` and there is nothing includable to commit, fail
   closed.
5. If policy is `optional` and the tree is clean, report success with no-op.
6. Never approve: an approval is a review on the forge, never a label.
7. **Includable paths only.** If the validated manifest's `handoff.forge`
   has `includable` (the live PRD, `review.md`), stage those paths and nothing
   else — except the step's own drops: when the step's handoff (`stage`,
   `outcome`) is a contract step drop point (`drop_points`, e.g. write-prd
   `promoted`), also stage the deletion of every artifact whose `drop-at` is
   that point (at promote: `docs/prd/{id}/` and `docs/outline/{id}.md`) with
   `git add -u -- <path>`, which stages deletions and never adds a file.
   Without `includable`, the step's papers are its contract artifacts:
   `steps.<step>.produces` names them, and `artifacts.<name>.path` gives each
   path with `{id}` (and any other placeholder) filled. Dirty harness, pin,
   submodule, `AGENTS.md`, `.gitmodules`, and `.prayog/` stay **unstaged**.
   Do not `git add -A` or `git add .`.
8. Check the item's `hold` label at the start and again before the push; a held item is paused: say so and end the run (no stop comment; `prayog-skills/references/stop.md`).

## Inputs

1. The step that just completed and its validated manifest's `handoff` (and
   its `forge` baton at a pull-request step) — never a block printed in chat
2. The contract (`prayog-skills/delivery-contract.yaml`)
3. Workspace root with includable changes

## Process

1. Resolve the step's `commit_workspace` policy from the contract, and
   re-check the step (NON-NEGOTIABLE 2).
2. Determine includable paths (NON-NEGOTIABLE 7). Never the rest of the
   dirty tree.
3. Bind the head: the branch `prayog claim` names for the step (contract
   `branches`); a step with none of its own (triage) commits on the item's
   work branch `{kind}/{id}`. Never the integration branch (papers reach it
   only through a gate; `on-integration`). Create the branch from the
   integration branch when it does not exist yet.
4. `git add` only those paths (plus `git add -u` of the step's drops) and
   commit with the message `{id}: {the paper and its state} ({step})` — for
   example `INIT-XXX-001: prd candidate 2 (write-prd)`. Push to the bound
   head when policy allows; the first push creates the remote branch, which
   needs no further confirmation (the policy is the step's). Leave every
   other local file unstaged. A repo with no remote (a local programme):
   commit all the same and report `Published: no — committed locally`; never
   call a commit a publish.
5. Report the result with
   [references/output-template.md](references/output-template.md) in chat.
   This skill has no workspace artifact (the justified no-op case included);
   do not invent a note file to hold the result.

## Workflow handoff

1. Show the result table from [references/output-template.md](references/output-template.md)
   in chat — never a handoff block.
2. Not a graph node: it carries out the policy of the step that names it
   (`forge.action` or `forge.commit_workspace`); the programme continues on
   that step's outcome.
3. End with the item's next steps, now that the papers are committed: run
   `python3 prayog-skills/bin/prayog frontier {id}` and copy its lines verbatim
   (`prayog-skills/references/next-step.md`). Never summarise them in prose.
