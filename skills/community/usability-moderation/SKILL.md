---
name: usability-moderation
description: >-
  Curated community skill (wrapper). Task scripting and moderation protocol from designpowers usability-testing, named to avoid collision with rampstack usability-testing. Planning input only; gate-neutral.
---

# Usability moderation (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/usability-testing.md](upstream/usability-testing.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **Distinct mount name.** Wrapped under `usability-moderation` so it does not collide with `skills/community/usability-testing/` (rampstack).
2. **Contract artifacts only.** Feed task scripting and moderation protocol into `docs/ux/{id}/test-plan.md` via `/plan-ux-validation`; use participant codes only.
3. **Gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
