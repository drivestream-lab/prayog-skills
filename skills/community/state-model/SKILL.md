---
name: state-model
description: >-
  Curated community skill (wrapper). Object lifecycle and six-state screen matrix modelling for UX briefs and review. Framing/findings only: no docs/hci/ file writes, no argument coupling, and never acts on a gate.
---

# State model (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/state-model.md](upstream/state-model.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **Input from UX artifacts.** Ignore upstream argument placeholders; model states for the screens and objects in `docs/ux/{id}/ux-brief.md`.
2. **No standalone file write.** Do not write `docs/hci/state-model.md`; record the six-state matrix in `docs/ux/{id}/ux-brief.md` and verify it in `/review-ux`.
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
