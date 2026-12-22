# prayog-skills

**Agent skills and the delivery contract for specification-driven delivery.**
The setup pins this repo into a programme; the same pin runs in **Cursor**,
**Claude Code**, PI and OpenCode. People and agents walk one contract,
`sdd-delivery/v3`, from `/write-outline` to the closure pull request. A gate
is signed by its decider approving its pull request; one required check,
`prayog`, guards the rest ([docs/policy-checks.md](docs/policy-checks.md)).

| | |
|---|---|
| **Tag** | **`v3.0.0-rc.9.1`** (pre-release on `contract-v3`, not `main`); [`VERSION`](VERSION) |
| **Set up with** | any setup supporting `sdd-delivery/v3`, lock schema 13 and manifest schema 2 ([docs/setup-interface.md](docs/setup-interface.md)) |
| **Contract** | [`delivery-contract.yaml`](delivery-contract.yaml) and [`workflow.yaml`](workflow.yaml): the rules; these pages do not restate them |
| **License** | [MIT](LICENSE) |

## Install

Through the setup only; it owns the pin and the Cursor and Claude Code mirrors
(do not use `npx skills add`). For each repo the setup runs this pin's
`prayog render-setup` and applies the manifest it prints: the meta repo (PM
lane) and every service repo (spec, build and integrate)
([docs/setup-interface.md](docs/setup-interface.md)).

The skill links are committed: clone with `--recurse-submodules` (on Windows,
with symlinks on — [docs/guide.md](docs/guide.md)), open the **repo root** and
invoke `/<name>`.

## Read next

| You | Read |
|---|---|
| Walk the pin (PM, tech lead, engineer, QA, decider) | [docs/guide.md](docs/guide.md) |
| Build or change a skill, extend the workflow, release | [docs/README.md](docs/README.md) |
| Adopt a community skill | [docs/community-skills.md](docs/community-skills.md) |

Our names, not BMAD's: artifacts answer why, capabilities, constraints,
non-goals and success under **our** headings. DORA charts are not this repo;
`records.online-signal` is the socket a partner can chart.
