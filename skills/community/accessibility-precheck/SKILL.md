---
name: accessibility-precheck
description: >-
  Curated community skill (wrapper). Early wireframe and flow accessibility precheck for UX review. Findings only: no skill chaining, no separate file writes, and never acts on a gate.
---

# Accessibility precheck (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/accessibility-precheck.md](upstream/accessibility-precheck.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No skill chaining.** Ignore the upstream Recommended next skill section; the UX lane frontier decides the next step.
2. **Findings only, gate-neutral.** Feed findings into `/review-ux` (`docs/ux/{id}/review.md`). Never write standalone `docs/hci/` files, never approve a pull request, sign a gate, or set a label.
