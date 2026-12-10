---
name: map-impact
description: >-
  Solution lane, first step: decide which of the programme's repos an item
  touches, from the signed PRD and the code itself (not memory, not the catalog
  alone). Every repo is in, maybe or out; in and maybe cite the code that makes
  it so, out records what was searched. Maybes become questions to their owner.
  Writes docs/impact/{id}.md in the meta repo. Use after the prd gate, before
  /write-solution. One skill for a person and an agent.
disable-model-invocation: true
---

# Map impact

> **Agents:** read this file and follow it. Do not invoke it as a tool — `disable-model-invocation` only stops automatic triggering.

## Job

Name **which repos change** for this item, and **why**, with evidence anyone
can re-check. With many repos this is the item's first real decision: a repo
missed here is found mid-build; a repo included for nothing walks a spec for
nothing.

This is not `/write-solution` (contracts, order) and not `/ground-prd` (how a
repo does its part). Do not design anything here.

## Start

Follow `prayog-skills/references/next-step.md` § Start: the item comes from
where you are, then `claim.py map-impact`.

## Code access (check first)

You need to read every repo's code. Use, in this order, what the session has:

1. a **code-graph tool** (an MCP the programme configured: callers, subscribers);
2. the **workspace**: the repos cloned beside this meta repo (`../<repo>`); read
   and search them;
3. **GitHub code search** (`gh search code --owner <org> …`): text only.

If none is available, **stop** and say: "Code access is not available: clone the
programme's repos beside the meta repo (launchpad workspace sync) or enable the
programme's code-graph tool." An impact map from the catalog alone is a guess
(`no-code-access`).

Never cite harness files (`.cursor/`, `.claude/`, `.agents/`, `.harness/`,
`prayog-skills/`, …; contract `code_access.exclude`): they mention every
requirement and prove nothing (`harness-evidence`).

## Sequence

1. Read the signed PRD (`docs/prd/{id}.md`): the requirements and contracts it
   names. Read the service catalog (`config/service-catalog-*.yaml`): what each
   repo owns, provides and consumes.
2. For **every service repo** in the catalog, search its code for what the
   requirements touch: the routes, events, schemas and calls involved. Search
   for wildcards and patterns too (a subscriber to `item.*` receives
   `item.bought`).
3. Decide each repo:
   - **in**: the code shows it must change. Cite it: `{source, at:
     "<repo>@<full commit sha>", path, line, quote}` — `at` is `git -C ../<repo>
     rev-parse HEAD` on its integration branch; `quote` is text on that line.
   - **maybe**: the code shows a link you cannot settle (it subscribes to all
     item events; does this change it?). Cite it, and raise a question to the
     repo's owner (kind `impact`).
   - **out**: nothing it owns is touched. Record **what you searched for**
     (`searched: [...]`); the check searches again and refuses an out it can
     contradict (`out-contradicted`).
4. Ask the maybe questions in chat, one per turn, through
   `prayog-skills/references/question-message.md`; record each in
   `docs/impact/{id}-questions.md`. A maybe answered "in" joins the impact.
5. Write `docs/impact/{id}.md` with the manifest, then run `check.py map-impact {id}` (the id may be left out).
   It re-reads every citation with git and re-runs every out search. Fix what
   it refuses; never argue with it.

## Verdict and next step

| Facts | Outcome → next |
|---|---|
| a maybe's question is unanswered | `needs-input` → re-run this skill (it asks the open question) |
| otherwise | `pass` → `/write-solution` |

## Manifest

The file ends with `## manifest`: one fenced `json` block.

```json
{
  "item": "INIT-XXX-001",
  "sources": ["workspace"],
  "repos": [
    {"repo": "shop-api", "verdict": "in", "why": "REQ-03: emits item.bought",
     "evidence": [{"source": "workspace", "at": "shop-api@<sha>", "path": "src/items.py", "line": 8,
                   "quote": "bus.emit(\"item.bought\""}]},
    {"repo": "shop-analytics", "verdict": "maybe", "why": "subscribes to every item event", "q": "Q1",
     "evidence": [{"source": "workspace", "at": "shop-analytics@<sha>", "path": "src/counters.py", "line": 5,
                   "quote": "@subscribe(\"item.*\")"}]},
    {"repo": "shop-billing", "verdict": "out", "why": "owns invoices only",
     "searched": ["item.bought", "item.*", "/bought"]}
  ],
  "handoff": {"stage": "map-impact", "outcome": "pass", "next": "write-solution"}
}
```

## End of run

Follow `prayog-skills/references/next-step.md` § End: one line saying what this
run produced, then the NEXT box `check.py map-impact` printed, **verbatim**.

## Stamp

Write these fields in the frontmatter of both files. `contract-version` is 3.

| Field | Value |
|---|---|
| contract-version | 3 |
| skill | map-impact |
| skill-version | 3.0.0-rc.9 |
| kind | the item's kind |
| repo | `owner/name` of the meta repo |
| role | tech-lead |
| lane | solution (from `delivery-contract.yaml` lanes) |
| act | author |
| actor | from `stamp.py` (the session's identity, never typed): the person's login, or the agent runtime (e.g. claude-code) when an agent runs the skill |
| actor-type | from `stamp.py`: human, or agent when an agent runtime runs the skill |
| on-behalf-of | from `stamp.py`, an agent's stamp only: the person whose session the agent works in (they never sign this work) |
| model | from `stamp.py --model <id>`: the model an agent runs as (never n/a); n/a for a person |

## NON-NEGOTIABLE

1. Write only `docs/impact/`. Do not design contracts or order here.
2. Every service repo in the catalog has a row.
3. In and maybe cite product code that reads back; out records its searches.
4. A maybe is the owner's call: ask it, never settle it.
5. Same skill for a person and an agent.

## How to run

**Person.** Open the meta repo, with the programme's repos cloned beside it.
Follow § Sequence.

**Agent.** Same steps, same paths, same stamp.
