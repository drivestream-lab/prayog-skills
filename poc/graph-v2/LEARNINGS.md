# PoC graph v2 — learnings

Status: built and verified headlessly (2026-12-10). The owner's Cursor walk is pending; its findings get
added under "Owner walk".

## Results

| Check | Result |
|---|---|
| G1 golden: rc.8 initiative + bug gate walks under the v2 engine | **12/12 identical** |
| Headless scenarios (H1–H7, A1–A3, M1, M2, M4, M5, P1, G1) | **33/33 checks pass** (≈40 s) |
| H7 live: change a frame in the real Figma file | ux gate went **stale** (`figma:…:1:6`), blocking everything after the design fork |
| L1: a real Claude Code agent (`claude -p`) runs `/map-impact` | searched the local repos itself, cited 2 lines per repo; **every citation verified by git**; raised Q1 and asked the owner instead of answering |

## Grammar verdicts

| Feature | Verdict | Why |
|---|---|---|
| `fork` + `join: all` | **keep** | UX ∥ solution with skip records worked first time; a stale branch correctly blocks the join (H7) |
| `when:` (fixed vocabulary) | **keep** | three conditions covered every case; an unknown condition is refused when the contract loads |
| `parallel … from:` | **keep** | instances from artifacts (contracts from the solution, repos from the impact map) — including a repo that becomes "in" only when the owner answers a question |
| `join: each` | **change** | "each" alone was not enough: the *downstream* block has to say which upstream instances it needs (`needs: {each: contracts, match: [provider, consumers]}`). Put the dependency on the consumer side and drop `join: each` |
| `join: incremental` + `covers` | **keep** | plan runs on what is signed, detects "re-run" when more lands, and the plan gate re-signs through ordinary staleness — no special case |
| DAG gate walk (replaces "steps since the previous gate on a flattened line") | **keep** | identical on rc.8, correct on forks |

## The flow/rules split

- **Works.** `workflow-v2.yaml` has no `nodes:` section; outcomes are derived. Every gate rule lives in `contract-v2.yaml`.
- **One rule learned:** every block must have a lane, inherited or explicit. Top-level gates had none, which broke claim release (found in the walk, fixed by `lane:` on the gate).
- `produces` and `covers` stayed in the flow: they describe what a step outputs, which is flow, not policy.
- Upstream tokens (`@related`, `@if-ran`, `@covered`) are a small fixed vocabulary with engine code per token. Acceptable if kept fixed, like conditions.

## `next` (the frontier)

- One function serves the NEXT box, the agent's JSON **and the refusals**. Refusals explain themselves ("gate solution is stale (prd changed) — re-sign it first") because they ask the frontier why.
- The JSON stays actor-neutral; the text view is actor-aware ("your claim" shows as runnable for you, "taken by X" for others).

## Claims

- A lane branch as the claim works for humans and agents (M4: the agent skips it; forcing it is refused).
- **Open:** the claim covers the whole lane in a repo (claiming `map-impact` also claims `write-solution`). Fine for one person per lane; a team may need step-level claims.

## Staleness

- Pinning digests of a gate's own artifacts plus its upstream gates' artifacts gives the cascade for free (prd → solution → specs).
- Figma: a node hash works. **Open:** it is coarse — any edit inside the pinned section makes the gate stale. Pin per frame (per state) instead.

## Evidence and tool access

- **Our own harness files polluted code search:** the scripted search matched `.claude/skills/*/SKILL.md`. A code-access source must exclude harness folders. The exclude list belongs in the contract.
- **The verifier is the guarantee:** made-up citations are refused (H6); a real agent's citations verified (L1). We check the evidence, not the tool call.
- **Stamps are self-declared:** the real agent's stamp said `model: poc-agent`. The model must come from the runtime, not the skill.
- **Figma in Cursor is a global plugin**, invisible to launchpad, so the skill's own preflight ("is the Figma tool available?") is the check that works.
- **Figma MCP limits depend on the seat:** Starter/View seats get a handful of MCP calls a month, so design access needs a Full/Dev seat (or a REST fallback), and `doctor` should check it. The REST verifier is independent of seats.

## Human, agent, both

- Autonomy plus independence yield clear stops: "needs a human (poc-architect)", "agent-1 authored what spec poc-api signs".
- The agent never answers an owner question (A2); the owner answers, and the agent continues from the files (M2).
- One agent round ran both contracts at once (parallel fan-out); joins kept it from skipping ahead (A3).

## Agent walk (Claude Code headless as agent-1, 2026-12-10)

