---
name: open-pr
description: >-
  Open or update a gate's ready pull request from a v3 handoff.forge baton
  (prd, spec, solution, contract, plan, ux, task, closeout or integrate):
  refuses unless the gate's check passes before the drop and its upstream
  gate has merged; commits the drop; writes the upstream line and the
  decider summary into the description; requests the decider team.
disable-model-invocation: true
---

# Open PR

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

Opens or updates a gate's **ready pull request**
(`forge.action: open_pr`, pin `draft: false`). This hop **asks the gate**:
the decider team signs it by approving the pull request's head. Looking at
papers happens on the branch before you run this skill.

## NON-NEGOTIABLE

1. Require a complete `handoff.forge` from the **v3 content** skill's
   manifest (Inputs 1) (`title` plus `body-from` the live artifact).
   Incomplete → block; do not invent a title. Do not write or require
   `pr-body.md`. The description is evidence-off-tree on GitHub.
2. Merge pin policy with handoff: **pin wins** on `action` and `draft`.
3. `action` must be `open_pr`. Open or update a **ready PR**
   (reviewable). Pin `draft: false`. Do not open a draft.
4. **The facts before the drop.** Refuse unless
   `python3 prayog-skills/bin/prayog check <gate> {id}` prints `PASS` on the
   commit before the drop (the pre-drop commit, the facts-head). A refusal is
   the run's stop: name each finding.
5. **The upstream gate has merged.** When the gate has an upstream
   (`gates.<gate>.upstream`), run `git fetch origin`, then
   `python3 prayog-skills/bin/prayog receipt <upstream> {id} --repo <the repo
   it merged into>`; refuse unless it prints `PASS`. Its `upstream:
   owner/name#N@head` line goes into the description.
6. **The drop is a commit of this pull request.** After the check passes,
   delete every `drop:` path `prayog check` printed and commit the deletion
   as the next commit of the branch, by the opener or its agent. The decider
   approves the head after the drop; an author of the pull request never
   approves it.
7. **The description carries what the decider approves**, from
   `prayog check <gate> {id} --json` at the pre-drop commit (`summary`): the
   `upstream:` line, the papers the gate signs (`signs`), the callouts, the
   accepted risks (signing accepts them), the open items, the comparison
   line (`comparison`) and the context line (`context`) — each list written
   out, `none` when empty — then the live artifact (`body-from`).
8. **Request the decider team** as the pull request's reviewer: the team
   `.github/prayog/policy.json` binds to the gate's decider (`deciders`),
   `--reviewer <org>/<team>` with `gh`. Never approve, never merge.
9. **Who authorizes** is the lane's driver (`autonomy.authorize` in the
   repo's `.github/prayog/policy.json`, else the contract): `human` — a
   person confirms before the pull request is opened or updated (chat yes /
   UI); a content skill's recommendation is not that confirmation. `agent` —
   the agent running the lane opens or updates it without asking.
10. Tool-neutral Forge tooling (`gh`, REST, …) — examples only.
11. A held item is paused: `prayog check` prints `HELD` (exit 3) — say so and
    end the run (no stop comment; `prayog-skills/references/stop.md`).
12. **Ticket lines, never a closing keyword.** The description starts with
    the tickets the pull request belongs to, as plain mentions: `item:
    owner/repo#N` on every pull request; then `repo: #N` (the repo ticket in
    this repo) on a spec, contract or integrate pull request, `wave: #N` on a
    closeout, `task: owner/repo#N` on a task pull request. Find each number
    by its key ("A ticket's number by its key" in
    `prayog-skills/references/forge-reads.md`; keys as `prayog board-plan`
    prints them). Never `Closes`, `Fixes` or `Resolves` a ticket: /sync-board
    alone closes tickets.
13. **Hold, don't kill.** The person (or agent) authorizing the pull request
    may decline it for a reason the papers can fix: record the hold —
    `python3 prayog-skills/bin/prayog send-back <gate> {id} --at pr --reason
    "<why>" [--finding "<row: what fails>"]` (plus `--contract`, `--task` or
    `--wave` for an instance) — commit it, and stop. The work goes back to
    the producer of the papers (the step's `revise` outcome). A hold counts
    against the lane's review loop. `failed` (stop the item) is never a hold.

## Inputs

1. The forge baton: `handoff.forge` in the manifest of the artifact the
   content skill validated — the live PRD (`docs/prd/{id}.md`) for
   `prd-pr-action`, `docs/spec/{id}/review.md` for `spec-pr-action`, the
   task record for `task-pr-action`, and the closeout
   `docs/spec/{id}/closeout/W{wave}.md` for `closeout-pr-action`
2. Pin node for the next `external-action` (`prd-pr-action`, `spec-pr-action`,
   `task-pr-action`, `closeout-pr-action` or `integrate-pr-action`)
3. Live artifact named by `forge.body-from` (compose the GitHub body;
   do not add a git file for it)

## Process

1. Validate `handoff.forge` against pin `requires`. Ask for the
   authorization (`prayog-skills/references/question-message.md`
   § Asking): open, **hold** (NON-NEGOTIABLE 13) or stop the item.
2. Ensure the branch exists. For `task-pr-action`, `closeout-pr-action` and
   `integrate-pr-action`, require `head_ref` and `base_ref` from the
   handoff: the task branch `{kind}/{id}-{task}` → `feature/{id}`; the
   closeout branch `{kind}/{id}-W{wave}` → `feature/{id}`; the integrate
   branch `{kind}/{id}-integrate` → the integration branch.
   **Integrate PR:** cut `{kind}/{id}-integrate` from the tip of
   `feature/{id}` (`git fetch origin; git switch -c {kind}/{id}-integrate
   origin/feature/{id}; git push -u origin {kind}/{id}-integrate`) once the
   last closeout has merged, and open the pull request from it. Never open
   `feature/{id}` → the integration branch: the integration branch does not
   accept it (`branches.roles.integration.accepts`). The integrate branch
   must keep containing the tip of `feature/{id}` (`gates.integrate.contains`).
   **Every other pull request** (PRD, spec, solution, contract, plan, ux): its
   branches are the contract's, never typed in a manifest — `prayog check <step>`
   prints them (`Forge: <head> → <base>`; `forge_refs` in `--json`).
3. On the pre-drop commit: `prayog check <gate> {id} --json` (NON-NEGOTIABLE
   4 and 7) and, after `git fetch origin`, `prayog receipt <upstream> {id}`
   (NON-NEGOTIABLE 5).
4. Commit the drop (NON-NEGOTIABLE 6) and push.
5. Create or update the **ready PR**: the title, the description
   (NON-NEGOTIABLE 12, then 7), the decider team as reviewer (NON-NEGOTIABLE 8).
6. Report the PR URL in the result table
   ([references/output-template.md](references/output-template.md)) —
   `artifact.path` is `null` (this skill has no workspace artifact); do not
   invent a note file to hold the result.

## Workflow handoff

1. Show the result table from [references/output-template.md](references/output-template.md)
   in chat — never a handoff block.
2. Not a graph node: it carries out the pin of the step that names it
   (`forge.action` or `forge.commit_workspace`); the programme continues on
   that step's outcome.
