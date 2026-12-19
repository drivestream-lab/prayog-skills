---
name: open-pr
description: >-
  Open or update a ready pull request from a v3 handoff.forge baton
  (prd, spec, task, closeout or integrate). Title + body-from the live artifact + includable.
  Do not commit a pr-body.md. Orchestrators use ForgeClient instead.
disable-model-invocation: true
---

# Open PR

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

Opens or updates a **ready pull request**
(`forge.action: open_pr`, pin `draft: false`). This hop **asks the
gate**. Looking at papers happens on the branch before you run this skill.

## NON-NEGOTIABLE

1. Require a complete `handoff.forge` from the **v3 content** skill's
   manifest (Inputs 1)
   (`title` plus `body-from` the live artifact). Incomplete → block; do
   not invent title/labels. Do not write or require `pr-body.md`. The PR
   description is evidence-off-tree on GitHub.
2. Merge pin policy with handoff: **pin wins** on `action`, `draft`,
   `apply_labels`, `revise_labels`, `remove_labels`.
3. `action` must be `open_pr`. Open or update a **ready PR**
   (reviewable). Pin `draft: false`. Do not open a draft. This hop is the
   ask; there is no second GitHub conversion step.
4. Apply only projection labels from policy. **Never** apply `*-lgtm`.
5. **Who authorizes** is the lane's driver (`autonomy.authorize` in the
   repo's `.github/prayog/policy.json`, else the contract): `human` — a
   person confirms before the pull request is opened or updated (chat yes /
   UI); a content skill's recommendation is not that confirmation. `agent` —
   the agent running the lane opens or updates it without asking. Either
   way the pull request stays ready and unsigned: signing is `/sign-gate`.
6. Tool-neutral Forge tooling (`gh`, REST, …) — examples only.
7. Check the item's `hold` label at the start and again before opening or updating the pull request; a held item is paused: say so and end the run (no stop comment; `prayog-skills/references/stop.md`).
8. **Hold, don't kill.** The person (or agent) authorizing the pull request
   may decline it for a reason the papers can fix: record the hold —
   `python3 prayog-skills/bin/prayog send-back <gate> {id} --at pr --reason
   "<why>" [--finding "<row: what fails>"]` (plus `--contract`, `--task` or
   `--wave` for an instance) — commit it, and stop. The work goes back to
   the producer of the papers (the step's `revise` outcome); the frontier
   shows `/<producer> — revise: held at the pull request`, then the review
   again, then this step. A hold counts against the lane's review loop.
   `failed` (stop the item) is never a hold.

## Inputs

1. The forge baton: `handoff.forge` in the manifest of the artifact the
   content skill validated — the live PRD (`docs/prd/{id}.md`) for
   `prd-pr-action`, `docs/spec/{id}/review.md` for `spec-pr-action`, the
   task record for `task-pr-action` (or, on a shortcut, the closeout), and
   the closeout `docs/spec/{id}/closeout/W{wave}.md` for `closeout-pr-action`
2. Pin node for the next `external-action` (`prd-pr-action`, `spec-pr-action`,
   `task-pr-action`, `closeout-pr-action` or `integrate-pr-action`)
3. Live artifact named by `forge.body-from` (compose the GitHub body;
   do not add a git file for it)

## Process

1. Validate `handoff.forge` against pin `requires` and label policy. Ask
   for the authorization (`prayog-skills/references/question-message.md`
   § Asking): open, **hold** (NON-NEGOTIABLE 8: the reason goes in the
   send-back record) or stop the item.
2. Ensure branch exists / matches readiness (without inventing policy).
   For `task-pr-action`, `closeout-pr-action` and `integrate-pr-action`,
   require `head_ref` and `base_ref` from the handoff: the task branch
   `{kind}/{id}-{task}` → `feature/{id}` (on a shortcut, → the integration
   branch); the closeout branch `{kind}/{id}-W{wave}` → `feature/{id}`;
   the integrate branch `{kind}/{id}-integrate` → the integration branch.
   **Integrate PR:** cut `{kind}/{id}-integrate` from the tip of
   `feature/{id}` (`git fetch origin; git switch -c {kind}/{id}-integrate
   origin/feature/{id}; git push -u origin {kind}/{id}-integrate`) once the
   last closeout has merged, and open the pull request from it. Never open
   `feature/{id}` → the integration branch: the integration branch does not
   accept it (`branches.roles.integration.accepts`). The integrate branch is
   unprotected: the drop and any merge of the integration branch are its
   opener's (or its agent's) commits, and it must keep containing the tip of
   `feature/{id}` (`gates.integrate.contains`).
   **Every other pull request** (PRD, spec, solution, contract, plan): its
   branches are the contract's, never typed in a manifest — `prayog check <step>`
   prints them (`Forge: <head> → <base>`; `forge_refs` in `--json`): the
   lane's branch (`{kind}/{id}-{lane}`, a contract's
   `{kind}/{id}-contract-{contract}`, the work branch `{kind}/{id}`) into the
   programme's integration branch.
3. Create or update a **ready PR** (title, body from the live artifact).
4. Apply `apply_labels`; remove `remove_labels` / obsolete projection labels
   per pin. Apply `revise_labels` (`prd/revised`, `spec/revised`,
   `wave/revised`, `integrate/revised`) **only when the PR already exists** — an update after
   review, which needs re-approval. Never on the first open: a new PR has
   nothing to re-approve (`revised-on-open`).
5. Report PR URL; emit forge-step handoff using
   [references/output-template.md](references/output-template.md) —
   `artifact.path` is `null` (this skill has no workspace artifact); do not
   invent a note file to hold the result.
6. Never merge. Never apply `*-lgtm`. Stop. Next is `/sign-gate` on that
   reviewable PR.

## Workflow handoff

1. Show the result table from [references/output-template.md](references/output-template.md)
   in chat — never a handoff block.
2. Not a graph node: it carries out the pin of the step that names it
   (`forge.action` or `forge.commit_workspace`); the programme continues on
   that step's outcome — the `Next:` line the content skill printed.
