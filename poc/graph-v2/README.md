# PoC: graph v2 — walk it in Cursor

Tracker: prayog-skills #201 · Draft PR #202 (never merged) · Results: `LEARNINGS.md`

A local sandbox (no GitHub) for one initiative, `INIT-POC-001` ("mark an item bought, and tell the
flatmates"), across a meta repo and five service repos. You walk it as a human in Cursor; `poc-agent`
walks it as an agent; you can mix both.

## Setup (once, or any time to reset)

```bash
prayog-skills/poc/graph-v2/setup.sh                    # → ~/workspace/drivestream-lab/poc-graph-v2
prayog-skills/poc/graph-v2/setup.sh --with-ux-skills   # same, with the UX lane's skill installed
```

Then open **`poc-graph-v2/poc-meta`** in Cursor (one folder per window, like a real programme).
Every skill ends with the NEXT box; follow it. In a terminal: `../bin/poc next INIT-POC-001`.

Identities (simulated): `nikd10x` (you, default), `poc-architect` (a second human), `agent-1` (an agent).
Say "as poc-architect" to a skill to act as that person. Figma: the UX steps read the real file
"Prayog PoC – Mark bought" (Mobility team); the check uses `FIGMA_TOKEN` or `~/.config/prayog-poc/figma_token`.

## The walk (human, in Cursor)

| Step | Where | Do | You should see |
|---|---|---|---|
| H1 | poc-meta | `/sign prd INIT-POC-001` | the design fork: UX **skipped** (record written), solution runnable |
| — | poc-meta | `/map-impact` — the agent searches the other repo folders and cites code | rows in/maybe/out with evidence; **Q1** about poc-analytics |
| — | poc-meta | answer Q1 in chat (B recommended) | write-solution runnable |
| — | poc-meta | `/write-solution`, then `/sign solution as poc-architect` (you wrote it, so you can't sign it) | contracts fan out: CTR-01 in poc-api, CTR-05 in poc-notify |
| H2 | poc-api | open poc-api, `/write-contract INIT-POC-001 CTR-01` | web's spec waits for **both** contracts |
| M5 | poc-api | `/sign contract INIT-POC-001 CTR-01 as poc-architect` | partial: still needs web-design (you) |
| H5 | poc-meta | try `/write-contract INIT-POC-001 CTR-05` in poc-meta | refused: runs in poc-notify |
| H3 | poc-api / poc-notify | finish the contracts, write and sign two specs | `/plan-build` runs on 2 of 3 specs (incremental) |
| H4 | poc-meta | edit `docs/prd/INIT-POC-001.md` | prd stale → after re-sign, solution stale → specs refuse |
| H6 | poc-meta | give `/map-impact` a citation that isn't in the code | refused: unverified evidence |
| H7 | (UX setup) | `../bin/poc enable-ux`, `/sign prd`, `/design-ux` (Figma MCP), sign ux; then change a frame in Figma | evidence verified; then ux gate **stale** |

## With the agent (terminal, any folder in the sandbox)

```bash
../bin/poc-agent INIT-POC-001 --once          # one round: runs what an agent may do, reports what waits
../bin/poc-agent INIT-POC-001 --until-stuck   # rounds until only humans can move it
../bin/poc-agent INIT-POC-001 --live          # keeps running while you work in Cursor (Ctrl-C to stop)
../bin/poc-agent INIT-POC-001 --once --llm    # one step done by a real Claude Code agent (claude -p)
```

Mixed cases: start a step yourself and run `--once` (M4: the agent skips your claim); let the agent write
the solution and sign it yourself (M1); write one spec and let the agent continue (M2).

## What's where

| File | Role |
|---|---|
| `workflow-v2.yaml` | the flow only (fork, when, parallel from, joins) |
| `contract-v2.yaml` | the rules only (gates, signers, autonomy, artifacts, conditions, evidence) |
| `FORMATS.md` | every record and the `next --json` schema |
| `engine.py` | state from files, the frontier, staleness, claims, signers |
| `verify.py` | evidence re-checks: git (code), Figma REST (design) |
| `poc.py` / `agent.py` | the CLI and the orchestrator |
| `golden_test.py` | rc.8 walks unchanged under the v2 engine |
| `scenario_test.py` | every scenario, headless |

Write your notes in `poc-graph-v2/FINDINGS.md` as you go.
