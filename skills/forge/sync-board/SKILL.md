---
name: sync-board
description: >-
  Project a work item onto the programme board from its validated artifacts
  and forge facts: the item ticket (the adopted intake issue); repo, contract,
  wave and task tickets as sub-issues; the Lane, Contract, Order, Appetite,
  Estimate, Actual and Context fields;
  the plan's order as blocked-by dependencies; the item's gate pull requests
  as Project items; every ticket's derived state and close reason, at every
  step that carries `forge.sync_board`. One-way and safe to repeat. The same
  plan (`prayog board-plan`, schema v3) serves a person (this skill, with
  `gh`) and a walker that writes tickets itself.
disable-model-invocation: true
---

# Sync board

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

The forge action **`sync_board`**: GitHub issues on the programme Project are
a **one-way projection** of the validated artifacts (the live PRD, the signed
impact map, solution and plan, each repo's work-manifest) and the forge facts
(signed gates, task pull requests, source labels, stop records). They are
never the source of truth: editing a projected field by hand changes nothing,
and the next sync restores it. No paper, gate or check reads the board. A
walker that writes tickets itself (an orchestrator)
applies the same plan with its own client; it never re-derives the rules.

## NON-NEGOTIABLE

1. **Plan before you touch GitHub.** Run `python3 prayog-skills/bin/prayog board-plan`
   (§ Process 3). It decides every ticket — key, type, repo, title, body,
   labels, parent, link, attributes, state, held — from the contract's
   `board` block. Do not add, rename or re-shape a ticket the plan does not
   list.
2. **Match by key, never by title.** Every ticket carries the contract's
   board marker (`board.marker` in the lock: `<!-- prayog-board: KEY -->`;
   `{id}` for the item, `{id}/{repo}` for a repo, `{id}/contract/{CTR}` for a
   contract, `{id}/{repo}/W{n}` for a wave, `{id}/{repo}/{task}` for a task;
   `{repo}` is the repository name without the owner). Find an existing issue by that marker; create only
   what is missing. A re-run creates nothing new (`duplicate-ticket`).
3. **Adopt, never duplicate, the item.** A ticket with `adopt: intake` is the
   intake issue that triage marked with the item key. It lives in the repo
   that holds the intake (the repo whose issue carries the marker; the triage
   stamp's `repo` names it). Look for its marker there, never in meta only. Never create it and
   never rewrite its body; set its title only when the plan gives one. Not
   found → print `/triage-item {id}` (it writes the marker) and stop
   (`no-intake`).
4. **Board binding, first** (read-only): `python3 prayog-skills/bin/prayog board-bind` — the board's
   number and url from meta's `.prayog/programme.json` as the setup wrote them, else the one open
   Project of the programme's org titled with the board's name. `unbound-board` (no board, or no or
   several Projects with that name) → stop as `prayog-skills/references/stop.md`
   § Setup and binding stops defines: the setup binds it.
5. **Hosting gate.** Every target repo has Issues enabled
   (`gh api repos/{owner}/{repo} --jq .has_issues`). If not, print the exact fix
   and stop — never claim synced (`issues-disabled`).
6. **Explicit authorization before you mutate.** Show the plan: create vs
   existing vs state change vs sub-issue link, per ticket, with the board URL.
   Act only after the person says yes. Same skill for a person and an agent:
   an agent stops at the plan unless its run grants the forge action.
7. **Hold.** Check the item's `hold` label at start and before each write
   (the plan's `held`). A held item is a pause (`references/stop.md`): say it
   is held and end the run, with no write at all (no ticket created, moved,
   opened or closed). The first sync after the hold is removed projects
   everything.
8. **Proof.** After acting, print every issue URL
   (`https://github.com/{owner}/{repo}/issues/{n}`) and confirm each is on the
   programme Project, in its derived state's column, under its parent, with
   the plan's `fields`, and that `closed: true` tickets (`done`, `stopped`)
   are **closed** with their `close_reason`, the rest **open**. No URL list
   means not synced.
9. Never apply or remove source labels (`hold`, `task/verified`,
   `wave/accepted`, `kind/*`, `attr/*`) or gate labels; add only the plan's
   labels.
10. **The only closer.** This skill alone writes and closes tickets. Pull
    requests name their tickets with plain mentions (`item:`, `repo:`,
    `wave:`, `task:` lines), never a closing keyword, so GitHub never closes a
    ticket behind the projection; a ticket closed by hand is reopened.

## Inputs

1. Work item id (`{id}`), its kind, and the step just reached.
2. The intake repo's `owner/name`: the repo whose issue carries the item's
   board marker (the triage stamp's `repo` names it). And, on meta's
   integration branch, the live PRD (`docs/prd/{id}.md`) and
   `.prayog/programme.json` (its `org` owns the impacted repos; each repo's
   role).
3. On the solution-design repo's integration branch, once their gates signed:
   the impact map (`docs/impact/{id}.md`), the solution
   (`docs/solution/{id}.md`) and the plan (`docs/plan/{id}.md`).
4. Each repo's work-manifest (`docs/spec/{id}/manifest.yaml`) once its spec
   gate is signed, with that repo's `owner/name`; after the integrate drop,
   read it at the integrate pull request's facts-head (`git worktree add <dir>
   <facts-head>`).
5. Meta governance: `project_board`, and a `kind_flows.<kind>.flow` override
   if it sets one.

## Process

0. **A local programme** (the repo has no forge remote; the intake is `docs/intake/{id}.md`): there is no
   board. Report a justified no-op — "no board: local programme" — and end the run; never a failure.
1. **Preflight, before anything else.** Board binding (rule 4), hosting gate (rule 5), hold (rule 7):
   each is a hard stop, so nothing is read or planned until they pass.
2. **Facts.** From GitHub, write the facts file `prayog board-plan` documents:
   - `reached`: item-level steps (`triage-item` done; a gate whose pull
     request merged on meta or the solution-design repo: `prd`, `solution`,
     `plan`, `release`, `closure`).
   - `repos.{owner/name}`: gates signed in that repo (`spec`, `integrate`).
   - `tickets.{id}/contract/{CTR}`: `contract` once its contract pull request
     (`{kind}/{id}-contract-{CTR}`) merged in the provider's repo, and `link`.
   - `tickets.{key}`: per wave, `wave` once its closeout pull request merged
     under the repo's wave sign-off; per task, `task-pr-action` once its task
     pull request (`{kind}/{id}-{task}`) is open and `task` once it merged,
     `link` (`number`, `url`, `state`), and `verified` (`actor`,
     `actor-type`, `at`) from the latest `labeled` event of `task/verified`
     while the label is still on the pull request
     (`gh api repos/{owner}/{repo}/issues/{n}/events`), and `assignees` (the
     task ticket's assignees' logins: a claimed task is never `ready`).
   - `merged`: the day (`YYYY-MM-DD`) the PRD gate's pull request merged on
     meta (`prd`) and the closure's (`closure`), each once it has — the
     Actual field counts from them; never typed.
   - `hold` (the item issue carries `hold`), `stopped` (the owner chose
     stop), `stops` (stop records on the item, with their `status`).
3. **Plan.** `python3 prayog-skills/bin/prayog board-plan --id {id} --kind {kind}
   --intake {owner}/{intake repo} --facts facts.json [--intake-text <the stored intake>]
   [--prd <meta>/docs/prd/{id}.md]
   --programme <meta>/.prayog/programme.json [--impact <design>/docs/impact/{id}.md]
   [--solution <design>/docs/solution/{id}.md] [--plan <design>/docs/plan/{id}.md]
   [--manifest <repo>/docs/spec/{id}/manifest.yaml --repo owner/name …]
   [--flow <governance override>] > plan.json` — fix every finding first. The
   stored intake is meta's `docs/intake/{id}.md`, or, before the outline commits
   it, the triage comment saved to a file (the Context field). Then
   the item's pull requests: `python3 prayog-skills/bin/prayog board-links prs --id {id}
   --kind {kind} --item {owner}/{intake repo}#{n} --programme <meta>/.prayog/programme.json
   --repo owner/name …` (every programme repo) — the gate, closeout, integrate, release
   and closure pull requests whose body carries `item: owner/repo#N`, each with its
   Lane and Status.
4. **Find — one key map per repo.** For each repo in the plan's `repos` (the
   intake repo included), read its issues once through GraphQL and map every
   **whole** key marker (`board.marker`) found in a body to its issue (a bare `KEY`
   would also match `KEY1`, `KEY2`):
   `gh api graphql --paginate -F owner={owner} -F name={repo} -f query='query($owner:String!,$name:String!,$endCursor:String){repository(owner:$owner,name:$name){issues(first:100,after:$endCursor,states:[OPEN,CLOSED],orderBy:{field:CREATED_AT,direction:DESC}){nodes{number state body parent{number repository{nameWithOwner}}} pageInfo{hasNextPage endCursor}}}}'`.
   Never use issue search (`--search`) or the REST issue listing: both lag
   behind writes by seconds, so a re-run right after a create misses the
   ticket and duplicates it.
5. **Authorize** (rule 6). Show the dependencies too:
   `python3 prayog-skills/bin/prayog board-links deps --plan plan.json --issues issues.json`
   (a dry run; `issues.json` maps each key to `owner/name#N` from the key maps).
6. **Apply,** parents before children (the plan's order):
   - **Find again** immediately before each create: re-read the newest page
     of that repo (the same query, `first:100`, without `--paginate`) and
     look for the whole marker, so a run started seconds after another does
     not duplicate.
   - Create each missing ticket with the plan's title, body and labels. On
     an existing one, update the title (when given), the body (unless
     adopted) and the plan's labels where they differ.
   - **Sub-issues:** when a ticket's `parent` is set and the key map shows
     no parent or a different one, hang it under the parent's issue
     (cross-repo allowed): `gh api repos/{owner}/{repo}/issues/{parent_number}/sub_issues -X POST
     -F sub_issue_id={child_id} -F replace_parent=true`, where `child_id` is
     the REST id (`gh api repos/{owner}/{repo}/issues/{n} --jq .id`).
   - **Task link:** the task body names its pull request (`task-pr: URL`),
     so GitHub cross-links them; the `verified` line shows who and when.
   - Add every issue to the Project and set its status column to the
     ticket's state (`planned`, `ready`, `in-progress`, `blocked`, `done`,
     `stopped`), and each of the plan's `fields` that is not null (`Lane`,
     `Contract`, `Order`, `Appetite`, `Estimate`, `Actual`, `Context`): `gh project
     item-edit --id <item> --project-id <project> --field-id <field>
     --single-select-option-id <option>` for Lane, Context and Status, `--text`
     for Contract, Estimate and Actual, `--number` for Order and Appetite (the ids from
     `gh project field-list <number> --owner <org> --format json`). Close
     `closed: true` tickets with the plan's `close_reason`
     (`gh issue close N -R owner/repo --reason "<close_reason>"`: completed for
     done, not planned for stopped); reopen any other ticket that was closed
     by hand.
   - **Blocked-by:** `prayog board-links deps … --apply` adds each ticket's
     `blocked_by` as a native dependency. A cross-repo dependency the forge
     refuses prints `ORDER-ONLY` (the Order field alone carries that order)
     or `BODY-ONLY` (a wave blocked by a contract: the wave's body carries
     its `needs:` line, the contract's body its `provided by:` waves) — say
     so in the run's line, and go on; it never fails the sync.
   - **Notes:** say each of the plan's `notes` (`unknown-ref`, `unprovided`)
     in the run's line: a ref no ticket has is reported, never a ticket.
   - **Pull requests as Project items:** add each pull request `board-links prs`
     listed (`gh project item-add <number> --owner <org> --url <url>`) and set
     its Status and Lane the same way. A task pull request is not added: its
     task ticket links it.
7. **Prove** (rule 8): build the key maps once more; exactly one issue per
   key. If a key has two, keep the oldest, close the newer as a duplicate of
   it (`gh issue close N --reason "not planned" --comment "Duplicate of #M"`),
   and say so. Then end the run.

## End of run

One line: what was created, linked and moved (or that the item is held and
nothing was written), with the board URL. Then the issue URLs. Never print a handoff block in chat.

## Workflow handoff

1. Not a graph node: it carries out `forge.sync_board` on the step that
   names it (`triage-item`, `prd`, `solution`, `contract`, `spec`, `plan`,
   `task-pr-action`, `task`, `wave`, `integrate`, `release`, `closure`). The
   programme then continues on that step's outcome.
2. A walker's forge client applies the same plan (`schema_version: 3`); this
   skill is the person's path.

## Stamp

Write these fields on the sync record (a comment on the item issue).
`contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | sync-board |
| skill-version | 3.0.0-rc.9.2 |
| kind | the work item's kind |
| repo | meta `owner/name` |
| role | the decider who signed the step, or platform-engineer |
| lane | forge (from `delivery-contract.yaml` lanes) |
| act | sync |
| actor | the login that ran the sync |
| actor-type | human or agent |
| model | the agent's model; blank for a person |
