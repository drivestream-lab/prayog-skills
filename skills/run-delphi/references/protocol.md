# `/run-delphi` protocol: register, rounds, scoring, PM questions, PRD changes

Read with [experts.md](experts.md) (the panel and its brief).

## 1. Artifacts (all under `docs/`, meta repo, like the other PM-lane papers)

```text
docs/delphi/{id}.md                                   the initiative's Delphi summary (index)
docs/delphi/{id}/questions.md                         the PM's answers after each round
docs/delphi/{id}/rounds/{n}/blockers.md               the key-blocker register as this round saw it
docs/delphi/{id}/rounds/{n}/expert-{role}-assessment.md   one per expert: domain, technology, business, specialist-<field>
docs/delphi/{id}/rounds/{n}/discussion.md             the shared discussion round
docs/delphi/{id}/rounds/{n}/report.md                 the round report (carries the handoff)
```

`{n}` is the round, 1 to 3. The revised PRD candidate stays at
`docs/prd/{id}/1.md`, revised in place by `/run-delphi` from the Delphi record.

## 2. Key blockers

From PRD candidate 1, before round 1:

1. Every blocking open question (`OPQ-*` with `blocking: true`).
2. Every open assumption (`ASM-*`), kill assumptions (`kills_shape: true`) marked
   **PM-authority**.
3. The success measure's kill line and thresholds, marked **PM-authority**.

Non-blocking open questions are **advisory**: experts assess them, they never
enter the denominator. A new blocking gap a round surfaces (a data flow or
input a brought-in item adds) joins the register of the next round under its
parent's id with a suffix, or as the `OPQ-*` it becomes.

## 3. PM-authority fence

Experts never close these; they may only benchmark them, and the status is
`open-pm`:

- a kill assumption (`kills_shape: true`);
- the problem's evidence (frequency, cost, source) and other facts only the PM holds;
- scope appetite: a discovered surface cut, moved later or brought in
  (`scope-change`) is a proposal (`proposed-scope`) until the PM ratifies it;
- the kill line, success and guardrail thresholds and what counts toward them.

## 4. Round status of each key blocker

| Status | Meaning | Counts as solved by consensus |
|---|---|---|
| `consensus` | all experts agree, or at least two thirds agree with no unresolved veto on feasibility, security, safety or legal compliance, backed by cited evidence, and the item is not PM-authority | yes |
| `proposed-scope` | consensus on a scope proposal the PM has yet to ratify | yes (the panel agreed; the PM still decides) |
| `open-disagreement` | experts remain split | no |
| `open-pm` | PM-authority | no |
| `pm-answered` | the PM answered it after an earlier round | yes, as the PM's answer |

## 5. Score and acceptance

`solved % = key blockers solved by consensus / key blockers × 100`

- **more than 80%** → `accepted`.
- **80% or less**, rounds left → `repeat`: the next round works only on what is
  still open and on gaps the round surfaced.
- **80% or less after round 3** → `escalated`: apply only what the panel solved,
  and hand every open item to the PM.

`prayog lint delphi` recomputes the score and the verdict from the report's
manifest and refuses a report that disagrees.

## 6. PM questions after each round

After each round's report, put to the PM, one question per turn, in the shape of
`prayog-skills/references/question-message.md`, every item the round leaves for
the PM:

- every `open-disagreement` and `open-pm` key blocker;
- every `proposed-scope` item, for the PM to cut, move later or bring in;
- every consensus the report marks as needing the PM (a jurisdiction, a policy
  such as credit, who sees what);
- a point the PM's own answer left unstated, as a follow-up (`Q3a`).

Never ask again what the PM already answered. Record each answer in
`docs/delphi/{id}/questions.md` with `prayog ask record`.

## 7. Templates

### Assessment (`expert-{role}-assessment.md`)

```markdown
# Expert assessment — <role>, round <n> — <id>
- Mode: independent (no other expert's assessment of this round read before posting)
- Jurisdiction assumed: <country, or none>

## Blocker walk
### <ID> — <short title>
- Identical solution in the domain?: yes / partial / no — <what exists, real URLs>
- Practicality: high / medium / low — <fit>
- Feasibility: high / medium / low — <effort and risks>
- Proposed answer: <answer, or "PM decides">
- Confidence: high / medium / low
- Veto: none / <feasibility | security | safety | legal>: <reason>
- New sub-questions: <none, or list>
```

### Discussion (`discussion.md`)

```markdown
# Discussion — round <n> — <id>
Shared: <the assessment files of this round>

## <role>
<response to disagreements, trade-offs and new sub-questions, with evidence>

## Outcome by item
| Item | Outcome after discussion | Status |
|---|---|---|
```

### Round report (`report.md`)

```markdown
---
skill: run-delphi
…
---
# Delphi round <n> report — <id>

## Panel
## Key blockers
## Outcome
| Item | Panel outcome | Status | Needs PM? |
|---|---|---|---|
## Score
## PM questions after this round
## manifest
```

Manifest of a round report (`returned`: candidate 1's `returned`, when a major judgement returned the promoted PRD as candidate 1; an earlier pass's reports then count for nothing):

```json
{
  "id": "<id>",
  "round": 1,
  "returned": 0,
  "panel": ["domain", "technology", "business"],
  "key_blockers": ["OPQ-01", "ASM-01"],
  "advisory": ["OPQ-10"],
  "items": [{"id": "OPQ-01", "status": "proposed-scope", "needs_pm": true}],
  "solved": 10,
  "solved_pct": 83.3,
  "verdict": "accepted",
  "pm_questions": ["OPQ-01"],
  "read": ["docs/prd/<id>/1.md"],
  "sources": [{"artifact": "prd-candidate", "repo": "<meta>", "path": "docs/prd/<id>/1.md", "commit": "<sha>", "status": "unsigned"}],
  "callouts": [],
  "handoff": {"stage": "run-delphi", "outcome": "pass"}
}
```

`handoff.outcome`: `needs-input` while a PM question of this round is unanswered,
or while the verdict is `repeat` and the next round has not run; `pass` once the
last round is accepted or escalated and every PM question after it is answered.

### Summary (`docs/delphi/{id}.md`)

Rounds run, panel, each round's score and verdict, the final verdict, every PM
answer with its question id, and the PRD changes with their provenance.

## 8. PRD changes and provenance

- A consensus outcome folded into candidate 1 is recorded where the PRD records
  decisions, with `source_stage: delphi`; where the PM answered, the decision
  names the PM's question (`q`).
- A decision of a kind the PM owns (`decision_kinds` `ask: always`) is folded
  only from the PM's answer. The panel's consensus alone is a proposal.
- Never delete or silently rewrite an assumption the outline carries; a close is
  the PM's, with its status note.
- An item left open stays open in `## open-questions` or `## assumptions` for
  `/run-readiness`, which asks only what remains open.
