# prayog-skills

**Agent skills for specification-driven delivery.** Launchpad pins this repo
into a programme. Same pin in **Cursor**, **Claude Code**, PI, and OpenCode.

Contract: **`sdd-delivery/v3`**. Tag: **`v3.0.0-rc.7`** (pre-release on
`contract-v3`, not `main`). rc.7 includes rc.6 through rc.1.

Walk: [`docs/guide.md`](docs/guide.md).
Pin: [`delivery-contract.yaml`](delivery-contract.yaml) · [`workflow.yaml`](workflow.yaml).

| | |
|---|---|
| **License** | [MIT](LICENSE) |
| **Version** | [`VERSION`](VERSION) — **3.0.0-rc.7** |
| **Install** | `launchpad apply-harness --apply` (required). Skills are gitignored until clone + apply. |
| **Pairs with** | [launchpad](https://github.com/drivestream-lab/launchpad) `@v0.5.40-rc.7` |

Not BMAD-compliant. Artifacts answer why / capabilities / constraints /
non-goals / success under **our** headings. DORA charts are not this repo;
`records.online-signal` is the socket Mandate W8 can chart.

---

## Skills

Packages live at `skills/{name}/` only (clean slate). Frozen v0.5.6 lanes
are on **tag `v0.5.6`**, not this tree. After apply-harness, open the **repo
root** and invoke `/<name>`.

| Skill | Who | Produces |
|-------|-----|----------|
| `/write-outline` | product-manager | `docs/outline/{id}.md` |
| `/write-prd` | product-manager | `docs/prd/{id}.md` |
| `/run-readiness` | product-manager | `docs/readiness/{id}/` |
| `/triage-item` | product-manager (initiative) / tech-lead (daily on a service) | kind + attributes |
| `/ground-prd` | tech-lead | `docs/grounding/{id}/` on the service |
| `/write-spec` | tech-lead (decides ADRs through questions) | `docs/spec/{id}/` spec, work-manifest, questions; MADR 4.0 ADRs in `adr_dir` |
| `/write-tests` | quality-engineer | `docs/spec/{id}/test-cases.md`: acceptance test cases at the boundary (no code) |
| `/review-spec` | tech-lead, not the author, fresh context | `docs/spec/{id}/review.md` (not the producer) |
| `/build-task` | the task's assignee (software-engineer hat) | one task: tests first, task branch, `docs/spec/{id}/tasks/{task}.md`, task PR into `feature/{id}` (or the integration branch on the single-task shortcut) |
| `/review-change` | any reviewer who is not an author | findings on the task PR as a comment review (never an approval) |
| `/close-wave` | tech-lead | `docs/spec/{id}/closeout/W{wave}.md` on the closeout PR into `feature/{id}` |
| `/sign-gate` | decider | attestation on the Approve review body or a PR comment |
| `/check-stale` | anyone | stale-signoff report |
| `/sync-board` | after a step that carries it | board projection from the validated artifacts and forge facts (`board_plan.py`, schema v2): adopted intake issue, wave and task sub-issues, task PR link and verified; one-way, key-matched, safe to repeat; `done`/`stopped` closes the issue |
| `/eval-skill` | anyone | `skills/{name}/evals/` |
| `/review-learnings` | anyone | LEARN clusters × skill-version |

Forge: `/commit-workspace`, `/open-pr` (opens a **ready** PR; that is the ask).

Enabler: `/setup-required-checks` wires a repo's CI to the check names its
governance requires (on app profiles). Curated community skills
(`skills/community/`: `test-driven-development`, `two-axis-review`) are
opt-in per programme. Tiers, policy and sources:
[docs/community-skills.md](docs/community-skills.md).

Cursor / PI / OpenCode: `.agents/skills/<name>/`.
Claude Code: `.claude/skills/<name>/`.

---

## Walk

The walk, the daily kinds and what each gate drops: [`docs/guide.md`](docs/guide.md).

---

## Install

```bash
launchpad apply-harness --meta --apply
launchpad apply-harness --repo <service> --apply
launchpad status --meta
```

Do not install this pin with `npx skills add`. Launchpad owns the pin filter
and the Cursor / Claude mirrors.

---

## Layout

```text
prayog-skills/
  VERSION
  delivery-contract.yaml
  workflow.yaml
  docs/guide.md
  profiles/                 # Launchpad skill lists per stack
  skills/{name}/            # v3 packages
```

---

## Release

Pre-release tags on `contract-v3`; `main` is not moved. Maintainers release
with `scripts/release.py` ([docs/README.md](docs/README.md#releasing)). A
programme that pins an rc tag sets `channel: pre-release` in its launchpad
harness config.

## License

MIT — see [LICENSE](LICENSE).
