# Human guide — sdd-delivery/v3

Our names. Not BMAD-compliant. Artifacts answer the same questions (why,
capabilities, constraints, non-goals, success) under **our** headings.

Works with **Cursor**, **Claude Code**, PI, and OpenCode. After
`launchpad apply-harness --apply`:

| Runtime | Skills live at | Invoke |
|---|---|---|
| Cursor / PI / OpenCode | `.agents/skills/<name>/` | `/<name>` |
| Claude Code | `.claude/skills/<name>/` | `/<name>` |

Open the **repo root**. Clone + apply-harness is required; `.claude/skills/*`
is gitignored.

Enforcement **github profile** (this guide’s default): GitHub CODEOWNERS + 1
approval. No Mandate App. `sign-gate` still writes the attestation.

## Walking-skeleton initiative

| Step | Who | Skill | Artifact |
|---|---|---|---|
| Outline | product-manager | `/write-outline` | `docs/outline/{id}.md` |
| PRD candidate | product-manager | `/write-prd` | `docs/prd/{id}/{n}.md` (`n`=1..4) |
| Readiness | principal-engineer | `/run-readiness` | score; if `/grilling` is installed, **start it**; else write `questions.md` and stop |
| Answer questions | product-manager | grilling chat, or edit `questions.md` | fill `answer` on every `blocks: true` row (options, example, rec + why) |
| Next candidate or promote | product-manager | `/write-prd` | `n+1` from those answers, or live `docs/prd/{id}.md` after PM names `n` |
| Commit PRD papers | product-manager | `/commit-workspace` | only `forge.includable` (harness/pin stay unstaged) |
| Draft PR | product-manager | `/open-draft-pr` | draft into `develop`, label `prd/revised` |
| Sign PRD | intent-decider | `/sign-gate` | approve-review-body attestation |
| Spec + manifest | tech-lead | `/write-spec` | `docs/spec/{id}/spec.md`, `manifest.yaml` |
| Tests | quality-engineer | `/write-tests` | `tests/acceptance/{id}/` |
| Review spec | tech-lead | `/review-spec` | pull-request |
| Sign spec | design-decider | `/sign-gate` | attestation |
| Build wave | software-engineer | `/build-wave` | code-change |
| Review code | code-reviewer | `/review-code` | pull-request |
| Close wave | software-engineer | `/close-wave` | — |
| Sign wave / release / closure | decider | `/sign-gate` | attestation |

Helpers: `/check-stale`, `/sync-tickets` (github profile writer),
`/eval-skill`, `/review-learnings`, `/commit-workspace`, `/open-draft-pr`.

In-flight work keeps its stamp `skill-version`. A skill bump canaries
**new items only**.

## Daily kinds (P2)

Start with `/triage-item` (kind + attributes). Then:

| Kind | Path |
|---|---|
| enhancement | spec for one repo → tests → one wave → sign-gate |
| bug | failing test first → wave → sign-gate |
| chore | wave + existing tests; no new PRD |
| spike | `docs/spike/{id}.md`; **no merge** |
| initiative | table above; first programme initiative is the walking skeleton |

## Papers vs evidence

walk-time papers (`docs/outline/{id}`, `docs/readiness/{id}`, `docs/spec/{id}`,
`tests/acceptance/{id}`, `docs/records/{id}/learnings.yaml`) exist **while the
item is open**. The last `/sign-gate` on a touched repo folds tests into
`tests/acceptance/{area}/` (`area:` on the manifest, default `core`) and drops
the rest from `develop`. The PRD stays until **initiative closure** on meta.

No extra purge command. Git + the attestation SHA are history. Domain tests
and source stay.

## Sign

`/sign-gate` writes YAML `attestation` on the Approve review. `stamp.repo` and
`attestation.repo` are both `owner/name`. REVIEWERS is read from `develop`.
Catch-all `* @x blocking` is rejected.

## Frozen v2

This pin is a **clean slate**. Frozen packages live on **tag `v0.5.6`**, not
here. In-flight v0.5.6 programmes stay on that tag. New programmes use this
walk. Delta: [`v2-to-v3.md`](v2-to-v3.md).
