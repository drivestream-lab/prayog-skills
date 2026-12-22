---
name: design-discovery
description: >-
  Curated community skill (wrapper). Problem-space framing and discovery questions for UX brief authoring. Framing input only: never creates design-state.md, never chains to other skills, and never signs or approves a gate.
---

# Design discovery (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/design-discovery.md](upstream/design-discovery.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No standalone approval gate.** Skip the upstream Step 6 brief-approval pause and never act on a gate; the UX lane contract owns brief review and sign-off.
2. **No upstream state file.** Do not create or update `design-state.md`; feed framing output directly into `docs/ux/{id}/ux-brief.md` via `/write-ux-brief`.
3. **No skill chaining.** Ignore upstream instructions to invoke another skill next.
4. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
