---
name: representative-task-writer
description: >-
  Curated community skill (wrapper). Non-leading usability scenario and trigger writing for UX validation plans. Planning input only: no skill chaining and never acts on a gate.
---

# Representative task writer (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/representative-task-writer.md](upstream/representative-task-writer.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No skill chaining.** Ignore the upstream Recommended next skill section.
2. **Contract artifacts only.** Feed non-leading scenarios and triggers into `docs/ux/{id}/test-plan.md` via `/plan-ux-validation`.
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
