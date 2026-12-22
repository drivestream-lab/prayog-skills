---
name: heuristic-eval
description: >-
  Curated community skill (wrapper). HCI heuristic inspection for UX review. Findings only: no docs/hci/ file writes, no argument coupling, and never acts on a gate.
---

# HCI heuristic inspection (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/heuristic-eval.md](upstream/heuristic-eval.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **Input from UX artifacts.** Ignore upstream argument placeholders; inspect the screens and flows in `docs/ux/{id}/`.
2. **No standalone file write.** Do not write `docs/hci/heuristic-evaluation.md`; report findings into `/review-ux` (`docs/ux/{id}/review.md`).
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
