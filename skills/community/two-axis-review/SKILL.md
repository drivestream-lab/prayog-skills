---
name: two-axis-review
description: >-
  Curated community skill (wrapper). Review a change since a fixed point on
  two separate axes, Standards (the repo's documented coding standards plus
  a code-smell baseline) and Spec (does it do what the item's spec and task
  record asked), and report both side by side. Findings only: it never
  approves, signs a gate or sets a label. Use on a branch, a pull request or
  work in progress before asking for review.
---

# Two-axis review (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/code-review.md](upstream/code-review.md) and follow its process,
with the overrides below. Where the two disagree, this file wins. Provenance,
pin and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No tracker setup.** Skip the upstream line that asks for its own setup
   skill. Read issues and pull requests the way the repo's forge skills do
   (`references/forge-reads.md` when the skills pack is mounted).
2. **Spec sources, in this order.** For a delivery item `{id}`: the task
   record `docs/spec/{id}/tasks/{task}.md` when the change is one task, then
   `docs/spec/{id}/spec.md` and `docs/spec/{id}/test-cases.md`. Then the
   upstream order (issue references, a path the user passed, a spec file).
   If none exists, the Spec axis reports "no spec available".
3. **Fixed point.** For a task pull request it is the base branch of the
   pull request (`feature/{id}` or the integration branch); otherwise ask.
4. **No sub-agents available?** Run the two axes one after the other, each
   from a fresh read of the diff and its own sources, and never let the
   first axis's report into the second.
5. **Findings only.** Post the report as a comment or return it in the
   reply. Never submit an approving review, never sign a gate
   (`/sign-gate`), never set or remove a label (`task/verified` included),
   never merge. The contract's own review step and gates decide; this
   report is input to them.
6. **Do not fix in the same run.** Fixing is the author's next task.

## Same skill for a person and an agent

**Person.** `/two-axis-review <fixed-point>`.
**Agent.** Same; the fixed point comes from the pull request.
