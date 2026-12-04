# What changed: v0.5.6 → sdd-delivery/v3

Greenfield v3 is [`guide.md`](guide.md) and the repo [`README.md`](../README.md).
This page is the delta for people who knew the v2 pin (`v0.5.6`,
`sdd-delivery/v2`).

Frozen `v0.5.6` packages live on **tag `v0.5.6`**, not on this tree.
This pin is a clean `skills/{name}/` slate. Keep / enhance / replace is
[#47](https://github.com/drivestream-lab/prayog-skills/issues/47) (E12) against
that tag — not a reason to remount v2 skills here.

| Topic | v2 (`v0.5.6`) | v3 (`v3.0.0-rc.6`) |
|---|---|---|
| Contract | `sdd-delivery/v2` | `sdd-delivery/v3` |
| Skill path | `skills/{requirements,development,forge}/<name>/` | `skills/{name}/` |
| PM start | `/prd-think` → `/prd-quality` → `/validate-requirements` | `/write-outline` → `/write-prd` `n` → `/run-readiness` (PM quality: grill + **red-team rival** `n+1`) → revise answers in place → promote named `n` |
| Grounding | `/prd-impact-map`, engg-reviews questions | `/ground-prd` on **each service** after prd gate (as-built + product questions to the PM). `/run-readiness` is catalogue seams only |
| Spec | `/spec-draft` → `/initiative-feasibility` → `/spec-technical-review` → `/spec-implementation-plan` | `/ground-prd` → `/write-spec` (+ `manifest.yaml`) → `/review-spec` |
| Tests | live scripts under `tests/verify`; human `/verify` removed already | `/write-tests` writes `tests/acceptance/{id}/` while open |
| Build | `/pre-implement` → `/loop-spec` → `/ground-spec` | `/build-wave` → `/review-code` → `/close-wave` |
| Gates | `type: human-checkpoint`; labels `impact-map-lgtm`, `spec-lgtm`, `wave-accepted` | `/sign-gate`; labels `prd/approved`, `spec/approved`, `wave/approved` |
| Forge PR | Draft PR + `mark_pr_ready` | One **ready** PR asks the gate. `/open-draft-pr` (human confirm; ForgeClient when `automated`). No mark-ready node. |
| Attestation | mixed | YAML on the **Approve review body**; `stamp.repo` is `owner/name` |
| Board | `/create-board-tickets` after spec merge | `/sync-tickets` (one-way); last gate `done`/`stopped` **closes** the GitHub issue |
| Closure | `/purge-initiative-artifacts-app` then `-meta` | **No purge skill.** Last `/sign-gate` folds tests and drops walk-time papers |
| Papers on `develop` | KEEP/PURGE allowlist at closure | Walk-time `{id}` papers leave; domain tests stay under `tests/acceptance/{area}/` |
| Learning | `/learning-extract` after a wave | LEARN clerk at `docs/records/{id}/learnings.yaml`; `/eval-skill`; `/review-learnings` |
| Kinds | initiative-shaped walk for everything | Nine kinds; `/triage-item`; spike does not merge |
| Runtimes | Cursor-first (`npx skills add -a cursor`) | Cursor, Claude Code, PI, OpenCode after `apply-harness` |
| BMAD | — | Equivalent questions, **our** names. Not BMAD-compliant. |
| DORA | — | Schema `records.online-signal`. Charts are Mandate W8. |

Pinning **v3.0.0-rc.6** does not convert an in-flight v0.5.6 programme. Stay
on `v0.5.6` until that programme closes, or start a **new** programme on v3.
