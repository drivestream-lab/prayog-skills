---
name: failure-path-audit
description: >-
  Curated community skill (wrapper). Error, empty, offline, and recovery path audit for UX review. Findings only: no docs/hci/ file writes, no argument coupling, and never acts on a gate.
---

# Failure-path audit (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/failure-path-audit.md](upstream/failure-path-audit.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **Input from UX artifacts.** Ignore upstream argument placeholders; audit the screens and flows in `docs/ux/{id}/ux-brief.md` and `docs/ux/{id}/prototype-manifest.md`.
2. **No standalone file write.** Do not write `docs/hci/failure-path-audit.md`; report findings into `/review-ux` (`docs/ux/{id}/review.md`).
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
