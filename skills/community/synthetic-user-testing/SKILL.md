---
name: synthetic-user-testing
description: >-
  Curated community skill (wrapper). Dry-run task sanity checks before human usability sessions. Rehearsal only: never substitutes for human validation, never reads/writes design-state.md, and never acts on a gate.
---

# Synthetic user testing (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/synthetic-user-testing.md](upstream/synthetic-user-testing.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No upstream state file.** Do not read or write `design-state.md`; read personas and brief from `docs/ux/{id}/ux-brief.md`.
2. **Dry-run only.** Synthetic runs sanity-check task wording and flow wiring before facilitation; they never count as human PDT or field sessions and never populate `validation-report.md` findings.
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
