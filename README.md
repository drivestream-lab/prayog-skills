# prayog-skills

**Agent skills and the delivery contract for specification-driven delivery.**
Launchpad pins this repo into a programme; the same pin runs in **Cursor**,
**Claude Code**, PI and OpenCode. People and agents walk one contract,
`sdd-delivery/v3`, from `/write-outline` to the last `/sign-gate`.

| | |
|---|---|
| **Tag** | **`v3.0.0-rc.7`** (pre-release on `contract-v3`, not `main`); [`VERSION`](VERSION) |
| **Pairs with** | [launchpad](https://github.com/drivestream-lab/launchpad) `@v0.5.40-rc.7` |
| **Contract** | [`delivery-contract.yaml`](delivery-contract.yaml) and [`workflow.yaml`](workflow.yaml): the rules; these pages do not restate them |
| **License** | [MIT](LICENSE) |

## Install

Through launchpad only; it owns the pin and the Cursor and Claude Code mirrors
(do not use `npx skills add`):

```bash
launchpad apply-harness --meta --apply             # PM lane, in <slug>-meta
launchpad apply-harness --repo <service> --apply   # spec, build and integrate, in each service
```

Skills are gitignored until clone + apply. Open the **repo root** and invoke
`/<name>`. A programme that pins an rc tag sets `channel: pre-release` in its
launchpad harness config.

## Read next

| You | Read |
|---|---|
| Walk the pin (PM, tech lead, engineer, QA, decider) | [docs/guide.md](docs/guide.md) |
| Build or change a skill, extend the workflow, release | [docs/README.md](docs/README.md) |
| Adopt a community skill | [docs/community-skills.md](docs/community-skills.md) |

Our names, not BMAD's: artifacts answer why, capabilities, constraints,
non-goals and success under **our** headings. DORA charts are not this repo;
`records.online-signal` is the socket a partner can chart.
