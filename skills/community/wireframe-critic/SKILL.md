---
name: wireframe-critic
description: >-
  Curated community skill (wrapper). Lo-fi wireframe structure and hierarchy critique for wireframe building and UX review. Findings only: no skill chaining and never acts on a gate.
---

# Wireframe critic (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/wireframe-critic.md](upstream/wireframe-critic.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No skill chaining.** Ignore the upstream Recommended next skill section.
2. **Findings only, gate-neutral.** Use as critique input to `/build-lofi-wireframe` and `/review-ux` (`docs/ux/{id}/review.md`). Never approve a pull request, sign a gate, set or remove a label, or merge.
