---
name: impeccable
description: >-
  Curated community skill (wrapper). UI craft floor, layout, typography, and critique rubrics for lo-fi wireframes and UX review. Rubric only: never invokes scripts/impeccable, never launches a local server or DevTools, and never acts on a gate.
---

# Impeccable UI craft and critique (curated wrapper)

This is a thin wrapper around a pinned upstream skill. Read
[upstream/impeccable.md](upstream/impeccable.md) and follow its method, with the
overrides below. Where the two disagree, this file wins. Provenance, pin
and review notes are in `skills/community/registry.yaml`; the upstream
license is in `upstream/LICENSE`.

## Overrides

1. **No bundled CLI, server, or DevTools.** Never invoke `scripts/impeccable` (not vendored), never launch `live-server` or a remote debugging port, and never write critique or audit storage files.
2. **Reviewed references only.** Only the reviewed craft and critique references are shipped under `upstream/reference/` (`craft-floor.md`, `craft.md`, `layout.md`, `typeset.md`, `critique.md`, `critique-rubric.md`, `audit.md`); ignore commands pointing to unshipped references.
3. **Lo-fi greyscale rule wins.** During `/build-lofi-wireframe`, apply layout, hierarchy, and typography craft within the greyscale lo-fi rule (no colorization or brand styling; only red open-issue annotation notes are exempt).
4. **Findings only, gate-neutral.** Never approve a pull request, sign a gate, set or remove a label, or merge.
