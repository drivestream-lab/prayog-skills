# prayog-skills

**Agent skills and the delivery contract for specification-driven delivery.**
The setup pins this repo into a programme; the same pin runs in **Cursor**,
**Claude Code**, PI and OpenCode. People and agents walk one contract,
`sdd-delivery/v3`, from `/write-outline` to the closure pull request. A gate
is signed by its decider approving its pull request; one required check,
`prayog`, guards the rest ([docs/policy-checks.md](docs/policy-checks.md)).

| | |
|---|---|
| **Tag** | **`v3.0.0-rc.9.2`** (pre-release on `contract-v3`, not `main`); [`VERSION`](VERSION) |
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

## UX lane

The UX lane turns a signed PRD into reviewed lo-fi wireframes and a clickable
Figma prototype, then hands a UX final report to the next lane. It is
provisioned and off by default; governance turns it on with
`lanes.ux.enabled`. When on, it runs after the PRD gate, beside the solution
lane, and both join before contracts.

| Step | Who | Skill | Writes |
|---|---|---|---|
| 1. UX intake | ux-researcher | `/write-ux-brief` | `docs/ux/{id}/ux-brief.md` and the index `docs/ux/{id}.md`; the `Customer Journey Flowcharts` and `Gaps & Assumptions` pages in Figma |
| 2. Lo-fi wireframe | ui-designer | `/build-lofi-wireframe` | `docs/ux/{id}/prototype-manifest.md` and greyscale Figma frames wired as one clickable prototype |
| 3. Validation plan | ux-researcher | `/plan-ux-validation` | `docs/ux/{id}/test-plan.md` |
| 4. Feedback synthesis | ux-researcher | `/distill-ux-feedback` | `docs/ux/{id}/validation-report.md` and the final report `docs/reports/{id}-UX-{report_name}-{version}.md` |
| 5. Review | ux-reviewer, not the author | `/review-ux`, in a fresh chat | `docs/ux/{id}/review.md` (checklist `C01`–`C36`) |
| 6. Sign | design-decider | approves the UX pull request | `{kind}/{id}-ux` |

Instructions:

1. **Start from a signed PRD.** `/write-ux-brief` refuses a PRD that is not
   signed or not ready. List every actor, journey (`J-nn`) and UI-affecting
   requirement (`REQ-nn`), the screen inventory and the six-state matrix.
   Record every unsettled product fact as an `OQ-nn` for the PM; never settle
   one yourself.
2. **Draw the customer journey flowcharts in Figma first,** one per `J-nn`,
   before any wireframe or final UX design.
3. **Keep every UX artefact in the item's Figma file,** not only in markdown:
   the journey flowcharts, the interactive prototype, the red open-issue notes
   and the `Gaps & Assumptions` page. Use the Figma plugin; do not vendor
   Figma's own skills.
4. **Build lo-fi in greyscale** for every screen in the brief. Add a **red
   annotation note** on each screen affected by an open issue; red notes are
   the one exception to greyscale. Flag flows that depend on live data, maps
   or offline behaviour (`REQ-50`) for a coded prototype, and keep the
   recorded-walkthrough fallback (`REQ-51`). Save a **named Figma version**
   and record its version ID in the index, the prototype manifest and the
   final report.
5. **Plan validation** with scenario tasks, participant codes only
   (`PDT-nn`, `FT-nn`) and synthetic data.
6. **Distil feedback** from real session notes only. If no sessions have run,
   mark the validation report pending; never invent sessions, quotes or
   findings. Write the final report with its seven sections: status and
   signoff, PRD input hashes, Figma links, completed flows, open issues, gaps
   and the handoff envelope. Leave the human signoff rows `pending`.
7. **Review before closing the round.** Run the end-to-end persona flow
   review gate: put all interactive screens on one Figma page so every click
   works in Present mode, confirm every screen is reachable with no dead ends
   or broken links, inspect rendered screenshots for incomplete screens or
   clipped text, and trace every persona's full flow. `/review-ux` then runs
   the `C01`–`C36` checklist.
8. **Open the UX lane pull request** from `{kind}/{id}-ux` into the
   integration branch. The `ux` gate is signed by the design-decider
   approving that pull request; `docs/ux/{id}.md` records the pinned Figma
   version ID. The signer must not be an author of the pull request.

The step-by-step walk is in [docs/guide.md](docs/guide.md); the rules are in
[`delivery-contract.yaml`](delivery-contract.yaml) and
[`workflow.yaml`](workflow.yaml).

## Delphi step

`/run-delphi` reviews PRD candidate 1 with a panel of experts **after**
`/write-prd` writes candidate 1 and **before** the first `/run-readiness`, so
evidence-backed blockers are settled before the PM spends readiness rounds on
them.

| | |
|---|---|
| **Where** | pm lane: `/write-prd` candidate 1 → `/run-delphi` → `/run-readiness` candidate 1 (`workflow.yaml`) |
| **Panel** | a **domain** expert (competitor products, domain conventions), a **technology** expert (tech stack, security, feasibility) and a **business** expert (operations, sales); a specialist only when the domain needs one. Each expert is a separate agent |
| **A round** | each expert works independently: researches web and data sources and walks every key blocker (does an identical solution exist in the domain, is it practical, is it feasible). Then the assessments are shared, a discussion round follows, and the round report scores the key blockers solved by consensus |
| **Accept** | more than 80% of key blockers solved by consensus. Otherwise the next round runs, at most 3 rounds; still at or below 80% after round 3, the step escalates and hands every open item to the PM |
| **PM authority** | the panel never closes a kill assumption, the problem's evidence, scope appetite or the kill line; it may only benchmark them |
| **PM questions** | after each round, every item the round leaves for the PM is asked one question per turn in the question-message format ([references/question-message.md](references/question-message.md)); the answers are folded into candidate 1 before readiness, and readiness then asks only what remains open |
| **Check** | `prayog check run-delphi {id}` (`prayog lint delphi <report>`) recomputes the score and verdict and refuses a step that hands on with a PM question unasked or unanswered |

Artifacts, under `docs/` like the other steps' papers (dropped at the prd gate):

```text
docs/delphi/{id}.md                                      summary of the initiative's Delphi run
docs/delphi/{id}/questions.md                            the PM's answers after each round
docs/delphi/{id}/rounds/{n}/blockers.md                  the key-blocker register of round n
docs/delphi/{id}/rounds/{n}/expert-{role}-assessment.md  one per expert (domain, technology, business, specialist-<field>)
docs/delphi/{id}/rounds/{n}/discussion.md                the discussion round
docs/delphi/{id}/rounds/{n}/report.md                    the round report
docs/prd/{id}/1.md                                       candidate 1, revised in place with source_stage: delphi
```

The protocol, scoring and templates are in
[skills/run-delphi/references/protocol.md](skills/run-delphi/references/protocol.md);
the panel and its brief in
[skills/run-delphi/references/experts.md](skills/run-delphi/references/experts.md).

## Read next

| You | Read |
|---|---|
| Walk the pin (PM, tech lead, engineer, QA, decider) | [docs/guide.md](docs/guide.md) |
| Build or change a skill, extend the workflow, release | [docs/README.md](docs/README.md) |
| Adopt a community skill | [docs/community-skills.md](docs/community-skills.md) |

Our names, not BMAD's: artifacts answer why, capabilities, constraints,
non-goals and success under **our** headings. DORA charts are not this repo;
`records.online-signal` is the socket a partner can chart.
