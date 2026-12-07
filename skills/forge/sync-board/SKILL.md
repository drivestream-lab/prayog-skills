---
name: sync-board
description: >-
  Project a work item onto the programme board from its validated artifacts:
  the initiative ticket after the PRD gate, wave tickets after the spec gate,
  and each ticket's derived state at every step that carries
  `forge.sync_board`. One-way and safe to repeat. Human-walker equivalent of
  ForgeClient `sync_board` (github profile). Orchestrators use ForgeClient.
disable-model-invocation: true
---

# Sync board

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

Human-walker equivalent of the forge action **`sync_board`**: GitHub issues on
the programme Project are a **one-way projection** of the validated artifacts
(the live PRD, each service's work-manifest). They are never the source of
truth: editing a ticket by hand changes nothing, and the next sync restores
the derived state. In the **mandate** profile Mandate is the writer — stop
and say so.

## NON-NEGOTIABLE

1. **Plan before you touch GitHub.** Run `python3 prayog-skills/scripts/board_plan.py`
   (§ Process 2). It decides every ticket — key, title, body, labels, parent,
   state — from the contract's `board` block and the validated artifacts. Do
   not add, rename or re-shape a ticket the plan does not list.
2. **Match by key, never by title.** Every body carries
   `<!-- prayog-board: KEY -->` (`{id}` for the item, `{id}/{repo}/W{n}` for a
   wave, `{id}/{repo}/{task}` for a task). Find an existing issue by that marker; create only what is missing.
   A re-run creates nothing new (`duplicate-ticket`).
3. **Board binding from meta governance** (read-only):
   `config/governance-*.yaml` → `project_board` (number, url). Missing → print
   `launchpad board-bind --meta` and stop (`unbound-board`).
4. **Hosting gate.** Every target repo has Issues enabled
   (`gh api repos/{owner}/{repo} --jq .has_issues`). If not, print the exact fix
   and stop — never claim synced (`issues-disabled`).
5. **Explicit authorization before you mutate.** Show the plan: create vs
   existing vs state change, per ticket, with the board URL. Act only after the
   person says yes. Same skill for a person and an agent: an agent stops at the
   plan unless its run grants the forge action.
6. **Proof.** After acting, print every issue URL
   (`https://github.com/{owner}/{repo}/issues/{n}`), confirm each is on the
   programme Project and in its derived state's column, and that `done` /
   `stopped` tickets are **closed**, the rest **open**. No URL list means not
   synced.
7. Never apply approval labels (`*-lgtm`) or gate labels; only the plan's
   labels. Never write REVIEWERS or CODEOWNERS.

## Inputs

1. Work item id (`{id}`) and the step just reached (the gate that was signed,
   or the wave pull request that opened).
2. The live PRD on meta's integration branch (`docs/prd/{id}.md`).
3. Each service's work-manifest (`docs/spec/{id}/manifest.yaml`) once its spec
   gate is signed, with that service's `owner/name`.
4. Meta governance (`project_board`), and the programme's enforcement profile.

## Process

1. **Reached steps.** From GitHub, list what has happened for `{id}`: signed
   gates (`{gate}/approved` on the merged pull request: `prd`, `spec`, `wave`,
   `closure`) and an open wave pull request (`wave-pr-action`).
2. **Plan.** `python3 prayog-skills/scripts/board_plan.py --id {id} --prd
   <meta>/docs/prd/{id}.md [--manifest <svc>/docs/spec/{id}/manifest.yaml
   --repo owner/name …] --reached <steps>` — fix every finding first.
3. **Preflight.** Board binding (rule 3), hosting gate (rule 4).
4. **Find.** For each planned ticket, read its repo's issues through GraphQL
   and match the **whole** key marker `<!-- prayog-board: KEY -->` (a bare
   `KEY` would also match `KEY1`, `KEY2`):
   `gh api graphql --paginate -F owner={owner} -F name={repo} -f query='query($owner:String!,$name:String!,$endCursor:String){repository(owner:$owner,name:$name){issues(first:100,after:$endCursor,states:[OPEN,CLOSED],orderBy:{field:CREATED_AT,direction:DESC}){nodes{number body} pageInfo{hasNextPage endCursor}}}}' --jq '.data.repository.issues.nodes[] | select(.body | contains("<!-- prayog-board: KEY -->")) | .number'`.
   Never use issue search (`--search`) or the REST issue listing: both lag
   behind writes by seconds, so a re-run right after a create misses the
   ticket and duplicates it.
5. **Authorize** (rule 5).
6. **Apply.** Find again (step 4) immediately before each create, so a run
   started seconds after another does not duplicate. Create the missing issues (title, body, labels from the plan); a
   wave issue becomes a sub-issue of the initiative issue. Add every issue to
   the Project and set its status column to the ticket's state. Close `done` /
   `stopped`; reopen anything else that was closed by hand.
7. **Prove** (rule 6): find every key once more; exactly one issue per key.
   If a key has two, keep the oldest, close the newer as a duplicate of it
   (`gh issue close N --reason "not planned" --comment "Duplicate of #M"`),
   and say so. Then end the run.

## End of run

One line: what was created, moved and left as is, with the board URL. Then
the issue URLs. Never print a handoff block in chat.

## Workflow handoff

1. Not a graph node: it carries out `forge.sync_board` on the step that
   names it (`prd`, `spec`, `wave-pr-action`, `wave`, `closure`). The
   programme then continues on that step's outcome.
2. Orchestrators use ForgeClient `sync_board` from the same plan; this skill
   is the person's path.

## Stamp

Write these fields on the sync record (a comment on the work item's
initiative issue). `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sync-board |
| skill-version | 3.0.0-rc.8 |
| profile | github (writer). mandate: skip — Mandate writes tickets |
| kind | the work item's kind |
| repo | meta `owner/name` |
| role | the decider who signed the step, or platform-engineer |
| lane | ops (from `delivery-contract.yaml` lanes) |
| model | recorded at run time; this skill does not name a model |