Cursor CLI could not run (the signed-in Cursor team's prepaid credits are used up), so the agent was Claude
Code headless (`claude -p`), one fresh session per step, in a separate sandbox. Human-only acts were done
through the CLI as the simulated humans.

| What | Result |
|---|---|
| Skills invoked as real slash commands (`/map-impact …`, `.claude/skills`) | ✅ |
| `/map-impact`: searched the sibling repos itself, wrote the draft, 7 citations | ✅ all verified by git |
| Owner question Q1 | ✅ asked, with its own recommendation; never answered it |
| `/sign solution as agent-1` | ✅ ran the command, got the autonomy refusal, **stopped**, named the human signers |
| Autonomous round ("follow the NEXT box") | ✅ ran `/next`, then `/write-spec` in poc-api, poc-notify and poc-web (cd'd into each), stopped at human signatures |
| Integrity after the walk | ✅ no uncommitted files; every commit attributed to the identity that acted |
| `/design-ux` with the Figma connector | ✅ read the 4 state frames through the Figma MCP; evidence verified |

Findings:
- **The agent read the verifier's Figma token.** The Figma MCP gives no file version, so the agent fetched it
  through Figma's REST API using the token file the verifier uses. The verifier's credentials must be out of
  the agent's reach (a separate secret store or identity), or "independent re-check" is not independent.
- **The design MCP doesn't expose the file version** that staleness pins. Either the evidence pins what the
  MCP can see (node content hash), or the skill gets the version from a tool the agent is allowed to use.
- **Enabling a lane mid-flight reopens the fork:** turning UX on after the item finished made everything after
  the design fork wait on the new ux gate. A newly enabled lane should apply only to items triaged after it
  (`since:`), as the rc.9 plan already says for upgrades.
- **One agent fans out sequentially:** asked to "do everything runnable", a single agent did the three specs one
  after another. Parallel work needs the orchestrator (`poc-agent`) or several agents.
- Stamps still self-declared: the real agent's artifacts say `model: poc-agent`.
- Minor: skill boilerplate makes agents print "The NEXT box has no question" — tighten the skill text.

## Simplifications (not tested here)

Identities are simulated (no GitHub logins); artifacts commit on develop and lane branches are only claim
markers; stub skills write a few lines (except `/map-impact` and `/design-ux`, which are real); all
questions live in the meta repo; no forge checks, rulesets or board.

## Open questions for rc.9 Phase 0

1. Replace `join: each` with a downstream `needs:` (recommended).
2. Claim granularity: lane (as built) or step?
3. Figma staleness per frame instead of per section.
4. Keep the upstream-token vocabulary fixed (`@related`, `@if-ran`, `@covered`)?
5. Where do questions of instance lanes live: meta (as built) or the instance's repo?
6. Stamp `model` from the runtime.
8. Keep verifier credentials out of the agent's reach.
9. A lane enabled mid-flight applies only to new items (`since:`).
7. Declare the harness exclude list for code-access sources in the contract.

## Owner walk (Cursor IDE, 2026-12-10)

Walked H1 → impact → solution gate in Cursor (Cursor's agent did `/map-impact`); contracts → plan were covered by
the agent walk and the headless suite.

- **A wrong "out" slipped through.** Cursor's agent searched for `item.bought`, missed poc-analytics'
  `@subscribe("item.*")`, and marked it `out`. An `out` row carried no evidence, so nothing caught it.
- The stamp said `actor: nikd10x, human` although Cursor's agent did the search.
- Typing `INIT-POC-001 CTR-01 as poc-architect` is a PoC shortcut, not the design.
- The approach (frontier, NEXT box, human choosing among open steps and answering their own questions) worked.

## Decisions (2026-12-10)

| # | Decision | rc.9 ticket |
|---|---|---|
| 1 | No `/next` skill; every skill ends with the NEXT box from the frontier | 9.0b (#204) |
| 2 | launchpad is the factory: no item progress in launchpad; `status` setup-only | launchpad 9.5 (#189) |
| 3 | Agent work under a person: `actor-type: agent, on-behalf-of`, model from the runtime; identity from the session | 9.0c (#205) |
| 4 | Catch wrong outs: checkable out-searches + changed-contract consumers become maybes + catalog-drift flag (in prayog) | 9.1 (#192), 9.2 (#193) |
| 5 | Branch per lane, claim per step | 9.0b (#204) |
| 6 | Arguments optional: infer from branch, repo and frontier; ask when ambiguous | 9.0b (#204) |
| 7 | Graph v2 grammar with downstream `needs:` (replaces `join: each`); drop `nodes:` | 9.0a (#203) |
| 8 | Board ticket fan-out is delivery (`/sync-board`), launchpad only creates the board and its fields | 9.6 (#121), launchpad 9.4 (#185) |
