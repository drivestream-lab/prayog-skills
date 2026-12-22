---
name: design-review
description: >-
  Curated community skill (wrapper). Structured design critique and defect taxonomy for UX review. Findings only: never writes design-state.md and never signs or approves a gate.
---

# Design review (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/design-review.md](upstream/design-review.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No upstream state file.** Do not read or write `design-state.md`; read the UX brief and prototype manifest under `docs/ux/{id}/` instead.
2. **Findings only, gate-neutral.** Return structured critique findings as input to `/review-ux` (`docs/ux/{id}/review.md`). Never approve a pull request, sign a gate, set or remove a label, or merge.
