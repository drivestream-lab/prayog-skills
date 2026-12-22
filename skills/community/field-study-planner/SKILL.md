---
name: field-study-planner
description: >-
  Curated community skill (wrapper). Field-session logistics and environmental constraints for UX validation planning. Planning input only: no skill chaining and never acts on a gate.
---

# Field study planner (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/field-study-planner.md](upstream/field-study-planner.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No skill chaining.** Ignore the upstream Recommended next skill section.
2. **Contract artifacts only.** Feed field logistics into `docs/ux/{id}/test-plan.md` via `/plan-ux-validation`; use participant codes only.
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
