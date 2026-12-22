---
name: research-planning
description: >-
  Curated community skill (wrapper). Study design, research question framing, and sampling for UX briefs and validation plans. Planning input only: never writes docs/designpowers/ files and never acts on a gate.
---

# Research planning (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/research-planning.md](upstream/research-planning.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No upstream output path.** Do not save to `docs/designpowers/research/`; feed study design into `docs/ux/{id}/ux-brief.md` or `docs/ux/{id}/test-plan.md`.
2. **Participant privacy.** Record participant codes only, never real names or contact details.
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
