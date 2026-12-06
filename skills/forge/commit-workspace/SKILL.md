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

Human-walker equivalent of Gateflow `ForgeClient` **commit workspace**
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
   else. Dirty harness, pin, submodule,
   `AGENTS.md`, `.gitmodules`, and `config/` stay **unstaged**. Do not
   `git add -A` or `git add .`.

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
3. `git add` only those paths. Publish to the bound head when policy
   allows. Leave every other local file unstaged.
4. Report the result and emit `handoff:` for this forge step using
   [references/output-template.md](references/output-template.md) —
   `artifact.path` is `null` (this skill has no workspace artifact, including
   the justified no-op case); do not invent a note file to hold the result.

## Workflow handoff

1. Emit the envelope from [references/output-template.md](references/output-template.md)
   in chat. Stage id: `commit-workspace`. Prefer `outcome: pass` when publish
   or justified no-op succeeded. `artifact.path: null` — there is no
   workspace file to persist for this stage.
2. When `handoff_path` is bound, **overwrite** that baton with the same
   envelope.
3. Forge skills are **not** workflow graph nodes — do not invent
   `next_candidates` from a missing pin node. If continuing the programme,
   re-read the **content** stage handoff and pinned transitions.
