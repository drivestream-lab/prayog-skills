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
7. Declare the harness exclude list for code-access sources in the contract.

## Owner walk

_Pending: notes from `poc-graph-v2/FINDINGS.md` go here._
