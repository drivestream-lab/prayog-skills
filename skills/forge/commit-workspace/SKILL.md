---
name: commit-workspace
description: >-
  Publish includable workspace changes to the remote head for this run (human
  walker Forge tooling). Use after a content skill when pin forge.commit_workspace
  is optional or required. Orchestrators use ForgeClient instead — do not
  auto-invoke this skill.
disable-model-invocation: true
---

# Commit workspace

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

Commits the workspace papers a step produced
(`forge.action` / pin field: `commit_workspace`).

## NON-NEGOTIABLE

1. Read pinned `workflow.yaml` for the **content** stage that just completed
   (`forge.commit_workspace`). Do not invent policy.
2. Bind the remote head from run / human context (wave PR, meta PR, spec
   branch) — not from a pin `head` enum.
3. If policy is `disabled`, stop and explain; do not publish.
4. If policy is `required` and there is nothing includable to publish, fail
   closed.
5. If policy is `optional` and the tree is clean, report success with no-op.
6. Never apply approval labels (`*-lgtm`).
7. Use available Forge tooling in this environment (git remote APIs, `gh`, …)
   as examples — tool-neutral. Do not assume a specific CLI exists.
8. Envelope contract is **`sdd-delivery/v3`**. Do not emit `sdd-delivery/v2`.
9. **Includable paths only.** If the validated manifest's `handoff.forge`
   has `includable` (the live PRD, `review.md`), stage those paths and nothing
   else — except the step's own drops: when the step's handoff (`stage`,
   `outcome`) is a contract step drop point (`drop_points`, e.g. write-prd
   `promoted`), also stage the deletion of every artifact whose `drop-at` is
   that point (at promote: `docs/prd/{id}/` and `docs/outline/{id}.md`) with
   `git add -u -- <path>`, which stages deletions and never adds a file.
   Dirty harness, pin, submodule,
   `AGENTS.md`, `.gitmodules`, and `.prayog/` stay **unstaged**. Do not
   `git add -A` or `git add .`.
10. Check the item's `hold` label at the start and again before the push; a held item is paused: say so and end the run (no stop comment; `prayog-skills/references/stop.md`).

## Inputs

1. The content skill's validated manifest `handoff` (and its `forge` baton
   at a pull-request step) — never a block printed in chat
2. Pinned root `workflow.yaml`
3. Workspace root with includable changes

## Process

1. Resolve prior stage + `commit_workspace` policy from the pin.
2. Determine includable paths: `handoff.forge.includable` if present,
   else the content stage's contract artifact paths. Never the rest of
   the dirty tree.
3. `git add` only those paths (plus `git add -u` of the step's drops, NON-NEGOTIABLE 9). Publish to the bound head when policy
   allows. Leave every other local file unstaged. A repo with no remote (a local programme): commit on the
   bound head all the same — the work branch `{kind}/{id}` (contract `branches.work`), created from the
   integration branch when it does not exist yet — **never on the integration branch** (papers reach it only
   through a gate; `on-integration`); report `Published: no — committed locally`; never call a commit a
   publish.
4. Report the result and emit `handoff:` for this forge step using
   [references/output-template.md](references/output-template.md) —
   `artifact.path` is `null` (this skill has no workspace artifact, including
   the justified no-op case); do not invent a note file to hold the result.

## Workflow handoff

1. Show the result table from [references/output-template.md](references/output-template.md)
   in chat — never a handoff block.
2. Not a graph node: it carries out the pin of the step that names it
   (`forge.action` or `forge.commit_workspace`); the programme continues on
   that step's outcome.
3. End with the item's next steps, now that the papers are committed: run
   `python3 prayog-skills/bin/prayog frontier {id}` and copy its lines verbatim
   (`prayog-skills/references/next-step.md`). Never summarise them in prose.
