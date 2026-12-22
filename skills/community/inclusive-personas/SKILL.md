---
name: inclusive-personas
description: >-
  Curated community skill (wrapper). Actor and persona coverage across ability and context for UX briefs. Framing input only: never writes docs/designpowers/ files and never acts on a gate.
---

# Inclusive personas (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/inclusive-personas.md](upstream/inclusive-personas.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No upstream output path.** Do not save to `docs/designpowers/personas/`; record actor and persona coverage inside `docs/ux/{id}/ux-brief.md` via `/write-ux-brief`.
2. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
