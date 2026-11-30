# For Launchpad

What the factory must do for **`sdd-delivery/v3`**. Knew v0.5.6?
[`v2-to-v3.md`](v2-to-v3.md).

## Materialize

1. Pin `prayog-skills` at the recorded tag (`v3.0.0-rc.3`).
2. Resolve names from `profiles/*.yaml` (meta-pm, python-backend, …).
3. Copy from `skills/{name}/` (flat). Fail closed if `SKILL.md` is missing.
4. Mirror into `.agents/skills/` and `.claude/skills/`. Seed `CLAUDE.md` once.
5. Do **not** copy pin `references/` to the consumer root.
6. Seed folders only (`.gitkeep`). Do not recreate folded `{id}` papers.
7. `done` / `stopped` on the ticket model → GitHub issue **closed**.

## Github vs mandate

| Profile | Ruleset | Check |
|---------|---------|-------|
| `github` | `sdd-governed`, CODEOWNERS + 1 approval, merge-commit only | Must **not** require `mandate/gate-decision` |
| `mandate` | same ruleset plus Mandate App | `mandate/gate-decision` with the recorded App id |

Launchpad upserts ruleset name `sdd-governed` only. It does not delete leftover
v2 GitHub labels — operators remove those by hand after `apply-gates`.

## Out of scope

- DORA UI
- Implementing LEARN harvest (skills clerk; humans grade)
- A `/purge` command
- Scoring frozen v0.5.6 packages (prayog #47)
