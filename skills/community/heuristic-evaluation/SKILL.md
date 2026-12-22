---
name: heuristic-evaluation
description: >-
  Curated community skill (wrapper). Nielsen heuristic evaluation rubric for UX review. Findings only: never reads or writes design-state.md and never signs or approves a gate.
---

# Heuristic evaluation (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/heuristic-evaluation.md](upstream/heuristic-evaluation.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No upstream state file.** Do not read or write `design-state.md`; use the UX brief and Figma prototype under `docs/ux/{id}/`.
2. **Findings only, gate-neutral.** Return heuristic findings as input to `/review-ux`. Never approve a pull request, sign a gate, set or remove a label, or merge.
